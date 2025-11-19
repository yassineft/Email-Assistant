# Step-by-Step Setup Guide

Follow these steps to "hire" and communicate with your AI Email Assistant!

## 📋 Prerequisites

- Python 3.8 or higher installed on your computer
- An email account (Gmail, Outlook, etc.)
- Internet connection

## 🚀 Step 1: Install Dependencies

Open your terminal/command prompt in the project directory and run:

```bash
pip install -r requirements.txt
```

This will install all necessary Python packages.

## 🤖 Step 2: Choose Your AI Assistant's "Brain"

You have two options:

### Option A: OpenAI (GPT) - Recommended for beginners

**Pros:** Easy setup, high quality responses
**Cons:** Requires API key, costs ~$0.002 per request

1. Visit https://platform.openai.com/signup
2. Create an account (you'll get $5 free credit)
3. Go to https://platform.openai.com/api-keys
4. Click "Create new secret key"
5. Copy the key (it looks like: `sk-proj-...`)

### Option B: Ollama (Local AI) - 100% Free & Private

**Pros:** Completely free, fully private, no internet needed for AI
**Cons:** Requires ~4GB disk space, slower on older computers

1. Download Ollama from https://ollama.ai/download
2. Install it on your system
3. Open terminal and run:
   ```bash
   ollama pull llama3.2
   ```
4. Keep Ollama running in the background

## 📧 Step 3: Set Up Email Access

### For Gmail Users:

1. **Enable 2-Factor Authentication**
   - Go to https://myaccount.google.com/security
   - Enable "2-Step Verification"

2. **Generate App Password**
   - Visit https://myaccount.google.com/apppasswords
   - Select "Mail" and your device
   - Copy the 16-character password (no spaces)

3. **Enable IMAP**
   - Go to Gmail Settings → Forwarding and POP/IMAP
   - Enable IMAP access

### For Outlook/Microsoft 365:

1. Go to Account Settings → Security
2. Enable "App passwords"
3. Generate a new app password for "Mail"

### For Other Email Providers:

Check your provider's documentation for:
- IMAP server address and port
- How to generate app-specific passwords

## ⚙️ Step 4: Configure the Assistant

1. **Copy the example configuration:**
   ```bash
   cp .env.example .env
   ```
   (On Windows, you can also just rename `.env.example` to `.env`)

2. **Edit the `.env` file:**
   
   Open `.env` in any text editor and fill in your details:

   ```env
   # If using OpenAI:
   AI_PROVIDER=openai
   OPENAI_API_KEY=sk-proj-your-key-here
   
   # If using Ollama:
   AI_PROVIDER=ollama
   OLLAMA_MODEL=llama3.2
   
   # Your email credentials:
   EMAIL_ADDRESS=your.email@gmail.com
   EMAIL_PASSWORD=your-app-password-here
   
   # Gmail settings (default):
   IMAP_SERVER=imap.gmail.com
   IMAP_PORT=993
   ```

3. **Save the file**

## 🎉 Step 5: "Hire" Your Assistant!

Run the assistant:

```bash
python email_assistant.py
```

You should see:

```
🤖 AI Email Assistant
Initializing your personal email assistant...

✓ AI backend initialized: openai
✓ Email connection established

============================================================
👋 Hello! I'm your AI Email Assistant.
I can help you:
  • Read and summarize emails
  • Draft professional responses
  • Search and filter messages
  • Analyze email sentiment and importance

Type 'help' to see available commands or just chat naturally!
============================================================

📥 Fetching emails...
✓ Found 5 email(s)

You: _
```

Congratulations! Your AI assistant is now hired and ready to work!

## 💬 Step 6: Communicate with Your Assistant

Try these commands:

1. **See what's in your inbox:**
   ```
   show unread
   ```

2. **Get a summary:**
   ```
   summarize inbox
   ```

3. **Ask for help with a specific email:**
   ```
   draft reply to 1
   ```

4. **Natural conversation:**
   ```
   What emails are most important?
   ```

## 🎯 Common Commands

- `show unread` - See unread emails
- `show today` - Emails from today
- `summarize inbox` - Get overview of emails
- `draft reply to [number]` - Create response to email
- `find emails about [topic]` - Search emails
- `help` - Show all commands
- `quit` - Exit the assistant

## ❓ Troubleshooting

### "Authentication failed"
- Double-check your email and app password in `.env`
- Make sure you're using an **app password**, not your regular password
- Verify IMAP is enabled in your email settings

### "Cannot connect to Ollama"
- Make sure Ollama is installed and running
- Try running `ollama serve` in a separate terminal
- Check if the model is downloaded: `ollama list`

### "OpenAI API error"
- Verify your API key is correct
- Check you have credits at https://platform.openai.com/usage
- Make sure there are no extra spaces in the `.env` file

### "No module named X"
- Run `pip install -r requirements.txt` again
- Make sure you're in the correct directory

## 🔒 Security Tips

- ✅ Keep your `.env` file private (never share it!)
- ✅ Use app-specific passwords, not your main email password
- ✅ The `.gitignore` file prevents accidentally committing `.env`
- ✅ Consider using Ollama for maximum privacy (all local)

## 🎓 Next Steps

Once you're comfortable with the basics:

1. **Customize the assistant's personality** - Edit `ai_backend.py`
2. **Add email filters** - Modify `email_handler.py`
3. **Create shortcuts** - Add your own commands in `email_assistant.py`
4. **Automate tasks** - Set up scheduled runs with cron/Task Scheduler

## 🆘 Need Help?

If you encounter any issues:

1. Check the error message carefully
2. Verify all settings in `.env`
3. Make sure all dependencies are installed
4. Try the troubleshooting section above

Enjoy your new AI Email Assistant! 🎉

