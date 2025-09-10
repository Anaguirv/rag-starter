# test_openai.py
"""
Script de verificación rápida de OpenAI:
- Lee OPENAI_API_KEY o API_KEY desde .env
- Intenta /v1/responses; si 401/404, cae a /v1/chat/completions
- Muestra diagnóstico claro y un extracto de la respuesta
"""

import os, sys, json, requests
from dotenv import load_dotenv

def mask(key: str, show=6):
    if not key: return ""
    return key[:show] + "..." + key[-4:]

def try_responses_api(model: str, prompt: str, key: str):
    url = "https://api.openai.com/v1/responses"
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    payload = {"model": model, "input": prompt}
    r = requests.post(url, headers=headers, json=payload, timeout=30)
    return r

def try_chat_api(model: str, prompt: str, key: str):
    url = "https://api.openai.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    payload = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    r = requests.post(url, headers=headers, json=payload, timeout=30)
    return r

def main():
    load_dotenv()
    key = os.getenv("OPENAI_API_KEY") or os.getenv("API_KEY")
    model = os.getenv("MODEL", "gpt-4o-mini")
    prompt = "Di 'OK' si recibiste este mensaje."

    print("== Verificación de entorno ==")
    if not key:
        print("❌ No se encontró OPENAI_API_KEY ni API_KEY en .env")
        print("   -> Crea/edita .env con:\n      OPENAI_API_KEY=sk-xxxxxxxx\n")
        sys.exit(1)
    print(f"✔ Clave detectada: {mask(key)}")
    print(f"✔ Modelo: {model}\n")

    print("== Intento 1: /v1/responses ==")
    try:
        r = try_responses_api(model, prompt, key)
        print(f"HTTP {r.status_code}")
        if r.ok:
            data = r.json()
            out = data.get("output") if isinstance(data, dict) else None
            print("✔ Éxito en /responses")
            print("Extracto:", (out or str(data))[:200])
            sys.exit(0)
        else:
            print("Cuerpo de error:", r.text[:400])
            if r.status_code in (401, 404):
                print("→ Fallback a /v1/chat/completions\n")
            else:
                print("⚠ Se intentará fallback igualmente.\n")
    except requests.RequestException as e:
        print("Error de red en /responses:", repr(e))
        print("→ Fallback a /v1/chat/completions\n")

    print("== Intento 2: /v1/chat/completions ==")
    try:
        r2 = try_chat_api(model, prompt, key)
        print(f"HTTP {r2.status_code}")
        if r2.ok:
            data = r2.json()
            try:
                content = data["choices"][0]["message"]["content"]
            except Exception:
                content = str(data)
            print("✔ Éxito en /chat/completions")
            print("Extracto:", content[:200])
            sys.exit(0)
        else:
            print("❌ Error también en /chat/completions")
            print("Cuerpo de error:", r2.text[:400])
            print("\nSugerencias:")
            print("- Verifica que la clave sea válida y activa (sin espacios).")
            print("- Usa OPENAI_API_KEY en .env (recomendado).")
            print("- Reabre/activa el venv tras editar .env.")
            print("- Revisa si hay proxy/firewall corporativo bloqueando api.openai.com.")
            sys.exit(2)
    except requests.RequestException as e:
        print("❌ Error de red en /chat/completions:", repr(e))
        print("\nSugerencias:")
        print("- Conexión/Proxy/Firewall: prueba otra red o configura el proxy.")
        print("- Si estás detrás de proxy, exporta HTTP_PROXY/HTTPS_PROXY.")
        sys.exit(3)

if __name__ == "__main__":
    main()
