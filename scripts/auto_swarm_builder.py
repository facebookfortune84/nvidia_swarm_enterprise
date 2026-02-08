import json
import os
import time
import re
import uuid
import logging
import traceback
import sys
from datetime import datetime
from typing import List, Dict, Any, Optional
from swarms import Agent  # pyright: ignore[reportMissingImports]
from dotenv import load_dotenv

# --- FEATURE 11 & 14: ENTERPRISE LOGGING & AUDIT ---
LOG_DIR = 'logs/builder'
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(name)s | %(message)s',
    handlers=[
        logging.FileHandler(
            f"{LOG_DIR}/build_audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log",
            encoding='utf-8'
        ),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("WorkforceArchitect")

load_dotenv()

# --- CONFIGURATION & DOMAIN SCHEMA ---
REGISTRY_PATH = 'registry/agents.json'
MODEL_NAME = "groq/llama-3.3-70b-versatile"
VERSION = "2.1.0-production"

DEPARTMENTS = {
    "Executive": [
        "CEO", "CTO", "COO", "CFO", "CLO",
        "VP_Engineering", "VP_Product", "Strategy_Director",
        "CSO", "Head_of_HR"
    ],
    "Product_Design": [
        "Principal_PM", "UX_Researcher", "UI_Designer", "Technical_Writer",
        "Product_Analyst", "Design_System_Lead", "Prototype_Engineer",
        "User_Advocate", "Creative_Director", "Localization_Manager"
    ],
    "Engineering": [
        "Backend_Lead", "Frontend_Architect", "AI_Researcher", "CUDA_Engineer",
        "DBA", "Mobile_Architect", "Cloud_Architect", "Compiler_Engineer",
        "Integration_Specialist", "API_Designer"
    ],
    "DevOps_Security": [
        "SRE_Lead", "SecOps_Engineer", "Pen_Tester", "Compliance_Officer",
        "Infra_Architect", "CICD_Specialist", "Security_Researcher",
        "Incident_Responder", "Network_Engineer", "SOC_Analyst"
    ],
    "QA": [
        "SDET_Lead", "Performance_Engineer", "Manual_Tester", "Automation_Lead",
        "Bug_Bounty_Manager", "Security_Auditor", "Mobile_QA",
        "API_Tester", "Data_Integrity", "Release_Manager"
    ],
    "HR_Legal": [
        "Senior_Recruiter", "Comp_Specialist", "Relations_Lead", "Corporate_Counsel",
        "IP_Lawyer", "Compliance_Auditor", "DI_Lead", "Training_Coordinator",
        "Talent_Scout", "HR_Data_Analyst"
    ],
    "Finance_Sales": [
        "Growth_Hacker", "Account_Executive", "Controller", "Payments_Lead",
        "Sales_Engineer", "Marketing_Strategist", "Procurement_Specialist",
        "Revenue_Analyst", "Customer_Success", "Partnership_Manager"
    ]
}


class BuildEngineUtils:
    """Feature 10: Pre-flight checks and data validation."""

    @staticmethod
    def validate_environment():
        """
        Validate that required environment variables and directories exist.
        Enforces Groq and Gemini presence and removes OpenAI to prevent fallback.
        """
        if not os.getenv("GROQ_API_KEY"):
            logger.error("FATAL: GROQ_API_KEY is not set in environment.")
            sys.exit(1)
        if not os.getenv("GOOGLE_API_KEY"):
            logger.error("FATAL: GOOGLE_API_KEY is not set in environment.")
            sys.exit(1)

        # REMOVE OPENAI KEY TO PREVENT FALLBACK
        if "OPENAI_API_KEY" in os.environ:
            del os.environ["OPENAI_API_KEY"]
            logger.info("OPENAI_API_KEY removed from environment for builder.")

        os.makedirs('registry', exist_ok=True)
        os.makedirs('registry/backups', exist_ok=True)

    @staticmethod
    def extract_json_safely(text: str) -> Optional[List[Dict]]:
        """
        Feature 3 & 11: Robust JSON extraction with bracket repair.
        Attempts to extract a JSON array from raw LLM output.
        """
        try:
            # Try primary regex search for array
            match = re.search(r'\[\s*{.*}\s*\]', text, re.DOTALL)
            json_str = match.group(0) if match else text

            # Clean potential markdown fluff
            json_str = json_str.strip().replace("```json", "").replace("```", "").strip()

            # Feature 11: Minimal attempt to fix common truncation
            if json_str.count('[') > json_str.count(']'):
                json_str += ']'

            return json.loads(json_str)
        except Exception as e:
            logger.debug(f"JSON extraction failed: {e}")
            return None


class WorkforceArchitect:
    """The master generation engine with built-in fault tolerance."""

    def __init__(self):
        """
        Initialize the architect agent using Groq LLaMA 3.3 70B.
        Produces only JSON arrays as configuration data.
        """
        self.architect = Agent(
            agent_name="Nvidia-Global-Architect",
            model_name=MODEL_NAME,
            provider="groq",
            system_prompt=(
                f"You are the Lead Organizational Architect for NVIDIA. System Version: {VERSION}. "
                "You produce only high-fidelity, production-grade JSON configuration data. "
                "Never include conversational text or markdown explanation. Output the raw JSON array only."
            ),
            max_loops=1,
            verbose=False
        )

    def generate_department(self, dept_name: str, roles: List[str], retry_limit: int = 3) -> List[Dict]:
        """
        Feature 4: Generates a department with backoff retries.
        Ensures each agent has a sufficiently detailed SOP and metadata.
        """
        prompt = f"""
        Generate a JSON array of 10 agents for the {dept_name} department.
        Target Roles: {', '.join(roles)}.

        CRITICAL CONSTRAINTS:
        - Each 'system_prompt' MUST be exactly 500 words or more.
        - Include deep technical Standard Operating Procedures (SOPs).
        - Detail the reporting line to the {dept_name} department head.
        - Ensure SOPs include domain-specific terms (CUDA, K8s, X402, GAAP).

        JSON SCHEMA PER AGENT:
        {{
            "role_name": "Full Position Title",
            "department": "{dept_name}",
            "system_prompt": "ACTUAL DETAILED MANUAL...",
            "kpis": ["Specific Metric 1", "Specific Metric 2"]
        }}
        """

        for attempt in range(retry_limit):
            try:
                logger.info(f"Building {dept_name} (Attempt {attempt+1}/{retry_limit})...")
                start_time = time.time()

                raw_response = self.architect.run(prompt)
                agents = BuildEngineUtils.extract_json_safely(raw_response)

                if agents and len(agents) >= 5:  # Accept partial batch if robust
                    # Feature 5, 8, 12: Enrichment and Verification
                    for agent in agents:
                        agent["agent_id"] = str(uuid.uuid4())
                        agent["metadata"] = {
                            "build_ver": VERSION,
                            "timestamp": datetime.now().isoformat(),
                            "status": "PROD_READY"
                        }
                        # Feature 5: Lazy generation check
                        if len(agent.get("system_prompt", "")) < 300:
                            raise ValueError(f"SOP for {agent.get('role_name')} is too short.")

                    duration = round(time.time() - start_time, 2)
                    logger.info(f"✅ {dept_name} build successful ({duration}s).")
                    return agents

                logger.warning(f"Incomplete JSON received for {dept_name}. Retrying...")
                time.sleep(15 * (attempt + 1))  # Jittered backoff
            except Exception as e:
                logger.error(f"Generation error in {dept_name}: {str(e)}")
                time.sleep(20)

        return []


def main():
    """Main entry point for building the 70-agent registry."""
    BuildEngineUtils.validate_environment()
    architect = WorkforceArchitect()

    # Feature 1 & 6: Checkpointing and Backups
    master_registry: List[Dict[str, Any]] = []
    if os.path.exists(REGISTRY_PATH):
        # Backup before modification
        backup_name = f"registry/backups/agents_bkp_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(REGISTRY_PATH, 'r', encoding='utf-8') as f:
            try:
                master_registry = json.load(f)
                with open(backup_name, 'w', encoding='utf-8') as bkp_f:
                    json.dump(master_registry, bkp_f)
                logger.info(f"Registry backed up to {backup_name}")
            except Exception:
                logger.warning("Existing registry corrupted. Starting fresh.")

    # Identify departments already built
    completed_depts = {a.get('department') for a in master_registry}

    total_start = time.time()
    for dept, roles in DEPARTMENTS.items():
        if dept in completed_depts:
            logger.info(f"Skipping {dept} (Already built in registry).")
            continue

        new_agents = architect.generate_department(dept, roles)

        if new_agents:
            master_registry.extend(new_agents)

            # Feature 9: Atomic Thread-Safe Save
            temp_file = f"{REGISTRY_PATH}.tmp"
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(master_registry, f, indent=4)
            os.replace(temp_file, REGISTRY_PATH)

            logger.info(f"Progress: {len(master_registry)}/70 agents hired.")
            # Feature 12: Adaptive Cooldown to protect Free Tier
            time.sleep(12)
        else:
            logger.critical(f"FATAL: Failed to build {dept} after retries. Manual intervention required.")
            break

    total_time = round(time.time() - total_start, 2)
    logger.info(f"🏁 Build sequence finished in {total_time}s. Registry: {REGISTRY_PATH}")


if __name__ == "__main__":
    main()