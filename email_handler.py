"""
Email Handler Module
Manages IMAP/SMTP connections and email operations.
"""

import os
import email
import imaplib
import json
from datetime import datetime, timedelta
from email.header import decode_header
from typing import List, Dict, Optional
from pathlib import Path


class EmailHandler:
    """Handles email account connection and operations."""
    
    def __init__(self):
        """Initialize email handler with credentials from environment."""
        self.email_address = os.getenv("EMAIL_ADDRESS")
        self.email_password = os.getenv("EMAIL_PASSWORD")
        self.imap_server = os.getenv("IMAP_SERVER", "imap.gmail.com")
        self.imap_port = int(os.getenv("IMAP_PORT", "993"))
        
        if not self.email_address or not self.email_password:
            raise ValueError(
                "EMAIL_ADDRESS and EMAIL_PASSWORD must be set in .env file"
            )
        
        self.connection = None
        self._connect()
        
        # Initialize category cache
        self.cache_dir = Path(".email_cache")
        self.cache_dir.mkdir(exist_ok=True)
        self.category_cache_file = self.cache_dir / "categories.json"
        self.category_cache = self._load_category_cache()
    
    def _connect(self):
        """Establish IMAP connection."""
        try:
            self.connection = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
            self.connection.login(self.email_address, self.email_password)
            self.connection.select("INBOX")
        except imaplib.IMAP4.error as e:
            raise ConnectionError(
                f"Failed to connect to email server: {str(e)}\n"
                "Check your email credentials and server settings in .env"
            )
    
    def close(self):
        """Close IMAP connection."""
        if self.connection:
            try:
                self.connection.close()
                self.connection.logout()
            except:
                pass
    
    def fetch_emails(
        self, 
        criteria: str = "ALL", 
        limit: int = 10,
        folder: str = "INBOX"
    ) -> List[Dict]:
        """
        Fetch emails from the server.
        
        Args:
            criteria: IMAP search criteria (e.g., "UNSEEN", "ALL", "SINCE_TODAY")
            limit: Maximum number of emails to fetch
            folder: Email folder to search (default: INBOX)
            
        Returns:
            List of email dictionaries
        """
        try:
            self.connection.select(folder)
            
            # Handle special criteria
            if criteria == "SINCE_TODAY":
                today = datetime.now().strftime("%d-%b-%Y")
                search_criteria = f'SINCE {today}'
            elif criteria == "UNSEEN":
                search_criteria = "UNSEEN"
            else:
                search_criteria = criteria
            
            # Search for emails
            status, messages = self.connection.search(None, search_criteria)
            
            if status != "OK":
                return []
            
            email_ids = messages[0].split()
            
            # Get most recent emails (up to limit)
            email_ids = email_ids[-limit:] if len(email_ids) > limit else email_ids
            email_ids = reversed(email_ids)  # Most recent first
            
            emails = []
            for email_id in email_ids:
                try:
                    email_data = self._fetch_email_by_id(email_id)
                    if email_data:
                        emails.append(email_data)
                except Exception as e:
                    # Skip problematic emails
                    continue
            
            return emails
        
        except Exception as e:
            raise Exception(f"Error fetching emails: {str(e)}")
    
    def _fetch_email_by_id(self, email_id: bytes) -> Optional[Dict]:
        """Fetch and parse a single email by ID."""
        try:
            status, msg_data = self.connection.fetch(email_id, "(RFC822)")
            
            if status != "OK":
                return None
            
            # Parse email
            email_body = msg_data[0][1]
            email_message = email.message_from_bytes(email_body)
            
            # Decode subject
            subject = self._decode_header_value(email_message["Subject"])
            
            # Get sender
            from_header = self._decode_header_value(email_message["From"])
            
            # Get date
            date_header = email_message["Date"]
            
            # Extract body
            body = self._get_email_body(email_message)
            
            # Check for attachments
            has_attachments, attachment_count = self._check_attachments(email_message)
            
            return {
                "id": email_id.decode(),
                "subject": subject or "(No subject)",
                "from": from_header or "Unknown",
                "date": date_header or "Unknown",
                "body": body or "(Empty message)",
                "has_attachments": has_attachments,
                "attachment_count": attachment_count,
                "raw": email_message
            }
        
        except Exception as e:
            return None
    
    def _decode_header_value(self, header_value: Optional[str]) -> str:
        """Decode email header value."""
        if not header_value:
            return ""
        
        decoded_parts = decode_header(header_value)
        decoded_string = ""
        
        for part, encoding in decoded_parts:
            if isinstance(part, bytes):
                if encoding:
                    decoded_string += part.decode(encoding, errors='ignore')
                else:
                    decoded_string += part.decode('utf-8', errors='ignore')
            else:
                decoded_string += str(part)
        
        return decoded_string
    
    def _get_email_body(self, email_message) -> str:
        """Extract plain text body from email."""
        body = ""
        
        if email_message.is_multipart():
            for part in email_message.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition"))
                
                if content_type == "text/plain" and "attachment" not in content_disposition:
                    try:
                        charset = part.get_content_charset() or 'utf-8'
                        body = part.get_payload(decode=True).decode(charset, errors='ignore')
                        break
                    except:
                        pass
        else:
            try:
                charset = email_message.get_content_charset() or 'utf-8'
                body = email_message.get_payload(decode=True).decode(charset, errors='ignore')
            except:
                body = str(email_message.get_payload())
        
        return body.strip()
    
    def _check_attachments(self, email_message) -> tuple:
        """
        Check if email has attachments.
        
        Returns:
            Tuple of (has_attachments: bool, attachment_count: int)
        """
        attachment_count = 0
        
        if email_message.is_multipart():
            for part in email_message.walk():
                content_disposition = str(part.get("Content-Disposition", ""))
                
                # Check if part is an attachment
                if "attachment" in content_disposition:
                    attachment_count += 1
                elif part.get_content_maintype() != 'multipart':
                    # Check for inline attachments (images, etc.)
                    filename = part.get_filename()
                    if filename:
                        attachment_count += 1
        
        return (attachment_count > 0, attachment_count)
    
    def mark_as_read(self, email_id: str):
        """Mark an email as read."""
        try:
            self.connection.store(email_id.encode(), '+FLAGS', '\\Seen')
        except Exception as e:
            print(f"Error marking email as read: {str(e)}")
    
    def mark_as_unread(self, email_id: str):
        """Mark an email as unread."""
        try:
            self.connection.store(email_id.encode(), '-FLAGS', '\\Seen')
        except Exception as e:
            print(f"Error marking email as unread: {str(e)}")
    
    def get_folders(self) -> List[str]:
        """Get list of available email folders."""
        try:
            status, folders = self.connection.list()
            if status == "OK":
                folder_list = []
                for folder in folders:
                    # Parse folder name (simplified)
                    folder_name = folder.decode().split('"')[-2]
                    folder_list.append(folder_name)
                return folder_list
            return []
        except Exception as e:
            print(f"Error getting folders: {str(e)}")
            return []
    
    def _load_category_cache(self) -> Dict:
        """Load category cache from disk."""
        try:
            if self.category_cache_file.exists():
                with open(self.category_cache_file, 'r') as f:
                    return json.load(f)
        except Exception:
            pass
        return {}
    
    def _save_category_cache(self):
        """Save category cache to disk."""
        try:
            with open(self.category_cache_file, 'w') as f:
                json.dump(self.category_cache, f)
        except Exception as e:
            print(f"Warning: Could not save category cache: {str(e)}")
    
    def cache_email_category(self, email_id: str, category: str, date_category: str):
        """Cache email categorization."""
        self.category_cache[email_id] = {
            'category': category,
            'date_category': date_category,
            'cached_at': datetime.now().isoformat()
        }
        self._save_category_cache()
    
    def get_cached_category(self, email_id: str) -> Optional[Dict]:
        """Get cached category for an email."""
        return self.category_cache.get(email_id)

