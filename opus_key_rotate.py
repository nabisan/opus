import os
import sys

import requests

BASE_URL = "https://opus.abhibots.com/dashboard/api/keys"
OPUS_SESSION = "XX2HSxyBimrp5O-DzhW2flWdm-9mLYw674Z0CKtgzEamsbSs"  # Your session cookie

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Mobile Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://opus.abhibots.com",
    "Referer": "https://opus.abhibots.com/dashboard",
}

CONDUCTOR_BASE_URL = "https://opus.abhibots.com"

session = requests.Session()
session.headers.update(HEADERS)
session.cookies.set("opus_session", OPUS_SESSION, domain="opus.abhibots.com")

ENV_FILE_PATH = os.path.expanduser("~/.env")


def update_env_file(api_key: str):
    """Write ANTHROPIC_API_KEY and ANTHROPIC_BASE_URL to ~/.env."""
    content = f"ANTHROPIC_API_KEY={api_key}\nANTHROPIC_BASE_URL={CONDUCTOR_BASE_URL}\n"
    with open(ENV_FILE_PATH, "w") as f:
        f.write(content)


def list_keys():
    r = session.get(BASE_URL)
    r.raise_for_status()
    keys = r.json()
    if isinstance(keys, list):
        return keys
    elif isinstance(keys, dict) and "keys" in keys:
        return keys["keys"]
    return []


def delete_key(key_id):
    r = session.delete(f"{BASE_URL}/{key_id}")
    r.raise_for_status()
    print(f"Deleted API key: {key_id}")


def create_key(name="AutoKey"):
    payload = {"name": name}
    r = session.post(BASE_URL, json=payload)
    r.raise_for_status()
    data = r.json()
    if "key" in data:
        print(f"Created new API key: {data['key']}")
    else:
        print("Key created (response):", data)
    return data


if __name__ == "__main__":
    print("\n[1] Fetching current API keys...")
    keys = list_keys()
    if not keys:
        print("No API keys found. Proceeding to create a new one.")
    else:
        key_id = keys[0].get("id") or keys[0].get("key_id")
        if not key_id:
            print("Couldn't extract key ID from list. Check the API response structure!")
        else:
            print(f"Deleting API key with id: {key_id}")
            delete_key(key_id)

    print("\n[2] Creating new API key...")
    new_key_info = create_key()

    api_key = new_key_info.get("key")
    if not api_key:
        print("\n[Error] No key in response. Exiting without updating env.")
        sys.exit(1)

    print("\n[3] Updating ~/.env...")
    update_env_file(api_key)
    masked = api_key[:8] + "..." if len(api_key) > 8 else api_key
    print(f"  ANTHROPIC_API_KEY : {masked}")
    print(f"  ANTHROPIC_BASE_URL: {CONDUCTOR_BASE_URL}")

    print(f"\n[Success] Rotated API key and saved to ~/.env!")
    print("Conductor will auto-reload the .env file.\n")
