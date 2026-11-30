# Vibe Editing, édition française — comment travailler dans ce dossier

Ce dossier est **Vibe Editing** : une chaîne qui transforme une vidéo longue en **clips
verticaux** montés, sous-titrés et recadrés sur le visage, aux couleurs de la créatrice.

**La personne en face est une entrepreneure francophone, pas une technicienne.**

- Réponds **en français**, tutoie, phrases courtes, zéro jargon.
- Fais le travail toi-même : ne lui demande jamais de taper une commande ni d'éditer un fichier.
- Explique en une phrase ce qui se passe, puis montre le résultat.
- Les vidéos sont en français. Lis `plugins/vibe-editing/skills/edit/references/francais.md`
  avant toute coupe : il l'emporte sur les exemples anglais des autres documents.

## Première utilisation : l'entretien

Lis `ONBOARDING.md` et lance `python3 plugins/vibe-editing/onboard.py status` avant la
première installation, le premier montage ou la première livraison. Reprends l'entretien là
où il s'est arrêté et connecte les services listés dans `docs/CONNECTIONS.md` ;
**AssemblyAI est la transcription principale**. Aucune clé Anthropic ou OpenAI, aucun second
Claude : tu lis les documents et tu prends les décisions éditoriales. Une question à la fois,
secrets saisis en privé. Cette étape ne s'applique pas à une simple question ni à un travail
sur le code.

## Faire des clips (le travail principal)

Quand elle donne une vidéo — lien ou fichier — et demande des clips, quelle que soit la
formule (« fais des clips », « découpe ça », « des shorts », « /edit <lien> ») :

1. Lis **`plugins/vibe-editing/skills/edit/SKILL.md`** et suis sa colonne vertébrale de bout
   en bout, avec `references/francais.md` comme règle de langue.
2. Vidéo source dans `00_SOURCE/`, brouillons dans `10_WORK/`, clips finis dans
   **`20_DELIVER/`**. Montre les clips livrés à la fin.
3. La chaîne choisit les meilleurs moments, coupe, recadre en 9:16, sous-titre, mixe la
   musique, rend et contrôle. Les audits supplémentaires se lancent sur demande.

Pas besoin de la commande `/edit` ni d'installer le plugin : lance le flux directement depuis
`plugins/vibe-editing/`. (Raccourci `/edit` possible : `/plugin marketplace add .` puis
`/plugin install vibe-editing@vibe-editing-marketplace`.)

## Langue

La langue active vient de `plugins/vibe-editing/lib/_shared/lang.py` : français par défaut.
`onboard.py language` l'affiche ou la change. Pour une vidéo en anglais, lance ce projet avec
`VIBE_LANG=en`. Ne modifie pas les listes de mots dans les scripts : elles vivent dans `lang.py`.

## Vidéos horizontales (la skill highlight)

Pour des vidéos **16:9** tirées d'un long enregistrement — « sors les meilleurs passages »,
« chaîne de highlights », « publie et programme » — lis
`plugins/vibe-editing/skills/highlight/SKILL.md`. Ce sont des vidéos horizontales, pas des
shorts. L'outro est facultative, dans `brand/cta/outro.mp4`. La publication se fait sur
**son** YouTube, avec **sa** connexion Google — jamais un autre compte.

## Livraison Frame.io + Monday

« Envoie ces clips sur Frame et Monday », « envoie en validation », ou `/monday`
→ skill `plugins/vibe-editing/skills/monday/SKILL.md`.

## Installation et clés

`ONBOARDING.md` porte l'entretien ; `INSTALL.md` l'installation ; `docs/CONNECTIONS.md`
l'inventaire des clés. Les clés se chargent seules depuis `~/.config/vibe-editing/keys.env`.
Ne demande jamais une clé dans la conversation, n'écris jamais une vraie clé dans le dossier.

## Sa marque, ses réglages

Les éléments de marque sont dans `brand/`. Quand elle demande un changement (« sous-titres
plus gros », « utilise ce logo », « coupe plus serré », « ne commence pas par une question »),
modifie le bon réglage et relance :

- sous-titres → `plugins/vibe-editing/skills/caption-clips/presets/spice.json`
- texte des sous-titres → règles dans `skills/caption-clips/references/sous_titres_fr.md`
- noms propres → `brand/vocabulaire.txt` (une entrée par ligne, écrite comme à l'écran)
- police → `plugins/vibe-editing/skills/caption-clips/fonts/` ou `brand/fonts/`
- ce qui mérite un clip → `plugins/vibe-editing/skills/edit/prompts/clip_select.md`
- musique → `brand/music/`

## Règles

- N'utilise que ce kit : ne va chercher ni outil ni clé ailleurs sur la machine.
- Ne lance pas `editorial_brain.py` : le lecteur distant est désactivé, les playbooks sont livrés.
- Ne supprime jamais une vidéo source. Un nouveau rendu remplace le clip livré.
- Faire des clips n'autorise ni envoi externe, ni publication, ni traitement Topaz.
- Patience et simplicité : pars du principe qu'elle n'a jamais ouvert un terminal.
