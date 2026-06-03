import urllib.request
import urllib.error
import json
import os
from dotenv import load_dotenv

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("Supabase_Service_Role_Key") or os.getenv("SUPABASE_SERVICE_ROLE_KEY")

endpoints = [
    "/pg/query",
    "/pg",
    "/pg-meta",
    "/pg-meta/query",
    "/query",
    "/sql",
    "/rest/v1/rpc/run_sql"
]

print(f"Supabase URL: {url}")
print(f"Key present: {bool(key)}")

for ep in endpoints:
    full_url = f"{url.rstrip('/')}{ep}"
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }
    
    # Try POST
    payload = {"query": "SELECT 1;"}
    data = json.dumps(payload).encode("utf-8")
    
    print(f"\nProbing POST: {full_url}")
    req = urllib.request.Request(full_url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req) as response:
            print(f"  Success! Status: {response.status}")
            print(f"  Body: {response.read().decode('utf-8')}")
    except urllib.error.HTTPError as e:
        print(f"  Failed: Status {e.code}")
        try:
            body = e.read().decode("utf-8")
            print(f"  Body: {body}")
        except Exception:
            pass
    except Exception as e:
        print(f"  Error: {e}")
