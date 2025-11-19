"""
Email Categorizer Module
Classifies emails into categories using AI and date-based sub-categories.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional
from ai_backend import AIBackend


class EmailCategory:
    """Email category definitions."""
    PRIMARY = "primary"
    SOCIAL = "social"
    PROMOTIONS = "promotions"
    NOTIFICATIONS = "notifications"
    
    ALL_CATEGORIES = [PRIMARY, SOCIAL, PROMOTIONS, NOTIFICATIONS]
    
    CATEGORY_DESCRIPTIONS = {
        PRIMARY: "Important personal or work emails, direct communications",
        SOCIAL: "Social media notifications, friend updates, community messages",
        PROMOTIONS: "Marketing emails, newsletters, promotional offers",
        NOTIFICATIONS: "System notifications, receipts, confirmations, automated messages"
    }
    
    CATEGORY_ICONS = {
        PRIMARY: "📧",
        SOCIAL: "👥",
        PROMOTIONS: "🏷️",
        NOTIFICATIONS: "🔔"
    }


class DateCategory:
    """Date-based sub-categories."""
    TODAY = "today"
    YESTERDAY = "yesterday"
    THIS_WEEK = "this_week"
    THIS_MONTH = "this_month"
    OLDER = "older"
    
    ALL_DATE_CATEGORIES = [TODAY, YESTERDAY, THIS_WEEK, THIS_MONTH, OLDER]


class EmailCategorizer:
    """Handles email categorization using AI."""
    
    def __init__(self, ai_backend: Optional[AIBackend] = None):
        """Initialize categorizer with AI backend."""
        self.ai = ai_backend or AIBackend()
        self.category_cache = {}  # Cache categorizations
    
    def categorize_email(self, email: Dict) -> str:
        """
        Categorize an email using AI analysis.
        
        Args:
            email: Email dictionary with 'from', 'subject', 'body'
            
        Returns:
            Category name (primary, social, promotions, notifications)
        """
        # Check cache first
        email_id = email.get('id')
        if email_id and email_id in self.category_cache:
            return self.category_cache[email_id]
        
        # Use AI to categorize
        category = self._ai_categorize(email)
        
        # Cache the result
        if email_id:
            self.category_cache[email_id] = category
        
        return category
    
    def _ai_categorize(self, email: Dict) -> str:
        """Use AI to determine email category."""
        prompt = f"""Classify this email into ONE of these categories:
- primary: Important personal or work emails, direct communications from real people
- social: Social media notifications, friend updates, community messages
- promotions: Marketing emails, newsletters, promotional offers, deals
- notifications: System notifications, receipts, confirmations, automated messages

Email details:
From: {email.get('from', 'Unknown')}
Subject: {email.get('subject', 'No subject')}
Body preview: {email.get('body', '')[:200]}

Respond with ONLY the category name (primary/social/promotions/notifications)."""

        try:
            response = self.ai.generate_response(prompt, max_tokens=50).lower().strip()
            
            # Extract category from response
            for category in EmailCategory.ALL_CATEGORIES:
                if category in response:
                    return category
            
            # Default to primary if unclear
            return EmailCategory.PRIMARY
            
        except Exception as e:
            # Fallback to rule-based categorization
            return self._rule_based_categorize(email)
    
    def _rule_based_categorize(self, email: Dict) -> str:
        """Fallback rule-based categorization."""
        from_addr = email.get('from', '').lower()
        subject = email.get('subject', '').lower()
        body = email.get('body', '').lower()
        
        # Social media indicators
        social_keywords = ['facebook', 'twitter', 'linkedin', 'instagram', 'social', 
                          'friend request', 'tagged you', 'mentioned you']
        if any(keyword in from_addr or keyword in subject for keyword in social_keywords):
            return EmailCategory.SOCIAL
        
        # Promotions indicators
        promo_keywords = ['sale', 'discount', 'offer', 'deal', 'promo', 'unsubscribe',
                         'newsletter', 'marketing', '% off', 'free shipping']
        if any(keyword in subject or keyword in body[:300] for keyword in promo_keywords):
            return EmailCategory.PROMOTIONS
        
        # Notifications indicators
        notif_keywords = ['notification', 'receipt', 'confirmation', 'noreply', 
                         'no-reply', 'automated', 'do not reply', 'invoice', 'order']
        if any(keyword in from_addr or keyword in subject for keyword in notif_keywords):
            return EmailCategory.NOTIFICATIONS
        
        # Default to primary
        return EmailCategory.PRIMARY
    
    def get_date_category(self, email_date_str: str) -> str:
        """
        Determine date category for an email.
        
        Args:
            email_date_str: Email date string
            
        Returns:
            Date category (today, yesterday, this_week, this_month, older)
        """
        try:
            # Parse email date
            from email.utils import parsedate_to_datetime
            email_date = parsedate_to_datetime(email_date_str)
            
            # Make timezone-aware comparison
            now = datetime.now(email_date.tzinfo)
            today = now.replace(hour=0, minute=0, second=0, microsecond=0)
            
            # Calculate differences
            if email_date >= today:
                return DateCategory.TODAY
            elif email_date >= today - timedelta(days=1):
                return DateCategory.YESTERDAY
            elif email_date >= today - timedelta(days=7):
                return DateCategory.THIS_WEEK
            elif email_date >= today - timedelta(days=30):
                return DateCategory.THIS_MONTH
            else:
                return DateCategory.OLDER
                
        except Exception as e:
            # If parsing fails, default to older
            return DateCategory.OLDER
    
    def organize_emails(self, emails: List[Dict]) -> Dict[str, Dict[str, List[Dict]]]:
        """
        Organize emails by category and date.
        
        Args:
            emails: List of email dictionaries
            
        Returns:
            Nested dictionary: {category: {date_category: [emails]}}
        """
        organized = {
            category: {
                date_cat: []
                for date_cat in DateCategory.ALL_DATE_CATEGORIES
            }
            for category in EmailCategory.ALL_CATEGORIES
        }
        
        for email in emails:
            # Determine category and date category
            category = self.categorize_email(email)
            date_category = self.get_date_category(email.get('date', ''))
            
            # Add to organized structure
            organized[category][date_category].append(email)
        
        return organized
    
    def get_category_summary(self, organized_emails: Dict) -> Dict[str, int]:
        """
        Get count summary for each category.
        
        Args:
            organized_emails: Organized email dictionary
            
        Returns:
            Dictionary with category counts
        """
        summary = {}
        
        for category in EmailCategory.ALL_CATEGORIES:
            total = sum(
                len(emails)
                for date_cat, emails in organized_emails.get(category, {}).items()
            )
            summary[category] = total
        
        return summary
    
    def batch_categorize(self, emails: List[Dict], show_progress: bool = True) -> List[Dict]:
        """
        Categorize multiple emails and add category info to each.
        
        Args:
            emails: List of email dictionaries
            show_progress: Whether to show progress messages
            
        Returns:
            List of emails with added 'category' and 'date_category' fields
        """
        categorized_emails = []
        
        for idx, email in enumerate(emails, 1):
            if show_progress and idx % 5 == 0:
                print(f"  Categorizing... {idx}/{len(emails)}")
            
            email_copy = email.copy()
            email_copy['category'] = self.categorize_email(email)
            email_copy['date_category'] = self.get_date_category(email.get('date', ''))
            categorized_emails.append(email_copy)
        
        return categorized_emails

