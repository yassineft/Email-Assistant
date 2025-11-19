"""
Utility functions for the Email Assistant.
"""

import os
import platform
from datetime import datetime, timedelta
from colorama import Fore, Style


def clear_screen():
    """Clear the terminal screen."""
    os.system('cls' if platform.system() == 'Windows' else 'clear')


def print_header(title: str):
    """Print a formatted header."""
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{title.center(60)}")
    print(f"{'='*60}{Style.RESET_ALL}\n")


def print_email(index: int, email_data: dict, compact: bool = False):
    """
    Print a formatted email summary.
    
    Args:
        index: Email index number
        email_data: Email dictionary
        compact: If True, print in compact single-line format
    """
    subject = email_data.get('subject', 'No Subject')
    sender = email_data.get('from', 'Unknown')
    date = email_data.get('date', 'Unknown')
    body_preview = email_data.get('body', '')[:150].replace('\n', ' ')
    has_attachments = email_data.get('has_attachments', False)
    attachment_count = email_data.get('attachment_count', 0)
    
    # Add attachment indicator to subject
    if has_attachments:
        attachment_badge = f" 📎({attachment_count})"
        subject = subject + attachment_badge
    
    if compact:
        # Compact format for category views
        formatted_date = format_timestamp(date)
        sender_short = extract_email_address(sender).split('@')[0][:20]
        subject_short = truncate_text(subject, 40)
        print(f"{Fore.YELLOW}[{index}] {Fore.WHITE}{formatted_date:15} {Fore.CYAN}{sender_short:20} {Fore.GREEN}{subject_short}")
    else:
        # Full format
        print(f"{Fore.YELLOW}[{index}] {Fore.GREEN}{subject}")
        print(f"    {Fore.CYAN}From: {Fore.WHITE}{sender}")
        print(f"    {Fore.CYAN}Date: {Fore.WHITE}{date}")
        if has_attachments:
            print(f"    {Fore.MAGENTA}📎 Attachments: {attachment_count} file{'s' if attachment_count > 1 else ''}")
        print(f"    {Fore.WHITE}{body_preview}...")
        print(f"{Fore.BLUE}{'-'*60}{Style.RESET_ALL}")


def parse_date_query(query: str) -> datetime:
    """
    Parse natural language date queries.
    
    Args:
        query: Natural language date string (e.g., "today", "yesterday", "last week")
        
    Returns:
        datetime object
    """
    query = query.lower()
    now = datetime.now()
    
    if "today" in query:
        return now.replace(hour=0, minute=0, second=0, microsecond=0)
    
    elif "yesterday" in query:
        return (now - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    
    elif "last week" in query or "past week" in query:
        return now - timedelta(days=7)
    
    elif "last month" in query or "past month" in query:
        return now - timedelta(days=30)
    
    else:
        return now - timedelta(days=7)  # Default to last week


def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to maximum length with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def extract_email_address(email_string: str) -> str:
    """
    Extract email address from string like 'Name <email@example.com>'.
    
    Args:
        email_string: Email string that may contain name and address
        
    Returns:
        Just the email address
    """
    if '<' in email_string and '>' in email_string:
        start = email_string.index('<') + 1
        end = email_string.index('>')
        return email_string[start:end]
    return email_string.strip()


def format_timestamp(timestamp: str) -> str:
    """Format email timestamp to readable format."""
    try:
        # Try to parse common email date formats
        from email.utils import parsedate_to_datetime
        dt = parsedate_to_datetime(timestamp)
        
        # Format relative to now
        now = datetime.now(dt.tzinfo)
        diff = now - dt
        
        if diff.days == 0:
            if diff.seconds < 3600:
                minutes = diff.seconds // 60
                return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
            else:
                hours = diff.seconds // 3600
                return f"{hours} hour{'s' if hours != 1 else ''} ago"
        elif diff.days == 1:
            return "Yesterday"
        elif diff.days < 7:
            return f"{diff.days} days ago"
        else:
            return dt.strftime("%b %d, %Y")
    except:
        return timestamp

