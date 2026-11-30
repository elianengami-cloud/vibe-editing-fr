# Vibe Editing, édition française — point d'entrée pour l'agent

Pour une première installation ou une demande de production (faire, monter, livrer des
clips), lis `ONBOARDING.md` et lance `python3 plugins/vibe-editing/onboard.py status` avant
de commencer. Reprends ce qui manque, une question à la fois, **en français et sans jargon**.

Les clés suivent `docs/CONNECTIONS.md` : AssemblyAI pour la transcription principale, Gemini
pour l'écoute de contrôle, Groq pour l'audit et le secours si elle les choisit. Tu lis les
playbooks livrés et tu prends les décisions de coupe et de style. Ne demande jamais de clé
Anthropic ou OpenAI, ni de second Claude. N'invente pas de fournisseur de remplacement.
Cet entretien n'est pas requis pour une simple question ou un travail sur le code.

Fais l'installation à sa place. Les secrets vont dans une saisie masquée ou un fichier local
privé : jamais dans la conversation, les arguments de commande, les fichiers suivis, les
captures ou les journaux. **Aucun jeton n'est livré dans ce kit** et aucun document éditorial
n'est téléchargé : `editorial_brain.py` est désactivé, ne le lance pas. Note précisément
configuré, vérifié, en attente, passé. Une clé acceptée ne prouve pas que la chaîne fonctionne.

Les vidéos sont en français : `plugins/vibe-editing/skills/edit/references/francais.md` fixe
les règles de langue et l'emporte sur les exemples anglais. Lis ensuite `CLAUDE.md` pour
l'aiguillage. N'utilise que ce kit et ses propres comptes. Faire des clips n'autorise ni
envoi externe, ni publication, ni traitement Topaz.
