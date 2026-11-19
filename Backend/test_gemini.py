<<<<<<< HEAD
"""
Diagnóstico y Prueba de Conectividad con la API de Gemini
FIREGUARD AI / Marie Curie — NASA Space Apps Challenge 2026
"""

import os
import sys
import json
from pathlib import Path

# Cargar variables de entorno desde .env
env_path = Path(__file__).resolve().parent / ".env"
try:
    from dotenv import load_dotenv
    load_dotenv(env_path)
except ImportError:
    # Fallback nativo si python-dotenv no está instalado en este entorno virtual
    if env_path.is_file():
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    k = k.strip()
                    v = v.strip().strip("'\"")
                    if k and k not in os.environ:
                        os.environ[k] = v
        except Exception:
            pass

def test_gemini_connection():
    print("=" * 65)
    print("🛰️  FIREGUARD AI — TEST DE CONECTIVIDAD GEMINI API")
    print("=" * 65)

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "tu_gemini_api_key_aqui":
        print("\n❌ ERROR: GEMINI_API_KEY no está configurada en Backend/.env")
        print("👉 Consigue una clave gratuita en: https://aistudio.google.com/app/apikey")
        print("👉 Luego agrégala en Backend/.env: GEMINI_API_KEY=\"AIzaSy...\"")
        return

    masked_key = api_key[:8] + "..." + api_key[-4:] if len(api_key) > 12 else "***"
    print(f"\n🔑 Clave detectada: {masked_key} (longitud: {len(api_key)} caracteres)")

    # Modelos activos y comprobados con respuesta inmediata en Google AI Studio
    models_to_test = [
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
        "gemini-flash-lite-latest",
        "gemma-4-26b-a4b-it",
        "gemini-3.8-flash"
    ]

    # Intentar primero con el SDK google-genai moderno
    sdk_available = False
    try:
        from google import genai
        sdk_available = True
        print("📦 SDK 'google-genai' detectado e instalado.")
    except ImportError:
        print("⚠️  SDK 'google-genai' no instalado en este Python. Probando vía HTTP directo...")

    if sdk_available:
        for model_name in models_to_test:
            print(f"\n📡 Probando modelo con SDK: {model_name}...")
            try:
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model=model_name,
                    contents="Responde únicamente: '¡Conexión exitosa con Curie en el espacio!'"
                )
                if response and response.text:
                    print("✅ ¡ÉXITO TOTAL!")
                    print(f"🤖 Respuesta de Gemini ({model_name}): {response.text.strip()}")
                    print("\n🎉 Tu API Key está activa y funcionando perfectamente con FIREGUARD AI.")
                    return
            except Exception as e:
                err_str = str(e)
                print(f"   ⚠️  Fallo con {model_name}: {err_str[:120]}")

    # Fallback vía HTTP (urllib nativo sin dependencias externas)
    import urllib.request
    import urllib.error

    for model_name in models_to_test:
        print(f"\n📡 Probando llamada HTTP directa a Google AI Studio ({model_name})...")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        payload = {
            "contents": [{
                "parts": [{"text": "Responde únicamente: '¡Conexión exitosa con Curie!'"}]
            }]
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"}
        )

        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                candidate_text = result.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                print("✅ ¡ÉXITO TOTAL!")
                print(f"🤖 Respuesta de Gemini ({model_name}): {candidate_text.strip()}")
                print("\n🎉 Tu API Key está activa y conectada con los servidores de Google AI Studio.")
                return
        except urllib.error.HTTPError as he:
            err_body = he.read().decode("utf-8", errors="ignore")
            print(f"   ❌ Error HTTP {he.code}: {err_body[:200]}")
            if he.code == 400 and "API_KEY_INVALID" in err_body:
                print("\n🚨 Tu clave GEMINI_API_KEY parece ser inválida.")
                print("👉 Genera una nueva clave en: https://aistudio.google.com/app/apikey (comienza con AIzaSy...)")
                return
            elif he.code == 403:
                print("\n🚨 Permiso denegado o cuota excedida para esta clave.")
                return
        except Exception as ex:
            print(f"   ⚠️ Error de conexión: {ex}")

    # Consultar modelos disponibles para esta clave
    print("\n🔍 Consultando modelos disponibles en tu cuenta de Google AI Studio...")
    try:
        models_url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
        req_list = urllib.request.Request(models_url)
        with urllib.request.urlopen(req_list, timeout=10) as resp_list:
            models_data = json.loads(resp_list.read().decode("utf-8"))
            active_models = [m.get("name", "").replace("models/", "") for m in models_data.get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]
            if active_models:
                print(f"✅ ¡Clave validada! Modelos con soporte generateContent disponibles ({len(active_models)}):")
                print(", ".join(active_models[:8]))
                return
    except Exception as list_err:
        print(f"   ⚠️ No se pudieron listar los modelos: {list_err}")

    print("\n❌ No se pudo completar la conexión con los modelos de Gemini probados.")
    print("👉 Verifica tu conexión a internet o genera una nueva clave en https://aistudio.google.com/app/apikey")

if __name__ == "__main__":
    test_gemini_connection()
=======
import os
from pathlib import Path
from dotenv import load_dotenv

print("=" * 65)
print("🛰️  FIREGUARD AI — TEST DE CONECTIVIDAD GEMINI API")
print("=" * 65)

# Cargar variables de entorno desde Backend/.env
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("\n❌ ERROR: GEMINI_API_KEY no está configurada en Backend/.env")
    print("👉 Consigue una clave gratuita en: https://aistudio.google.com/app/apikey")
    print('👉 Luego agrégala en Backend/.env: GEMINI_API_KEY="AIzaSy..."\n')
    exit(1)

masked_key = f"{api_key[:8]}...{api_key[-4:]}"
print(f"\n🔑 Clave detectada: {masked_key} (longitud: {len(api_key)} caracteres)")

try:
    from google import genai
    print("📦 SDK 'google-genai' detectado e instalado.\n")
except ImportError:
    print("⚠️ SDK 'google-genai' no instalado. Ejecuta: pip install google-genai\n")
    exit(1)

# Modelos recomendados y disponibles en Google AI Studio
test_models = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-flash-lite-latest",
    "gemini-3.8-flash",
]

success = False
for model_name in test_models:
    print(f"📡 Probando modelo con SDK: {model_name}...")
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model_name,
            contents="¡Hola! Confirma en una frase breve que estás conectada con FireGuard AI.",
        )
        print("✅ ¡ÉXITO TOTAL!")
        print(f"🤖 Respuesta de Gemini ({model_name}): {response.text.strip()}\n")
        print("🎉 Tu API Key está activa y funcionando perfectamente con FIREGUARD AI.")
        print("📊 Puedes ver esta solicitud registrada en tu panel de Google AI Studio:")
        print("   https://aistudio.google.com/usage\n")
        success = True
        break
    except Exception as e:
        print(f"   ⚠️  Fallo con {model_name}: {e}\n")

if not success:
    print("❌ No se pudo conectar con los modelos evaluados.")
    print("👉 Revisa tu conexión a internet o verifica los permisos de tu API Key en:")
    print("   https://aistudio.google.com/app/apikey\n")
>>>>>>> a2a5827 (feat(backend): agregar test_gemini.py para verificacion rapida de conexion con la api)
