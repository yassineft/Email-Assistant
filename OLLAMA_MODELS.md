# Ollama Model Guide for Email Assistant

## Recommended Models

### 🚀 Best for Most Users: Llama 3.2
```bash
ollama pull llama3.2
```
- **Size:** ~2GB
- **RAM needed:** 8GB
- **Speed:** Fast
- **Quality:** Excellent
- **Use in .env:** `OLLAMA_MODEL=llama3.2`

### ⚡ Fastest (Lower RAM): Llama 3.2 3B
```bash
ollama pull llama3.2:3b
```
- **Size:** ~2GB
- **RAM needed:** 4GB
- **Speed:** Very fast
- **Quality:** Good
- **Use in .env:** `OLLAMA_MODEL=llama3.2:3b`

### 🎯 Best Quality: Llama 3.1 8B
```bash
ollama pull llama3.1:8b
```
- **Size:** ~4.7GB
- **RAM needed:** 16GB
- **Speed:** Moderate
- **Quality:** Excellent
- **Use in .env:** `OLLAMA_MODEL=llama3.1:8b`

### 💼 Alternative: Mistral
```bash
ollama pull mistral
```
- **Size:** ~4GB
- **RAM needed:** 8GB
- **Speed:** Fast
- **Quality:** Very good
- **Use in .env:** `OLLAMA_MODEL=mistral`

### 🔬 Lightweight: Phi-3
```bash
ollama pull phi3
```
- **Size:** ~2.3GB
- **RAM needed:** 4GB
- **Speed:** Very fast
- **Quality:** Good for short responses
- **Use in .env:** `OLLAMA_MODEL=phi3`

## How to Switch Models

1. **Pull the new model:**
   ```bash
   ollama pull llama3.2
   ```

2. **Update your .env file:**
   ```env
   OLLAMA_MODEL=llama3.2
   ```

3. **Restart the email assistant:**
   ```bash
   python email_assistant.py
   ```

## Troubleshooting

### "Model not found" or 404 error
- Run `ollama list` to see installed models
- Make sure the model name in `.env` exactly matches the output of `ollama list`
- Pull the model if missing: `ollama pull <model-name>`

### Model downloads very slowly
- Models are large (2-5GB), download takes time
- Check your internet connection
- Download continues even if you close terminal

### "Out of memory" error
- Your computer doesn't have enough RAM
- Try a smaller model like `llama3.2:3b` or `phi3`
- Close other applications to free up RAM

### Want to see all available models?
Visit: https://ollama.ai/library

## Testing Your Model

Before using with the email assistant, test the model:

```bash
ollama run llama3.2
```

Type: "Write a professional email greeting"

If you get a response, the model works correctly!

## My Model Comparison

| Model | Size | RAM | Speed | Quality | Best For |
|-------|------|-----|-------|---------|----------|
| llama3.2:3b | 2GB | 4GB | ⚡⚡⚡ | ⭐⭐⭐ | Low-end PCs |
| llama3.2 | 2GB | 8GB | ⚡⚡ | ⭐⭐⭐⭐ | Most users |
| llama3.1:8b | 5GB | 16GB | ⚡ | ⭐⭐⭐⭐⭐ | Best quality |
| mistral | 4GB | 8GB | ⚡⚡ | ⭐⭐⭐⭐ | Alternative |
| phi3 | 2GB | 4GB | ⚡⚡⚡ | ⭐⭐⭐ | Very fast |

**Recommendation:** Start with `llama3.2` - it's the best balance of speed and quality!

