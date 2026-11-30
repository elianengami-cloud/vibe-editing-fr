#!/usr/bin/env python3
"""
spice_format_fr.py — mise en forme FRANÇAISE du texte des sous-titres.

Pendant français de spice_format.py : même API, mêmes garanties (déterministe, stdlib,
horodatage préservé mot à mot), mais des règles écrites pour le français.

API publique :
    format_caption_text(text: str) -> str
    format_words(words: list[dict]) -> list[dict]      # {"word","start","end"}

spice_format.py délègue ici automatiquement quand la langue active est le français
(voir lib/_shared/lang.py). Spécification lisible : references/sous_titres_fr.md

Les règles, dans l'ordre :
    0. Hésitations supprimées                    euh, heu, hum, hmm…
    1. Nombres en lettres -> chiffres            vingt-trois -> 23 · deux mille -> 2 000
       ("un/une" reste l'article ; "neuf" reste l'adjectif sauf contexte chiffré)
    2. Rangs et listes                           numéro un -> n°1 · étape une -> étape 1
    3. Argent                                    vingt mille euros -> 20 000 € · 3 millions d'euros -> 3M€
    4. Pourcentages                              dix pour cent -> 10 %
    5. Multiplicateurs                           fois dix -> x10
    6. Heures et durées                          dix-huit heures trente -> 18h30 · 30 minutes -> 30 min
    7. Milliers                                  espace insécable : 20 000 (années intactes : 2024)
    8. Majuscules                                tout en minuscules, sauf noms propres et sigles
    9. Ponctuation                               , . ; : … « » supprimés · ? et ! conservés,
                                                 précédés d'une espace insécable (typographie française)
"""
from __future__ import annotations

import json
import os
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

# ── accès à lib/_shared ────────────────────────────────────────────────────────────────────
_ROOT = next((q for q in Path(__file__).resolve().parents if (q / ".claude-plugin").is_dir()), None)
if _ROOT and str(_ROOT / "lib" / "_shared") not in sys.path:
    sys.path.insert(0, str(_ROOT / "lib" / "_shared"))
import nombres_fr as _nb  # noqa: E402

NBSP = " "            # espace insécable — rendue comme une espace par toutes les polices


def _option(name: str, default: bool) -> bool:
    """Réglage booléen : variable d'environnement, puis config/language.json, puis défaut."""
    env = os.environ.get("VIBE_FR_" + name.upper())
    if env is not None:
        return env.strip().lower() not in ("0", "false", "non", "no", "")
    try:
        value = json.loads((_ROOT / "config" / "language.json").read_text()).get(name)
        if isinstance(value, bool):
            return value
    except Exception:
        pass
    return default


# ── données ────────────────────────────────────────────────────────────────────────────────

HESITATIONS = {"euh", "euhh", "euhm", "heu", "heuu", "hum", "humm", "hmm", "hm", "mmh", "mm",
               "mmm", "pff", "pfff"}

# Sigles sûrs (jamais un mot français courant en minuscules). "roi", "ca", "pme"… exigent une
# preuve dans la transcription (le moteur de transcription les a écrits en capitales).
ACRONYMS = {
    "ceo": "CEO", "cfo": "CFO", "coo": "COO", "cto": "CTO", "kpi": "KPI", "kpis": "KPIs",
    "seo": "SEO", "vsl": "VSL", "crm": "CRM", "pdf": "PDF", "faq": "FAQ", "tva": "TVA",
    "urssaf": "URSSAF", "siret": "SIRET", "b2b": "B2B", "b2c": "B2C", "saas": "SaaS",
    "usa": "USA", "ia": "IA", "cta": "CTA", "dm": "DM", "dms": "DMs", "cdi": "CDI",
    "cdd": "CDD", "smic": "SMIC", "api": "API", "roas": "ROAS", "cac": "CAC", "ltv": "LTV",
    "tv": "TV", "rh": "RH", "pdg": "PDG", "sms": "SMS", "url": "URL", "qr": "QR",
    "tf1": "TF1", "ue": "UE", "onu": "ONU", "chatgpt": "ChatGPT", "gpt": "GPT",
}

