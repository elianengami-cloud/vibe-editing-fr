#!/usr/bin/env python3
"""lang.py — THE single home for everything language-dependent in the pipeline.

This edition of the kit is French-first. Every script that used to hardcode English
(ASR language, filler lists, "never end a clip on this word" lists, caption function
words, spell-check language…) now asks this module instead.

Language resolution (first hit wins):
  1. env  VIBE_LANG            (per-run / per-project override, e.g. VIBE_LANG=en)
  2. file ~/.config/vibe-editing/language   (one line: fr | en — written by onboarding)
  3. file <plugin>/config/language.json     ({"language": "fr"} — the shipped default)
  4. "fr"

Usage in a script:
    from lang import pick, code
    SINGLE_FILLERS = pick("single_fillers", {"um", "uh", ...})   # English literal stays the fallback

`pick(key, english_default)` returns the table for the active language, or the English
default when the active language is English (or the key has no translation). Keeping the
English literals in place means VIBE_LANG=en reproduces the original behaviour exactly.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

SUPPORTED = ("fr", "en")
DEFAULT = "fr"

_PLUGIN_ROOT = Path(__file__).resolve().parents[2]
_USER_FILE = Path.home() / ".config" / "vibe-editing" / "language"
_SHIPPED_FILE = _PLUGIN_ROOT / "config" / "language.json"


def _clean(value) -> str | None:
    value = (value or "").strip().lower().replace("_", "-").split("-")[0]
    return value if value in SUPPORTED else None


def code() -> str:
    """Active language code ('fr' or 'en'). Re-read on every call so tests/env overrides apply."""
    hit = _clean(os.environ.get("VIBE_LANG"))
    if hit:
        return hit
    try:
        hit = _clean(_USER_FILE.read_text())
        if hit:
            return hit
    except OSError:
        pass
    try:
        hit = _clean(json.loads(_SHIPPED_FILE.read_text()).get("language"))
        if hit:
            return hit
    except (OSError, ValueError, AttributeError):
        pass
    return DEFAULT


def is_french() -> bool:
    return code() == "fr"


def set_user_language(value: str) -> str:
    """Persist the user's language privately (used by onboarding). Returns the stored code."""
    hit = _clean(value)
    if not hit:
        raise ValueError(f"Langue non prise en charge : {value!r} (choix : {', '.join(SUPPORTED)})")
    _USER_FILE.parent.mkdir(parents=True, exist_ok=True)
    _USER_FILE.write_text(hit + "\n")
    return hit


# ── provider parameters ────────────────────────────────────────────────────────────────────

def asr_language() -> str:
    """ISO-639-1 code sent to AssemblyAI / Groq Whisper / local Whisper."""
    return code()


def spellcheck_language() -> str:
    return code()          # pyspellchecker ships both "fr" and "en"


def wordfreq_language() -> str:
    return code()


def num2words_language() -> str:
    return code()


def mfa_models() -> tuple[str, str]:
    """(acoustic model, dictionary) for Montreal Forced Aligner in script-cut."""
    return ("french_mfa", "french_mfa") if is_french() else ("english_us_arpa", "english_us_arpa")


_TESS_CACHE: dict = {}


def tesseract_language() -> str:
    """Language argument for `tesseract -l`. French captions need the 'fra' pack to read é/è/ç;
    falls back to 'eng' (accents may be misread) when the pack is not installed."""
    if not is_french():
        return "eng"
    if "fra" not in _TESS_CACHE:
        try:
            import subprocess
            listed = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True)
            _TESS_CACHE["fra"] = "fra" in (listed.stdout + listed.stderr).split()
        except Exception:
            _TESS_CACHE["fra"] = False
    return "fra+eng" if _TESS_CACHE["fra"] else "eng"


# ── text normalisation shared by every word-list lookup ────────────────────────────────────

_APOS = str.maketrans({"’": "'", "‘": "'", "ʼ": "'", "`": "'"})
_NON_WORD = re.compile(r"[^\w'\-]", re.UNICODE)


def norm(word: str) -> str:
    """Lowercase, unify apostrophes, drop punctuation — but KEEP accents, apostrophes and hyphens.
    (The original helpers used [^a-z'] which deletes é/è/à/ç and silently breaks French.)"""
    return _NON_WORD.sub("", (word or "").translate(_APOS).strip().lower()).strip("-'")


# French clitics that the ASR glues to the next word with an apostrophe: "l'argent", "j'ai",
# "qu'on", "c'est". `head()` returns the clitic ("l'", "j'", "qu'", "c'") or "" — used when a
# rule needs to know that a token STARTS with a function word.
_ELISION = re.compile(r"^(l|d|j|m|t|s|n|c|qu|jusqu|lorsqu|puisqu|quoiqu)'", re.I)


