# AI Email Assistant - API Documentation

## Overview

This REST API provides comprehensive access to all AI Email Assistant functionality, including:
- Email fetching and management
- AI-powered categorization
- Email summarization
- Reply drafting
- Smart search
- Natural language queries

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API uses credentials from the `.env` file. Future versions will support API key authentication.

## Key Features

### 📎 Attachment Detection
All email responses automatically detect and report attachments:
- `has_attachments` (boolean): Whether the email has attachments
- `attachment_count` (integer): Number of attached files
- When attachments are present, a note is appended to the email body:
  - Example: `"\n\n[This email contains 2 attached files]"`

### 📧 Full Email Body
- The API returns the **complete email body** (not just a preview)
- Plain text content is extracted from all email types
- HTML emails are automatically converted to plain text
- Multi-part emails are properly parsed

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file with:
```env
AI_PROVIDER=openai
OPENAI_API_KEY=your-api-key
EMAIL_ADDRESS=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
IMAP_SERVER=imap.gmail.com
SMTP_SERVER=smtp.gmail.com
API_HOST=0.0.0.0
API_PORT=8000
```

### 3. Start the API Server

```bash
python api_routes.py
```

Or using uvicorn directly:
```bash
uvicorn api_routes:app --reload --host 0.0.0.0 --port 8000
```

### 4. Access Documentation

- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## API Endpoints

### Health & Status

#### `GET /`
Root endpoint with API information.

**Response:**
```json
{
  "name": "AI Email Assistant API",
  "version": "1.0.0",
  "status": "operational",
  "docs": "/docs",
  "health": "/health"
}
```

#### `GET /health`
Health check for all services.

**Response:**
```json
{
  "status": "healthy",
  "email_connected": true,
  "ai_provider": "openai",
  "timestamp": "2025-11-11T10:30:00"
}
```

---

### Email Management

#### `POST /emails/fetch`
Fetch emails from the server.

**Request Body:**
```json
{
  "criteria": "UNSEEN",
  "limit": 20,
  "folder": "INBOX"
}
```

**Parameters:**
- `criteria` (string): IMAP search criteria
  - `"UNSEEN"` - Unread emails (default)
  - `"ALL"` - All emails
  - `"SINCE_TODAY"` - Today's emails
- `limit` (integer): Max emails to fetch (1-100, default: 20)
- `folder` (string): Email folder (default: "INBOX")

**Response:**
```json
{
  "success": true,
  "count": 15,
  "emails": [
    {
      "id": "12345",
      "subject": "Project Update",
      "from": "john@example.com",
      "date": "Mon, 11 Nov 2025 10:30:00 +0000",
      "body": "Here's the latest update on the project. All milestones are on track and we're ready for the next phase.\n\n[This email contains 2 attached files]",
      "has_attachments": true,
      "attachment_count": 2,
      "category": "primary",
      "date_category": "today"
    }
  ],
  "message": "Successfully fetched 15 emails"
}
```

**Example (JavaScript/Fetch):**
```javascript
const response = await fetch('http://localhost:8000/emails/fetch', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    criteria: 'UNSEEN',
    limit: 20,
    folder: 'INBOX'
  })
});

const data = await response.json();
console.log(`Fetched ${data.count} emails`);
```

**Example (Python):**
```python
import requests

response = requests.post('http://localhost:8000/emails/fetch', json={
    'criteria': 'UNSEEN',
    'limit': 20,
    'folder': 'INBOX'
})

data = response.json()
print(f"Fetched {data['count']} emails")
```

#### `GET /emails/{email_id}`
Get detailed information about a specific email.

**Parameters:**
- `email_id` (path): Email ID from the fetch response

**Response:**
```json
{
  "id": "12345",
  "subject": "Project Update",
  "from": "john@example.com",
  "date": "Mon, 11 Nov 2025 10:30:00 +0000",
  "body": "Full email body content here...\n\n[This email contains 1 attached file]",
  "has_attachments": true,
  "attachment_count": 1,
  "category": "primary",
  "date_category": "today"
}
```

