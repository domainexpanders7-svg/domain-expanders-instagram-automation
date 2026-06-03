import urllib.request
import json
import os
from dotenv import load_dotenv

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("Supabase_Service_Role_Key") or os.getenv("SUPABASE_SERVICE_ROLE_KEY")

full_url = f"{url.rstrip('/')}/rest/v1/"
headers = {
    "apikey": key,
    "Authorization": f"Bearer {key}",
    "Accept": "application/json"
}

req = urllib.request.Request(full_url, headers=headers)
try:
    with urllib.request.urlopen(req) as response:
        schema = json.loads(response.read().decode("utf-8"))
        print("Successfully fetched OpenAPI schema!")
        print(f"Title: {schema.get('info', {}).get('title')}")
        
        # Print paths (which are tables/functions)
        paths = schema.get("paths", {})
        print("\n--- Available Paths/Endpoints ---")
        for path in sorted(paths.keys()):
            print(f"  {path}")
            
        definitions = schema.get("definitions", {})
        print("\n--- Definitions ---")
        for name in sorted(definitions.keys()):
            print(f"  {name}")
            
except Exception as e:
    print(f"Failed to fetch schema: {e}")
