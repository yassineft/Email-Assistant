# ⚡ Quick Start Guide

Get your AI Email Assistant running in 5 minutes!

## 1️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

## 2️⃣ Copy and Configure Settings

```bash
# Copy the example config file
copy env.example .env     # Windows
cp env.example .env       # Mac/Linux

# Edit .env with your favorite text editor
notepad .env             # Windows
nano .env                # Mac/Linux
```

## 3️⃣ Fill in Your Settings

In the `.env` file, set:

### For OpenAI (Easiest):
```env
AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
EMAIL_ADDRESS=your.email@gmail.com
EMAIL_PASSWORD=your-app-password
```

### For Local AI (Free):
```env
AI_PROVIDER=ollama
OLLAMA_MODEL=llama3.2
EMAIL_ADDRESS=your.email@gmail.com
EMAIL_PASSWORD=your-app-password
```

**Important:** Use an **app-specific password**, not your regular email password!

📧 **Gmail**: Get app password at https://myaccount.google.com/apppasswords
📧 **Outlook**: Account Settings → Security → App passwords

## 4️⃣ Run Your Assistant!

```bash
python email_assistant.py
```

## 5️⃣ Try These Commands

```
show unread          # See unread emails
summarize inbox      # Get email overview
draft reply to 1     # Create response
help                 # See all commands
```

## 🚨 Having Issues?

### Authentication Error
- Use an **app password**, not your regular password
- Enable IMAP in email settings
- Double-check credentials in `.env`

### Can't Connect to Ollama
- Install from https://ollama.ai/
- Run: `ollama pull llama3.2`
- Start service: `ollama serve`

### OpenAI Error
- Check API key at https://platform.openai.com/api-keys
- Verify you have credits

---

**For detailed setup instructions, see [SETUP_GUIDE.md](SETUP_GUIDE.md)**

**For full feature list, see [README.md](README.md)**

