import os
import time
import requests
import base64
from dotenv import load_dotenv

load_dotenv()

def animer_avatar(texte):
    """Envoie le texte à D-ID pour animer l'image fixe et retourne un lien MP4."""
    api_key = os.getenv("D_ID_API_KEY")
    image_url = os.getenv("D_ID_IMAGE_URL")

    if not api_key or not image_url:
        print("⚠️ Clé API D-ID ou URL de l'image manquante dans le .env !")
        return None

    # D-ID exige une authentification "Basic" avec la clé encodée en Base64
    encoded_key = base64.b64encode(api_key.encode('utf-8')).decode('utf-8')
    
    url = "https://api.d-id.com/talks"
    headers = {
        "accept": "application/json",
        "content-type": "application/json",
        "authorization": f"Basic {encoded_key}"
    }
    
    payload = {
        "source_url": image_url,
        "script": {
            "type": "text",
            "input": texte,
            "provider": {
                "type": "microsoft",
                "voice_id": "fr-FR-DeniseNeural" # Voix féminine très claire
            }
        }
    }
    
    try:
        # 1. On commande la vidéo à D-ID
        reponse = requests.post(url, json=payload, headers=headers)
        if reponse.status_code != 201:
            print(f"⚠️ Erreur D-ID ({reponse.status_code}) : {reponse.text}")
            return None
            
        talk_id = reponse.json()["id"]
        
        # 2. On attend que les serveurs aient fini de la calculer
        print("🎬 Génération de la vidéo D-ID en cours...")
        for essai in range(45): 
            time.sleep(2)
            res_status = requests.get(f"{url}/{talk_id}", headers=headers)
            data = res_status.json()
            
            statut_actuel = data.get("status")
            print(f"⏳ Essai {essai+1}/45 - Statut D-ID : {statut_actuel}")
            
            if statut_actuel == "done":
                print("✅ Vidéo générée avec succès !")
                return data.get("result_url")
            elif statut_actuel in ["error", "rejected"]:
                print(f"⚠️ D-ID a rejeté la demande : {data}")
                return None
                
        print("⚠️ D-ID a mis trop de temps à répondre.")
        return None
        
    except Exception as e:
        print(f"⚠️ Erreur de script D-ID : {e}")
        return None