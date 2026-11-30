# Installation — Vibe Editing, édition française

Un plugin Claude Code portable. Il fonctionne depuis n'importe quel dossier.

Tu n'as rien à taper toi-même : ouvre le dossier dans Claude Code et dis
**« Installe Vibe Editing pour moi »**. Ce document est la référence que l'agent suit.

## 1. Ajouter le plugin

Ce dossier est à la fois la marketplace et le plugin. Dans Claude Code :

```text
/plugin marketplace add /chemin/absolu/vers/le/dossier
/plugin install vibe-editing@vibe-editing-marketplace
```

Vérifier :

```text
/plugin        # vibe-editing apparaît comme activé
/edit          # le point d'entrée du montage
```

Le plugin n'est pas obligatoire : l'agent peut lancer le flux directement depuis les scripts
de `plugins/vibe-editing/`.

## 2. Outils système

| Outil | Rôle | macOS | Windows | Linux |
|---|---|---|---|---|
| **FFmpeg avec libass** — obligatoire | Montage, rendu, incrustation des sous-titres | `brew install ffmpeg` | `winget install Gyan.FFmpeg` | `sudo apt-get install -y ffmpeg` |
| **yt-dlp** — obligatoire | Récupérer une vidéo depuis un lien | installé par `requirements.txt` | idem | idem |
| **tesseract** + français — facultatif | Relire les sous-titres incrustés pendant l'audit | `brew install tesseract tesseract-lang` | `winget install UB-Mannheim.TesseractOCR` | `sudo apt-get install -y tesseract-ocr tesseract-ocr-fra` |
| **rclone** — facultatif | Récupérer des vidéos depuis Google Drive | `brew install rclone` | `winget install Rclone.Rclone` | `sudo apt-get install -y rclone` |

Sans le pack français de tesseract, l'audit relit mal les accents : installe-le si tu utilises
les audits de sous-titres.

Sur macOS, `./setup.sh` fait tout d'un coup.

## 3. Dépendances Python (3.10 ou plus)

```bash
cd plugins/vibe-editing
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Facultatif, selon l'usage :

```bash
pip install faster-whisper   # transcription locale de secours, sans clé
pip install torch            # diarisation / alignement
pip install mediapipe        # recadrage par maillage du visage
```

## 4. Diagnostic

```bash
python3 plugins/vibe-editing/doctor.py
```

Il affiche la langue active, ce qui est installé et la commande exacte pour ce qui manque.

## 5. L'entretien guidé

Dis **« Installe Vibe Editing pour moi »** et suis [ONBOARDING.md](ONBOARDING.md). AssemblyAI
assure la transcription, Gemini l'écoute de contrôle. L'agent lit les playbooks livrés : aucune
clé Anthropic ou OpenAI. [Toutes les connexions](CONNECTIONS.md).

L'agent lance `python3 plugins/vibe-editing/onboard.py set ASSEMBLYAI_API_KEY` dans un
terminal interactif pour que tu saisisses ta clé en privé. Les vraies valeurs sont rangées
hors du dossier ; `config/keys.env.example` ne contient que des exemples vides.

## 6. Langue

```bash
python3 plugins/vibe-editing/onboard.py language        # affiche la langue active
python3 plugins/vibe-editing/onboard.py language en     # change la langue par défaut
VIBE_LANG=en <commande>                                 # une seule fois, pour un projet
```

Ordre de priorité : variable `VIBE_LANG`, puis ton réglage (`~/.config/vibe-editing/language`),
puis `config/language.json`, puis le français.

## 7. Tes ressources

| Ressource | Par défaut | Pour changer |
|---|---|---|
| Police des sous-titres | **Montserrat** libre, livrée | dépose la tienne dans `brand/fonts/` |
| Musiques | aucune livrée | dépose des titres libres de droits, puis `VIBE_MUSIC=/ton/dossier` |
| Noms propres de ta marque | vide | `brand/vocabulaire.txt`, une entrée par ligne |
| Goût éditorial | playbooks livrés + [francais.md](../skills/edit/references/francais.md) | modifie `skills/edit/prompts/clip_select.md` |

## 8. Chemins

Tout se résout depuis **`${CLAUDE_PLUGIN_ROOT}`**. Les scripts Python se localisent seuls en
remontant jusqu'au marqueur `.claude-plugin/`. Aucun chemin absolu n'est requis.

## 9. Lancer

`/edit` accepte un **fichier local, un lien ou un lien Drive**, puis déroule la chaîne :
récupération, transcription, sélection des moments, coupe, recadrage, sous-titres, musique,
rendu, contrôles, livraison. Une fois un projet et son `manifest.json` créés :

```bash
python3 "$CLAUDE_PLUGIN_ROOT/skills/render/engine.py" <dossier_projet>          # construire
python3 "$CLAUDE_PLUGIN_ROOT/skills/render/engine.py" <dossier_projet> --bump   # réviser (étapes modifiées seulement)
```

## 10. Vérifier que tout marche

```bash
cd plugins/vibe-editing && python3 -m pytest tests -q
```

Puis un premier clip court de bout en bout sur une vraie vidéo. Après ça, les lots s'enchaînent.
