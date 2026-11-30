# Vibe Editing — édition française

**Une vidéo longue entre. Des clips verticaux montés, sous-titrés et contrôlés sortent.**

Toute la chaîne du format court, pilotée par Claude Code : récupération de la vidéo →
transcription en français → sélection des meilleurs moments → coupe → recadrage 9:16 sur le
visage → sous-titres → musique → rendu → contrôles → livraison.

Pas de logiciel de montage. Pas de terminal. Tu parles, l'agent monte.

> **Commence ici :** ouvre ce dossier dans **Claude Code** et dis
> **« Installe Vibe Editing pour moi »**. L'agent installe tout, te guide pour tes clés,
> règle ta marque, puis sort un premier clip. Le pas-à-pas complet est dans
> [`GUIDE.md`](GUIDE.md).

## Récupérer le kit

1. Sur cette page GitHub, clique sur le bouton vert **Code**, puis **Download ZIP**.
2. Décompresse le dossier où tu veux sur ton ordinateur.
3. Ouvre ce dossier dans **Claude Code** et écris : **« Installe Vibe Editing pour moi. »**

## En trois phrases

```
« Installe Vibe Editing pour moi. »
« Fais des clips à partir de cette vidéo : <lien ou fichier> »
« Mets les sous-titres plus bas et coupe plus serré. »
```

Vérifier l'installation à tout moment : `python3 plugins/vibe-editing/doctor.py`

## Ce qui est pensé pour le français

| Sujet | Ce que fait le kit |
|---|---|
| Transcription | Envoyée en français à AssemblyAI et Whisper |
| Sous-titres | `20 000 €`, `33 %`, `18h30`, `x4`, espace avant `?` et `!`, accents, noms propres |
| Nombres | « quatre-vingt-dix-sept » → `97`, y compris septante et nonante |
| Mots parasites | « euh », « ben », « du coup », « en fait », « tu vois » — coupés avec discernement |
| Accroches et chutes | Un clip ne s'ouvre pas sur « alors » et ne finit pas sur « voilà » |
| Césure | Aucun écran ne se termine sur « un », « de » ou « avec » |
| Ta marque | `brand/vocabulaire.txt` garde ton prénom et tes programmes bien écrits |
| L'agent | Te parle en français, sans jargon |

Règles détaillées : [sous-titres](plugins/vibe-editing/skills/caption-clips/references/sous_titres_fr.md)
· [montage](plugins/vibe-editing/skills/edit/references/francais.md).
Une vidéo en anglais ? `VIBE_LANG=en` pour ce projet, rien à réinstaller.

## Ce que tu apportes

| Tu apportes | Où |
|---|---|
| Tes clés (AssemblyAI obligatoire, Gemini recommandé) | L'[entretien guidé](ONBOARDING.md) les range en privé |
| Tes vidéos | Un lien, un fichier, ou le dossier `00_SOURCE/` du projet |
| Tes musiques libres de droits | `brand/music/` |
| Ta marque | `brand/` : logo, police, exemple de sous-titres, vocabulaire |

## Ce qui n'est volontairement pas dedans

- **Aucune clé.** Chacune utilise ses propres comptes. [Inventaire complet](docs/CONNECTIONS.md).
- **Aucune connexion à un serveur tiers pour les consignes de montage.** Les playbooks sont
  livrés dans le dossier ; rien n'est téléchargé en cours de route.
- **Aucune police sous licence.** Montserrat, libre, est livrée.
- **Aucune donnée personnelle ni vidéo de cliente.**

## Confidentialité

Tes vidéos restent sur ta machine, sauf l'audio envoyé à AssemblyAI et Gemini pour la
transcription, sur **tes** comptes. Tes clés sont rangées dans `~/.config/vibe-editing/`,
jamais dans ce dossier, jamais dans la conversation.

## Livrer sur Frame.io + Monday (facultatif)

Dis **« Envoie ces clips sur Frame et Monday »**. La première fois, l'agent connecte tes
comptes et demande où ranger les clips de chaque marque.
[Mise en place](plugins/vibe-editing/skills/monday/references/onboarding.md).

## Pour les curieuses

```bash
cd plugins/vibe-editing && python3 -m pytest tests -q     # 66 tests, dont 31 pour le français
```

## Origine et licence

Édition française de [Vibe Editing](https://github.com/maddexritter-rgb/vibe-editing),
distribuée sous licence MIT. Le détail des changements est dans [`NOTICE.md`](NOTICE.md).