**Example:**
```javascript
const emailId = '12345';
const response = await fetch(`http://localhost:8000/emails/${emailId}`);
const email = await response.json();
```

#### `GET /emails/folders/list`
Get list of available email folders.

**Response:**
```json
["INBOX", "Sent", "Drafts", "Spam", "Trash"]
```

#### `POST /emails/{email_id}/mark-read`
Mark an email as read.

**Response:**
```json
{
  "success": true,
  "message": "Email marked as read"
}
```

#### `POST /emails/{email_id}/mark-unread`
Mark an email as unread.

**Response:**
```json
{
  "success": true,
  "message": "Email marked as unread"
}
```

---

### Email Categorization

#### `POST /emails/categorize`
Categorize all emails using AI.

**Request Body:**
```json
{
  "limit": 50
}
```

**Parameters:**
- `limit` (integer): Max emails to categorize (1-200, default: 50)

**Response:**
```json
{
  "success": true,
  "total_emails": 45,
  "categories": [
    {
      "category": "primary",
      "icon": "📧",
      "description": "Important personal or work emails",
      "count": 15,
      "date_breakdown": {
        "today": 3,
        "yesterday": 5,
        "this_week": 4,
        "this_month": 2,
        "older": 1
      }
    },
    {
      "category": "social",
      "icon": "👥",
      "description": "Social media notifications",
      "count": 10,
      "date_breakdown": {
        "today": 5,
        "yesterday": 3,
        "this_week": 2,
        "this_month": 0,
        "older": 0
      }
    }
  ],
  "message": "Successfully categorized 45 emails"
}
```

**Example:**
```javascript
// Categorize emails
const response = await fetch('http://localhost:8000/emails/categorize', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ limit: 50 })
});

const data = await response.json();
console.log('Categories:', data.categories);
```

#### `GET /categories`
Get overview of all email categories.

**Response:**
Same as categorize response's `categories` array.

#### `POST /categories/{category}/emails`
Get emails from a specific category.

**Path Parameters:**
- `category` (string): Category name
  - `primary` - Important work/personal emails
  - `social` - Social media notifications
  - `promotions` - Marketing emails
  - `notifications` - System notifications

**Request Body:**
```json
{
  "category": "primary",
  "date_filter": "today"
}
```

**Parameters:**
- `date_filter` (string, optional): Date filter
  - `today`, `yesterday`, `this_week`, `this_month`, `older`

**Response:**
```json
{
  "success": true,
  "count": 5,
  "emails": [
    {
      "id": "12345",
      "subject": "Meeting Tomorrow",
      "from": "boss@company.com",
      "date": "Mon, 11 Nov 2025 10:30:00 +0000",
      "body_preview": "Don't forget our meeting...",
      "category": "primary",
      "date_category": "today"
    }
  ],
  "message": "Found 5 emails in primary"
}
```

**Example:**
```javascript
// Get today's primary emails
const response = await fetch('http://localhost:8000/categories/primary/emails', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    category: 'primary',
    date_filter: 'today'
  })
});

const data = await response.json();
console.log(`${data.count} primary emails today`);
```

---

### AI-Powered Features

#### `POST /ai/summarize`
Summarize email(s) using AI.

**Request Body:**
```json
{
  "email_id": "12345",
  "summarize_all": false
}
```

**Parameters:**
- `email_id` (string, optional): Specific email to summarize
- `summarize_all` (boolean): If true, summarize all current emails

**Response:**
```json
{
  "success": true,
  "summary": "This email discusses the upcoming project deadline and requests a status update by Friday...",
  "email_id": "12345"
}
```

**Example:**
```javascript
// Summarize a specific email
const response = await fetch('http://localhost:8000/ai/summarize', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    email_id: '12345'
  })
});

const data = await response.json();
console.log('Summary:', data.summary);
```

#### `POST /ai/draft-reply`
Draft a reply to an email using AI.

**Request Body:**
```json
{
  "email_id": "12345",
  "context": "Be polite and mention we'll have the report ready by Thursday"
}
```

**Parameters:**
- `email_id` (string, required): Email to reply to
- `context` (string, optional): Additional instructions

**Response:**
```json
{
  "success": true,
  "draft": "Dear John,\n\nThank you for your email. I wanted to update you that we'll have the report ready by Thursday as requested...\n\nBest regards",
  "original_email_id": "12345"
}
```

**Example:**
```javascript
// Draft a reply
const response = await fetch('http://localhost:8000/ai/draft-reply', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    email_id: '12345',
    context: 'Be professional and confirm the meeting time'
  })
});

