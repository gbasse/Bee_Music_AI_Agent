import os
from flask import Flask, jsonify, request, render_template
from dotenv import load_dotenv

# Importation de nos propres modules
from ai.llm_agent import generer_reponse_bee
from db.mongodb_client import recuperer_historique, sauvegarder_echange, recuperer_historique_complet
from ai.text_to_speech import generer_audio_base64
from ai.rag_memory import trouver_contexte_pertinent

load_dotenv()

# --- CONFIGURATION FLASK ---
app = Flask(__name__, 
            template_folder='../frontend/templates',
            static_folder='../frontend/static')

@app.route('/', methods=['GET'])
def home():
    """Affiche l'interface web principale (index.html)."""
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """Route principale de conversation avec Bee."""
    data = request.json
    message = data.get("message", "")
    
    if not message:
        return jsonify({"erreur": "Aucun message reçu"}), 400

    # --- NOUVEAU : La Mémoire à Long Terme (RAG) ---
    # 1. On récupère toute la base de données
    historique_complet = recuperer_historique_complet()
    
    # 2. On cherche les 2 conversations passées les plus proches de la question actuelle
    archives_pertinentes = trouver_contexte_pertinent(message, historique_complet, top_k=2)
    
    # 3. On prépare un message secret pour Gemini (Prompt enrichi)
    message_enrichi = message
    if archives_pertinentes:
        souvenirs = "\n".join([f"- Souvenir : Tu m'avais répondu '{doc['bee_response']}'" for doc in archives_pertinentes])
        message_enrichi = f"Contexte de nos anciennes discussions sur le sujet :\n{souvenirs}\n\nEn tenant compte de ces souvenirs pour ne pas te répéter et montrer que tu as une bonne mémoire, réponds à ma nouvelle question : {message}"

    # ÉTAPE 1 : Récupérer les 5 derniers échanges (Mémoire à court terme pour la fluidité)
    historique_recent = recuperer_historique(limite=5)

    # ÉTAPE 2 : Générer la réponse de Bee (sans le RAG pour le moment)
    reponse_texte = generer_reponse_bee(message, historique_recent)
    
    # ÉTAPE 3 : Sauvegarder dans MongoDB
    sauvegarder_echange(message, reponse_texte, categorie_musicale="general")
    
    # ÉTAPE 4 : Générer la VOIX (au lieu de la vidéo)
    audio_base64 = generer_audio_base64(reponse_texte)

    # ÉTAPE 5 : Renvoyer la réponse et l'audio à l'interface
    return jsonify({
        "reponse_bee": reponse_texte,
        "audio": audio_base64
    })

# --- LANCEMENT DU SERVEUR ---
if __name__ == '__main__':
    print("🐝 Lancement du serveur Bee (Mémoire RAG activée)...")
    app.run(debug=True, port=5000)