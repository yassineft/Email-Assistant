# API Quick Start Guide

## For Frontend Developers

This guide will help you get the API running and test it in 5 minutes.

## Prerequisites

- Python 3.8+
- Email account (Gmail recommended)
- OpenAI API key OR Ollama installed locally

---

## Step 1: Install Dependencies (30 seconds)

```bash
pip install -r requirements.txt
```

---

## Step 2: Configure Environment (2 minutes)

Create a `.env` file in the project root:

```env
# AI Configuration
AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-api-key-here

# Email Configuration (Gmail example)
EMAIL_ADDRESS=your.email@gmail.com
EMAIL_PASSWORD=your-app-password

# Gmail Settings
IMAP_SERVER=imap.gmail.com
SMTP_SERVER=smtp.gmail.com
IMAP_PORT=993
SMTP_PORT=587

# API Settings
API_HOST=0.0.0.0
API_PORT=8000
```

### Getting Gmail App Password

1. Go to https://myaccount.google.com/apppasswords
2. Enable 2-Factor Authentication if not already enabled
3. Generate an "App Password" for "Mail"
4. Use this password in your `.env` file

---

## Step 3: Start the API Server (10 seconds)

```bash
python api_routes.py
```

You should see:
```
🚀 Starting AI Email Assistant API
📡 Host: 0.0.0.0
🔌 Port: 8000
📖 Docs: http://0.0.0.0:8000/docs
```

---

## Step 4: Test the API (2 minutes)

### Open Interactive Documentation

Navigate to: **http://localhost:8000/docs**

This provides a Swagger UI where you can test all endpoints interactively!

### Quick Test Sequence

1. **Health Check**
   - Click on `GET /health`
   - Click "Try it out"
   - Click "Execute"
   - Should return `"status": "healthy"`

2. **Fetch Emails**
   - Click on `POST /emails/fetch`
   - Click "Try it out"
   - Use default values or modify:
     ```json
     {
       "criteria": "UNSEEN",
       "limit": 10,
       "folder": "INBOX"
     }
     ```
   - Click "Execute"
   - You should see your emails!

3. **Categorize Emails**
   - Click on `POST /emails/categorize`
   - Click "Try it out"
   - Execute with default values
   - Watch AI organize your emails!

---

## Testing with cURL

### Health Check
```bash
curl http://localhost:8000/health
```

### Fetch Emails
```bash
curl -X POST http://localhost:8000/emails/fetch \
  -H "Content-Type: application/json" \
  -d '{"criteria": "UNSEEN", "limit": 5}'
```

### Categorize Emails
```bash
curl -X POST http://localhost:8000/emails/categorize \
  -H "Content-Type: application/json" \
  -d '{"limit": 20}'
```

### Get Categories
```bash
curl http://localhost:8000/categories
```

### Summarize Email
```bash
curl -X POST http://localhost:8000/ai/summarize \
  -H "Content-Type: application/json" \
  -d '{"email_id": "YOUR_EMAIL_ID"}'
```

---

## Testing with JavaScript

### Basic Fetch Example

```javascript
// Test connection
async function testAPI() {
  const baseURL = 'http://localhost:8000';
  
  // 1. Health check
  console.log('Testing health...');
  const health = await fetch(`${baseURL}/health`).then(r => r.json());
  console.log('Health:', health);
  
  // 2. Fetch emails
  console.log('Fetching emails...');
  const emails = await fetch(`${baseURL}/emails/fetch`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ criteria: 'UNSEEN', limit: 5 })
  }).then(r => r.json());
  console.log('Emails:', emails);
  
  // 3. Categorize
  console.log('Categorizing...');
  const categories = await fetch(`${baseURL}/emails/categorize`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ limit: 20 })
  }).then(r => r.json());
  console.log('Categories:', categories);
}

testAPI();
```

### Axios Example

```javascript
const axios = require('axios');

const API = axios.create({
  baseURL: 'http://localhost:8000',
  headers: { 'Content-Type': 'application/json' }
});

// Fetch emails
const fetchEmails = async () => {
  const { data } = await API.post('/emails/fetch', {
    criteria: 'UNSEEN',
    limit: 10
  });
  return data.emails;
};

// Categorize
const categorize = async () => {
  const { data } = await API.post('/emails/categorize', {
    limit: 50
  });
  return data.categories;
};

// Summarize
const summarize = async (emailId) => {
  const { data } = await API.post('/ai/summarize', {
    email_id: emailId
  });
  return data.summary;
};
```

