"""
Deployment Switcher for CloudSync Online Workspace Portal (Simulated Local Docker/Cloud Release)
Switches the active version served at the EXACT SAME URL: http://localhost:8080/portal

Usage:
  python demo_portal/deploy.py v1      # Deploy Release v1.0 (Buggy Initial Build)
  python demo_portal/deploy.py v2      # Redeploy Release v2.0 (Fixes + Post-Release Test Suite)
  python demo_portal/deploy.py reset   # Reset demo session bug store & deploy v1.0
  python demo_portal/deploy.py status  # Show current active deployment version
"""

import os
import sys
import json
import datetime

PORTAL_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(PORTAL_DIR, "deployment_state.json")
BUGS_FILE = os.path.join(PORTAL_DIR, "portal_bugs_store.json")


def get_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"version": "v1", "deployed_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}


def set_version(version: str):
    version = version.lower().strip()
    if version not in ("v1", "v2"):
        raise ValueError("Version must be 'v1' or 'v2'")
    state = {
        "version": version,
        "deployed_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "target_url": "http://localhost:8080/portal"
    }
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    return state


def reset_session():
    with open(BUGS_FILE, "w", encoding="utf-8") as f:
        json.dump([], f, indent=2)
    return set_version("v1")


def main():
    if len(sys.argv) < 2:
        print("Usage: python demo_portal/deploy.py [v1 | v2 | reset | status]")
        sys.exit(1)

    cmd = sys.argv[1].lower().strip()
    if cmd in ("v1", "v2"):
        state = set_version(cmd)
        print("=" * 72)
        print(f"  DEPLOYMENT COMPLETE -> Active Release: {state['version'].upper()}")
        print(f"  Target URL (Same URL) : {state['target_url']}")
        print(f"  Timestamp             : {state['deployed_at']}")
        print("  Refresh http://localhost:8080/portal in your browser to see the update!")
        print("=" * 72)
    elif cmd == "reset":
        state = reset_session()
        print("=" * 72)
        print("  DEMO SESSION RESET COMPLETE")
        print(f"  Cleared live portal bug store & deployed {state['version'].upper()} at {state['target_url']}")
        print("=" * 72)
    elif cmd == "status":
        state = get_state()
        bugs_count = 0
        if os.path.exists(BUGS_FILE):
            try:
                with open(BUGS_FILE, "r", encoding="utf-8") as f:
                    bugs_count = len(json.load(f))
            except Exception:
                pass
        print(f"Active Deployment : {state['version'].upper()} (Deployed: {state.get('deployed_at', 'N/A')})")
        print(f"Target URL        : http://localhost:8080/portal")
        print(f"Session Bugs      : {bugs_count} portal tickets recorded")
    else:
        print(f"Unknown command '{cmd}'. Use: v1, v2, reset, or status")
        sys.exit(1)


if __name__ == "__main__":
    main()
