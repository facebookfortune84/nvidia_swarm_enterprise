import os
from swarms import Agent  # pyright: ignore[reportMissingImports]

def test_provider(agent_name: str, model: str, provider: str):
    """Instantiate a simple agent and confirm provider + model routing."""
    print(f"\n--- Testing {agent_name} ---")
    try:
        agent = Agent(
            agent_name=agent_name,
            system_prompt="Provider routing test. Respond with exactly: PROVIDER_OK",
            model_name=model,
            provider=provider,
            max_loops=1,
            verbose=False
        )
        result = agent.run("Say only: PROVIDER_OK")
        print(f"Model: {model}")
        print(f"Provider: {provider}")
        print(f"Response: {result}")
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    # Ensure OpenAI fallback is impossible
    if "OPENAI_API_KEY" in os.environ:
        del os.environ["OPENAI_API_KEY"]

    print("\n=== PROVIDER ROUTING TEST ===")

    # Test Groq CEO logic-tier
    test_provider(
        agent_name="TEST_CEO",
        model="groq/llama-3.3-70b-versatile",
        provider="groq"
    )

    # Test Gemini specialist-tier (correct model)
    test_provider(
        agent_name="TEST_SPECIALIST",
        model="gemini/gemini-1.5-flash-latest",
        provider="google"
    )

    print("\nIf both agents respond with PROVIDER_OK, routing is correct.\n")