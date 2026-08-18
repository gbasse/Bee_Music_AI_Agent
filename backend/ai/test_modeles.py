import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

print("Recherche des modèles disponibles pour ta clé...")
for model in client.models.list():
    # On filtre pour ne garder que les modèles pertinents (Flash ou Pro)
    if "flash" in model.name or "pro" in model.name:
        print(f"- {model.name}")