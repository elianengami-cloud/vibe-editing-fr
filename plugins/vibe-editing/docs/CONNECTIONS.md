# Clés et connexions

Chaque utilisatrice apporte **ses propres** comptes. Aucune clé n'est livrée dans ce kit, et
on ne partage jamais les siennes. L'agent raisonne et monte avec la session en cours :
**aucune clé Anthropic ou OpenAI**.

## Le montage

| Service / champ | Rôle dans la chaîne | Statut |
| --- | --- | --- |
| `ASSEMBLYAI_API_KEY` | Transcription principale en français : mots horodatés, locuteurs, hésitations | Obligatoire |
| `GEMINI_API_KEY` | Écoute l'audio source et signale les mots mal entendus | Recommandé |
| `GROQ_API_KEY` | Transcription d'audit, secours Whisper, anciens assistants scriptés | Facultatif |
| Agent actif | Lit les playbooks, choisit les coupes, style les sous-titres | Déjà là |

La langue envoyée à chaque service vient de `lib/_shared/lang.py` : français par défaut.

### AssemblyAI — à faire en premier

1. Ouvre le [tableau de bord AssemblyAI](https://www.assemblyai.com/dashboard) et connecte-toi.
2. **API Keys** → crée une clé pour ce travail, copie-la en privé.
3. L'agent lance `python3 plugins/vibe-editing/onboard.py set ASSEMBLYAI_API_KEY` ; tu saisis
   la valeur dans la fenêtre masquée. Puis `onboard.py verify ASSEMBLYAI_API_KEY`.

La vérification liste au plus une transcription et n'affiche aucun texte. Elle prouve l'accès
en lecture, pas le crédit disponible. Le premier vrai clip sert de test de traitement.

Chaque tâche payante acceptée est notée aussitôt dans un fichier privé `.job.json` à côté de la
transcription demandée. Si l'attente est interrompue, relance la même commande : elle reprend
le même identifiant. Ne supprime jamais ce reçu pour forcer un second envoi — tu paierais deux fois.

Le français est pris en charge nativement par les modèles récents d'AssemblyAI ; à défaut, le
service bascule sur son modèle multilingue. Le kit demande aussi les hésitations (« euh ») :
si ton compte ne les fournit pas en français, la coupe des hésitations s'appuie sur le
contrôle acoustique `disfluency_gate.py`, qui écoute l'audio au lieu de lire le texte.
[Obtenir sa clé](https://www.assemblyai.com/docs/faq/how-to-get-your-api-key).

### Gemini — l'écoute de contrôle

Ouvre [AI Studio](https://aistudio.google.com/apikey), connecte-toi, crée une clé. Enregistre
avec `onboard.py set GEMINI_API_KEY`, puis `onboard.py verify GEMINI_API_KEY`. La vérification
confirme l'authentification seulement : contrôle que le modèle d'écoute est bien disponible
sur ton compte avant de déclarer l'écoute prête. Un passage non écouté est noté indisponible,
jamais inventé. [Instructions officielles](https://ai.google.dev/gemini-api/docs/api-key).

### Les playbooks éditoriaux — livrés, lus par l'agent

Tout est dans le kit : `skills/edit/references/` (dont
[`francais.md`](../skills/edit/references/francais.md), prioritaire), `skills/edit/prompts/`
et `vault/CLIP_CUTTING_PLAYBOOK.md`. L'agent lit ces documents et la transcription, puis
décide lui-même.

**Rien n'est téléchargé depuis un serveur tiers.** Le kit d'origine embarquait un jeton vers
la base de son auteur pour y récupérer des consignes de montage « en direct ». Cette édition
l'a retiré : `config/editorial-brain.json` est vide et désactivé, et `editorial_brain.py`
refuse de s'exécuter. Raison : des consignes distantes peuvent changer sans que tu le saches.
Si tu veux un jour ta propre passerelle, renseigne ton adresse dans ce fichier, place ton
jeton dans `~/.config/vibe-editing/editorial-team.json` et passe `enabled` à `true`.

### Groq — audit et secours

[Console Groq](https://console.groq.com/keys) → **API Keys → Create API Key**. Enregistre avec
`onboard.py set GROQ_API_KEY`, vérifie avec `onboard.py verify GROQ_API_KEY`. AssemblyAI reste
principal même si les deux clés existent. Une transcription de secours ne vaut pas la
principale pour repérer qui parle et les hésitations.
[Démarrage officiel](https://console.groq.com/docs/quickstart).

## Livraison Frame.io + Monday

→ Skill [`monday`](../skills/monday/SKILL.md) et son
[pas-à-pas](../skills/monday/references/onboarding.md).

| Élément | Où le trouver |
| --- | --- |
| Jeton personnel Monday | Photo de profil → Developers → API token → Show → Copy |
| Client ID + Client Secret Adobe | Developer Console → Frame.io API → OAuth Web App |
| Jetons d'accès Frame | Connexion dans le navigateur ; l'assistant les enregistre et les renouvelle |
| Dossiers Frame et tableaux Monday de chaque marque | Tirés de tes liens ; ce sont des destinations, pas des secrets |

Les fichiers restent dans `~/.config/vibe-editing/delivery/`. L'installation ne fait que lire
ton identité et la structure : aucun envoi, aucune ligne de test créée.

## Fonctions supplémentaires (seulement si tu les choisis)

### Vidéos sur Google Drive

Connexion par navigateur via **rclone**, pas de clé à coller. Lance `rclone config`, crée
`gdrive`, choisis Google Drive en **lecture seule**, connecte-toi avec le compte qui voit ton
dossier. Vérifie par une lecture du dossier choisi ; n'utilise jamais `rclone config show`,
qui afficherait les jetons. [Guide officiel](https://rclone.org/drive/).

### Titres, brouillons et programmation YouTube

Il faut ton propre **fichier JSON d'application de bureau Google OAuth**, puis une connexion
dans le navigateur. Une simple clé YouTube ne permet pas de publier. Dans la
[console Google Cloud](https://console.cloud.google.com/) : crée un projet, active **YouTube
Data API v3**, configure l'écran de consentement (ajoute-toi comme utilisatrice de test), crée
un client OAuth **Desktop app** et télécharge son JSON dans `~/.config/vibe-editing/youtube/`.

Installe `google-api-python-client` et `google-auth-oauthlib` uniquement pour cette fonction.
Affiche la chaîne exacte avant toute publication. L'installation n'autorise ni programmation
ni mise en ligne. [Guide officiel](https://developers.google.com/youtube/data/quickstart/python).

### Programmation Buffer et hébergement public

**Jeton Buffer :** [Réglages Buffer → API](https://publish.buffer.com/settings/api) → crée une
clé personnelle. Enregistre `BUFFER_TOKEN`, lance `fill_queue.py discover`, confirme le bon
canal et enregistre `BUFFER_CHANNEL_ID`.

**Hébergement :** Buffer a besoin d'une adresse publique pour la vidéo. L'envoi livré parle à
Supabase Storage et attend **ton** `SUPABASE_URL`, `SUPABASE_KEY` et `SUPABASE_BUCKET`, avec
une clé `service_role` ancienne génération. Garde cette clé privilégiée sur ta machine,
utilise un espace dédié à la livraison : un média public est accessible à tous. Avec une clé
nouvelle génération, note l'envoi local en attente ; une adresse déjà publique passe par
`--video-url`. [Créer sa clé Buffer](https://support.buffer.com/en-us/articles/how-to-create-your-buffer-api-key-ShIgYVwM6j),
[types de clés Supabase](https://supabase.com/docs/guides/getting-started/api-keys).

Un essai à blanc est un aperçu de programmation, pas une autorisation de publier.

### Amélioration Topaz

`TOPAZ_API_KEY` ne sert **que pour un traitement Topaz demandé explicitement**. Elle n'est pas
nécessaire pour un montage normal, et l'enregistrer n'autorise aucun traitement. Ce kit
portable ne contient pas toute la route d'exécution Topaz : note-la en attente tant qu'elle
n'est pas installée et vérifiée. [Compte développeur Topaz](https://developer.topazlabs.com/).

## Stockage et état de préparation

`onboard.py set <CHAMP>` demande une saisie masquée, conserve les champs déjà remplis et écrit
`~/.config/vibe-editing/keys.env` en accès privé (mode 0600, dossier 0700). Le kit le charge
tout seul ; une variable d'environnement explicite garde la priorité.

Aucun secret dans la conversation, dans un fichier suivi par Git ou dans une configuration
MCP. `onboard.py run -- <assistant> …` transmet les valeurs à un sous-programme sans les
mettre en argument ; ne t'en sers jamais pour afficher un environnement.

`onboard.py status` indique la **présence** des clés et la langue active. `verify` fait une
requête en lecture seule et n'affiche aucune réponse. Les notes de progression ne sont pas
des preuves de test : note « en attente » plutôt que « vérifié » en cas de doute. Le
diagnostic `doctor.py` contrôle les outils locaux et la présence des clés ; il ne se connecte
à aucun compte.

Aucun composant livré n'utilise de clé **ElevenLabs**, **Deepgram** ou **Hugging Face** : ne
demande pas aux utilisatrices d'en créer. Le paquet Python `openai` sert ici de client
compatible Groq et n'implique aucune clé OpenAI.
