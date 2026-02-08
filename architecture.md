# NVIDIA Enterprise Multi-Agent Architecture

1. Overview

This document describes the architecture of the NVIDIA-inspired multi-agent enterprise system built by Robert. It combines:

- A Python-based cognitive engine
- An n8n-based orchestration engine
- Groq and Gemini LLM providers
- A 70-agent digital workforce
- Full auditability, logging, and mission reporting

2.0 Components

2.1 Cognitive Engine (Python)

- Implements:
  - Agent definitions
  - SOP-driven system prompts
  - Swarm logic (HierarchicalSwarm)
  - Tool execution via `enterprise_tools.py`
  - Long-context reasoning
  - Mission report generation

- Key modules:
  - `main.py` → `NvidiaEnterpriseEngine`
  - `scripts/auto_swarm_builder.py` → 70-agent registry builder
  - `tools/enterprise_tools.py` → Departmental and global tools
  - `api_server.py` → REST API for n8n

2.2 Orchestration Engine (n8n)

- Handles:
  - Mission triggering (webhook/manual/cron)
  - HTTP calls to Python API
  - Retries and error handling
  - Logging and execution history
  - File writing and notifications

- Workflows:
  - Build Workforce
  - Run Mission
  - Provider Routing Test (optional)
  - Tool Execution (optional)

2.3 LLM Providers

- Groq:
  - Model: `groq/llama-3.3-70b-versatile`
  - Used for: CEO / executive reasoning

- Gemini:
  - Model: `gemini/gemini-1.5-flash-latest`
  - Used for: Specialist agents in all departments

 3.0  Data Flow

1. n8n receives a mission objective (e.g., via webhook).
2. n8n calls `POST /run_mission` on the Python API.
3. Python:
   - Loads the 70-agent registry.
   - Constructs agents with department-specific tools.
   - Routes CEO to Groq, specialists to Gemini.
   - Runs a HierarchicalSwarm with CEO + department leads.
   - Produces a mission summary and writes a report.
4. n8n:
   - Receives the mission result.
   - Optionally writes additional files or sends notifications.

4.1 Provider Routing

- CEO:
  - Provider: Groq
  - Model: `groq/llama-3.3-70b-versatile`

- Non-CEO:
  - Provider: Google
  - Model: `gemini/gemini-1.5-flash-latest`

OpenAI is explicitly removed from the environment to prevent fallback.

5.0 Logging and Audit

- Python:
  - Logs to `logs/orchestrator/<MISSION_ID>/mission_audit.log`
  - Builder logs to `logs/builder/`
  - Tools log to `logs/enterprise_system/tools/`

- n8n:
  - Stores execution logs and node-level input/output.

6.0 Deployment

- Docker Compose:
  - `api` service exposes FastAPI on port 8000.
  - `n8n` service exposes the orchestrator on port 5678.

- Volumes:
  - `./registry` for agent registry
  - `./reports` for mission reports
  - `./logs` for logs
  - `./n8n_data` for n8n state

## 7.Extensibility

- Add new departments by:
  - Updating `DEPARTMENTS` in the builder.
  - Adding tools in `enterprise_tools.py`.
  - Rebuilding the registry via the Build Workforce workflow.

- Add new workflows in n8n for:
  - Scheduled missions
  - Incident response
  - Automated reporting

## 8.Guarantees

- No OpenAI fallback.
- Deterministic provider routing.
- Full mission auditability.
- Clear separation of orchestration (n8n) and cognition (Python).
  