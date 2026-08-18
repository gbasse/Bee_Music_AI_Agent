import os
import math
from google import genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

def generer_embedding(texte):
    """
    Désactivé temporairement. Renvoie toujours None.
    """
    return None


def calculer_similarite(vecteur1, vecteur2):
    """
    Calcule la similarité cosinus entre deux vecteurs.
    Plus le résultat est proche de 1, plus les textes ont le même sens.
    """
    if not vecteur1 or not vecteur2:
        return 0.0
    
    # Formule mathématique de la similarité cosinus
    dot_product = sum(a * b for a, b in zip(vecteur1, vecteur2))
    magnitude1 = math.sqrt(sum(a * a for a in vecteur1))
    magnitude2 = math.sqrt(sum(b * b for b in vecteur2))
    
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0
        
    return dot_product / (magnitude1 * magnitude2)

def trouver_contexte_pertinent(question, historique_complet, top_k=2):
    """
    Compare la question actuelle avec tout l'historique et renvoie les meilleurs échanges.
    """
    vecteur_question = generer_embedding(question)
    if not vecteur_question:
        return []

    scores = []
    for echange in historique_complet:
        # On vérifie si l'échange possède bien une signature vectorielle
        if "embedding" in echange and echange["embedding"]:
            score = calculer_similarite(vecteur_question, echange["embedding"])
            scores.append((score, echange))

    # On trie les résultats du meilleur score au pire
    scores.sort(key=lambda x: x[0], reverse=True)
    
    # On ne garde que les "top_k" meilleurs résultats
    meilleurs_echanges = [item[1] for item in scores[:top_k]]
    return meilleurs_echanges