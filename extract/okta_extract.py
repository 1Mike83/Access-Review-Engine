import json
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "okta_users.json"

def read_env():
    env = {}
    for line in (ROOT / ".env").read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip()
    return env

def extract_users():
    env = read_env()
    org_url = env["OKTA_ORG_URL"].rstrip("/")
    token = env["OKTA_TOKEN"]

    headers = {
        "Authorization": f"SSWS {token}",
        "Accept": "application/json",
    }

    users = []
    url = f"{org_url}/api/v1/users?limit=200"
    while url:
        resp = requests.get(url, headers=headers)
        resp.raise_for_status()
        users.extend(resp.json())
        url = resp.links.get("next", {}).get("url")

    OUT.write_text(json.dumps(users, indent=2))
    print(f"Pulled {len(users)} users from Okta -> {OUT.name}")

if __name__ == "__main__":
    extract_users()