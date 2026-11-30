# Commence ici — Vibe Editing, édition française

Ouvre ce dossier dans Claude Code et écris :

> **Installe Vibe Editing pour moi. Suis ONBOARDING.md, guide-moi pour obtenir mes clés,
> pose une question à la fois et garde ma progression pour qu'on puisse reprendre.**

L'agent s'occupe de l'installation et des réglages. Toi, tu te connectes à tes comptes et tu
saisis tes clés dans une fenêtre privée. Rien ne se lance tout seul : l'entretien démarre la
première fois que tu demandes une installation ou un clip.

## Ce qu'il te faut

Ton agent lit les playbooks de montage et prend les décisions éditoriales. **Aucune clé
Anthropic ou OpenAI n'est nécessaire.** Il reste les services qui traitent l'audio :

| Connexion | À quoi elle sert | Où l'obtenir |
| --- | --- | --- |
| **Clé AssemblyAI** — obligatoire | Transcription en français, minutage mot à mot, qui parle | [Tableau de bord AssemblyAI](https://www.assemblyai.com/dashboard) → API Keys |
| **Clé Gemini** — recommandée | Écoute l'audio et signale ce que la transcription a mal entendu | [Google AI Studio](https://aistudio.google.com/apikey) → Create API key |
| **Clé Groq** — facultative | Contrôles d'audit et transcription de secours | [Console Groq](https://console.groq.com/keys) → Create API Key |

Chaque service facture l'usage sur ton propre compte. Compte quelques centimes par vidéo pour
la transcription. Tes vidéos sont envoyées à ces services pour être transcrites : c'est normal,
mais à savoir si tu traites des enregistrements de clientes.

Pour livrer sur **Frame.io + Monday**, il faut en plus ton jeton Monday et une application
Adobe Frame.io. [Toutes les connexions, pas à pas](CONNECTIONS.md).

## Instructions pour l'agent — mène cet entretien

`<plugin>` désigne `plugins/vibe-editing` dans un dossier cloné, ou `${CLAUDE_PLUGIN_ROOT}`
dans une installation par marketplace. Remplace ce chemin dans les commandes ci-dessous. Ce
guide et CONNECTIONS.md vivent dans `<plugin>/docs/`.

**Parle français, tutoie, une question à la fois, zéro jargon.** L'utilisatrice n'a jamais
ouvert un terminal : tu lances les commandes toi-même et tu expliques en une phrase ce qui se
passe. Ne lui demande jamais de coller une clé dans la conversation.

**Avant le premier clip**, lance `python3 plugins/vibe-editing/onboard.py status`, lis la
progression enregistrée et reprends uniquement ce qui manque. Cette étape concerne
l'utilisation du produit, pas une simple question ni un travail sur le code.

### 1. La langue et les outils

Vérifie la langue : `python3 plugins/vibe-editing/onboard.py language`. Elle vaut `fr` par
défaut. Si l'utilisatrice tourne aussi en anglais, explique qu'on bascule projet par projet
(`VIBE_LANG=en`) sans rien réinstaller.

Demande : **« Pour quelles marques montes-tu, et fais-tu surtout des formats courts ? »**
Enregistre une identité par marque ; les formats courts sont le choix par défaut.

Lance `doctor.py` avec le Python du dossier `.venv` et installe seulement ce qu'il signale,
en suivant [INSTALL.md](INSTALL.md).

### 2. Les connexions de montage

**AssemblyAI d'abord**, puis **Gemini**, en suivant [CONNECTIONS.md](CONNECTIONS.md). Groq
seulement si elle veut les audits ou la transcription de secours.

Pour chaque clé : ouvre la page du compte, donne le chemin de clic en une ligne, laisse-la
saisir la valeur dans la fenêtre masquée de `onboard.py set <CHAMP>`, puis lance la
vérification en lecture seule `onboard.py verify <CHAMP>`. Si l'interface ne permet pas de
saisie privée, ouvre le fichier local privé pour qu'elle y entre la clé, puis reprends.
Jamais de secret dans un argument de commande, dans le code ou dans `.mcp.json`.

Tout est rangé dans `~/.config/vibe-editing/`, lisible par elle seule. `onboard.py status`
indique la présence, jamais la valeur. Note précisément **configuré**, **vérifié**,
**en attente** ou **passé** : une clé acceptée ne prouve pas que tout fonctionne.

Les playbooks éditoriaux sont livrés dans le kit. **Ne lance pas `editorial_brain.py` :**
le lecteur distant est désactivé dans cette édition, rien n'est téléchargé d'un serveur tiers.

### 3. La livraison (si elle la veut)

Demande : **« Veux-tu envoyer tes clips sur Frame.io et Monday ? »** Si oui :

→ Utilise la skill `plugins/vibe-editing/skills/monday/SKILL.md`.

Demande ses initiales, puis pour chaque marque le lien du dossier Frame et du tableau Monday.
L'installation n'autorise ni envoi de test ni modification d'un tableau. Google Drive,
YouTube, Buffer et Topaz se branchent à la demande, section par section de CONNECTIONS.md.

### 4. Sa marque, puis un vrai clip

En un seul échange court, demande : logo, police, exemple de sous-titres qu'elle aime,
musiques libres de droits, préférences de montage.

Puis remplis avec elle **`brand/vocabulaire.txt`** : son prénom, le nom de ses programmes,
ses marques, écrits exactement comme ils doivent apparaître à l'écran. C'est ce qui évite
« le club » au lieu de « Le Club » dans les sous-titres.

Montre une liste courte : **connexion · configuré / vérifié / en attente / passé · prochaine
étape**. Enregistre avec `onboard.py record <fonction> --status <statut>`. Ne note jamais
`editing: verified` avant d'avoir lu [francais.md](../skills/edit/references/francais.md) et
produit un clip lisible à partir d'une vidéo qu'elle a fournie. Un diagnostic vert ou une clé
acceptée ne valent pas un test complet. Demande une vidéo ou un lien quand tout est prêt.

Termine en montrant le clip et ce qu'elle peut dire ensuite :

- **« Fais des clips à partir de cette vidéo. »**
- **« Mets les sous-titres plus gros / plus bas. »**
- **« Coupe plus serré, enlève les hésitations. »**
- **« Envoie ces clips sur Frame et Monday. »**

Un envoi, une publication ou un traitement Topaz demandent toujours une demande explicite
pour la vidéo concernée.

## Reprendre ou modifier

Dis **« continue l'installation »**, **« ajoute une marque »** ou **« change ma clé »**.
L'agent relit la progression et repart de là. Détail des connexions : [CONNECTIONS.md](CONNECTIONS.md).
Installation : [INSTALL.md](INSTALL.md).
