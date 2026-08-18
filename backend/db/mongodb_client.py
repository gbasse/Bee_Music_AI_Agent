import os
from pymongo import MongoClient
from datetime import datetime
from dotenv import load_dotenv

# --- NOUVEL IMPORT : Le générateur d'embedding ---
from ai.rag_memory import generer_embedding

load_dotenv()

# Connexion à MongoDB Atlas
MONGO_URI = os.getenv("MONGODB_URI")
client = MongoClient(MONGO_URI)
db = client["bee_database"]
collection = db["user_history"]

def sauvegarder_echange(message_utilisateur, reponse_bee, categorie_musicale="general"):
    """
    Sauvegarde la conversation ET sa signature vectorielle dans MongoDB.
    """
    # 1. On fusionne la question et la réponse pour avoir le contexte complet
    texte_a_vectoriser = f"Question : {message_utilisateur} | Réponse : {reponse_bee}"
    
    # 2. On fait appel à Gemini pour transformer ce texte en vecteur (liste de nombres)
    vecteur = generer_embedding(texte_a_vectoriser)
    
    # 3. On prépare le document final
    document = {
        "user_message": message_utilisateur,
        "bee_response": reponse_bee,
        "category": categorie_musicale,
        "timestamp": datetime.utcnow(),
        "embedding": vecteur  # NOUVEAU : La coordonnée mathématique est enregistrée !
    }
    
    # 4. On l'insère dans la base de données
    try:
        resultat = collection.insert_one(document)
        return resultat.inserted_id
    except Exception as e:
        print(f"⚠️ Erreur lors de la sauvegarde MongoDB : {e}")
        return None

def recuperer_historique(limite=5):
    """
    Récupère les échanges les plus récents (Mémoire à court terme).
    """
    try:
        # On exclut le champ "embedding" du retour pour ne pas surcharger la mémoire classique
        curseur = collection.find({}, {"embedding": 0}).sort("timestamp", -1).limit(limite)
        return list(curseur)
    except Exception as e:
        print(f"⚠️ Erreur lors de la récupération MongoDB : {e}")
        return []

def recuperer_historique_complet():
    """
    NOUVEAU : Récupère toute la base (avec les vecteurs) pour la recherche sémantique (RAG).
    """
    try:
        return list(collection.find({}))
    except Exception as e:
        print(f"⚠️ Erreur lors de la récupération complète MongoDB : {e}")
        return []