PROPER = {w.lower(): w for w in (
    "Instagram Insta Facebook TikTok YouTube LinkedIn WhatsApp Telegram Snapchat Pinterest "
    "Google Gmail Amazon Netflix Spotify Apple iPhone Canva Stripe PayPal Zoom Notion Slack "
    "Shopify Calendly Systeme.io Kajabi Podia Substack Meta Microsoft OpenAI Claude Gemini "
    "France Paris Lyon Marseille Québec Montréal Canada Belgique Bruxelles Suisse Genève "
    "Luxembourg Afrique Cameroun Sénégal Abidjan Dakar Douala Yaoundé Europe Amérique "
    "Dubaï Londres Dieu Jésus Christ Bible Seigneur Noël Pâques Hormozi"
).split()}

CURRENCY = {
    "euro": "€", "euros": "€", "€": "€", "eur": "€",
    "dollar": "$", "dollars": "$", "$": "$", "usd": "$",
    "livre": "£", "livres": "£", "£": "£",
    "chf": "CHF", "fcfa": "FCFA", "cfa": "FCFA",
}
PERCENT = {"pourcent", "pourcents", "%"}
SEQ_NOUNS = {
    "étape", "jour", "semaine", "mois", "point", "règle", "niveau", "phase", "module",
    "leçon", "erreur", "raison", "conseil", "clé", "secret", "chapitre", "partie",
    "question", "option", "astuce", "pilier", "épisode", "saison", "version", "tome",
    "exercice", "idée", "principe", "loi", "vérité", "mythe", "signe", "preuve", "page",
}
# "mille" + ces mots = expression figée, on n'écrit pas 1 000.
MILLE_IDIOMS = {"merci", "mercis", "fois", "excuses", "bisous", "feux", "et", "pardons", "bravos"}
# "neuf" n'est converti en 9 que suivi d'un de ces indices chiffrés (sinon c'est l'adjectif).
NEUF_OK_NEXT = (set(CURRENCY) | PERCENT | SEQ_NOUNS | {
    "heure", "heures", "minute", "minutes", "seconde", "secondes", "an", "ans", "année",
    "années", "mois", "semaines", "jours", "fois", "personnes", "clients", "clientes",
    "ventes", "mille", "cent", "cents", "millions", "milliards", "k", "sur", "à", "points",
    "étapes", "erreurs", "raisons", "conseils", "piliers", "secrets", "questions", "enfants",
})
NEUF_BAD_PREV = {"tout", "toute", "flambant", "quoi", "de", "du", "comme", "état", "est",
                 "c'est", "truc", "regard", "souffle", "départ", "sang", "produit", "projet"}

_TERMINAL = set(".?!…")
_TRAIL_RE = re.compile(r"[\.\,\;\:\!\?\…\»\"\)\]   ]+$")
_LEAD_RE = re.compile(r"^[\«\"\(\[   ]+")
_APOS = str.maketrans({"’": "'", "‘": "'", "ʼ": "'", "`": "'"})
_ELISION_RE = re.compile(r"^((?:l|d|j|m|t|s|n|c|qu|jusqu|lorsqu|puisqu|quoiqu)')(.+)$", re.I)
_PROTECTED_RE = re.compile(
    r"^(?:[\w.+-]+@[\w-]+\.[\w.]+"            # e-mail
    r"|(?:https?://)?[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}(?:/\S*)?"   # domaine / URL
    r"|(?:[a-z]\.){2,})$", re.I)               # sigle pointé : s.a.r.l.


class Tok:
    __slots__ = ("text", "trail", "src", "kind", "val", "scale", "spoken", "sent_start",
                 "final", "raw")

    def __init__(self, text, trail="", src=None, sent_start=False):
        self.text = text          # cœur du mot, sans ponctuation de bord
        self.trail = trail        # ponctuation finale d'origine
        self.src = list(src) if src else []
        self.kind = "w"           # "w" mot | "num" nombre à rendre
        self.val = None           # Decimal pour kind == "num"
        self.scale = None         # None | "K" | "M" | "Md"
        self.spoken = False       # nombre issu de mots (et non de chiffres)
        self.sent_start = sent_start
        self.final = False        # True : forme définitive, plus aucune règle n'y touche
        self.raw = text           # graphie d'origine (preuve de majuscule)

    def low(self):
        return self.text.lower()

    def __repr__(self):
        return f"Tok({self.text!r}{'#' + str(self.val) if self.kind == 'num' else ''})"


# ── tokenisation ───────────────────────────────────────────────────────────────────────────

