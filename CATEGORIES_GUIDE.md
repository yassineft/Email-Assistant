# Email Categorization Guide

## Overview

The AI Email Assistant now includes an intelligent categorization system that automatically organizes your emails into meaningful categories and sub-categories based on date and email type.

## Categories

### 📧 Primary
Important personal or work emails and direct communications from real people.
- Business correspondence
- Personal messages
- Direct communications requiring attention
- Important updates from colleagues or clients

### 👥 Social
Social media notifications, friend updates, and community messages.
- Facebook, Twitter, LinkedIn, Instagram notifications
- Friend requests and mentions
- Community forum updates
- Social network activity

### 🏷️ Promotions
Marketing emails, newsletters, and promotional offers.
- Sales and discount announcements
- Marketing campaigns
- Newsletters and subscriptions
- Promotional deals and offers

### 🔔 Notifications
System notifications, receipts, confirmations, and automated messages.
- Order confirmations
- Receipts and invoices
- System alerts
- Automated notifications
- Shipping updates

## Date Sub-Categories

Within each category, emails are further organized by date:

- **Today**: Emails received today
- **Yesterday**: Emails from yesterday
- **This Week**: Emails from the past 7 days
- **This Month**: Emails from the past 30 days
- **Older**: Emails older than 30 days

## Using Categories

### Categorize Your Emails

First, run the categorization command to analyze and organize your emails:

```
categorize
```

This will:
1. Fetch your recent emails
2. Use AI to classify each email into a category
3. Organize them by date
4. Cache the results for faster future access
5. Display a summary overview

### View Categories Overview

To see a summary of all categories:

```
categories
```

or

```
show categories
```

This displays:
- Total count for each category
- Category descriptions
- Quick tips for viewing specific categories

### View Specific Categories

To view emails in a specific category:

```
show primary
show social
show promotions
show notifications
```

### Filter by Date

Combine categories with date filters:

```
show primary today
show social yesterday
show promotions this week
show notifications this month
```

### Examples

**View all important emails from today:**
```
show primary today
```

**Check social media notifications from this week:**
```
show social this week
```

**Review promotional emails:**
```
show promotions
```

**See all system notifications:**
```
show notifications
```

## How It Works

### AI-Powered Classification

The system uses AI to analyze:
- Sender email address
- Subject line
- Email body content
- Common patterns and keywords

The AI considers multiple factors to make intelligent classification decisions.

### Fallback Rules

If AI categorization is unavailable, the system falls back to rule-based classification using:
- Sender domain analysis
- Subject line keywords
- Body content patterns
- Common email formats

### Caching

Categories are cached locally in `.email_cache/categories.json` to:
- Speed up subsequent views
- Reduce AI API calls
- Maintain consistent categorization
- Work offline for previously categorized emails

## Tips and Best Practices

1. **Regular Categorization**: Run `categorize` daily to keep your inbox organized
2. **Focus on Primary**: Check `show primary today` first for important emails
3. **Quick Scan**: Use date filters to focus on recent emails
4. **Combine with Commands**: After viewing categories, use email numbers for other commands:
   - `summarize email 1`
   - `draft reply to 2`
5. **Refresh When Needed**: Use `refresh` to check for new emails, then `categorize` again

## Customization

The categorization system adapts to your email patterns over time. The AI learns from:
- Your email content
- Common senders
- Typical communication patterns

## Privacy Note

Email categorization happens locally on your machine (or through your configured AI provider). No email content is stored permanently except in the local cache file, which is excluded from version control.

## Troubleshooting

**Problem**: Categories don't update
**Solution**: Run `categorize` again to refresh

**Problem**: Wrong category assignment
**Solution**: The AI learns from context. More emails provide better classification

**Problem**: Slow categorization
**Solution**: Categories are cached. First run is slower, subsequent views are fast

**Problem**: No categories shown
**Solution**: Make sure you've run `categorize` first

## Command Reference

| Command | Description |
|---------|-------------|
| `categorize` | Analyze and categorize all emails |
| `categories` | Show category overview |
| `show primary` | View primary emails |
| `show social` | View social emails |
| `show promotions` | View promotional emails |
| `show notifications` | View notification emails |
| `show <category> today` | Filter by today |
| `show <category> yesterday` | Filter by yesterday |
| `show <category> this week` | Filter by this week |
| `show <category> this month` | Filter by this month |

## Integration with Other Features

Categories work seamlessly with existing features:

- **Summarization**: Summarize emails within a category
- **Search**: Find emails in specific categories
- **Drafting**: Reply to categorized emails
- **Analysis**: AI understands category context

## Future Enhancements

Planned features:
- Custom categories
- Smart filters
- Priority scoring within categories
- Category-based actions (archive, delete, etc.)
- Learning from user corrections