const data = await response.json();
console.log('Draft:', data.draft);
```

#### `POST /ai/query`
Ask AI a question about your emails.

**Request Body:**
```json
{
  "query": "What are my most important emails today?"
}
```

**Response:**
```json
{
  "success": true,
  "response": "Based on your recent emails, the most important ones today are: 1) Project deadline reminder from your manager, 2) Client meeting request for tomorrow, 3) Budget approval needed by EOD..."
}
```

**Example:**
```javascript
// Ask AI about emails
const response = await fetch('http://localhost:8000/ai/query', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    query: 'What emails need urgent attention?'
  })
});

const data = await response.json();
console.log('AI Response:', data.response);
```

#### `POST /ai/search`
Search emails using natural language.

**Request Body:**
```json
{
  "query": "emails from John about the budget",
  "in_category": "primary"
}
```

**Parameters:**
- `query` (string): Search query in natural language
- `in_category` (string, optional): Search within specific category

**Response:**
```json
{
  "success": true,
  "results": [
    {
      "id": "12345",
      "subject": "Budget Review Q4",
      "from": "john@company.com",
      "date": "Mon, 11 Nov 2025 10:30:00 +0000",
      "body_preview": "Here's the budget analysis..."
    }
  ],
  "count": 1,
  "query": "emails from John about the budget"
}
```

---

### Settings

#### `GET /settings`
Get current application settings.

**Response:**
```json
{
  "email_address": "user@example.com",
  "imap_server": "imap.gmail.com",
  "ai_provider": "openai",
  "ai_model": "gpt-3.5-turbo",
  "categories": ["primary", "social", "promotions", "notifications"],
  "date_categories": ["today", "yesterday", "this_week", "this_month", "older"]
}
```

---

## Error Handling

All endpoints return consistent error responses:

```json
{
  "success": false,
  "error": "Error message",
  "detail": "Detailed error information"
}
```

### HTTP Status Codes

- `200` - Success
- `400` - Bad Request (invalid parameters)
- `404` - Not Found (email not found)
- `500` - Internal Server Error

**Example Error:**
```json
{
  "success": false,
  "error": "Email not found",
  "status_code": 404
}
```

---

## Integration Examples

### React Frontend Example

```jsx
import React, { useState, useEffect } from 'react';

