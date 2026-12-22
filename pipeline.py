import subprocess
import sys

STEPS = [
    ("Valuation Analyst Agent", [sys.executable, "agents/analyst_agent.py"]),
    ("QA Supervisor Agent",     [sys.executable, "agents/qa_supervisor.py"]),
    ("Content Agent",           [sys.executable, "agents/content_agent.py"]),
]

def main():
    for name, cmd in STEPS:
        print(f"\n=== Running {name} ===")
        res = subprocess.run(cmd)
        if res.returncode != 0:
            print(f"FAILED: {name} exited with code {res.returncode}")
            sys.exit(res.returncode)
    print("\nAll agents finished successfully.")

if __name__ == "__main__":
    main()
