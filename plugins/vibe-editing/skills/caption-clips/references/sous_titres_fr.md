# Sous-titres en français — la spécification

Moteur : `scripts/spice_format_fr.py` (déterministe, aucune IA, minutage préservé mot à mot).
Il s'active tout seul quand la langue du kit est le français (`lib/_shared/lang.py`).
Tests : `tests/test_francais.py`.

## Le look

Texte en **minuscules**, 3 mots maximum par écran, un écran par idée. Pas de point, pas de
virgule. Les chiffres portent l'emphase (gras, parfois plus grand). C'est le style « spice »
d'origine, adapté à la typographie française.

## Les règles

| # | Règle | Dit | Affiché |
|---|---|---|---|
| 0 | Hésitations supprimées | « euh, en fait… » | `en fait` |
| 1 | Nombres en chiffres | « vingt-trois clientes » | `23 clientes` |
| 1 | « un / une » reste l'article | « un client sur deux » | `un client sur 2` |
| 1 | « neuf » reste l'adjectif hors contexte chiffré | « un produit tout neuf » | `un produit tout neuf` |
| 1 | Deux petits nombres à la suite | « deux trois fois » | `2-3 fois` |
| 2 | Rangs | « numéro un » · « étape une » | `n°1` · `étape 1` |
| 3 | Argent : symbole APRÈS le nombre | « vingt mille euros » | `20 000 €` |
| 3 | Argent compact à partir du million | « trois millions d'euros » | `3M€` |
| 3 | Raccourci K conservé | « vingt K » | `20K` |
| 3 | Devises reconnues | euros, dollars, livres, francs CFA, francs suisses | `€ $ £ FCFA CHF` |
| 4 | Pourcentages | « trente-trois pour cent » | `33 %` |
| 5 | Multiplicateurs | « fois quatre » · « 10x » | `x4` · `x10` |
| 6 | Heures et durées | « dix-huit heures trente » · « trente minutes » | `18h30` · `30 min` |
| 7 | Milliers | « deux mille clientes » | `2 000 clientes` |
| 7 | Les années restent collées | « en deux mille vingt-quatre » | `en 2024` |
| 8 | Noms propres et sigles gardent leur casse | « sur instagram, l'ia » | `sur Instagram l'IA` |
| 9 | `?` et `!` gardés, précédés d'une espace insécable | « Pourquoi ? » | `pourquoi ?` |

Les espaces à l'intérieur de `20 000 €`, `33 %` et `pourquoi ?` sont **insécables** : le bloc
reste sur une seule ligne et compte pour un seul mot.

Les nombres belges et suisses sont compris : septante, huitante, octante, nonante.

## Noms propres : d'où vient la majuscule

1. **Ton vocabulaire de marque** — `brand/vocabulaire.txt`, une entrée par ligne, écrite
   exactement comme tu la veux à l'écran (`Mastermind Scale`, `Le Club`, ton prénom, tes
   programmes). C'est la source la plus fiable.
2. Les marques et lieux courants déjà connus du kit (Instagram, TikTok, Canva, Paris, Québec…).
3. Les sigles sûrs (CEO, KPI, IA, VSL, CTA, TVA…).
4. La transcription elle-même : un mot écrit avec une majuscule **au milieu d'une phrase** est
   un nom propre. Un sigle écrit en capitales (`ROI`) le reste — c'est ce qui distingue
   `notre ROI` de `le roi`.

Un nom propre mal orthographié par la transcription se corrige par clip avec
`captions.corrections` dans le manifeste : `{"éliane": "Eliane"}`.

## Découpage des écrans

- Un écran ne franchit jamais une fin de phrase ni une virgule.
- Un écran ne se termine jamais sur un mot-outil (`un`, `de`, `avec`, `le`, `ont`…) : le mot
  descend sur l'écran suivant. `avec un` | `événement` devient `avec un événement`.
- Un mot seul après une fin de phrase reste seul à l'écran (un chiffre isolé frappe plus fort).

## Réglages

| Réglage | Où | Défaut |
|---|---|---|
| Langue | `onboard.py language fr` ou variable `VIBE_LANG` | `fr` |
| Espace avant `?` et `!` | `config/language.json` → `espace_avant_ponctuation` | `true` |
| Vocabulaire de marque | `brand/vocabulaire.txt` ou `~/.config/vibe-editing/vocabulaire.txt` | vide |

## Pour l'agent : écrire le style mot par mot

Le fichier de style (`captions.director`) reste rédigé par l'agent à partir de
`spice_norm.json`. En français :

- **Emphase** sur les chiffres, l'argent, le mot qui porte le contraste (« pas », « chez toi »,
  « modèle ») et le dernier mot de la chute.
- Jamais d'emphase sur un mot-outil seul (`de`, `que`, `c'est`).
- Une seule voix = blanc. Jaune uniquement pour une autre voix (invitée, objection rejouée).
- Les jetons composés (`20 000 €`, `pourquoi ?`) portent un seul index : on les style en bloc.
