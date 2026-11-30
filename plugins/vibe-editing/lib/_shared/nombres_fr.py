#!/usr/bin/env python3
"""nombres_fr.py — French number words <-> values. Stdlib only, deterministic.

    parse_run(["quatre-vingt-dix-sept"])              -> (97, 1)
    parse_run(["deux", "mille", "vingt-quatre"])      -> (2024, 3)
    parse_run(["trois", "cent", "mille", "euros"])    -> (300000, 3)
    words_to_int("soixante et onze")                  -> 71
    int_to_words(97)                                  -> "quatre-vingt-dix-sept"

Covers France (soixante-dix, quatre-vingts, quatre-vingt-dix) and Belgium / Switzerland
(septante, huitante, octante, nonante). `parse_run` is GREEDY but GRAMMATICAL: it stops as
soon as the next word cannot extend the number, so "deux trois fois" is 2 then 3 (never 5)
and "un" on its own is never a number (it is almost always the article).
"""
from __future__ import annotations

import re

UNITS = {"zéro": 0, "zero": 0, "un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4,
         "cinq": 5, "six": 6, "sept": 7, "huit": 8, "neuf": 9}
TEENS = {"onze": 11, "douze": 12, "treize": 13, "quatorze": 14, "quinze": 15, "seize": 16}
TENS = {"vingt": 20, "vingts": 20, "trente": 30, "quarante": 40, "cinquante": 50,
        "soixante": 60, "septante": 70, "huitante": 80, "octante": 80, "nonante": 90}
HUNDRED = {"cent", "cents"}
THOUSAND = {"mille"}
BIG = {"million": 10 ** 6, "millions": 10 ** 6, "milliard": 10 ** 9, "milliards": 10 ** 9}

_APOS = str.maketrans({"’": "'", "‘": "'"})


def _clean(tok: str) -> str:
    return re.sub(r"[^\w\-']", "", (tok or "").translate(_APOS).lower()).strip("-'")


def is_number_word(tok: str) -> bool:
    """True if EVERY hyphen part of `tok` is a French number word ('quatre-vingt-dix', 'cent')."""
    parts = [p for p in _clean(tok).split("-") if p]
    return bool(parts) and all(
        p in UNITS or p in TEENS or p in TENS or p == "dix" or p in HUNDRED or p in THOUSAND
        or p in BIG or p == "et" for p in parts) and any(p != "et" for p in parts)


class _Group:
    """State machine for one sub-thousand group (0..999)."""

    def __init__(self):
        self.hundreds = 0        # 0 or n*100
        self.sub = 0             # value below 100
        self.state = "start"     # start | unit | tens | sixty | eighty | ten | done | hundred
        self.last_unit = None    # the bare unit just read (to allow 'quatre' + 'vingt')
        self.seen = False
        self.pending_et = False

    @property
    def value(self):
        return self.hundreds + self.sub

    def feed(self, p: str) -> bool:
        """Consume one part. Returns False (state untouched) if it cannot extend the group."""
        st = self.state
        if p == "et":
            if st in ("tens", "sixty") and not self.pending_et:
                self.pending_et = True
                return True
            return False
        if self.pending_et:
            # only "et un / et une" (21, 31, …, 61) and "et onze" (71)
            if p in ("un", "une") and st in ("tens", "sixty"):
                self.sub += 1; self.state = "done"; self.pending_et = False; self.seen = True
                return True
            if p == "onze" and st == "sixty":
                self.sub += 11; self.state = "done"; self.pending_et = False; self.seen = True
                return True
            return False
        if p in UNITS:
            v = UNITS[p]
            if st in ("start", "hundred"):
                if v == 0 and (self.seen or st == "hundred"):
                    return False
                self.sub = v; self.state = "unit"; self.last_unit = v
            elif st in ("tens", "sixty", "eighty"):
                if v == 0:
                    return False
                self.sub += v; self.state = "done"
            elif st == "ten":
                if v not in (7, 8, 9):
                    return False
                self.sub += v; self.state = "done"
            else:
                return False
            self.seen = True
            return True
        if p in TEENS:
            if st in ("start", "hundred"):
                self.sub = TEENS[p]
            elif st in ("sixty", "eighty"):
                self.sub += TEENS[p]
            else:
                return False
            self.state = "done"; self.seen = True
            return True
        if p == "dix":
            if st in ("start", "hundred"):
                self.sub = 10; self.state = "ten"
            elif st in ("sixty", "eighty"):
                self.sub += 10; self.state = "ten"
            else:
                return False
            self.seen = True
            return True
        if p in TENS:
            v = TENS[p]
            if v == 20 and st == "unit" and self.last_unit == 4:      # quatre-vingt(s)
                self.sub = 80; self.state = "eighty"
            elif st in ("start", "hundred"):
                self.sub = v
                self.state = "sixty" if v == 60 else "tens"
            else:
                return False
            self.seen = True
            return True
        if p in HUNDRED:
            if self.hundreds:
                return False
            if st == "start":
                self.hundreds = 100
            elif st == "unit" and self.last_unit and self.last_unit >= 2:
                self.hundreds = self.last_unit * 100; self.sub = 0
            else:
                return False
            self.state = "hundred"; self.last_unit = None; self.seen = True
            return True
        return False


