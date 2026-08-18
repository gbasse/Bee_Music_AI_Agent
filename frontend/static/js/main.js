// Récupération des éléments de la page
const chatBox = document.getElementById('chat-box');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const micBtn = document.getElementById('mic-btn'); // Pour plus tard !
const beeAvatar = document.getElementById('bee-avatar');
const beeVideo = document.getElementById('bee-video');
const appContainer = document.querySelector('.app-container');



// Fonction pour ajouter un message dans la fenêtre de chat
function ajouterMessage(texte, expediteur) {
    const div = document.createElement('div');
    // On applique la bonne classe CSS selon si c'est toi ou Bee
    div.classList.add('message');
    div.classList.add(expediteur === 'user' ? 'user-message' : 'bee-message');
    div.textContent = texte;
    
    chatBox.appendChild(div);
    
    // Faire défiler le chat vers le bas automatiquement
    chatBox.scrollTop = chatBox.scrollHeight;
}

// Fonction principale pour envoyer le message au serveur
async function envoyerMessage() {
    const message = userInput.value.trim();
    if (!message) return; // Ne rien faire si le champ est vide

    // 1. Afficher ton message et vider le champ
    ajouterMessage(message, 'user');
    userInput.value = '';

    // 2. Afficher un message d'attente (optionnel mais sympa)
    const chargementId = "chargement-" + Date.now();
    const divChargement = document.createElement('div');
    divChargement.id = chargementId;
    divChargement.classList.add('message', 'bee-message');
    divChargement.textContent = "Bee réfléchit...";
    chatBox.appendChild(divChargement);
    chatBox.scrollTop = chatBox.scrollHeight;

    try {
        // 3. Envoyer la requête à ton API Flask
        const reponse = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message: message })
        });

        const data = await reponse.json();
        
        // 4. Retirer le message d'attente
        document.getElementById(chargementId).remove();

        // 5. Afficher la vraie réponse de Bee
        if (data.reponse_bee) {
            ajouterMessage(data.reponse_bee, 'bee');
            
          // --- JOUER LA VOIX ET TRANSFORMER L'INTERFACE ---
        if (data.audio) {
            const audio = new Audio("data:audio/mp3;base64," + data.audio);

            // Bee commence à parler : Animation lumière + Écran partagé
            beeAvatar.classList.add('speaking');
            appContainer.classList.add('split-layout');

            // Bee a fini de parler : Retour à la normale
            audio.onended = function() {
                beeAvatar.classList.remove('speaking');
                appContainer.classList.remove('split-layout');
            };

            audio.play();
            }
            
        }else {
            ajouterMessage("Oups, je n'ai pas compris la réponse du serveur.", 'bee');
        }

    } catch (erreur) {
        document.getElementById(chargementId).remove();
        ajouterMessage("Erreur de connexion au serveur. Bee est hors ligne !", 'bee');
        console.error("Erreur:", erreur);
    }
}

// --- ÉCOUTEURS D'ÉVÉNEMENTS ---

// Quand on clique sur le bouton "Envoyer"
sendBtn.addEventListener('click', envoyerMessage);

// Quand on appuie sur la touche "Entrée" du clavier
userInput.addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        envoyerMessage();
    }
});


// --- RECONNAISSANCE VOCALE (Les oreilles de Bee) ---

// On récupère la zone d'animation qu'on avait préparée dans le HTML
const visualizer = document.getElementById('voice-visualizer');

// Vérification de la compatibilité du navigateur
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

if (SpeechRecognition) {
    const recognition = new SpeechRecognition();
    recognition.lang = 'fr-FR'; // Bee t'écoutera en français
    recognition.interimResults = false; // On attend que tu finisses ta phrase
    recognition.maxAlternatives = 1;

    // 1. Quand on clique sur le bouton Micro
    micBtn.addEventListener('click', () => {
        try {
            recognition.start();
        } catch (e) {
            console.log("Le micro est déjà actif.");
        }
    });

    // 2. Quand le micro commence à écouter
    recognition.onstart = function() {
        // Changement visuel pour indiquer que ça enregistre
        micBtn.style.backgroundColor = '#ff4757'; // Le bouton devient rouge vif
        micBtn.style.color = 'white';
        userInput.placeholder = "Je t'écoute...";
        visualizer.classList.remove('hidden'); // Affiche le texte "Écoute en cours... 🎵" en haut
        beeAvatar.classList.add('listening');
    };

    // 3. Quand tu as fini de parler et qu'il a compris
    recognition.onresult = function(event) {
        const transcript = event.results[0][0].transcript;
        // On place le texte reconnu dans la barre de saisie
        userInput.value = transcript; 
        
        // On déclenche automatiquement l'envoi au serveur Flask !
        envoyerMessage(); 
    };

    // 4. Quand l'écoute s'arrête (après avoir parlé ou par silence)
    recognition.onend = function() {
        // On remet le design par défaut
        micBtn.style.backgroundColor = 'var(--light-pink)';
        micBtn.style.color = '';
        userInput.placeholder = "Écris ton message ici...";
        visualizer.classList.add('hidden'); // Cache l'animation
        beeAvatar.classList.remove('listening');
    };

    // 5. S'il y a un problème (ex: micro non autorisé)
    recognition.onerror = function(event) {
        console.error("Erreur de reconnaissance vocale : ", event.error);
        userInput.placeholder = "Oups, erreur micro. Réessaie !";
    };

} else {
    // Si tu utilises un navigateur qui ne supporte pas la Web Speech API
    micBtn.addEventListener('click', () => {
        alert("Désolé, la reconnaissance vocale n'est pas supportée par ton navigateur. Essaie sur Chrome ou Edge !");
    });
}