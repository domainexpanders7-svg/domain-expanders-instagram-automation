import urllib.request
import urllib.error
import json
import os
from dotenv import load_dotenv

load_dotenv()

key = os.getenv("Supabase_Service_Role_Key") or os.getenv("SUPABASE_SERVICE_ROLE_KEY")
ref = "kozyoenlpookqucqzwjh"

endpoints = [
    f"https://api.supabase.com/v1/pg-meta/{ref}/query",
    f"https://api.supabase.com/v1/projects/{ref}/database/query",
    f"https://api.supabase.com/v1/projects/{ref}/query",
    f"https://api.supabase.com/v1/pg-meta/{ref}/tables",
]

for url in endpoints:
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    payload = {"query": "SELECT 1;"}
    data = json.dumps(payload).encode("utf-8")
    
    print(f"\nProbing POST: {url}")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if "query" in url else "GET")
    try:
        with urllib.request.urlopen(req) as response:
            print(f"  Success! Status: {response.status}")
            print(f"  Body: {response.read().decode('utf-8')[:300]}")
    except urllib.error.HTTPError as e:
        print(f"  Failed: Status {e.code}")
        try:
            body = e.read().decode("utf-8")
            print(f"  Body: {body[:300]}")
        except Exception:
            pass
    except Exception as e:
        print(f"  Error: {e}")
