import os
import requests
import base64
from dotenv import load_dotenv

load_dotenv()

def generer_audio_base64(texte):
    """
    Envoie le texte à ElevenLabs et retourne l'audio encodé en Base64.
    """
    api_key = os.getenv("ELEVENLABS_API_KEY")
    voice_id = os.getenv("ELEVENLABS_VOICE_ID")
    
    if not api_key or not voice_id:
        print("⚠️ Clés ElevenLabs manquantes dans le .env !")
        return None

    # URL de l'API avec le modèle multilingue v2 (parfait pour le français et les termes musicaux anglais)
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": api_key
    }
    
    data = {
        "text": texte,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75
        }
    }
    
    try:
        response = requests.post(url, json=data, headers=headers)
        
        if response.status_code == 200:
            # On encode le fichier audio en texte (Base64) pour l'envoyer facilement au navigateur
            audio_base64 = base64.b64encode(response.content).decode('utf-8')
            return audio_base64
        else:
            print(f"⚠️ Erreur ElevenLabs : {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"⚠️ Erreur de connexion à ElevenLabs : {e}")
        return None