import json
import urllib.error
import urllib.request

from .config import (
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OLLAMA_TIMEOUT_SECONDS,
    OLLAMA_NUM_CTX,
    OLLAMA_NUM_PREDICT,
)


class OllamaClient:
    """Minimal synchronous client for Ollama's /api/chat JSON mode."""

    def __init__(self, timeout=None, model=None, base_url=None):
        self.timeout = timeout or OLLAMA_TIMEOUT_SECONDS
        self.model = model or OLLAMA_MODEL
        self.base_url = (base_url or OLLAMA_BASE_URL).rstrip("/")

    def chat_json(self, system_prompt: str, user_prompt: str) -> dict:
        payload = {
            "model": self.model,
            "stream": False,
            "format": "json",
            "keep_alive": "10m",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "options": {
                "temperature": 0.1,
                "num_ctx": OLLAMA_NUM_CTX,
                "num_predict": OLLAMA_NUM_PREDICT,
            },
        }
        request = urllib.request.Request(
            f"{self.base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            raise RuntimeError(f"Ollama HTTP {exc.code}: {detail}") from exc
        except (TimeoutError, urllib.error.URLError) as exc:
            reason = getattr(exc, "reason", exc)
            if isinstance(reason, TimeoutError) or isinstance(exc, TimeoutError):
                raise TimeoutError(
                    f"Ollama timed out after {self.timeout}s. Reduce OLLAMA_NUM_PREDICT "
                    "or use a smaller/quantized model."
                ) from exc
            raise RuntimeError(
                f"Cannot reach Ollama at {self.base_url}: {reason}. Start Ollama and retry."
            ) from exc
        except json.JSONDecodeError as exc:
            raise ValueError("Ollama returned an invalid HTTP JSON response.") from exc

        content = body.get("message", {}).get("content", "")
        if not isinstance(content, str) or not content.strip():
            raise ValueError(f"Ollama returned an empty response. Done: {body.get('done')}")
        try:
            result = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Ollama response was not valid JSON. First 500 characters: " + content[:500]
            ) from exc
        if not isinstance(result, dict):
            raise ValueError("Ollama JSON response must be an object.")
        return result
