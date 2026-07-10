import os
import time
import requests
from dotenv import load_dotenv

# Load workspace root .env file
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

def call_gemini(
    prompt: str, 
    system_instruction: str = None, 
    max_retries: int = 3, 
    backoff_factor: float = 2.0, 
    timeout: float = 60.0,   # Increased from 10s → 60s; Gemini can be slow
    response_mime_type: str = "text/plain"
) -> str:
    """
    Reusable Gemini API client.
    Sends prompt (and optional system instruction) to Google Gemini API REST endpoint.
    Includes exponential backoff retry logic and timeout handling.
    """
    # Fetch key dynamically in case it gets set/updated at runtime
    api_key = os.getenv("GEMINI_API_KEY") or GEMINI_API_KEY
    if not api_key or api_key.strip() == "your_gemini_api_key_here":
        raise ValueError("GEMINI_API_KEY is not set in environment variables.")
        
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={api_key}"
    
    # Format payload according to Gemini REST API specification
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]
    }
    
    if system_instruction:
        payload["systemInstruction"] = {
            "parts": [
                {"text": system_instruction}
            ]
        }
        
    # Configure generation parameters to suppress hallucinations
    payload["generationConfig"] = {
        "temperature": 0.2,  # Low temperature for deterministic, auditor-appropriate summaries
        "maxOutputTokens": 1024
    }
    
    if response_mime_type:
        payload["generationConfig"]["responseMimeType"] = response_mime_type

    
    headers = {
        "Content-Type": "application/json"
    }
    
    last_error = None
    for attempt in range(max_retries):
        try:
            print(f"[Gemini] Attempt {attempt+1}/{max_retries} — calling API (timeout={timeout}s)...")
            # We set timeout parameter on the post request to handle hanging connections
            response = requests.post(url, json=payload, headers=headers, timeout=timeout)
            
            # Check for HTTP errors
            if response.status_code != 200:
                raise requests.HTTPError(
                    f"Gemini API returned status {response.status_code}: {response.text}"
                )
                
            res_json = response.json()
            candidates = res_json.get("candidates", [])
            if not candidates:
                raise ValueError("No candidates returned from Gemini API.")
                
            parts = candidates[0].get("content", {}).get("parts", [])
            if not parts:
                raise ValueError("No parts returned in candidate content.")
                
            text = parts[0].get("text", "")
            print(f"[Gemini] Success on attempt {attempt+1}.")
            return text.strip()
            
        except (requests.RequestException, ValueError, KeyError) as e:
            last_error = e
            print(f"[Gemini] Call failed on attempt {attempt+1}/{max_retries}: {e}")
            if attempt < max_retries - 1:
                sleep_time = backoff_factor ** attempt
                print(f"[Gemini] Retrying in {sleep_time:.1f}s...")
                time.sleep(sleep_time)
                
    raise RuntimeError(
        f"Gemini API unavailable after {max_retries} attempts. Last error: {last_error}"
    )
