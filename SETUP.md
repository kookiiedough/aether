# 🚀 AETHER Setup Guide

Complete step-by-step guide to get AETHER running on your system.

## Prerequisites

Before you begin, ensure you have:

1. **Python 3.10 or higher**
   - Check: `python --version` (Windows) or `python3 --version` (Mac/Linux)
   - Download from: https://www.python.org/downloads/

2. **OpenRouter API Key**
   - Sign up at: https://openrouter.ai/
   - Navigate to: https://openrouter.ai/keys
   - Create a new API key
   - Fund your account with a small amount ($5-10 recommended to start)

3. **pip (Python package manager)**
   - Should come with Python installation
   - Check: `pip --version`

## Installation Steps

### Option 1: Quick Start (Recommended)

**Windows:**
```bash
# Double-click start.bat OR run in terminal:
start.bat
```

**Mac/Linux:**
```bash
# Make the script executable
chmod +x start.sh

# Run it
./start.sh
```

The script will:
- ✅ Check Python version
- ✅ Install all dependencies
- ✅ Create .env file if needed
- ✅ Start the server at http://localhost:8000

### Option 2: Manual Setup

#### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- FastAPI (web framework)
- httpx (async HTTP client for OpenRouter)
- WeasyPrint (PDF rendering)
- Jinja2 (templating)
- Pydantic (data validation)
- And more...

#### Step 2: Configure API Key

1. Copy the example environment file:
```bash
# Windows
copy .env.example .env

# Mac/Linux
cp .env.example .env
```

2. Edit `.env` and add your OpenRouter API key:
```
OPENROUTER_API_KEY=sk-or-v1-your-actual-api-key-here
```

#### Step 3: Start the Server

```bash
python -m uvicorn backend.main:app --reload
```

Or for production:
```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

#### Step 4: Access the Application

Open your browser and navigate to:
```
http://localhost:8000
```

You should see the beautiful AETHER interface!

## Verification

### Test the API

```bash
# Health check
curl http://localhost:8000/health

# Expected response:
# {"status":"healthy","version":"1.0.0","system":"AETHER v1.0 'Stylus'"}
```

### Run Demo Script

```bash
python scripts/demo.py
```

This will:
- Test 3 different topics
- Monitor generation progress
- Download the generated PDFs
- Provide a test summary

## Troubleshooting

### Issue: "ModuleNotFoundError"

**Solution:** Ensure all dependencies are installed:
```bash
pip install -r requirements.txt --upgrade
```

### Issue: "WeasyPrint installation failed"

**Linux/Mac:**
```bash
# Ubuntu/Debian
sudo apt-get install libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0

# Mac (using Homebrew)
brew install pango gdk-pixbuf libffi
```

**Windows:**
WeasyPrint should work out of the box. If not:
```bash
pip install --upgrade weasyprint
```

### Issue: "Cannot connect to server"

**Check if server is running:**
- You should see output like: `Uvicorn running on http://0.0.0.0:8000`
- If not, restart with: `python -m uvicorn backend.main:app --reload`

**Check port availability:**
Port 8000 might be in use. Try a different port:
```bash
python -m uvicorn backend.main:app --reload --port 8001
```

### Issue: "API key invalid" or "OpenRouter error"

**Verify API key:**
1. Check `.env` file has the correct key
2. Ensure no extra spaces: `OPENROUTER_API_KEY=sk-or-...`
3. Verify key is active at: https://openrouter.ai/keys
4. Check account has credits: https://openrouter.ai/activity

**Test API key directly:**
```bash
curl https://openrouter.ai/api/v1/models \
  -H "Authorization: Bearer YOUR_API_KEY"
```

### Issue: "Generation takes too long" or "Timeout"

**Possible causes:**
1. **Model is slow** - DeepSeek usually responds in 30-60 seconds
2. **Network issues** - Check internet connection
3. **API rate limiting** - Wait a moment and try again

**Solutions:**
- Increase timeout in code (default is 300 seconds)
- Try a different model in `backend/config.py`
- Check OpenRouter status: https://openrouter.ai/status

### Issue: "PDF rendering failed"

**Check outputs directory:**
```bash
# Ensure it exists and is writable
ls -la outputs/
```

**Check template file:**
```bash
# Ensure template exists
ls -la backend/templates/report.html
```

## Configuration Options

### Change Models

Edit `backend/config.py`:
```python
# Primary model
primary_model: str = "deepseek/deepseek-chat"

# Fallback models
fallback_models: list[str] = [
    "meta-llama/llama-3.1-70b-instruct",
    "anthropic/claude-3-5-sonnet"
]
```

### Adjust Output Length

Edit `backend/config.py`:
```python
# Minimum word count before continuation
min_word_count: int = 4500

# Target word count
target_word_count: int = 5000

# Maximum tokens per request
max_tokens: int = 6500
```

### Customize Colors

Edit `backend/config.py` → `color_palettes` dictionary:
```python
color_palettes: dict = {
    "technology": {
        "primary": "#0a192f",
        "accent": "#64ffda",
        "text": "#ccd6f6"
    },
    # Add your own categories...
}
```

## Docker Deployment (Advanced)

### Build Image
```bash
docker build -t aether:latest .
```

### Run Container
```bash
docker run -d \
  -p 8000:8000 \
  -e OPENROUTER_API_KEY=your_key_here \
  -v $(pwd)/outputs:/app/outputs \
  --name aether \
  aether:latest
```

### Access Logs
```bash
docker logs -f aether
```

## Performance Expectations

### Generation Time
- **Text Generation**: 30-90 seconds (depends on model)
- **Parsing**: 1-2 seconds
- **PDF Rendering**: 3-5 seconds
- **Total**: ~2-4 minutes per report

### Costs (via OpenRouter)
- **DeepSeek**: ~$0.14 per report
- **Llama 3 70B**: ~$0.80 per report
- **Claude Opus**: ~$7.50 per report

### Output Quality
- **Word Count**: 5000-7000 words
- **Sections**: 6-10 major sections
- **Key Insights**: 8-12 extracted
- **PDF Size**: 200-500 KB typically

## Next Steps

Once everything is working:

1. **Try different topics** - Test the versatility
2. **Customize visual design** - Tweak colors and fonts
3. **Explore the API** - Build integrations
4. **Review the code** - Understand the pipeline
5. **Contribute** - Add new features!

## Support

If you encounter issues not covered here:

1. Check the main `README.md` for architecture details
2. Review error messages carefully
3. Check OpenRouter status and account credits
4. Ensure all files are in the correct structure

## System Architecture Reminder

```
USER INPUT (topic)
    ↓
[LLM Gateway] → Generate 5000+ word markdown
    ↓
[Parser] → Extract structure, credentials, insights
    ↓
[Visual Engine] → Select colors, fonts, layouts
    ↓
[PDF Renderer] → Create beautiful PDF
    ↓
FINAL PDF OUTPUT
```

Each component is independent and testable. If generation fails, check which stage is failing.

---

**Happy Generating!** 🎉

The era of automated genius begins now.
