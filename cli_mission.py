import argparse
import requests
import json

def run_mission(objective: str, retries: int = 1):
    payload = {"objective": objective, "retries": retries}
    resp = requests.post("<http://localhost:8000/run_mission>", json=payload, timeout=600)
    resp.raise_for_status()
    data = resp.json()
    print(json.dumps(data, indent=2))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Trigger NVIDIA Enterprise Mission")
    parser.add_argument("objective", type=str, help="Mission objective")
    parser.add_argument("--retries", type=int, default=1, help="Number of retries")
    args = parser.parse_args()
    run_mission(args.objective, args.retries)