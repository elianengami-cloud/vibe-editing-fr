# Monter en français — à lire avant toute coupe

Cette édition du kit est réglée pour des vidéos **en français**. Les playbooks d'origine de ce
dossier sont rédigés en anglais et restent valables pour la méthode (contraste, tension, chute).
Ce document dit ce qui change en français. En cas de conflit, **ce document l'emporte**.

## 1. Ce que l'agent fait toujours

- Il parle à l'utilisatrice **en français**, sans jargon technique.
- Il rédige en français tout ce qui est visible : titres, descriptions, noms de clips, rapports.
- Il choisit les moments à partir de la transcription française, sans la traduire.
- Il ne télécharge aucun document éditorial depuis un serveur externe : tout est dans ce dossier.

## 2. L'accroche (les 3 premières secondes)

Le clip s'ouvre sur l'accroche. Rien avant. Les formes qui marchent en français :

| Forme | Exemple |
|---|---|
| Contraste « pas X, mais Y » | « Ce n'est pas que les gens n'achètent pas. Ils n'achètent pas chez toi. » |
| Activité banale + gros chiffre | « J'organise des événements en ligne et ça fait 20 000 € en trois jours. » |
| Vérité à contre-courant | « Tu n'as pas besoin de plus de contenu. Tu as besoin d'un modèle. » |
| Aveu | « J'ai perdu la moitié de mon équipe en six mois. » |
| Chiffre net | « 33 % des participantes achètent. Voilà pourquoi. » |
| Question que la spectatrice se pose | « Pourquoi tes lancements plafonnent ? » |

À couper **avant** l'accroche, sans exception :

- les préambules : « alors », « donc », « du coup », « bon », « en fait », « écoutez »,
  « comme je disais », « pour revenir à ça » ;
- les salutations et la logistique : « bonjour à toutes », « est-ce que vous m'entendez » ;
- les hésitations : « euh », « ben », « bah ».

`reqc.py` et `qa_prebuild_audit.py` refusent un clip qui s'ouvre sur un de ces mots.

## 3. La chute

Le clip se termine sur une **phrase complète** qui porte un principe réutilisable.

- Jamais sur un mot-outil (`et`, `de`, `que`, `parce`, `c'est`…) : `ending_check.py` le bloque.
- Jamais sur une formule de sortie : « voilà », « merci », « à bientôt », « bref ».
- Jamais sur un appel à l'action nu : « lien en bio », « inscris-toi », « écris-moi ».
- Si la phrase forte arrive une seconde plus loin, on prolonge jusqu'à elle.

## 4. Mots parasites

`detect_fillers.py` coupe automatiquement, avec prudence :

| Type | Coupé | Gardé |
|---|---|---|
| Hésitations | euh, heu, hum, ben, bah | — |
| Tics de phrase | « tu vois », « vous savez », « je veux dire », « on va dire », « si tu veux » | « vous savez **que**… », « tu sais **pourquoi**… » |
| Début de phrase seulement | « du coup », « en fait », « donc », « alors », « bon », « voilà », « bref » | « alors **que**… », « voilà **pourquoi**… », au milieu d'une phrase |
| Mot isolé par une pause | « hein », « ok » | dans le fil d'une phrase |

Règle d'oreille : on coupe ce qui ralentit, jamais ce qui porte le sens. « Du coup » au milieu
d'un raisonnement reste. Trois « du coup » d'affilée en début de phrase partent.

## 5. Débit et durée

Le français compte plus de syllabes que l'anglais pour la même idée. Repères :

- 40 à 65 secondes pour un clip de valeur, 15 à 30 secondes pour une punchline.
- Environ 150 à 190 mots par minute pour un débit naturel de coach.
- Les seuils de pause restent ceux du kit : au-delà de 0,8 s, on resserre.

## 6. Sous-titres

Tout est décrit dans
[`sous_titres_fr.md`](../../caption-clips/references/sous_titres_fr.md) : minuscules, chiffres,
`20 000 €`, `33 %`, espace avant `?`, noms propres. Le vocabulaire de marque de l'utilisatrice
est dans `brand/vocabulaire.txt` — le lire avant de styliser les sous-titres.

## 7. Titres (YouTube, descriptions)

- En français, sans majuscule à chaque mot : « Pourquoi tes lancements plafonnent ».
- Tutoiement par défaut, sauf si la marque vouvoie.
- Guillemets français pour une citation : « … ».
- Pas d'anglicisme inutile ; les termes du métier restent (« high-ticket », « closing »).

## 8. Transcription

- AssemblyAI et Whisper reçoivent `language_code = fr` automatiquement.
- Vérifier une vidéo en anglais : `VIBE_LANG=en` pour ce projet uniquement.
- Vidéo qui mélange français et anglais : garder `fr` ; corriger les noms propres avec
  `captions.corrections` et `brand/vocabulaire.txt`.