def _peel(raw: str):
    core = (raw or "").translate(_APOS).strip()
    core = _LEAD_RE.sub("", core)
    trail = ""
    # un domaine / e-mail garde ses points internes ; on ne retire que la ponctuation de bord
    m = _TRAIL_RE.search(core)
    if m:
        candidate = core[: m.start()]
        trail = m.group(0)
        if candidate == "" and core:           # jeton purement ponctuation ("?", "…")
            return "", core
        core = candidate
    return core, trail


def _tokens_from(raws):
    toks = []
    sent_start = True
    for i, raw in enumerate(raws):
        core, trail = _peel(raw)
        if core == "":
            # ponctuation orpheline : on la rattache au mot précédent
            if toks and trail:
                toks[-1].trail += trail
                if any(c in _TERMINAL for c in trail):
                    sent_start = True
            continue
        t = Tok(core, trail, src=[i], sent_start=sent_start)
        toks.append(t)
        sent_start = any(c in _TERMINAL for c in trail)
    return toks


def _merge(dst_first, *others):
    src = list(dst_first.src)
    for o in others:
        src.extend(o.src)
    return src


# ── règle 0 : hésitations ──────────────────────────────────────────────────────────────────

def drop_hesitations(toks):
    out = []
    carry_start = False
    for t in toks:
        if re.sub(r"[^\w]", "", t.low()) in HESITATIONS:
            carry_start = carry_start or t.sent_start or any(c in _TERMINAL for c in t.trail)
            if out and any(c in "?!" for c in t.trail):
                out[-1].trail += t.trail
            continue
        if carry_start:
            t.sent_start = True
            carry_start = False
        out.append(t)
    return out


# ── règle 1 : nombres ──────────────────────────────────────────────────────────────────────

_DIGITS_RE = re.compile(r"^\d+$")
_DEC_COMMA_RE = re.compile(r"^\d+,\d+$")
_DEC_DOT_RE = re.compile(r"^\d+\.\d{1,2}$")
_THOUSANDS_RE = re.compile(r"^\d{1,3}(?:[.   ]\d{3})+$")
_SUFFIXED_RE = re.compile(
    r"^(?P<cur1>[€$£])?(?P<num>\d+(?:[.,]\d+)?)\s?(?P<suf>k|m|md|mds|%|€|\$|£|x|h|e|er|ère|ème|eme|nd|nde)?$",
    re.I)
_CLOCK_RE = re.compile(r"^(\d{1,2})\s?[hH:]\s?(\d{2})$")
_X_NUM_RE = re.compile(r"^[x×](\d+(?:[.,]\d+)?)$", re.I)


def _dec(text: str):
    try:
        return Decimal(text.replace(",", "."))
    except InvalidOperation:
        return None


def _literal_number(text: str):
    """Valeur d'un littéral purement numérique ('20000', '1,5', '20.000', '20 000') ou None."""
    if _DIGITS_RE.match(text):
        return Decimal(text)
    if _THOUSANDS_RE.match(text):
        return Decimal(re.sub(r"[.   ]", "", text))
    if _DEC_COMMA_RE.match(text) or _DEC_DOT_RE.match(text):
        return _dec(text)
    return None


