import os
import json
import urllib.request
import urllib.error
from dotenv import load_dotenv

# Load credentials from .env
load_dotenv()

def mask_key(key: str) -> str:
    if not key:
        return "Not Configured"
    if len(key) <= 8:
        return "***"
    return f"{key[:4]}...{key[-4:]}"

def test_sdk():
    print("\n--- 1. Testing Gemini SDK Implementation ---")
    try:
        from google import genai
        api_key = os.getenv("GEMINI_API_KEY")
        print(f"Loaded GEMINI_API_KEY: {mask_key(api_key)}")
        print(f"Key Prefix: {api_key[:3] if api_key else 'None'}")
        print(f"Key Length: {len(api_key) if api_key else 0}")
        
        if not api_key:
            print("SKIPPED: No key present.")
            return

        print("Initializing genai.Client...")
        client = genai.Client(api_key=api_key)
        
        model_name = "gemini-2.5-flash"
        print(f"Requesting generate_content using model: {model_name}")
        response = client.models.generate_content(
            model=model_name,
            contents="ping"
        )
        print("SDK Response Successful:")
        print(response.text)
    except Exception as e:
        print(f"SDK Test Failed: {type(e).__name__} - {e}")


def test_raw_api(model_name: str):
    print(f"\n--- 2. Testing Raw API Endpoint (Model: {model_name}) ---")
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("SKIPPED: No key present.")
        return

    # Endpoint URL (Safely mask key for display)
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
    display_url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={mask_key(api_key)}"
    
    headers = {
        "Content-Type": "application/json"
    }
    
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": "ping"}
                ]
            }
        ]
    }
    
    data = json.dumps(payload).encode("utf-8")
    
    print(f"Request URL: {display_url}")
    print(f"Request Headers: {headers}")
    print(f"Request Payload: {json.dumps(payload)}")
    
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req) as response:
            status = response.status
            headers = dict(response.info())
            body = response.read().decode("utf-8")
            print(f"Response Status: {status}")
            print(f"Response Headers: {headers}")
            print(f"Response Body: {body}")
    except urllib.error.HTTPError as e:
        print(f"Response Status: {e.code}")
        print(f"Response Headers: {dict(e.headers)}")
        try:
            body = e.read().decode("utf-8")
            print(f"Response Body: {body}")
        except Exception:
            print("Could not read response body.")
    except Exception as e:
        print(f"Request failed to connect: {e}")


def main():
    print("==================================================")
    print("            GEMINI CONNECTIVITY DIAGNOSIS         ")
    print("==================================================")
    
    # 1. SDK Check
    test_sdk()
    
    # 2. Raw endpoint checks
    test_raw_api("gemini-2.5-flash")
    test_raw_api("gemini-1.5-flash")
    test_raw_api("gemini-1.5-pro")
    
    # 3. Key type verification & Recommendations
    api_key = os.getenv("GEMINI_API_KEY", "")
    print("\n--- 3. Key & Platform Diagnosis ---")
    if api_key.startswith("AIzaSy"):
        print("Key Type: Legacy Google AI Studio (AIzaSy format)")
    elif api_key.startswith("AQ."):
        print("Key Type: New Google Developer / Cloud Key (AQ. format)")
    else:
        print("Key Type: Unknown Format")
        
    print("\nSuggestions for 403 PERMISSION_DENIED / Project Denied Access:")
    print("1. Confirm if the Google Cloud Project hosting the API key is active. (Check Google Cloud Console).")
    print("2. Verify if the 'Generative Language API' (for AI Studio) is enabled in that Google Cloud Project.")
    print("3. If this key is generated under a Google Workspace account, verify if your administrator has restricted AI Studio/Gemini developer access.")
    print("4. Try creating a brand-new API key from a personal Google Account at https://aistudio.google.com/ to test connection isolated from organization policies.")
    print("5. Double-check that your IP address/region is on the supported country list for Google Gemini API (https://ai.google.dev/gemini-api/docs/available-regions).")

if __name__ == "__main__":
    main()