def parse_run(tokens, start: int = 0):
    """Parse the longest grammatical French number starting at tokens[start].

    Returns (value, n_tokens_consumed) or (None, 0). A lone "un"/"une" is NOT a number;
    a lone "et" never starts one. Hyphenated tokens count as ONE token.
    """
    total = 0
    group = _Group()
    consumed = 0
    last_scale = None            # enforces descending scales: milliard > million > mille
    parts_seen = []
    i = start
    while i < len(tokens):
        raw = _clean(tokens[i])
        parts = [p for p in raw.split("-") if p]
        if not parts:
            break
        # try to take the WHOLE token; roll back if any part fails
        snap = (total, group.__dict__.copy(), last_scale, list(parts_seen))
        ok = True
        for p in parts:
            if p in THOUSAND:
                if last_scale is not None and last_scale <= 1000:
                    ok = False; break
                if group.pending_et or (group.seen and group.value == 0):
                    ok = False; break
                total += (group.value if group.seen else 1) * 1000
                group = _Group(); last_scale = 1000
            elif p in BIG:
                scale = BIG[p]
                if last_scale is not None and last_scale <= scale:
                    ok = False; break
                if not group.seen or group.pending_et or group.value == 0:
                    ok = False; break
                total += group.value * scale
                group = _Group(); last_scale = scale
            elif not group.feed(p):
                ok = False; break
            parts_seen.append(p)
        if not ok:
            total, gd, last_scale, parts_seen = snap
            group = _Group(); group.__dict__.update(gd)
            break
        consumed += 1
        i += 1
    if group.pending_et:
        # trailing "et" was not part of the number ("vingt et …" + non-number): give it back
        consumed -= 1
        parts_seen = parts_seen[:-1]
    if consumed <= 0 or not parts_seen:
        return None, 0
    if parts_seen in (["un"], ["une"]):
        return None, 0
    return total + group.value, consumed


def words_to_int(text: str):
    """'soixante et onze' -> 71. Returns None unless the WHOLE text is one number."""
    toks = [t for t in re.split(r"\s+", (text or "").strip()) if t]
    if not toks:
        return None
    if [_clean(t) for t in toks] in (["un"], ["une"]):
        return 1
    value, n = parse_run(toks)
    return value if n == len(toks) else None


_U = ["zéro", "un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix",
      "onze", "douze", "treize", "quatorze", "quinze", "seize", "dix-sept", "dix-huit", "dix-neuf"]
_T = {20: "vingt", 30: "trente", 40: "quarante", 50: "cinquante", 60: "soixante"}


def _below_100(n: int) -> str:
    if n < 20:
        return _U[n]
    if n < 70:
        t, u = divmod(n, 10)
        if u == 0:
            return _T[t * 10]
        return _T[t * 10] + (" et un" if u == 1 else "-" + _U[u])
    if n < 80:
        return "soixante" + (" et onze" if n == 71 else "-" + _U[n - 60])
    if n == 80:
        return "quatre-vingts"
    return "quatre-vingt-" + _U[n - 80]


def _below_1000(n: int) -> str:
    h, r = divmod(n, 100)
    if h == 0:
        return _below_100(r)
    head = "cent" if h == 1 else _U[h] + " cent"
    if r == 0:
        return head + ("s" if h > 1 else "")
    return head + " " + _below_100(r)


def int_to_words(n: int) -> str:
    """97 -> 'quatre-vingt-dix-sept'. Supports 0 … 999 999 999 999."""
    n = int(n)
    if n < 0:
        return "moins " + int_to_words(-n)
    if n < 1000:
        return _below_1000(n)
    out = []
    for scale, sing, plur in ((10 ** 9, "milliard", "milliards"), (10 ** 6, "million", "millions")):
        q, n = divmod(n, scale)
        if q:
            out.append(_below_1000(q) + " " + (sing if q == 1 else plur))
    q, n = divmod(n, 1000)
    if q:
        thousands = "" if q == 1 else _below_1000(q)
        if thousands.endswith("cents") or thousands.endswith("vingts"):
            thousands = thousands[:-1]           # "deux cent mille", "quatre-vingt mille"
        out.append((thousands + " mille").strip())
    if n:
        out.append(_below_1000(n))
    return " ".join(out)


if __name__ == "__main__":
    import sys
    arg = " ".join(sys.argv[1:])
    print(int_to_words(int(arg)) if arg.isdigit() else words_to_int(arg))
