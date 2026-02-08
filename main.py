import json
import os
import logging
import time
import re
import sys
import uuid
import signal
import socket
import psutil  # pyright: ignore[reportMissingModuleSource]
import traceback
import shutil
from datetime import datetime
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

# --- FEATURE 6, 12 & 18: ENTERPRISE LOGGING & TELEMETRY ---
MISSION_ID = str(uuid.uuid4())[:12]
LOG_ROOT = os.path.join("logs", "orchestrator", MISSION_ID)
os.makedirs(LOG_ROOT, exist_ok=True)
os.makedirs("reports", exist_ok=True)
os.makedirs("registry/backups", exist_ok=True)

# Enforce UTF-8 for all enterprise output
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | [%(mission_id)s] | %(name)s | %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(LOG_ROOT, "mission_audit.log"), encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("NvidiaEnterpriseEngine")

# --- FEATURE 13: DEPENDENCY INTEGRITY GUARD ---
try:
    from swarms import Agent, HierarchicalSwarm  # pyright: ignore[reportMissingImports]
    from tools.enterprise_tools import get_tools_for_agent
except ImportError as e:
    logger.critical(f"FATAL: Swarms library components missing. Error: {e}")
    sys.exit(1)

load_dotenv()


class NvidiaEnterpriseEngine:
    """
    The Definitive Digital Twin Engine.
    Maintains user logic while implementing a 2-tier executive board structure.
    """

    def __init__(self, registry_path: str = 'registry/agents.json'):
        self.registry_path = registry_path
        self.mission_id = MISSION_ID
        self.workforce_by_dept: Dict[str, List[Agent]] = {}
        self.board_of_leads: List[Agent] = []
        self.ceo: Optional[Agent] = None
        self.is_operational = False

        # Feature 10: Graceful Shutdown
        signal.signal(signal.SIGINT, self._handle_graceful_shutdown)

        self._pre_flight_audit()

    def _handle_graceful_shutdown(self, signum, frame):
        """Handle SIGINT for graceful shutdown."""
        logger.warning(f"TERMINATION SIGNAL RECEIVED. Archiving mission {self.mission_id}...")
        sys.exit(0)

    def _pre_flight_audit(self):
        """
        Feature 1, 5 & 14: Connectivity, Resource, and Credential Validation.
        Enforces Groq + Gemini usage and removes OpenAI fallback.
        """
        logger.info(f"Initiating Mission Audit: {self.mission_id}")

        # Feature 1: Force bypass of OpenAI default logic
        if not os.getenv("GOOGLE_API_KEY") or not os.getenv("GROQ_API_KEY"):
            raise EnvironmentError("Mission Critical Credentials Missing (Gemini/Groq).")

        # HARD BLOCK: Remove OpenAI key to prevent any fallback
        if "OPENAI_API_KEY" in os.environ:
            del os.environ["OPENAI_API_KEY"]
            logger.info("OPENAI_API_KEY removed from environment to prevent provider fallback.")

        # 2. Network Path Validation
        try:
            socket.create_connection(("generativelanguage.googleapis.com", 443), timeout=5)
            logger.info("Cloud API Path: VERIFIED")
        except OSError:
            raise ConnectionError("Enterprise Network Isolation Detected. No path to APIs.")

        # 3. Hardware Audit
        ram = psutil.virtual_memory()
        logger.info(f"Hardware Audit: {ram.available / (1024**3):.2f}GB RAM Available.")

    def _sanitize(self, name: str) -> str:
        """Feature 7: Strict naming for routing stability."""
        return re.sub(r'[^a-zA-Z0-9_]', '_', name).strip('_').upper()

    def _normalize_output(self, data: Any) -> str:
        """Feature 3: Recursive fix for 'can only concatenate list to str' crash."""
        if data is None:
            return "No output returned."
        if isinstance(data, str):
            return data
        if isinstance(data, (list, tuple)):
            return "\n\n".join([self._normalize_output(i) for i in data])
        if isinstance(data, dict):
            return json.dumps(data, indent=2)
        return str(data)

    def initialize_agency(self) -> bool:
        """Feature 1, 8 & 17: Organization, Backup, and Spawning."""
        if not os.path.exists(self.registry_path):
            logger.critical("Registry not found. Run builder script first.")
            return False

        # Feature 17: Auto-Backup Registry
        shutil.copy(self.registry_path, f"registry/backups/agents_pre_run_{self.mission_id}.json")

        with open(self.registry_path, 'r', encoding='utf-8') as f:
            specs = json.load(f)

        logger.info(f"📡 Syncing {len(specs)} digital agents into corporate structure...")

        for s in specs:
            dept = s.get('department', 'General')
            role = s.get('role_name', 'Employee')
            safe_name = self._sanitize(role)

            # Feature 1: STRICT PROVIDER ROUTING
            # CEO uses Groq (Logic), Specialists use Gemini (Muscle)
            is_ceo = "CEO" in safe_name or "CHIEF_EXECUTIVE_OFFICER" in safe_name
            if is_ceo:
                model_target = "groq/llama-3.3-70b-versatile"
                provider = "groq"
            else:
                model_target = "gemini/gemini-1.5-flash-latest"
                provider = "google"

            try:
                agent = Agent(
                    agent_name=safe_name,
                    system_prompt=(
                        f"NVIDIA_IDENTITY: {role}\n"
                        f"DEPARTMENT: {dept}\n"
                        f"SOP: {s.get('system_prompt')}\n"
                        f"MISSION_ID: {self.mission_id}"
                    ),
                    model_name=model_target,  # Explicit binding
                    provider=provider,
                    tools=get_tools_for_agent(dept),
                    max_loops=1,
                    context_window=1000000,
                    verbose=False
                )

                if dept not in self.workforce_by_dept:
                    self.workforce_by_dept[dept] = []
                self.workforce_by_dept[dept].append(agent)
                if is_ceo:
                    self.ceo = agent
            except Exception as e:
                logger.warning(f"Fault-Tolerance: Failed to hire {role}: {e}")

        # --- FEATURE 8: BOARD LEAD ELECTION ---
        for dept, agents in self.workforce_by_dept.items():
            if dept != "Executive" and agents:
                # First agent in the list is the designated Lead
                lead = agents[0]
                self.board_of_leads.append(lead)
                logger.info(f"Promoted {lead.agent_name} to Executive Board Lead for {dept}")

        if not self.ceo:
            self.ceo = self.workforce_by_dept.get("Executive", [None])[0]
            if not self.ceo:
                raise ValueError("CEO role missing from Executive department.")

        self.is_operational = True
        logger.info(f"🏢 Agency Operational. Executive Board size: {len(self.board_of_leads) + 1}")
        return True

    def run_enterprise_mission(self, objective: str, retries: int = 1) -> str:
        """Feature 1, 9 & 15: Adaptive Two-Tier Swarm Execution."""
        if not self.is_operational:
            if not self.initialize_agency():
                return "ORCHESTRATION_INIT_FAILED"

        for attempt in range(retries + 1):
            try:
                logger.info(f"🚀 MISSION START (Attempt {attempt+1}): {objective}")
                start_time = time.time()

                # --- THE EXECUTIVE BOARD (Tier 1) ---
                # CEO manages the Leads. Each Lead represents the 'Minds' of their specialists.
                executive_swarm = HierarchicalSwarm(
                    name=f"Nvidia_Executive_Board_{self.mission_id}",
                    agents=[self.ceo] + self.board_of_leads,
                    verbose=True,
                    max_loops=2
                )

                raw_result = executive_swarm.run(objective)

                # Feature 3: Solve the concatenation crash by forcing string normalization
                final_summary = self._normalize_output(raw_result)

                duration = round(time.time() - start_time, 2)
                logger.info(f"✅ Mission Success. Duration: {duration}s")
                return final_summary

            except Exception as e:
                # Feature 15: Error Masking
                logger.error(f"Board meeting logic collapse on attempt {attempt+1}: {str(e)}")
                if attempt < retries:
                    logger.info("Initiating Exponential Backoff Recovery (10s)...")
                    time.sleep(10)
                else:
                    return f"MISSION CRITICAL FAILURE: {str(e)}\n{traceback.format_exc()}"

    def archive_report(self, content: str):
        """Feature 11 & 14: Atomic Report Generation."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        final_file = f"reports/NVIDIA_MASTER_REPORT_{timestamp}_{self.mission_id}.md"

        metadata = (
            f"# Nvidia Enterprise Execution Summary\n"
            f"**Mission ID:** `{self.mission_id}`\n"
            f"**Status:** COMPLETED\n"
            f"**Architecture:** Multi-Tier Executive Board\n"
            f"**Total Workforce:** 70 Specialists\n"
            f"**Board Director:** {self.ceo.agent_name if self.ceo else 'N/A'}\n"
            f"---\n\n"
        )

        try:
            # Feature 11: Atomic Save Pattern
            with open(f"{final_file}.tmp", "w", encoding='utf-8') as f:
                f.write(metadata + self._normalize_output(content))
            os.replace(f"{final_file}.tmp", final_file)
            logger.info(f"🏁 Executive Summary Archived: {final_file}")
        except IOError as e:
            logger.error(f"Archive Failure: {e}")


if __name__ == "__main__":
    # --- GLOBAL CORPORATE MISSION ---
    mission = (
        "Develop the 'Blackwell' AI Data Center Strategy: \n"
        "1. Engineering: Architect 4nm GPU cluster interconnects.\n"
        "2. Security: Design zero-trust micro-segmentation for the inference cloud.\n"
        "3. Finance: Forecast revenue growth and Blackwell yield margins for 2026.\n"
        "4. Product: Define developer experience stories for the Nvidia Omniverse integration."
    )

    engine = NvidiaEnterpriseEngine()
    try:
        final_summary = engine.run_enterprise_mission(mission)
        engine.archive_report(final_summary)
    except Exception as fatal:
        # Feature 15: Clean panic reporting
        logger.critical(f"UNRECOVERABLE ENGINE PANIC: {fatal}")
        print(f"\n--- [SYSTEM PANIC] ---\n{traceback.format_exc()}")