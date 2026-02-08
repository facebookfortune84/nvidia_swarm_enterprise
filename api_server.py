from fastapi import FastAPI  # pyright: ignore[reportMissingImports]
from pydantic import BaseModel
from typing import Optional
import uvicorn

from scripts.auto_swarm_builder import main as build_agents
from main import NvidiaEnterpriseEngine

app = FastAPI(title="NVIDIA Enterprise Cognitive Engine")

class MissionRequest(BaseModel):
    objective: str
    retries: Optional[int] = 1

@app.post("/build_agents")
def build():
    build_agents()
    return {"status": "OK", "message": "Agents built successfully."}

@app.post("/run_mission")
def run_mission(req: MissionRequest):
    engine = NvidiaEnterpriseEngine()
    result = engine.run_enterprise_mission(req.objective, req.retries)
    engine.archive_report(result)
    return {"status": "OK", "result": result}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)