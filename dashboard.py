from fastapi import FastAPI, Request  # pyright: ignore[reportMissingImports]
from fastapi.responses import HTMLResponse  # pyright: ignore[reportMissingImports]
import os
from glob import glob

app = FastAPI(title="NVIDIA Mission Dashboard")

REPORT_DIR = "reports"

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    reports = sorted(glob(os.path.join(REPORT_DIR, "NVIDIA_MASTER_REPORT_*.md")), reverse=True)
    items = []
    for r in reports:
        name = os.path.basename(r)
        items.append(f"<li><a href='/report/{name}'>{name}</a></li>")
    html = f"""
    <html>
    <head><title>NVIDIA Mission Dashboard</title></head>
    <body>
      <h1>NVIDIA Mission Dashboard</h1>
      <h2>Reports</h2>
      <ul>
        {''.join(items) if items else '<li>No reports yet.</li>'}
      </ul>
    </body>
    </html>
    """
    return html

@app.get("/report/{filename}", response_class=HTMLResponse)
async def report(filename: str):
    path = os.path.join(REPORT_DIR, filename)
    if not os.path.exists(path):
        return HTMLResponse("<h1>Report not found</h1>", status_code=404)
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    return f"<pre>{content}</pre>"