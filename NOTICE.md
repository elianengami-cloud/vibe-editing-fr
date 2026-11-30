# Origine et changements

Ce dossier est une **édition française** de
[Vibe Editing](https://github.com/maddexritter-rgb/vibe-editing), publié sous licence MIT
(voir [`LICENSE`](LICENSE), conservée telle quelle comme la licence l'exige).

## Ce que cette édition change

**Langue**
- `plugins/vibe-editing/lib/_shared/lang.py` : point unique pour tout ce qui dépend de la
  langue. Français par défaut, anglais intact avec `VIBE_LANG=en`.
- `lib/_shared/nombres_fr.py` : lecture et écriture des nombres français.
- `skills/caption-clips/scripts/spice_format_fr.py` : mise en forme française des sous-titres.
- Transcription (AssemblyAI, Groq, Whisper local, MLX) envoyée dans la langue active.
- Mots parasites, ouvertures interdites, fins de phrase, mots-outils, titres : tables françaises.
- Découpage des écrans : phrases respectées, pas d'écran fini sur un mot-outil.
- Audit des sous-titres : `20 000 €` et « vingt mille euros » se comparent à égalité.
- Reconnaissance des sous-titres incrustés en français quand le pack tesseract est installé.

**Corrections**
- Les expressions régulières du type `[^a-z']` effaçaient les lettres accentuées dans 17
  scripts : elles acceptent maintenant é, è, à, ç, œ…
- 36 scripts appelaient `_pl.Path` sans importer `pathlib` : import ajouté.

**Sécurité**
- Le jeton partagé vers la base de l'auteur d'origine est retiré et le lecteur distant
  `editorial_brain.py` est désactivé. Les playbooks livrés sont la seule source.

**Documentation**
- Guides en français : `README.md`, `GUIDE.md`, `QUICKSTART.md`, `ONBOARDING.md`,
  `CLAUDE.md`, `AGENTS.md`, `plugins/vibe-editing/docs/`, références françaises des skills.
- Diagnostic `doctor.py` en français, avec les commandes macOS, Windows et Linux.

**Tests**
- `plugins/vibe-editing/tests/test_francais.py` : 31 tests. La suite anglaise d'origine donne
  le même résultat qu'avant ces changements.

## Ce qui reste en anglais

Les playbooks internes de `skills/edit/references/` et le PDF `Vibe-Editing-Playbook.pdf`
sont ceux de l'auteur d'origine. L'agent les lit sans difficulté ;
`references/francais.md` fixe ce qui change en français et l'emporte en cas de conflit.