const EmailDashboard = () => {
  const [emails, setEmails] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  
  const API_BASE = 'http://localhost:8000';
  
  // Fetch and categorize emails on load
  useEffect(() => {
    const loadEmails = async () => {
      try {
        // Fetch emails
        const fetchResponse = await fetch(`${API_BASE}/emails/fetch`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ criteria: 'UNSEEN', limit: 20 })
        });
        const fetchData = await fetchResponse.json();
        setEmails(fetchData.emails);
        
        // Categorize emails
        const catResponse = await fetch(`${API_BASE}/emails/categorize`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ limit: 50 })
        });
        const catData = await catResponse.json();
        setCategories(catData.categories);
        
        setLoading(false);
      } catch (error) {
        console.error('Error loading emails:', error);
        setLoading(false);
      }
    };
    
    loadEmails();
  }, []);
  
  const handleSummarize = async (emailId) => {
    const response = await fetch(`${API_BASE}/ai/summarize`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email_id: emailId })
    });
    const data = await response.json();
    alert(data.summary);
  };
  
  if (loading) return <div>Loading...</div>;
  
  return (
    <div>
      <h1>Email Dashboard</h1>
      
      <div className="categories">
        {categories.map(cat => (
          <div key={cat.category} className="category-card">
            <span>{cat.icon}</span>
            <h3>{cat.category.toUpperCase()}</h3>
            <p>{cat.count} emails</p>
          </div>
        ))}
      </div>
      
      <div className="emails">
        {emails.map(email => (
          <div key={email.id} className="email-card">
            <h4>{email.subject}</h4>
            <p>From: {email.from}</p>
            <p>{email.body_preview}</p>
            <button onClick={() => handleSummarize(email.id)}>
              Summarize
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};

export default EmailDashboard;
```

### Vue.js Frontend Example

```vue
<template>
  <div class="email-assistant">
    <h1>AI Email Assistant</h1>
    
    <!-- Categories -->
    <div class="categories">
      <div 
        v-for="category in categories" 
        :key="category.category"
        class="category-card"
        @click="viewCategory(category.category)"
      >
        <span class="icon">{{ category.icon }}</span>
        <h3>{{ category.category.toUpperCase() }}</h3>
        <p>{{ category.count }} emails</p>
      </div>
    </div>
    
    <!-- Emails -->
    <div class="emails">
      <div 
        v-for="email in emails" 
        :key="email.id"
        class="email-item"
      >
        <h4>{{ email.subject }}</h4>
        <p class="from">From: {{ email.from }}</p>
        <p class="preview">{{ email.body_preview }}</p>
        <div class="actions">
          <button @click="summarize(email.id)">Summarize</button>
          <button @click="draftReply(email.id)">Draft Reply</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      emails: [],
      categories: [],
      apiBase: 'http://localhost:8000'
    };
  },
  
  mounted() {
    this.loadEmails();
    this.loadCategories();
  },
  
  methods: {
    async loadEmails() {
      const response = await fetch(`${this.apiBase}/emails/fetch`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ criteria: 'UNSEEN', limit: 20 })
      });
      const data = await response.json();
      this.emails = data.emails;
    },
    
    async loadCategories() {
      const response = await fetch(`${this.apiBase}/emails/categorize`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ limit: 50 })
      });
      const data = await response.json();
      this.categories = data.categories;
    },
    
    async viewCategory(category) {
      const response = await fetch(
        `${this.apiBase}/categories/${category}/emails`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ 
            category: category,
            date_filter: 'today'
          })
        }
      );
      const data = await response.json();
      this.emails = data.emails;
    },
    
    async summarize(emailId) {
      const response = await fetch(`${this.apiBase}/ai/summarize`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email_id: emailId })
      });
      const data = await response.json();
      alert(data.summary);
    },
    
    async draftReply(emailId) {
      const response = await fetch(`${this.apiBase}/ai/draft-reply`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email_id: emailId })
      });
      const data = await response.json();
      alert(data.draft);
    }
  }
};
</script>
```

---

## CORS Configuration

For production, update the CORS settings in `api_routes.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React dev server
        "http://localhost:8080",  # Vue dev server
        "https://your-domain.com"  # Production frontend
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Rate Limiting & Performance

### Best Practices

1. **Cache categorization results** - Categories are cached locally
2. **Limit concurrent requests** - API handles one email operation at a time
3. **Use appropriate limits** - Don't fetch more emails than needed
4. **Implement pagination** - For large email lists

### Recommended Flow

```javascript
// 1. Health check
await fetch('/health');

// 2. Fetch recent emails
await fetch('/emails/fetch', { 
  method: 'POST',
  body: JSON.stringify({ criteria: 'UNSEEN', limit: 20 })
});

// 3. Categorize (first time or periodically)
await fetch('/emails/categorize', {
  method: 'POST',
  body: JSON.stringify({ limit: 50 })
});

// 4. Get categories overview
await fetch('/categories');

// 5. View specific category
await fetch('/categories/primary/emails', {
  method: 'POST',
  body: JSON.stringify({ 
    category: 'primary',
    date_filter: 'today'
  })
});
```

---

## Troubleshooting

### Common Issues

**Connection Refused**
- Ensure API server is running: `python api_routes.py`
- Check port is not in use: Change `API_PORT` in `.env`

**CORS Errors**
- Update `allow_origins` in `api_routes.py`
- Use correct frontend URL

**Authentication Errors**
- Verify `.env` credentials
- Check email provider settings (IMAP enabled)

**Slow AI Responses**
- Use appropriate `max_tokens` values
- Consider local LLM (Ollama) for faster responses
- Implement loading states in frontend

---

## Support & Resources

- **Interactive API Docs**: http://localhost:8000/docs
- **GitHub Issues**: Report bugs and request features
- **Email Categories Guide**: See `CATEGORIES_GUIDE.md`
- **Main README**: See `README.md`

---

## Changelog

### Version 1.0.0
- Initial release with full email management
- AI-powered categorization
- Summarization and reply drafting
- Natural language search
- Complete REST API

---

## License

MIT License - Free to use and modify