def apply_literals(toks):
    """Chiffres déjà écrits par la transcription : on les type, on recolle '20' + '000'."""
    out = []
    i = 0
    while i < len(toks):
        t = toks[i]
        text = t.text
        m = _CLOCK_RE.match(text)
        if m:                                             # 18h30 / 18:30
            t.text = f"{int(m.group(1))}h{m.group(2)}"; t.final = True
            out.append(t); i += 1; continue
        m = _X_NUM_RE.match(text)
        if m:                                             # x10
            t.text = "x" + m.group(1).replace(".", ","); t.final = True
            out.append(t); i += 1; continue
        val = _literal_number(text)
        if val is not None:
            # "20" "000" (milliers séparés par la transcription)
            j = i + 1
            src = list(t.src)
            trail = t.trail
            if _DIGITS_RE.match(text) and len(text) <= 3 and not trail:
                digits = text
                while (j < len(toks) and re.fullmatch(r"\d{3}", toks[j].text)
                       and not any(c in ",.;:" for c in trail)):
                    digits += toks[j].text
                    src.extend(toks[j].src)
                    trail = toks[j].trail
                    j += 1
                    if trail:
                        break
                val = Decimal(digits)
            n = Tok(text, trail, src=src, sent_start=t.sent_start)
            n.kind = "num"; n.val = val
            out.append(n); i = j; continue
        m = _SUFFIXED_RE.match(text)
        if m and (m.group("suf") or m.group("cur1")):
            val = _dec(m.group("num"))
            suf = (m.group("suf") or "").lower()
            if val is not None:
                n = Tok(text, t.trail, src=t.src, sent_start=t.sent_start)
                if suf in ("e", "er", "ère", "ème", "eme", "nd", "nde"):        # 1er, 2e
                    n.text = m.group("num") + {"eme": "e", "ème": "e"}.get(suf, suf)
                    n.final = True
                    out.append(n); i += 1; continue
                n.kind = "num"; n.val = val
                if suf in ("k", "m", "md", "mds"):
                    n.scale = {"k": "K", "m": "M", "md": "Md", "mds": "Md"}[suf]
                    n.val = val * {"K": 1000, "M": 10 ** 6, "Md": 10 ** 9}[n.scale]
                out.append(n)
                cur = m.group("cur1") or (suf if suf in "€$£" and suf else None)
                if cur:
                    c = Tok(cur, "", src=[], sent_start=False)
                    c.trail = n.trail; n.trail = ""
                    out.append(c)
                elif suf == "%":
                    c = Tok("%", n.trail, src=[]); n.trail = ""
                    out.append(c)
                elif suf == "x":
                    n.kind = "w"; n.text = "x" + _fmt_plain(val); n.final = True
                elif suf == "h":
                    n.kind = "w"; n.text = f"{int(val)}h"; n.final = True
                i += 1; continue
        out.append(t); i += 1
    return out


def _neuf_is_number(toks, i):
    prev = toks[i - 1].low() if i > 0 else ""
    nxt = toks[i + 1].low() if i + 1 < len(toks) else ""
    if toks[i].trail and not nxt:
        return False
    if prev in NEUF_BAD_PREV and nxt not in NEUF_OK_NEXT:
        return False
    return nxt in NEUF_OK_NEXT or _nb.is_number_word(nxt)


