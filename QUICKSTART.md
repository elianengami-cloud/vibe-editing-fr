# Démarrage rapide

1. Ouvre ce dossier dans Claude Code et dis **« Installe Vibe Editing pour moi. »**
2. Suis l'[entretien](ONBOARDING.md) : outils, clés, marque. Une question à la fois.
3. Donne une vidéo et dis **« Fais des clips à partir de ça. »**

La transcription passe par AssemblyAI, en français. L'agent t'accompagne pour créer tes clés
et les range en privé. [Toutes les connexions](docs/CONNECTIONS.md).

Les clips terminés sont dans le dossier `20_DELIVER/` du projet.

| Tu veux | Tu dis |
|---|---|
| Des clips verticaux | « Fais des clips à partir de cette vidéo. » |
| Changer les sous-titres | « Sous-titres plus gros », « plus bas », « en jaune sur les chiffres » |
| Resserrer | « Coupe plus serré, enlève les hésitations. » |
| Corriger un nom | « Écris toujours Le Club avec des majuscules. » |
| Des vidéos horizontales pour YouTube | « Sors les meilleurs passages en 16:9. » |
| Livrer | « Envoie ces clips sur Frame et Monday. » |

Contrôle technique : `python3 plugins/vibe-editing/doctor.py`
Progression de l'installation : `python3 plugins/vibe-editing/onboard.py status`
