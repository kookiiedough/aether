# AETHER - Automated Expert Report Generator

![AETHER Logo](https://img.shields.io/badge/AETHER-v1.0%20Stylus-64ffda?style=for-the-badge)

**Automated Expertise & Transcendent Heuristic Engagement Renderer**

Transform any topic into a comprehensive 5000+ word expert report with stunning visual design in minutes.

## 🌟 Features

### The Three-Layer System

1. **🎭 Persona Forge** - Ritually summons elite domain experts with authentic credentials
2. **⚗️ Synthesis Engine** - Extracts hierarchical structure and key insights using NLP
3. **🎨 Visual Alchemy** - Algorithmic art direction that creates beautiful graphic PDFs

### What Makes AETHER Different

- **Credential-Backed Expertise**: Each report is authored by a synthesized expert with domain-specific credentials
- **5000+ Word Depth**: Comprehensive analysis, not superficial summaries
- **Beautiful by Default**: Topic-aware color palettes, elegant typography, integrated diagrams
- **Instant Generation**: Complete reports in 3-4 minutes
- **Zero Configuration**: Simple topic input → stunning PDF output

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- OpenRouter API key ([get one here](https://openrouter.ai/keys))

### Installation

1. **Clone or download this repository**

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure your API key**
```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your OpenRouter API key
OPENROUTER_API_KEY=your_actual_api_key_here
```

4. **Run the server**
```bash
python -m uvicorn backend.main:app --reload
```

5. **Open your browser**
Navigate to: `http://localhost:8000`

## 💡 Usage

### Via Web Interface

1. Enter any topic (e.g., "The Future of Quantum Battery Technology")
2. Click "Generate Report"
3. Watch the three-stage process:
   - 📝 Persona Invocation (LLM generation)
   - 🧠 Synthesis (Structure parsing)
   - 🎨 Visual Alchemy (PDF rendering)
4. Download your beautiful PDF report!

### Via API

```bash
# Start generation
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"topic": "Quantum Computing Applications in Finance"}'

# Response: {"job_id": "uuid", "status": "pending", ...}

# Check status
curl http://localhost:8000/api/status/{job_id}

# Download when complete
curl http://localhost:8000/api/download/{job_id} -o report.pdf
```

## 🏗️ Architecture

### Component Overview

```
AETHER/
├── backend/
│   ├── main.py           # FastAPI orchestrator
│   ├── llm_gateway.py    # OpenRouter API integration
│   ├── parser.py         # Markdown structure analyzer
│   ├── visual_engine.py  # Algorithmic art director
│   ├── pdf_renderer.py   # WeasyPrint PDF generation
│   ├── models.py         # Pydantic schemas
│   ├── config.py         # Configuration management
│   └── templates/
│       └── report.html   # Jinja2 report template
├── frontend/
│   ├── index.html        # Premium web UI
│   ├── styles.css        # Glassmorphism design system
│   └── app.js            # Client-side logic
├── outputs/              # Generated PDF reports
└── requirements.txt
```

### The Pipeline

1. **LLM Gateway** - Formats the exact prompt template with GODMODE markers, calls DeepSeek via OpenRouter, handles streaming and continuation
2. **Parser** - Extracts expert credentials, builds hierarchical section tree, identifies key insights
3. **Visual Engine** - Selects color palette based on topic, chooses fonts based on tone, generates layout grammar
4. **PDF Renderer** - Renders HTML/CSS with Jinja2, generates diagrams with Mermaid.js, exports high-fidelity PDF

## 🎨 Design Philosophy

AETHER implements **computational art direction** - every visual decision is algorithmic but taste-driven:

- **Color Palettes**: Technology → blues/cyans, Biology → greens, Finance → blue/gold
- **Typography**: Technical → Roboto Mono/Inter, Persuasive → Montserrat/Merriweather
- **Layout Grammar**: Dense content → 2-column with whitespace, Many sections → grid-structured

## 🔧 Configuration

### Environment Variables

```bash
# Required
OPENROUTER_API_KEY=sk-or-...

# Optional Model Config
PRIMARY_MODEL=deepseek/deepseek-chat
FALLBACK_MODELS=["meta-llama/llama-3.1-70b-instruct", "anthropic/claude-3-5-sonnet"]
MAX_TOKENS=6500
TEMPERATURE=0.7

# Optional Server Config
HOST=0.0.0.0
PORT=8000
DEBUG=True
```

### Customizing Visual Design

Edit `backend/config.py` to modify:
- Color palettes for different topic categories
- Font pairs for different tones
- Layout rules and spacing

## 📊 Example Topics

Try these to see AETHER's versatility:

- "The Future of Fusion Energy Research"
- "Blockchain Applications in Healthcare Systems"
- "Neuroplasticity and Learning Enhancement Techniques"
- "Sustainable Urban Agriculture at Scale"
- "Quantum Machine Learning for Drug Discovery"

## 🛠️ Development

### Running Tests
```bash
# Install dev dependencies
pip install pytest pytest-asyncio pytest-cov

# Run tests
pytest backend/tests/ --cov=backend
```

### Docker Deployment
```bash
# Build image
docker build -t aether:latest .

# Run container
docker run -p 8000:8000 -e OPENROUTER_API_KEY=your_key aether:latest
```

## 🚧 Roadmap

### Phase 2: Interactive Reports (Planned)
- Hosted HTML versions with expandable sections
- Interactive diagrams
- Follow-up queries to the expert persona

### Phase 3: Continuous Reports (Vision)
- Automated monitoring of new research
- Delta reports showing what's changed
- Living documents that evolve

### Phase 4: Emergent Experts (Future)
- Cross-domain connection identification
- Autonomous topic proposal
- Proactive knowledge synthesis

## ⚠️ Important Notes

### API Costs
AETHER uses LLM APIs (via OpenRouter) which have associated costs:
- DeepSeek: ~$0.14 per report (5000 tokens out)
- Claude/GPT fallbacks: Higher cost

Monitor your usage at [OpenRouter Dashboard](https://openrouter.ai/activity)

### Prompt Preservation
The exact prompt format (including GODMODE markers) is **critical** for output quality. Do not modify `PROMPT_TEMPLATE` in `llm_gateway.py` unless you understand the implications.

### PDF Rendering
WeasyPrint requires system dependencies. On Windows, it should work out of the box with the pip install. On Linux:
```bash
sudo apt-get install libpango-1.0-0 libpangocairo-1.0-0
```

## 🤝 Contributing

This is a research project demonstrating automated content generation and visual design. Contributions welcome for:
- Additional layout styles
- Improved diagram generation
- Alternative rendering engines
- Quality scoring systems

## 📄 License

MIT License - See LICENSE file for details

## 🙏 Credits

Created based on the architectural vision of Dr. Aris Thorne's AETHER specification.

**Tech Stack:**
- FastAPI (API framework)
- OpenRouter (LLM gateway)
- DeepSeek (Primary LLM)
- WeasyPrint (PDF rendering)
- Jinja2 (Templating)
- Mermaid.js (Diagrams)

---

**System Codename:** AETHER v1.0 "Stylus"  
**Tagline:** *When language models meet visual intelligence*

Built by the Automated Genius Factory.
