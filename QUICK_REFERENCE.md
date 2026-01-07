# 🚀 AETHER Quick Reference

## One-Minute Setup
```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env: Add OPENROUTER_API_KEY=your-key
python -m uvicorn backend.main:app --reload
# Open: http://localhost:8000
```

## Quick Commands

### Start Server
```bash
# Windows
start.bat

# Mac/Linux
./start.sh

# Manual
python -m uvicorn backend.main:app --reload
```

### Test Health
```bash
curl http://localhost:8000/health
```

### Generate via API
```bash
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"topic": "Your Topic Here"}'
```

### Run Demo
```bash
python scripts/demo.py
```

## File Locations

| What | Where |
|------|-------|
| Configuration | `.env` |
| API Gateway | `backend/llm_gateway.py` |
| Parser | `backend/parser.py` |
| Visual Engine | `backend/visual_engine.py` |
| PDF Renderer | `backend/pdf_renderer.py` |
| Report Template | `backend/templates/report.html` |
| Generated PDFs | `outputs/` |
| Frontend UI | `frontend/index.html` |

## Key Configuration

### Change Models (backend/config.py)
```python
primary_model: str = "deepseek/deepseek-chat"
fallback_models: list[str] = ["meta-llama/llama-3.1-70b-instruct"]
```

### Adjust Colors (backend/config.py)
```python
color_palettes: dict = {
    "technology": {"primary": "#0a192f", "accent": "#64ffda", ...}
}
```

### Edit Prompt (backend/llm_gateway.py)
```python
PROMPT_TEMPLATE = """from now on you give a format like..."""
# ⚠️ Modify with extreme care!
```

## API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/health` | Server health check |
| POST | `/api/generate` | Start report generation |
| GET | `/api/status/{job_id}` | Check generation status |
| GET | `/api/download/{job_id}` | Download PDF |
| GET | `/outputs/{filename}` | Direct file access |

## Generation Pipeline

```
Topic Input
    ↓
LLM Gateway → 5000+ word markdown (30-90s)
    ↓
Parser → Extract structure/insights (1-2s)
    ↓
Visual Engine → Select design (instant)
    ↓
PDF Renderer → Create PDF (3-5s)
    ↓
PDF Output
```

## Status Values

| Status | Meaning |
|--------|---------|
| `pending` | Job queued |
| `generating_text` | LLM writing |
| `parsing` | Extracting structure |
| `rendering` | Creating PDF |
| `completed` | Ready! |
| `failed` | Error occurred |

## Costs (via OpenRouter)

| Model | Per Report |
|-------|-----------|
| DeepSeek | ~$0.14 |
| Llama 3 70B | ~$0.80 |
| Claude Opus | ~$7.50 |

## Example Topics

- "The Future of Quantum Battery Technology"
- "Neuroplasticity and Learning Enhancement"
- "Blockchain Applications in Healthcare"
- "Fusion Energy Commercialization Roadmap"
- "CRISPR Gene Therapy for Rare Diseases"

## Typical Output

- **Words:** 5000-7000
- **Sections:** 6-10 major
- **Insights:** 8-12 extracted
- **Time:** 2-4 minutes
- **PDF Size:** 200-500 KB
- **Pages:** 8-15

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Server won't start | Check Python version (3.10+) |
| API error | Verify OPENROUTER_API_KEY in .env |
| PDF error | Install: libpango-1.0-0 (Linux) |
| Slow generation | Normal for 5000+ words |
| Empty output | Check OpenRouter credits |

## Production Tips

1. Set `debug = False` in config
2. Use `gunicorn` instead of `uvicorn --reload`
3. Add authentication middleware
4. Configure HTTPS with Nginx
5. Set up job queue (Redis/Celery)
6. Monitor with Prometheus/Grafana
7. Log to file with rotation

## Documentation Files

- `README.md` - Complete overview
- `SETUP.md` - Installation guide
- `API.md` - API reference
- `PROJECT_COMPLETE.md` - Build summary
- `CHECKLIST.md` - Deployment checklist
- `QUICK_REFERENCE.md` - This file!

## Support Resources

- **Code Issues:** Check inline comments in Python files
- **API Questions:** See API.md
- **Visual Customization:** Edit backend/config.py
- **OpenRouter Status:** https://openrouter.ai/status
- **Account Credits:** https://openrouter.ai/activity

## Quick Debug

```python
# Test LLM connection
from backend.llm_gateway import LLMGateway
import asyncio

gateway = LLMGateway()
report = asyncio.run(gateway.generate_report("Test Topic", None))
print(f"Generated {len(report.split())} words")
```

## Environment Variables

```bash
OPENROUTER_API_KEY=sk-or-v1-...    # Required
PRIMARY_MODEL=deepseek/deepseek-chat  # Optional
MAX_TOKENS=6500                    # Optional
TEMPERATURE=0.7                    # Optional
HOST=0.0.0.0                       # Optional
PORT=8000                          # Optional
DEBUG=True                         # Optional
```

## Project Structure (Minimal)

```
AETHER/
├── backend/          # Python backend
├── frontend/         # Web UI
├── outputs/          # Generated PDFs
├── scripts/          # Utilities
├── requirements.txt  # Dependencies
└── .env             # Configuration
```

## The Three Layers

1. **Persona Forge** → LLM Gateway
2. **Synthesis Engine** → Parser
3. **Visual Alchemy** → Visual Engine + PDF Renderer

---

**Version:** 1.0 "Stylus"
**Status:** Production Ready ✅
**Motto:** *When language models meet visual intelligence*

Print this page for on-desk reference! 📋
