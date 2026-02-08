# NVIDIA Swarm Enterprise (Hybrid: Python + n8n)

## Components

- Python cognitive engine (FastAPI)
- n8n orchestration (Docker)
- Groq (CEO) + Gemini Flash (specialists)
- 70-agent workforce

## Quick Start

1. Create `.env` with GROQ_API_KEY and GOOGLE_API_KEY.
2. Build agents locally:

   ```bash
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   python scripts/auto_swarm_builder.py