def apply_number_words(toks):
    out = []
    i = 0
    n = len(toks)
    while i < n:
        t = toks[i]
        if t.kind != "w" or t.final or not _nb.is_number_word(t.text):
            out.append(t); i += 1; continue
        # un nombre ne traverse pas une ponctuation : on borne la fenêtre
        window = []
        j = i
        while j < n and toks[j].kind == "w" and not toks[j].final and _nb.is_number_word(toks[j].text):
            window.append(toks[j].text)
            j += 1
            if toks[j - 1].trail:
                break
        value, used = _nb.parse_run(window)
        if not used:
            out.append(t); i += 1; continue
        low = t.low()
        if used == 1:
            nxt = toks[i + 1].low() if i + 1 < n else ""
            if low == "neuf" and not _neuf_is_number(toks, i):
                out.append(t); i += 1; continue
            if low == "mille" and nxt in MILLE_IDIOMS:
                out.append(t); i += 1; continue
            if low in ("cent", "cents") and (i > 0 and toks[i - 1].low() == "pour"):
                out.append(t); i += 1; continue          # "pour cent" traité par la règle %
        last = toks[i + used - 1]
        num = Tok(" ".join(x.text for x in toks[i:i + used]), last.trail,
                  src=_merge(*toks[i:i + used]), sent_start=t.sent_start)
        num.kind = "num"; num.val = Decimal(value); num.spoken = True
        # "trois millions", "un milliard et demi"… : on garde l'échelle pour un rendu compact
        said = {p for x in toks[i:i + used] for p in x.low().split("-")}
        for unit_words, scale, div in ((("milliard", "milliards"), "Md", 10 ** 9),
                                       (("million", "millions"), "M", 10 ** 6)):
            if said & set(unit_words) and value % (div // 100) == 0:
                num.scale = scale
                break
        out.append(num)
        i += used
    return out


def apply_scales(toks):
    """'20' + 'mille' -> 20000 ; '3' + 'millions' -> échelle M ; '20' + 'k' -> échelle K."""
    out = []
    i = 0
    while i < len(toks):
        t = toks[i]
        nxt = toks[i + 1] if i + 1 < len(toks) else None
        if t.kind == "num" and nxt is not None and nxt.kind == "w" and not t.trail and not nxt.final:
            low = nxt.low()
            scale = None
            if low == "mille" and t.val < 1000 and t.scale is None:
                t.val *= 1000
            elif low in ("million", "millions") and t.scale is None:
                scale = "M"; t.val *= 10 ** 6
            elif low in ("milliard", "milliards") and t.scale is None:
                scale = "Md"; t.val *= 10 ** 9
            elif low in ("k", "ka") and t.scale is None and t.val < 1000:
                scale = "K"; t.val *= 1000
            else:
                out.append(t); i += 1; continue
            t.scale = scale or t.scale
            t.src = _merge(t, nxt); t.trail = nxt.trail
            out.append(t); i += 2; continue
        out.append(t); i += 1
    return out


# ── mise en forme des valeurs ──────────────────────────────────────────────────────────────

def _group(n: int) -> str:
    s = str(abs(n))
    parts = []
    while len(s) > 3:
        parts.insert(0, s[-3:]); s = s[:-3]
    parts.insert(0, s)
    return ("-" if n < 0 else "") + NBSP.join(parts)


def _fmt_plain(val: Decimal, group: bool = True) -> str:
    """12345.5 -> '12 345,5' (virgule décimale, milliers en espace insécable)."""
    val = val.normalize() if val == val.to_integral() else val
    if val == val.to_integral():
        n = int(val)
        return _group(n) if group else str(n)
    whole = int(val)
    frac = str(val).split(".")[1].rstrip("0")
    return (_group(whole) if group else str(whole)) + ("," + frac if frac else "")


def _fmt_scaled(val: Decimal, scale: str) -> str:
    """3000000,'M' -> '3M' ; 1500000,'M' -> '1,5M' ; 20000,'K' -> '20K' ; 2e9,'Md' -> '2Md'."""
    div = {"K": 1000, "M": 10 ** 6, "Md": 10 ** 9}[scale]
    return _fmt_plain(val / div, group=False) + scale


def _is_year(tok: Tok, nxt_low: str) -> bool:
    if tok.val != tok.val.to_integral() or tok.scale:
        return False
    n = int(tok.val)
    return 1900 <= n <= 2099 and nxt_low not in CURRENCY and nxt_low not in PERCENT


# ── règle 2 : rangs et listes ──────────────────────────────────────────────────────────────

def apply_sequences(toks):
    out = []
    i = 0
    while i < len(toks):
        t = toks[i]
        nxt = toks[i + 1] if i + 1 < len(toks) else None
        if t.kind == "w" and not t.final and nxt is not None and not t.trail:
            low = t.low()
            n_val = None
            if nxt.kind == "num" and nxt.val == nxt.val.to_integral() and not nxt.scale:
                n_val = int(nxt.val)
            elif nxt.kind == "w" and nxt.low() in ("un", "une"):
                n_val = 1
            if n_val is not None and low in ("numéro", "numero", "n°", "no"):
                m = Tok(f"n°{n_val}", nxt.trail, src=_merge(t, nxt), sent_start=t.sent_start)
                m.final = True
                out.append(m); i += 2; continue
            if n_val == 1 and nxt.kind == "w" and low in SEQ_NOUNS:
                # "étape une" -> "étape 1" (le rang, pas l'article)
                after = toks[i + 2].low() if i + 2 < len(toks) else ""
                if nxt.trail or after == "" or not after[:1].isalpha() or after in (
                        "c'est", "est", "on", "tu", "vous", "je", "il", "elle", "la", "le"):
                    out.append(t)
                    one = Tok("1", nxt.trail, src=nxt.src); one.final = True
                    out.append(one); i += 2; continue
        out.append(t); i += 1
    return out


# ── règles 3-6 : argent, %, multiplicateurs, heures ────────────────────────────────────────

def _currency_at(toks, i):
    """Devise à partir de toks[i] : ('€', nb_jetons) — gère 'euros', \"d'euros\", 'de dollars',
    'francs CFA', 'francs suisses'. Sinon (None, 0)."""
    if i >= len(toks):
        return None, 0
    t = toks[i]
    if t.kind != "w" or t.final:
        return None, 0
    low = t.low()
    if low in CURRENCY:
        return CURRENCY[low], 1
    m = re.match(r"^d'(.+)$", low)
    if m and m.group(1) in CURRENCY:
        return CURRENCY[m.group(1)], 1
    if low == "de" and i + 1 < len(toks) and toks[i + 1].low() in CURRENCY and not t.trail:
        return CURRENCY[toks[i + 1].low()], 2
    if low in ("franc", "francs") and i + 1 < len(toks) and not t.trail:
        nxt = toks[i + 1].low()
        if nxt in ("cfa", "fcfa"):
            return "FCFA", 2
        if nxt in ("suisse", "suisses"):
            return "CHF", 2
    return None, 0


def apply_units(toks):
    out = []
    i = 0
    n = len(toks)
    while i < n:
        t = toks[i]
        # "fois dix" / "x 10" -> x10
        if (t.kind == "w" and not t.final and not t.trail and t.low() in ("fois", "x", "×")
                and i + 1 < n and toks[i + 1].kind == "num" and not toks[i + 1].scale
                and not (i > 0 and out and out[-1].kind == "num")):
            num = toks[i + 1]
            m = Tok("x" + _fmt_plain(num.val, group=False), num.trail, src=_merge(t, num),
                    sent_start=t.sent_start)
            m.final = True
            out.append(m); i += 2; continue
        if t.kind != "num":
            out.append(t); i += 1; continue
        if t.trail and not any(c in "?!" for c in t.trail) and any(c in ".;:…" for c in t.trail):
            out.append(t); i += 1; continue           # fin de phrase : pas d'unité derrière
        # argent
        sym, used = _currency_at(toks, i + 1)
        if sym and not any(c in ".;:…?!" for c in t.trail):
            last = toks[i + used]
            if t.scale:
                body = _fmt_scaled(t.val, t.scale) + ("" if len(sym) == 1 else NBSP) + sym
            else:
                body = _fmt_plain(t.val) + NBSP + sym
            m = Tok(body, last.trail, src=_merge(t, *toks[i + 1:i + 1 + used]),
                    sent_start=t.sent_start)
            m.final = True
            out.append(m); i += 1 + used; continue
        nxt = toks[i + 1] if i + 1 < n else None
        nlow = nxt.low() if (nxt is not None and nxt.kind == "w" and not nxt.final) else ""
        clean_join = not t.trail
        # pourcentage : "pour cent" / "pourcent" / "%"
        if clean_join and nlow == "pour" and i + 2 < n and toks[i + 2].low() in ("cent", "cents"):
            last = toks[i + 2]
            m = Tok(_fmt_plain(t.val) + NBSP + "%", last.trail, src=_merge(t, nxt, last),
                    sent_start=t.sent_start)
            m.final = True
            out.append(m); i += 3; continue
        if clean_join and nlow in PERCENT:
            m = Tok(_fmt_plain(t.val) + NBSP + "%", nxt.trail, src=_merge(t, nxt),
                    sent_start=t.sent_start)
            m.final = True
            out.append(m); i += 2; continue
        # heures : "18 heures 30" -> 18h30 ; "3 heures" -> 3h
        if clean_join and nlow in ("heure", "heures", "h") and t.val == t.val.to_integral() \
                and not t.scale and t.val < 1000:
            used_toks = [t, nxt]
            body = f"{int(t.val)}h"
            trail = nxt.trail
            k = i + 2
            if (not nxt.trail and k < n and toks[k].kind == "num" and not toks[k].scale
                    and toks[k].val == toks[k].val.to_integral() and 0 < toks[k].val < 60):
                minutes = toks[k]
                after = toks[k + 1].low() if k + 1 < n else ""
                if not _currency_at(toks, k + 1)[0] and after not in PERCENT and after not in (
                        "fois", "personnes", "clients", "clientes", "ans", "jours", "mois"):
                    body += f"{int(minutes.val):02d}"
                    used_toks.append(minutes); trail = minutes.trail; k += 1
                    if not minutes.trail and k < n and toks[k].low() in ("minute", "minutes"):
                        used_toks.append(toks[k]); trail = toks[k].trail; k += 1
            m = Tok(body, trail, src=_merge(*used_toks), sent_start=t.sent_start)
            m.final = True
            out.append(m); i = k; continue
        if clean_join and nlow in ("minute", "minutes") and not t.scale:
            m = Tok(_fmt_plain(t.val) + NBSP + "min", nxt.trail, src=_merge(t, nxt),
                    sent_start=t.sent_start)
            m.final = True
            out.append(m); i += 2; continue
        out.append(t); i += 1
    return out


# ── règle 7 : rendu des nombres restants ───────────────────────────────────────────────────

def merge_ranges(toks):
    """'deux trois fois' -> '2-3 fois' : deux petits entiers consécutifs dits à la suite."""
    out = []
    for t in toks:
        prev = out[-1] if out else None
        if (prev is not None and prev.kind == "num" and t.kind == "num" and not prev.trail
                and prev.spoken and t.spoken and not prev.scale and not t.scale
                and prev.val == prev.val.to_integral() and t.val == t.val.to_integral()
                and 1 <= prev.val < 10 and t.val == prev.val + 1):
            prev.text = f"{int(prev.val)}-{int(t.val)}"
            prev.kind = "w"; prev.final = True
            prev.src = _merge(prev, t); prev.trail = t.trail
            continue
        out.append(t)
    return out


def render_numbers(toks):
    for i, t in enumerate(toks):
        if t.kind != "num":
            continue
        nxt_low = toks[i + 1].low() if i + 1 < len(toks) else ""
        if t.scale == "K":
            t.text = _fmt_scaled(t.val, "K")
        elif t.scale in ("M", "Md"):
            unit, div = ("million", 10 ** 6) if t.scale == "M" else ("milliard", 10 ** 9)
            q = t.val / div
            if t.spoken and q != q.to_integral():
                # "deux millions cinq cent mille abonnés" : pas de "d'" dit, on écrit les chiffres
                t.text = _fmt_plain(t.val)
            else:
                t.text = _fmt_plain(q, group=False) + NBSP + unit + ("s" if q >= 2 else "")
        elif _is_year(t, nxt_low):
            t.text = str(int(t.val))
        else:
            t.text = _fmt_plain(t.val)
        t.kind = "w"; t.final = True
    return toks


# ── règle 8 : majuscules ───────────────────────────────────────────────────────────────────

_VOCAB_CACHE = None


def user_vocabulary() -> dict:
    """Noms propres de la marque (une entrée par ligne, graphie exacte) — clé en minuscules.
    Lus dans : $VIBE_VOCAB, ~/.config/vibe-editing/vocabulaire.txt, <dépôt>/brand/vocabulaire.txt"""
    global _VOCAB_CACHE
    if _VOCAB_CACHE is not None:
        return _VOCAB_CACHE
    paths = []
    if os.environ.get("VIBE_VOCAB"):
        paths.append(Path(os.environ["VIBE_VOCAB"]))
    paths.append(Path.home() / ".config" / "vibe-editing" / "vocabulaire.txt")
    if _ROOT:
        paths.append(_ROOT.parent.parent / "brand" / "vocabulaire.txt")
        paths.append(_ROOT / "config" / "vocabulaire.txt")
    vocab = {}
    for p in paths:
        try:
            for line in p.read_text(encoding="utf-8").splitlines():
                line = line.split("#", 1)[0].strip()
                if line:
                    vocab.setdefault(line.lower(), line)
        except OSError:
            continue
    _VOCAB_CACHE = vocab
    return vocab


def _zipf(word: str):
    try:
        from wordfreq import zipf_frequency
        return zipf_frequency(word, "fr")
    except Exception:
        return None


def _case_word(word: str, sent_start: bool, evidence: set, punctuated: bool) -> str:
    """Graphie finale d'un mot simple (sans élision)."""
    low = word.lower()
    vocab = user_vocabulary()
    if low in vocab:
        return vocab[low]
    if low in ACRONYMS:
        return ACRONYMS[low]
    if low in PROPER:
        return PROPER[low]
    letters = [c for c in word if c.isalpha()]
    if not letters:
        return word
    if len(letters) >= 2 and all(c.isupper() for c in letters):
        return word                                   # sigle écrit en capitales par la transcription
    if any(c.isupper() for c in word[1:]) and not word.isupper():
        return word                                   # casse interne : iPhone, McKinsey, TikTok
    if word[:1].isupper():
        if not sent_start and punctuated:
            return word                               # majuscule en milieu de phrase = nom propre
        if low in evidence:
            return word                               # vu ailleurs en nom propre dans ce texte
        z = _zipf(low)
        if z is not None and z < 1.8 and len(low) > 3:
            return word                               # mot très rare en début de phrase : nom propre
    return low


def apply_capitalization(toks):
    punctuated = any(any(c in _TERMINAL for c in t.trail) for t in toks)
    evidence = set()
    if punctuated:
        for t in toks:
            if t.kind == "w" and not t.final and not t.sent_start and t.raw[:1].isupper():
                core = _ELISION_RE.sub(r"\2", t.raw)
                for part in re.split(r"[\s\-]", core):
                    if part[:1].isupper():
                        evidence.add(part.lower())
    for t in toks:
        if t.final or t.kind != "w":
            continue
        if _PROTECTED_RE.match(t.text):
            t.text = t.text.lower()
            continue
        m = _ELISION_RE.match(t.text)
        head, body = (m.group(1).lower(), m.group(2)) if m else ("", t.text)
        # une élision en tête annule le statut "début de phrase" pour le mot qui suit (L'IA, D'Instagram)
        start = t.sent_start and not head
        parts = re.split(r"([\s\-])", body)
        for k, part in enumerate(parts):
            if part in (" ", "-", "") or part.isspace():
                continue
            is_first = (k == 0)
            cased = _case_word(part, start and is_first, evidence, punctuated)
            if head and is_first and t.sent_start and cased[:1].isupper() and cased == part \
                    and part.lower() not in evidence and part.lower() not in PROPER \
                    and part.lower() not in user_vocabulary() and not part.isupper() \
                    and not any(c.isupper() for c in part[1:]):
                cased = part.lower()                  # "L'Argent" en début de phrase -> l'argent
            parts[k] = cased
        t.text = head + "".join(parts)
    return toks


# ── règle 9 : ponctuation ──────────────────────────────────────────────────────────────────

def apply_punctuation(toks, hints: bool = False):
    """Ponctuation affichée : seuls ? et ! restent. Avec hints=True (mode mots horodatés), un
    point ou une virgule est gardé EN FIN DE JETON comme simple repère de découpage : le moteur
    de rendu coupe l'écran à cet endroit puis masque le signe (generate_spice.disp)."""
    spaced = _option("espace_avant_ponctuation", True)
    for t in toks:
        keep = ""
        for c in t.trail:
            if c in "?!" and c not in keep:
                keep += c
        hint = ""
        if hints and not keep:
            if any(c in ".…;:" for c in t.trail):
                hint = "."
            elif "," in t.trail:
                hint = ","
        t.trail = (((NBSP if spaced else "") + keep) if keep else "") + hint
    return toks


# ── pipeline ───────────────────────────────────────────────────────────────────────────────

def _run(toks, hints: bool = False):
    toks = drop_hesitations(toks)
    toks = apply_literals(toks)
    toks = apply_number_words(toks)
    toks = apply_scales(toks)
    toks = apply_sequences(toks)
    toks = apply_units(toks)
    toks = merge_ranges(toks)
    toks = render_numbers(toks)
    toks = apply_capitalization(toks)
    toks = apply_punctuation(toks, hints=hints)
    return [t for t in toks if (t.text + t.trail) != ""]


def format_caption_text(text: str) -> str:
    if not text or not text.strip():
        return ""
    toks = _run(_tokens_from(text.split()))
    return " ".join(t.text + t.trail for t in toks).strip()


def format_words(words):
    """Applique les règles à une liste de mots horodatés en préservant le minutage : un jeton
    fusionné (nombre composé, somme d'argent, %) prend le début de son premier mot source et la
    fin de son dernier. Ne renvoie jamais d'horodatage vide."""
    if not words:
        return []
    toks = _run(_tokens_from([(w.get("word") or "") for w in words]), hints=True)
    n_in = len(words)
    result = []
    prev_end = None
    for t in toks:
        text = t.text + t.trail
        src = [s for s in t.src if 0 <= s < n_in]
        start = end = None
        hi = None
        if src:
            lo, hi = min(src), max(src)
            start = words[lo].get("start")
            end = words[hi].get("end")
        if start is None:
            start = prev_end if prev_end is not None else (words[0].get("start") or 0.0)
        if end is None or end <= start:
            nxt = words[hi + 1].get("start") if (hi is not None and hi + 1 < n_in) else None
            end = nxt if (nxt is not None and nxt > start) else start + 0.01
        result.append({"word": text, "start": start, "end": end})
        prev_end = end
    return result


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--words":
        data = json.loads(Path(sys.argv[2]).read_text())
        words = data.get("words", data) if isinstance(data, dict) else data
        Path(sys.argv[3]).write_text(
            json.dumps({"words": format_words(words)}, indent=2, ensure_ascii=False))
        return
    sys.stdout.write(format_caption_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
