import json
import os
from swarms import Agent  # pyright: ignore[reportMissingImports]
from tools.enterprise_tools import get_tools_for_agent

REGISTRY_PATH = "registry/agents.json"

def validate_agent(entry):
    """
    Instantiate an agent from the registry and print its expected vs actual
    provider and model_name routing.
    """
    role = entry.get("role_name", "UNKNOWN_ROLE")
    dept = entry.get("department", "UNKNOWN_DEPT")
    sop = entry.get("system_prompt", "")

    is_ceo = "CEO" in role.upper() or "CHIEF_EXECUTIVE_OFFICER" in role.upper()

    expected_provider = "groq" if is_ceo else "google"
    expected_model = (
        "groq/llama-3.3-70b-versatile" if is_ceo
        else "gemini/gemini-1.5-flash-latest"
    )

    agent = Agent(
        agent_name=role,
        system_prompt=sop,
        model_name=expected_model,
        provider=expected_provider,
        tools=get_tools_for_agent(dept),
        max_loops=1,
        verbose=False
    )

    print(f"\n--- {role} ({dept}) ---")
    print(f"Expected Provider: {expected_provider}")
    print(f"Expected Model:    {expected_model}")
    print(f"Agent.provider:    {agent.provider}")
    print(f"Agent.model_name:  {agent.model_name}")

    if agent.provider == expected_provider and agent.model_name == expected_model:
        print("STATUS: ✔ Provider routing correct")
    else:
        print("STATUS: ❌ Provider or model mismatch")

def main():
    """Validate provider/model routing for all agents in the registry."""
    if not os.path.exists(REGISTRY_PATH):
        print("Registry missing. Run builder first.")
        return

    # Remove OpenAI key to prevent fallback
    if "OPENAI_API_KEY" in os.environ:
        del os.environ["OPENAI_API_KEY"]

    with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
        agents = json.load(f)

    print("\n=== ENTERPRISE PROVIDER VALIDATION ===")
    for entry in agents:
        validate_agent(entry)

if __name__ == "__main__":
    main()