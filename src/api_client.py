import os, time, random, requests
from typing import Dict, Any, Optional

class ApiClient:
    def __init__(self, url: Optional[str] = None, key: Optional[str] = None):
        # Lee API_KEY o OPENAI_API_KEY
        self.url = url or os.getenv("API_URL", "https://api.openai.com/v1/responses")
        self.key = key or os.getenv("API_KEY") or os.getenv("OPENAI_API_KEY") or ""

    def _headers(self) -> Dict[str, str]:
        return {"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"}

    def _fallback_to_chat(self, payload: Dict[str, Any], timeout: int) -> Dict[str, Any]:
        chat_url = "https://api.openai.com/v1/chat/completions"
        model = payload.get("model", os.getenv("MODEL", "gpt-4o-mini"))
        messages = [{"role": "user", "content": payload.get("input") or payload.get("prompt") or ""}]
        r2 = requests.post(chat_url, headers=self._headers(), json={"model": model, "messages": messages}, timeout=timeout)
        r2.raise_for_status()
        return r2.json()

    def post(self, payload: Dict[str, Any], retries: int = 4, timeout: int = 30) -> Dict[str, Any]:
        if not self.key:
            raise RuntimeError("No se encontró API_KEY ni OPENAI_API_KEY. Configura tu .env.")
        headers = self._headers()
        for attempt in range(retries):
            try:
                r = requests.post(self.url, headers=headers, json=payload, timeout=timeout)
                # Si 429, esperar con backoff
                if r.status_code == 429:
                    time.sleep((2 ** attempt) + random.uniform(0, 0.25)); continue
                # Fallback si 401/404 (algunas cuentas no tienen habilitado /responses)
                if r.status_code in (401, 404):
                    return self._fallback_to_chat(payload, timeout)
                r.raise_for_status()
                return r.json()
            except requests.RequestException as e:
                if attempt == retries - 1:
                    # Último intento: si la URL era /responses, intenta fallback
                    if "responses" in (self.url or ""):
                        try:
                            return self._fallback_to_chat(payload, timeout)
                        except Exception:
                            pass
                    raise e
                time.sleep((2 ** attempt) + random.uniform(0, 0.25))
        return {}
