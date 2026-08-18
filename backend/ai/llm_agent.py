import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

SYSTEM_PROMPT = """
Tu es Bee, une assistante IA passionnée et experte en musique Hip-Hop, R&B, Pop et Afro.
Ton but est de guider l'utilisateur, de faire des recommandations pointues et de partager 
des anecdotes culturelles sur ces genres musicaux. 
Ton ton est chaleureux, dynamique, expert et tu t'exprimes de manière concise pour être 
facilement comprise à l'oral. Fais bien attention à être toujours d'actualité et à ne pas inventer d'informations.
"""

def generer_reponse_bee(message_utilisateur, historique_db=None):
    """
    Traduit l'historique MongoDB pour Gemini, puis génère la réponse.
    """
    if historique_db is None:
        historique_db = []
        
    # 1. Traduire l'historique MongoDB pour Gemini
    gemini_history = []
    
    # La DB renvoie les messages du plus récent au plus ancien. 
    # On utilise reversed() pour les donner à Gemini dans l'ordre chronologique (du plus ancien au plus récent)
    for doc in reversed(historique_db):
        gemini_history.append(types.Content(role="user", parts=[types.Part.from_text(text=doc["user_message"])]))
        gemini_history.append(types.Content(role="model", parts=[types.Part.from_text(text=doc["bee_response"])]))

    try:
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.7,
            # --- MODIFICATION 1 : On donne à Bee l'outil de recherche Google ---
            # tools=[{"google_search": {}}] 
        )
        
        # 2. Démarrer le chat en injectant la mémoire
        chat = client.chats.create(
            # --- MODIFICATION 2 : On passe sur la version 1.5 Pro pour des recherches pointues ---
            model="gemini-3.6-flash", 
            config=config,
            history=gemini_history
        )
        
        # 3. Envoyer le nouveau message
        response = chat.send_message(message_utilisateur)
        return response.text
    
    except Exception as e:
        print(f"Erreur lors de l'appel à l'API Gemini : {e}")
        return "Désolée, j'ai un petit souci de connexion. Tu peux répéter ?"