def head(word: str) -> str:
    m = _ELISION.match(norm(word))
    return m.group(0) if m else ""


def strip_elision(word: str) -> str:
    """'l'argent' -> 'argent', \"qu'on\" -> 'on'. Non-elided words are returned normalised."""
    w = norm(word)
    return _ELISION.sub("", w)


# ── French tables ──────────────────────────────────────────────────────────────────────────
# Every key mirrors an English literal that still lives next to its consumer.

_FR: dict[str, object] = {
    # Pure hesitation sounds — always safe to cut / never shown as a caption.
    "single_fillers": {
        "euh", "euhh", "euhm", "heu", "heuu", "hum", "humm", "hmm", "hm", "mmh", "mm", "mmm",
        "ben", "bah", "beh", "bof", "pff", "pfff", "ah", "ahh", "oh", "ohh", "eh",
    },
    # Cut ONLY when isolated by a pause (a tag word hanging off a sentence).
    "isolated_only": {"hein", "ok", "okay", "nan"},
    # Exact multi-word verbal tics. Guards below keep the real uses ("vous savez que…").
    "phrase_fillers": [
        ["on", "va", "dire"],
        ["je", "veux", "dire"],
        ["comment", "dire"],
        ["tu", "vois"],
        ["vous", "voyez"],
        ["tu", "sais"],
        ["vous", "savez"],
        ["si", "tu", "veux"],
        ["si", "vous", "voulez"],
    ],
    # Cut only at the very start of a sentence (after a pause or terminal punctuation).
    "sentence_initial_only": {
        "et du coup": ["et", "du", "coup"],
        "du coup": ["du", "coup"],
        "en fait": ["en", "fait"],
        "bon ben": ["bon", "ben"],
        "eh bien": ["eh", "bien"],
        "et donc": ["et", "donc"],
        "enfin bref": ["enfin", "bref"],
        "donc": ["donc"],
        "alors": ["alors"],
        "bon": ["bon"],
        "bref": ["bref"],
        "voilà": ["voilà"],
    },
    # A filler match is CANCELLED when the word right after it is one of these: the phrase is
    # then doing real grammatical work ("vous savez que", "alors que", "voilà pourquoi").
    "filler_next_guard": {
        "tu sais": {"que", "quoi", "pourquoi", "comment", "ce", "très", "bien", "pas", "déjà",
                    "où", "quand", "combien", "si", "qui", "tout", "faire"},
        "vous savez": {"que", "quoi", "pourquoi", "comment", "ce", "très", "bien", "pas", "déjà",
                       "où", "quand", "combien", "si", "qui", "tout", "faire"},
        "tu vois": {"que", "ce", "pas", "bien", "le", "la", "les", "un", "une", "des", "comment",
                    "où", "pourquoi", "ça", "tout", "quelqu'un"},
        "vous voyez": {"que", "ce", "pas", "bien", "le", "la", "les", "un", "une", "des",
                       "comment", "où", "pourquoi", "ça", "tout", "quelqu'un"},
        "si tu veux": {"que", "un", "une", "des", "le", "la", "les", "plus", "vraiment", "y",
                       "en", "te", "faire", "passer", "avoir", "être", "savoir", "ton", "ta", "tes"},
        "si vous voulez": {"que", "un", "une", "des", "le", "la", "les", "plus", "vraiment", "y",
                           "en", "vous", "faire", "passer", "avoir", "être", "savoir", "votre", "vos"},
        "comment dire": {"non", "que", "les", "la", "le", "ça", "à"},
        "alors": {"que"},
        "donc": {"voilà"},
        "bon": {"nombre", "sens", "courage", "moment", "choix", "exemple", "point", "niveau",
                "résultat", "client", "prix", "positionnement", "message", "produit", "coach"},
        "voilà": {"pourquoi", "comment", "ce", "ce que", "où", "le", "la", "les", "un", "une",
                  "mon", "ma", "mes", "des", "à", "qui", "tout", "l'"},
        "en fait": {"partie", "de"},
        "du coup": {"de"},
    },
    # …and when the word right BEFORE it is one of these ("comme vous savez", "si tu vois").
    "filler_prev_guard": {
        "tu sais": {"si", "ne", "comme", "que", "quand", "et", "mais"},
        "vous savez": {"si", "ne", "comme", "que", "quand"},
        "tu vois": {"si", "ne", "comme", "que", "quand"},
        "vous voyez": {"si", "ne", "comme", "que", "quand"},
    },
    # A clip must not OPEN on one of these (preface / connector / hesitation).
    "bad_openers": {
        "et", "donc", "mais", "ou", "alors", "euh", "heu", "hum", "bah", "ben", "bon", "voilà",
        "ouais", "oui", "ok", "okay", "enfin", "puis", "aussi", "car", "or", "ni", "hein",
        "bref", "genre", "mm", "hmm", "parce", "ensuite", "après",
    },
    "filler_openers": {
        "et", "donc", "mais", "ou", "alors", "euh", "heu", "hum", "bah", "ben", "bon", "voilà",
        "ouais", "ok", "okay", "enfin", "puis", "aussi", "hein", "bref", "genre",
    },
    "connectors": {
        "et", "mais", "donc", "ou", "alors", "bon", "ben", "bah", "genre", "enfin", "puis",
        "ok", "okay", "voilà", "bref", "car", "or", "aussi", "ensuite",
    },
    "hesitations": {"euh", "heu", "hum", "hmm", "mm", "mmh", "ah", "bah", "ben", "eh", "euhm"},
    # Words that can NEVER be the last word of a complete French sentence.
    "hard_midclause": {
        "et", "mais", "ou", "donc", "car", "ni", "or", "que", "parce", "puisque", "lorsque",
        "quand", "si", "comme", "dont", "le", "la", "les", "un", "une", "des", "du", "de", "au",
        "aux", "à", "mon", "ma", "mes", "ton", "ta", "tes", "son", "sa", "ses", "notre", "nos",
        "votre", "vos", "ce", "cet", "cette", "ces", "très", "trop", "est", "sont", "était",
        "étaient", "suis", "es", "êtes", "sommes", "ai", "as", "avons", "avez", "ont", "je",
        "tu", "il", "on", "ils", "ne", "se", "me", "te", "en", "dans", "chez", "par", "vers",
        "entre", "sans", "sous", "afin", "tandis", "jusqu'à", "c'est", "j'ai", "qu'il",
        "qu'elle", "qu'on", "qu'ils", "qu'elles", "n'est", "d'un", "d'une", "l'on",
    },
    # An interviewer / host taking the floor — means the speaker's thought was complete.
    "interviewer_regex": (
        r"\b(comment|pourquoi|qu'est-ce|est-ce que|raconte|racontez|dis-moi|dites-moi|"
        r"parle-moi|parlez-moi|explique|expliquez|d'accord|super|génial|parfait|top|merci|"
        r"excellent|magnifique|incroyable|j'adore|trop bien|question suivante|on passe|"
        r"prochaine question|et toi|et vous|ok|okay)\b"
    ),
    # Unstressed words: a long ASR span on one of these is an absorbed pause, so the caption
    # onset is corrected toward the span's end. Stored in bare() form (no apostrophes/hyphens).
    "function_words": {
        "le", "la", "les", "un", "une", "des", "du", "de", "d", "l", "et", "ou", "mais", "donc",
        "car", "que", "qui", "quoi", "je", "j", "tu", "il", "elle", "on", "nous", "vous", "ils",
        "elles", "ce", "c", "cet", "cette", "ces", "ça", "mon", "ma", "mes", "ton", "ta", "tes",
        "son", "sa", "ses", "notre", "nos", "votre", "vos", "leur", "leurs", "est", "sont",
        "était", "suis", "es", "êtes", "a", "ai", "as", "ont", "avez", "en", "y", "à", "au",
        "aux", "dans", "sur", "pour", "par", "avec", "sans", "ne", "n", "pas", "plus", "se",
        "s", "me", "m", "te", "t", "si", "quand", "comme", "alors", "puis", "parce", "cest",
        "jai", "quil", "quelle", "quon", "dun", "dune", "nest", "lon", "juste", "très",
    },
    # A caption screen must not END on one of these (bare form: no apostrophes). The renderer
    # carries them down to the next screen so every screen reads as a phrase.
    "weak_tails": {
        "le", "la", "les", "un", "une", "des", "de", "du", "d", "l", "à", "au", "aux", "et",
        "ou", "mais", "que", "qu", "qui", "en", "sur", "avec", "pour", "dans", "par", "chez",
        "sans", "vers", "ton", "ta", "tes", "mon", "ma", "mes", "son", "sa", "ses", "notre",
        "votre", "nos", "vos", "leur", "leurs", "ce", "cet", "cette", "ces", "je", "j", "tu",
        "il", "elle", "on", "nous", "vous", "ils", "elles", "ne", "n", "se", "s", "me", "m",
        "te", "t", "y", "est", "sont", "a", "ont", "as", "ai", "es", "suis", "c", "cest",
        "jai", "très", "si", "quand", "comme", "donc", "car", "parce", "dun", "dune", "quil",
        "quon", "quelle", "nest", "tas", "tes",
    },
    "number_words": {
        "zéro", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix", "onze",
        "douze", "treize", "quatorze", "quinze", "seize", "vingt", "trente", "quarante",
        "cinquante", "soixante", "cent", "cents", "mille", "million", "millions", "milliard",
        "milliards", "pourcent", "euro", "euros", "dollar", "dollars", "balles",
    },
    # A clip that ENDS on one of these fades out instead of landing a point.
    "winddown_regex": (
        r"\b(merci( beaucoup| à tous| à toutes)?|bonne chance|c'est tout|voilà|à bientôt|"
        r"à très vite|bisous|ciao|prenez soin de vous|on se retrouve|bref|bon courage)\b[.!…]*\s*$"
    ),
    # A clip that ENDS on a bare call-to-action / tactic instead of a principle.
    "tactic_tail_regex": (
        r"\b(il suffit de|tu (peux|dois|devrais)|vous (pouvez|devez|devriez)|inscris-toi|"
        r"inscrivez-vous|lien (en|dans (la|ma)) bio|clique[sz]?|commente[sz]?|abonne-toi|"
        r"abonnez-vous|je te conseille|je vous conseille|je recommande|envoie-moi|"
        r"envoyez-moi|écris-moi|écrivez-moi)\b"
    ),
    # Spoken contractions the ASR writes out → their standard form, so a caption/transcript
    # comparison does not flag them as a mismatch.
    "spoken_spellings": {
        "chuis": "je suis", "j'suis": "je suis", "chais": "je sais", "j'sais": "je sais",
        "t'as": "tu as", "t'es": "tu es", "t'étais": "tu étais", "t'avais": "tu avais",
        "y'a": "il y a", "ya": "il y a", "y'avait": "il y avait", "ouais": "oui",
        "ptêt": "peut-être", "p'têt": "peut-être", "pis": "puis", "ben": "bien",
        "j'peux": "je peux", "j'vais": "je vais", "j'ai": "j'ai", "c'que": "ce que",
        "qu'est-c'que": "qu'est-ce que", "okay": "ok",
    },
    # Units that must never stay spelled out in a burned caption (the formatter writes € $ %).
    "spelled_units_regex": r"\b(pour ?cents?|pourcents?|euros?|dollars?)\b",
    # Title filler stripped from the front of generated titles.
    "title_filler": {"alors", "donc", "bon", "ok", "okay", "ouais", "voilà", "et", "mais", "le",
                     "la", "les", "un", "une", "du", "coup", "en", "fait"},
    # Caption-director stop words (never emphasised on their own).
    "stop_words": {
        "le", "la", "les", "un", "une", "des", "du", "de", "et", "ou", "mais", "donc", "car",
        "est", "sont", "était", "suis", "es", "êtes", "je", "tu", "il", "elle", "on", "nous",
        "vous", "ils", "elles", "ce", "cet", "cette", "ces", "ça", "que", "qui", "à", "au",
        "aux", "dans", "sur", "pour", "par", "avec", "sans", "ne", "pas", "plus", "se", "me",
        "te", "si", "en", "y", "mon", "ma", "mes", "ton", "ta", "tes", "son", "sa", "ses",
        "notre", "votre", "leur", "a", "ai", "as", "ont", "c'est", "j'ai", "très", "tout",
        "comme", "quand", "alors", "puis", "aussi",
    },
}


def pick(key: str, english_default=None):
    """Table for the active language; the English literal passed by the caller otherwise."""
    if is_french() and key in _FR:
        return _FR[key]
    return english_default


def regex(key: str, english_default: str, flags=re.I):
    """Compiled regex for the active language."""
    return re.compile(pick(key, english_default), flags)


def filler_guarded(phrase: str, prev_word: str | None, next_word: str | None) -> bool:
    """True when a matched filler phrase is actually doing grammatical work and must be KEPT.
    Always False in English (the original behaviour has no guards)."""
    if not is_french():
        return False
    nxt = norm(next_word or "")
    prv = norm(prev_word or "")
    next_guard = _FR["filler_next_guard"].get(phrase, ())
    if nxt and (nxt in next_guard or head(nxt) in next_guard or strip_elision(nxt) in next_guard):
        return True
    if prv and prv in _FR["filler_prev_guard"].get(phrase, ()):
        return True
    return False


def describe() -> dict:
    return {"language": code(), "asr_language": asr_language(), "supported": list(SUPPORTED)}


if __name__ == "__main__":
    print(json.dumps(describe(), indent=2, ensure_ascii=False))
