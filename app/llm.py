import os
import requests

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")


def invoke(prompt: str, system: str = "") -> str:
    """Send a prompt to Ollama using /api/generate, return response text."""
    url = f"{OLLAMA_HOST}/api/generate"
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
    }
    if system:
        payload["system"] = system

    try:
        response = requests.post(url, json=payload, timeout=120)
        response.raise_for_status()
        data = response.json()
        return data.get("response", "").strip()
    except requests.exceptions.ConnectionError:
        raise ConnectionError(
            f"Cannot connect to Ollama at {OLLAMA_HOST}. "
            "Please ensure Ollama is running (`ollama serve`) and the model is pulled (`ollama pull mistral`)."
        )
    except requests.exceptions.Timeout:
        raise TimeoutError("Ollama request timed out. The model may be loading or the prompt is too long.")
    except requests.exceptions.HTTPError as e:
        raise RuntimeError(f"Ollama API error: {e.response.status_code} — {e.response.text}")


def chat(messages: list[dict]) -> str:
    """Chat-style completion. messages = [{'role': 'user'/'assistant'/'system', 'content': '...'}]"""
    url = f"{OLLAMA_HOST}/api/chat"
    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
    }

    try:
        response = requests.post(url, json=payload, timeout=120)
        response.raise_for_status()
        data = response.json()
        return data.get("message", {}).get("content", "").strip()
    except requests.exceptions.ConnectionError:
        raise ConnectionError(
            f"Cannot connect to Ollama at {OLLAMA_HOST}. "
            "Please ensure Ollama is running (`ollama serve`) and the model is pulled (`ollama pull mistral`)."
        )
    except requests.exceptions.Timeout:
        raise TimeoutError("Ollama request timed out. The model may be loading or the prompt is too long.")
    except requests.exceptions.HTTPError as e:
        raise RuntimeError(f"Ollama API error: {e.response.status_code} — {e.response.text}")


def check_connection() -> tuple[bool, str]:
    """Check if Ollama is reachable. Returns (ok, message)."""
    try:
        url = f"{OLLAMA_HOST}/api/tags"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            models = [m["name"] for m in response.json().get("models", [])]
            if models:
                return True, f"Connected — available models: {', '.join(models)}"
            return True, "Connected — no models found (run `ollama pull mistral`)"
        return False, f"Ollama returned status {response.status_code}"
    except Exception as e:
        return False, str(e)
