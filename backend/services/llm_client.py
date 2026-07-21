"""
LLM Client for eArztbrief - Bayer Internal LLM API
Adapted from snippets/llm/bayer-llm-client.py
"""

import os
import httpx

# LLM Configuration from environment variables
LLM_CONFIG = {
    "endpoint": os.getenv("SECRET_1") or os.getenv("LLM_ENDPOINT"),
    "api_key": os.getenv("API_KEY") or os.getenv("LLM_API_KEY"),
    "model": os.getenv("SECRET_2") or os.getenv("LLM_MODEL") or "gpt-4",
    "temperature": float(os.getenv("LLM_TEMPERATURE", "0.1")),
    "max_tokens": int(os.getenv("LLM_MAX_TOKENS", "0")) or None,
}


async def call_llm(
    prompt: str,
    system_prompt: str = "Du bist ein hilfreicher Assistent.",
    model: str = None,
    temperature: float = None,
    max_tokens: int = None,
    skip_mock: bool = False,
) -> str:
    """
    Call the Bayer internal LLM API (OpenAI-compatible format).

    Args:
        prompt: The user message to send
        system_prompt: System prompt (default: helpful assistant in German)
        model: Model override
        temperature: Temperature override
        max_tokens: Max tokens override
        skip_mock: If True, throw instead of using mock

    Returns:
        LLM response text
    """
    endpoint = LLM_CONFIG["endpoint"]
    api_key = LLM_CONFIG["api_key"]

    # If not configured, fall back to mock (useful for local dev without credentials)
    if not endpoint or not api_key:
        if skip_mock:
            raise ValueError("LLM not configured - set SECRET_1 and API_KEY environment variables")
        print("[LLM] No endpoint/API key configured, using mock response")
        return f"[MOCK LLM Response] Dies ist eine simulierte Antwort. Konfigurieren Sie SECRET_1 und API_KEY für echte LLM-Funktionalität."

    selected_model = model or LLM_CONFIG["model"]

    # Auto-append /chat/completions
    full_endpoint = endpoint if endpoint.endswith("/chat/completions") else f"{endpoint}/chat/completions"

    body = {
        "model": selected_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        "temperature": temperature if temperature is not None else LLM_CONFIG["temperature"],
    }

    token_limit = max_tokens or LLM_CONFIG["max_tokens"]
    if token_limit:
        body["max_tokens"] = token_limit

    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            response = await client.post(
                full_endpoint,
                json=body,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]
        except Exception as e:
            print(f"[LLM] API call failed: {e}")
            raise ValueError(f"LLM API call failed: {str(e)}")


async def test_llm_connection() -> dict:
    """
    Test the LLM connection. Returns config status and response time.
    """
    import time

    if not LLM_CONFIG["endpoint"] or not LLM_CONFIG["api_key"]:
        return {
            "success": False,
            "message": "LLM not configured",
            "config": {
                "endpoint": bool(LLM_CONFIG["endpoint"]),
                "api_key": bool(LLM_CONFIG["api_key"]),
                "model": LLM_CONFIG["model"],
            },
        }

    start = time.time()
    try:
        await call_llm('Antworte mit genau einem Wort: "OK"', max_tokens=10, skip_mock=True)
        return {
            "success": True,
            "message": "LLM connection successful",
            "response_time": round((time.time() - start) * 1000),
            "model": LLM_CONFIG["model"],
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"LLM connection failed: {e}",
            "response_time": round((time.time() - start) * 1000),
            "model": LLM_CONFIG["model"],
        }
