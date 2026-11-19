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