---

## Common Frontend Integration Patterns

### 1. Initial Load Pattern

```javascript
const loadDashboard = async () => {
  // Fetch recent emails
  const emails = await fetchEmails({ criteria: 'UNSEEN', limit: 20 });
  
  // Categorize them
  const categories = await categorizeEmails({ limit: 50 });
  
  // Update UI
  setEmails(emails.emails);
  setCategories(categories.categories);
};
```

### 2. Category Navigation

```javascript
const viewCategory = async (category, dateFilter = null) => {
  const response = await fetch(
    `http://localhost:8000/categories/${category}/emails`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        category: category,
        date_filter: dateFilter
      })
    }
  );
  const data = await response.json();
  return data.emails;
};

// Usage
const primaryToday = await viewCategory('primary', 'today');
const socialEmails = await viewCategory('social'); // all dates
```

### 3. Email Actions

```javascript
const emailActions = {
  async summarize(emailId) {
    const res = await fetch('http://localhost:8000/ai/summarize', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email_id: emailId })
    });
    return (await res.json()).summary;
  },
  
  async draftReply(emailId, context = null) {
    const res = await fetch('http://localhost:8000/ai/draft-reply', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email_id: emailId, context })
    });
    return (await res.json()).draft;
  },
  
  async markRead(emailId) {
    await fetch(`http://localhost:8000/emails/${emailId}/mark-read`, {
      method: 'POST'
    });
  }
};
```

---

## React Hooks Example

```javascript
import { useState, useEffect } from 'react';

const useEmailAPI = () => {
  const [emails, setEmails] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  
  const API_BASE = 'http://localhost:8000';
  
  useEffect(() => {
    loadEmails();
  }, []);
  
  const loadEmails = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/emails/fetch`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ criteria: 'UNSEEN', limit: 20 })
      });
      const data = await res.json();
      setEmails(data.emails);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };
  
  const categorizeEmails = async () => {
    const res = await fetch(`${API_BASE}/emails/categorize`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ limit: 50 })
    });
    const data = await res.json();
    setCategories(data.categories);
    return data;
  };
  
  return { emails, categories, loading, loadEmails, categorizeEmails };
};

// Usage in component
function EmailDashboard() {
  const { emails, categories, loading, categorizeEmails } = useEmailAPI();
  
  if (loading) return <div>Loading...</div>;
  
  return (
    <div>
      <button onClick={categorizeEmails}>Categorize</button>
      {/* Render emails and categories */}
    </div>
  );
}
```

---

## Environment Variables for Frontend

Create a `.env.local` in your frontend project:

```env
# React
REACT_APP_API_URL=http://localhost:8000

# Vue
VUE_APP_API_URL=http://localhost:8000

# Next.js
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Then use in your code:
```javascript
const API_URL = process.env.REACT_APP_API_URL;
// or
const API_URL = process.env.VUE_APP_API_URL;
// or
const API_URL = process.env.NEXT_PUBLIC_API_URL;
```

---

## Troubleshooting

### CORS Errors

If you get CORS errors, the API is configured to allow all origins by default. For production, update `api_routes.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Connection Refused

1. Make sure API is running: `python api_routes.py`
2. Check the correct port (default: 8000)
3. Try `http://localhost:8000` instead of `http://0.0.0.0:8000`

### Slow Responses

- AI operations can take 2-5 seconds
- Implement loading states in your UI
- Consider using local LLM (Ollama) for faster responses

---

## Next Steps

1. ✅ Test all endpoints in Swagger UI: http://localhost:8000/docs
2. ✅ Read full API documentation: `API_DOCUMENTATION.md`
3. ✅ Check out integration examples above
4. ✅ Start building your frontend!

---

## API Endpoint Summary

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check |
| `/emails/fetch` | POST | Fetch emails |
| `/emails/{id}` | GET | Get email details |
| `/emails/categorize` | POST | Categorize emails |
| `/categories` | GET | Get categories overview |
| `/categories/{cat}/emails` | POST | Get category emails |
| `/ai/summarize` | POST | Summarize email(s) |
| `/ai/draft-reply` | POST | Draft reply |
| `/ai/query` | POST | Ask AI questions |
| `/ai/search` | POST | Search emails |
| `/settings` | GET | Get settings |

---

## Support

- **Full API Docs**: `API_DOCUMENTATION.md`
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Happy coding! 🚀

