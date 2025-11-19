#!/usr/bin/env python3
"""
AI Email Assistant - Main Application
Manages the interaction between user, AI, and email system.
"""

import os
import sys
from datetime import datetime, timedelta
from typing import Optional
from colorama import init, Fore, Style
from dotenv import load_dotenv

from ai_backend import AIBackend
from email_handler import EmailHandler
from email_categorizer import EmailCategorizer, EmailCategory, DateCategory
from utils import clear_screen, print_header, print_email, parse_date_query

# Initialize colorama for colored terminal output
init(autoreset=True)


class EmailAssistant:
    """Main Email Assistant class that orchestrates all operations."""
    
    def __init__(self):
        """Initialize the email assistant with AI and email handlers."""
        load_dotenv()
        
        print_header("🤖 AI Email Assistant")
        print(f"{Fore.CYAN}Initializing your personal email assistant...\n")
        
        # Initialize AI backend
        try:
            self.ai = AIBackend()
            print(f"{Fore.GREEN}✓ AI backend initialized: {self.ai.provider}")
        except Exception as e:
            print(f"{Fore.RED}✗ Failed to initialize AI: {str(e)}")
            sys.exit(1)
        
        # Initialize email handler
        try:
            self.email_handler = EmailHandler()
            print(f"{Fore.GREEN}✓ Email connection established")
        except Exception as e:
            print(f"{Fore.RED}✗ Failed to connect to email: {str(e)}")
            print(f"{Fore.YELLOW}Please check your .env configuration")
            sys.exit(1)
        
        self.running = True
        self.current_emails = []
        self.organized_emails = {}  # Categorized emails
        
        # Initialize email categorizer
        self.categorizer = EmailCategorizer(self.ai)
        
    def introduce(self):
        """Assistant introduces itself to the user."""
        print(f"\n{Fore.GREEN}{'='*60}")
        print(f"{Fore.CYAN}👋 Hello! I'm your AI Email Assistant.")
        print(f"{Fore.WHITE}I can help you:")
        print(f"  • Read and summarize emails")
        print(f"  • Draft professional responses")
        print(f"  • Search and filter messages")
        print(f"  • Analyze email sentiment and importance")
        print(f"\n{Fore.YELLOW}Type 'help' to see available commands or just chat naturally!")
        print(f"{Fore.GREEN}{'='*60}\n")
    
    def show_help(self):
        """Display available commands and usage examples."""
        help_text = f"""
{Fore.CYAN}📋 Available Commands & Examples:{Style.RESET_ALL}

{Fore.GREEN}Email Viewing:{Style.RESET_ALL}
  • "show unread" or "show inbox" - Display recent unread emails
  • "show recent 10" - Show last 10 emails
  • "show today" - Emails from today
  • "show from john@email.com" - Emails from specific sender

{Fore.GREEN}📁 Categories (NEW!):{Style.RESET_ALL}
  • "categories" or "show categories" - View email categories overview
  • "show primary" - View important personal/work emails
  • "show social" - View social media notifications
  • "show promotions" - View marketing emails
  • "show notifications" - View system notifications
  • "show primary today" - Filter by category and date
  • "categorize" - Analyze and categorize all emails

{Fore.GREEN}Email Analysis:{Style.RESET_ALL}
  • "summarize inbox" - Get overview of recent emails
  • "summarize email 1" - Summarize specific email by number
  • "what's important?" - Identify priority emails

{Fore.GREEN}Writing Assistance:{Style.RESET_ALL}
  • "draft reply to 1" - Create reply to email #1
  • "draft email to john@email.com about meeting"
  • "help me respond professionally to 2"

{Fore.GREEN}Search & Filter:{Style.RESET_ALL}
  • "find emails about project" - Search by keyword
  • "find from Sarah last week" - Filter by sender and date
  • "show important from yesterday"

{Fore.GREEN}System Commands:{Style.RESET_ALL}
  • "help" - Show this help message
  • "refresh" - Check for new emails
  • "settings" - View current configuration
  • "clear" - Clear screen
  • "quit" or "exit" - Exit the assistant

{Fore.YELLOW}💡 Tip: You can also just chat naturally! Try asking questions like:
   "What emails do I need to respond to urgently?"
   "Summarize what John said about the budget"
{Style.RESET_ALL}
"""
        print(help_text)
    
    def show_settings(self):
        """Display current configuration."""
        print(f"\n{Fore.CYAN}⚙️  Current Settings:{Style.RESET_ALL}")
        print(f"  AI Provider: {Fore.GREEN}{self.ai.provider}")
        print(f"  Email: {Fore.GREEN}{self.email_handler.email_address}")
        print(f"  IMAP Server: {Fore.GREEN}{self.email_handler.imap_server}")
        print(f"  Connected: {Fore.GREEN}Yes\n")
    
    def fetch_emails(self, criteria="UNSEEN", limit=10):
        """Fetch emails based on criteria."""
        try:
            print(f"{Fore.YELLOW}📥 Fetching emails...")
            self.current_emails = self.email_handler.fetch_emails(
                criteria=criteria, 
                limit=limit
            )
            
            if not self.current_emails:
                print(f"{Fore.YELLOW}No emails found matching criteria: {criteria}")
                return []
            
            print(f"{Fore.GREEN}✓ Found {len(self.current_emails)} email(s)\n")
            return self.current_emails
        
        except Exception as e:
            print(f"{Fore.RED}Error fetching emails: {str(e)}")
            return []
    
    def display_emails(self, emails=None):
        """Display list of emails."""
        if emails is None:
            emails = self.current_emails
        
        if not emails:
            print(f"{Fore.YELLOW}No emails to display.")
            return
        
        for idx, email in enumerate(emails, 1):
            print_email(idx, email)
    
    def handle_command(self, user_input: str):
        """Process user commands and queries."""
        command = user_input.lower().strip()
        
        # System commands
        if command in ["quit", "exit", "bye"]:
            print(f"{Fore.CYAN}👋 Goodbye! Have a great day!")
            self.running = False
            return
        
        if command == "help":
            self.show_help()
            return
        
        if command == "settings":
            self.show_settings()
            return
        
        if command in ["clear", "cls"]:
            clear_screen()
            self.introduce()
            return
        
        if command == "refresh":
            self.fetch_emails()
            self.display_emails()
            return
        
        # Categorization commands
        if command in ["categorize", "categorize emails", "organize"]:
            self.categorize_current_emails()
            return
        
        if command in ["categories", "show categories", "list categories"]:
            self.show_categories_overview()
            return
        
        # Category viewing commands
        if command.startswith("show"):
            # Check if it's a category command
            if self.handle_category_show_command(command):
                return
            # Otherwise, handle as regular show command
            self.handle_show_command(command)
            return
        
        # Summarize commands
        if "summarize" in command:
            self.handle_summarize_command(command)
            return
        
        # Draft/reply commands
        if any(word in command for word in ["draft", "reply", "respond", "write"]):
            self.handle_draft_command(user_input)
            return
        
        # Search/find commands
        if any(word in command for word in ["find", "search", "look for"]):
            self.handle_search_command(user_input)
            return
        
        # General AI query
        self.handle_ai_query(user_input)
    
    def handle_category_show_command(self, command: str) -> bool:
        """
        Handle category-specific show commands.
        Returns True if handled as category command, False otherwise.
        """
        # Parse command for category and date
        words = command.split()
        
        # Check for category keywords
        category = None
        for cat in EmailCategory.ALL_CATEGORIES:
            if cat in command:
                category = cat
                break
        
        if not category:
            return False
        
        # Check for date filter
        date_filter = None
        date_keywords = ["today", "yesterday", "this week", "this_week", 
                        "this month", "this_month", "week", "month", "older"]
        
        for date_key in date_keywords:
            if date_key in command:
                date_filter = date_key.replace(' ', '_')
                break
        
        # Show the category
        self.show_category(category, date_filter)
        return True
    
    def handle_show_command(self, command: str):
        """Handle 'show' commands to display emails."""
        if "unread" in command or "inbox" in command:
            emails = self.fetch_emails(criteria="UNSEEN", limit=20)
            self.display_emails(emails)
        
        elif "today" in command:
            emails = self.fetch_emails(criteria="SINCE_TODAY", limit=50)
            self.display_emails(emails)
        
        elif "all" in command or "recent" in command:
            # Extract number if present (e.g., "show recent 10")
            words = command.split()
            limit = 10
            for word in words:
                if word.isdigit():
                    limit = int(word)
                    break
            emails = self.fetch_emails(criteria="ALL", limit=limit)
            self.display_emails(emails)
        
        else:
            print(f"{Fore.YELLOW}Try: 'show unread', 'show today', or 'show recent 10'")
    
    def handle_summarize_command(self, command: str):
        """Handle summarization requests."""
        if not self.current_emails:
            self.fetch_emails()
        
        if "inbox" in command or "all" in command:
            # Summarize entire inbox
            email_contents = [
                f"From: {e['from']}\nSubject: {e['subject']}\nPreview: {e['body'][:200]}"
                for e in self.current_emails
            ]
            
            prompt = f"Summarize these emails, highlighting important ones:\n\n" + "\n\n---\n\n".join(email_contents)
            print(f"\n{Fore.CYAN}🤖 Analyzing your emails...\n")
            response = self.ai.generate_response(prompt)
            print(f"{Fore.WHITE}{response}\n")
        
        else:
            # Try to extract email number
            words = command.split()
            email_num = None
            for word in words:
                if word.isdigit():
                    email_num = int(word)
                    break
            
            if email_num and 1 <= email_num <= len(self.current_emails):
                email = self.current_emails[email_num - 1]
                prompt = f"Summarize this email concisely:\n\nFrom: {email['from']}\nSubject: {email['subject']}\n\n{email['body']}"
                print(f"\n{Fore.CYAN}🤖 Summarizing email #{email_num}...\n")
                response = self.ai.generate_response(prompt)
                print(f"{Fore.WHITE}{response}\n")
            else:
                print(f"{Fore.YELLOW}Please specify which email to summarize (e.g., 'summarize email 1')")
    
    def handle_draft_command(self, user_input: str):
        """Handle email drafting requests."""
        print(f"\n{Fore.CYAN}✍️  Drafting email...\n")
        
        # Check if replying to specific email
        words = user_input.lower().split()
        email_num = None
        for i, word in enumerate(words):
            if word.isdigit():
                email_num = int(word)
                break
            elif word == "to" and i + 1 < len(words):
                # "reply to 1" or "draft to john@email.com"
                next_word = words[i + 1]
                if next_word.isdigit():
                    email_num = int(next_word)
                    break
        
        if email_num and self.current_emails and 1 <= email_num <= len(self.current_emails):
            # Draft reply to specific email
            email = self.current_emails[email_num - 1]
            prompt = f"""Draft a professional reply to this email:

From: {email['from']}
Subject: {email['subject']}

{email['body']}

Please write a clear, professional response."""
            
            response = self.ai.generate_response(prompt)
            print(f"{Fore.GREEN}{'='*60}")
            print(f"{Fore.WHITE}{response}")
            print(f"{Fore.GREEN}{'='*60}\n")
            print(f"{Fore.YELLOW}💡 Review and edit before sending!")
        
        else:
            # General draft request
            prompt = f"Help me write an email. User request: {user_input}"
            response = self.ai.generate_response(prompt)
            print(f"{Fore.GREEN}{'='*60}")
            print(f"{Fore.WHITE}{response}")
            print(f"{Fore.GREEN}{'='*60}\n")
    
    def handle_search_command(self, user_input: str):
        """Handle search/find commands."""
        print(f"{Fore.YELLOW}🔍 Searching emails...")
        
        # For now, fetch recent emails and let AI help filter
        if not self.current_emails:
            self.fetch_emails(criteria="ALL", limit=30)
        
        email_summaries = [
            f"#{i+1} From: {e['from']} | Subject: {e['subject']}"
            for i, e in enumerate(self.current_emails)
        ]
        
        prompt = f"""User wants to search/find emails. Request: "{user_input}"

Available emails:
{chr(10).join(email_summaries)}

Help the user find relevant emails and list the numbers that match their request."""
        
        response = self.ai.generate_response(prompt)
        print(f"\n{Fore.WHITE}{response}\n")
    
    def handle_ai_query(self, user_input: str):
        """Handle general AI queries about emails."""
        if not self.current_emails:
            self.fetch_emails()
        
        # Provide email context to AI
        email_context = "\n\n".join([
            f"Email #{i+1}:\nFrom: {e['from']}\nSubject: {e['subject']}\nBody: {e['body'][:300]}..."
            for i, e in enumerate(self.current_emails[:5])
        ])
        
        prompt = f"""User query: {user_input}

Recent emails context:
{email_context}

Please help the user with their request."""
        
        print(f"\n{Fore.CYAN}🤖 Thinking...\n")
        response = self.ai.generate_response(prompt)
        print(f"{Fore.WHITE}{response}\n")
    
    def categorize_current_emails(self):
        """Categorize current emails and display overview."""
        if not self.current_emails:
            print(f"{Fore.YELLOW}No emails loaded. Fetching emails...")
            self.fetch_emails(criteria="ALL", limit=50)
        
        if not self.current_emails:
            print(f"{Fore.YELLOW}No emails to categorize.")
            return
        
        print(f"{Fore.CYAN}🗂️  Categorizing {len(self.current_emails)} emails...\n")
        
        # Categorize emails
        categorized = self.categorizer.batch_categorize(self.current_emails)
        
        # Cache categories
        for email in categorized:
            self.email_handler.cache_email_category(
                email['id'],
                email['category'],
                email['date_category']
            )
        
        # Organize by category and date
        self.organized_emails = self.categorizer.organize_emails(categorized)
        
        # Display summary
        self.show_categories_overview()
    
    def show_categories_overview(self):
        """Display overview of email categories."""
        if not self.organized_emails:
            print(f"{Fore.YELLOW}Please run 'categorize' first to organize emails.")
            return
        
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.CYAN}📁 Email Categories Overview")
        print(f"{Fore.CYAN}{'='*70}\n")
        
        summary = self.categorizer.get_category_summary(self.organized_emails)
        
        for category in EmailCategory.ALL_CATEGORIES:
            icon = EmailCategory.CATEGORY_ICONS[category]
            count = summary.get(category, 0)
            desc = EmailCategory.CATEGORY_DESCRIPTIONS[category]
            
            # Color code categories
            if category == EmailCategory.PRIMARY:
                color = Fore.GREEN
            elif category == EmailCategory.SOCIAL:
                color = Fore.BLUE
            elif category == EmailCategory.PROMOTIONS:
                color = Fore.MAGENTA
            else:
                color = Fore.YELLOW
            
            print(f"{color}{icon} {category.upper()}: {count} emails")
            print(f"{Fore.WHITE}   {desc}\n")
        
        print(f"{Fore.CYAN}💡 Use 'show <category>' to view emails (e.g., 'show primary')")
        print(f"{Fore.CYAN}💡 Add date filter: 'show primary today' or 'show social this week'")
        print(f"{Fore.CYAN}{'='*70}\n")
    
    def show_category(self, category: str, date_filter: Optional[str] = None):
        """Display emails from a specific category."""
        if not self.organized_emails:
            print(f"{Fore.YELLOW}Categorizing emails first...")
            self.categorize_current_emails()
            if not self.organized_emails:
                return
        
        # Validate category
        if category not in EmailCategory.ALL_CATEGORIES:
            print(f"{Fore.RED}Unknown category: {category}")
            print(f"{Fore.YELLOW}Valid categories: primary, social, promotions, notifications")
            return
        
        # Get emails for category
        category_emails = self.organized_emails.get(category, {})
        
        # Filter by date if specified
        if date_filter:
            date_cat = self._parse_date_filter(date_filter)
            if date_cat:
                emails_to_show = category_emails.get(date_cat, [])
                date_label = date_filter.replace('_', ' ').title()
            else:
                print(f"{Fore.RED}Unknown date filter: {date_filter}")
                return
        else:
            # Show all dates
            emails_to_show = []
            for date_cat in DateCategory.ALL_DATE_CATEGORIES:
                emails_to_show.extend(category_emails.get(date_cat, []))
            date_label = "All Time"
        
        # Display
        icon = EmailCategory.CATEGORY_ICONS[category]
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.CYAN}{icon} {category.upper()} - {date_label}")
        print(f"{Fore.CYAN}{'='*70}\n")
        
        if not emails_to_show:
            print(f"{Fore.YELLOW}No emails in this category.")
            return
        
        # Display by date sub-categories
        if not date_filter:
            for date_cat in DateCategory.ALL_DATE_CATEGORIES:
                date_emails = category_emails.get(date_cat, [])
                if date_emails:
                    date_label = date_cat.replace('_', ' ').title()
                    print(f"\n{Fore.CYAN}━━━ {date_label} ({len(date_emails)} emails) ━━━")
                    for idx, email in enumerate(date_emails, 1):
                        print_email(idx, email, compact=True)
        else:
            for idx, email in enumerate(emails_to_show, 1):
                print_email(idx, email)
        
        print(f"\n{Fore.CYAN}{'='*70}\n")
    
    def _parse_date_filter(self, date_str: str) -> Optional[str]:
        """Parse date filter string to DateCategory."""
        date_str_lower = date_str.lower().replace(' ', '_')
        
        if date_str_lower in DateCategory.ALL_DATE_CATEGORIES:
            return date_str_lower
        
        # Handle variations
        mappings = {
            'this_week': DateCategory.THIS_WEEK,
            'week': DateCategory.THIS_WEEK,
            'this_month': DateCategory.THIS_MONTH,
            'month': DateCategory.THIS_MONTH,
        }
        
        return mappings.get(date_str_lower)
    
    def run(self):
        """Main loop for the assistant."""
        self.introduce()
        
        # Fetch initial emails
        self.fetch_emails()
        
        while self.running:
            try:
                user_input = input(f"{Fore.GREEN}You: {Style.RESET_ALL}").strip()
                
                if not user_input:
                    continue
                
                self.handle_command(user_input)
                
            except KeyboardInterrupt:
                print(f"\n{Fore.CYAN}👋 Goodbye!")
                break
            except Exception as e:
                print(f"{Fore.RED}Error: {str(e)}")
                print(f"{Fore.YELLOW}Type 'help' for available commands")
        
        # Cleanup
        self.email_handler.close()


def main():
    """Entry point for the application."""
    try:
        assistant = EmailAssistant()
        assistant.run()
    except Exception as e:
        print(f"{Fore.RED}Fatal error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()

