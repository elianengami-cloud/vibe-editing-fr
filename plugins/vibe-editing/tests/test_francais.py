"""Édition française : langue, nombres, mise en forme des sous-titres, coupe et audits.

Lancer :  python3 -m pytest tests/test_francais.py -q
"""
import importlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHARED = ROOT / "lib" / "_shared"
CAPTIONS = ROOT / "skills" / "caption-clips" / "scripts"
for path in (str(SHARED), str(CAPTIONS), str(ROOT)):
    if path not in sys.path:
        sys.path.insert(0, path)

NB = " "


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class LangueTests(unittest.TestCase):
    def setUp(self):
        self.old = os.environ.get("VIBE_LANG")
        os.environ["VIBE_LANG"] = "fr"
        import lang
        self.lang = importlib.reload(lang)

    def tearDown(self):
        if self.old is None:
            os.environ.pop("VIBE_LANG", None)
        else:
            os.environ["VIBE_LANG"] = self.old

    def test_le_francais_est_la_langue_livree(self):
        os.environ.pop("VIBE_LANG", None)
        shipped = json.loads((ROOT / "config" / "language.json").read_text())
        self.assertEqual(shipped["language"], "fr")

    def test_variable_d_environnement_prioritaire(self):
        os.environ["VIBE_LANG"] = "en"
        self.assertEqual(self.lang.code(), "en")
        self.assertEqual(self.lang.asr_language(), "en")
        self.assertEqual(self.lang.pick("single_fillers", {"um"}), {"um"})
        os.environ["VIBE_LANG"] = "fr-FR"
        self.assertEqual(self.lang.code(), "fr")

    def test_langue_inconnue_retombe_sur_le_defaut(self):
        os.environ["VIBE_LANG"] = "klingon"
        self.assertIn(self.lang.code(), self.lang.SUPPORTED)

    def test_norm_garde_les_accents(self):
        self.assertEqual(self.lang.norm("Événement,"), "événement")
        self.assertEqual(self.lang.norm("qu’est-ce"), "qu'est-ce")
        self.assertEqual(self.lang.strip_elision("l'argent"), "argent")
        self.assertEqual(self.lang.head("Qu'on"), "qu'")

    def test_tables_francaises(self):
        self.assertIn("euh", self.lang.pick("single_fillers", set()))
        self.assertIn("et", self.lang.pick("hard_midclause", set()))
        self.assertTrue(self.lang.regex("winddown_regex", "x").search("Voilà, merci beaucoup."))

    def test_gardes_des_tics(self):
        self.assertTrue(self.lang.filler_guarded("vous savez", None, "que"))
        self.assertTrue(self.lang.filler_guarded("alors", None, "que"))
        self.assertTrue(self.lang.filler_guarded("voilà", None, "pourquoi"))
        self.assertTrue(self.lang.filler_guarded("tu sais", "si", "faire"))
        self.assertFalse(self.lang.filler_guarded("tu vois", "ça", "il"))
        os.environ["VIBE_LANG"] = "en"
        self.assertFalse(self.lang.filler_guarded("vous savez", None, "que"))


class NombresTests(unittest.TestCase):
    def setUp(self):
        import nombres_fr
        self.nb = nombres_fr

    def test_lecture(self):
        cases = {
            "quatre-vingt-dix-sept": 97, "deux mille vingt-quatre": 2024, "soixante et onze": 71,
            "vingt et un": 21, "quatre-vingts": 80, "cent": 100, "deux cents": 200, "mille": 1000,
            "trois cent mille": 300000, "un million": 10 ** 6, "dix-sept": 17,
            "deux millions cinq cent mille": 2500000, "nonante-neuf": 99, "septante": 70,
            "mille neuf cent quatre-vingt-dix-neuf": 1999, "trois milliards": 3 * 10 ** 9,
        }
        for text, value in cases.items():
            self.assertEqual(self.nb.words_to_int(text), value, text)

    def test_un_seul_n_est_pas_un_nombre(self):
        self.assertEqual(self.nb.parse_run(["un", "client"]), (None, 0))
        self.assertEqual(self.nb.parse_run(["et", "un"]), (None, 0))

    def test_arret_grammatical(self):
        self.assertEqual(self.nb.parse_run(["deux", "trois", "fois"]), (2, 1))
        self.assertEqual(self.nb.parse_run(["vingt", "et", "des"]), (20, 1))
        self.assertEqual(self.nb.parse_run(["mille", "mille"]), (1000, 1))
        self.assertEqual(self.nb.parse_run(["trois", "cent", "mille", "euros"]), (300000, 3))

    def test_aller_retour(self):
        for n in list(range(0, 1200)) + [1999, 2024, 80000, 200000, 10 ** 6, 2500300, 10 ** 9 + 71]:
            self.assertEqual(self.nb.words_to_int(self.nb.int_to_words(n)), n, n)


class SousTitresTests(unittest.TestCase):
    def setUp(self):
        self.old = os.environ.get("VIBE_LANG")
        os.environ["VIBE_LANG"] = "fr"
        os.environ.pop("VIBE_FR_ESPACE_AVANT_PONCTUATION", None)
        os.environ["VIBE_VOCAB"] = os.devnull
        import spice_format_fr
        self.fr = importlib.reload(spice_format_fr)
        self.f = self.fr.format_caption_text

    def tearDown(self):
        os.environ.pop("VIBE_VOCAB", None)
        os.environ.pop("VIBE_FR_ESPACE_AVANT_PONCTUATION", None)
        if self.old is None:
            os.environ.pop("VIBE_LANG", None)
        else:
            os.environ["VIBE_LANG"] = self.old

    def check(self, source, expected):
        self.assertEqual(self.f(source), expected.replace("~", NB), source)

    def test_minuscules_et_ponctuation(self):
        self.check("Euh, ce n'est pas que les gens n'achètent pas. Ils n'achètent pas chez toi !",
                   "ce n'est pas que les gens n'achètent pas ils n'achètent pas chez toi~!")
        self.check("Est-ce que tu veux scaler sans t'épuiser ? Vraiment ?",
                   "est-ce que tu veux scaler sans t'épuiser~? vraiment~?")
        self.check("« Tu n'as pas besoin de plus de contenu », dit-elle : tu as besoin d'un modèle.",
                   "tu n'as pas besoin de plus de contenu dit-elle tu as besoin d'un modèle")

    def test_espace_avant_ponctuation_reglable(self):
        os.environ["VIBE_FR_ESPACE_AVANT_PONCTUATION"] = "0"
        self.assertEqual(self.f("Pourquoi ?"), "pourquoi?")

    def test_nombres(self):
        self.check("J'ai généré vingt mille euros en trois jours avec un événement virtuel.",
                   "j'ai généré 20~000~€ en 3 jours avec un événement virtuel")
        self.check("Un client sur deux revient. Une fois sur trois.",
                   "un client sur 2 revient une fois sur 3")
        self.check("Deux trois fois par an, pas plus.", "2-3 fois par an pas plus")
        self.check("Quatre événements par an, soixante-cinq jours de travail.",
                   "4 événements par an 65 jours de travail")

    def test_neuf_et_mille_restent_des_mots_quand_il_le_faut(self):
        self.check("C'est un produit tout neuf, lancé en deux mille vingt-quatre.",
                   "c'est un produit tout neuf lancé en 2024")
        self.check("Elle a neuf clients.", "elle a 9 clients")
        self.check("Mille mercis !", "mille mercis~!")

    def test_argent(self):
        self.check("On est passé de sept cent mille dollars à trois millions d'euros.",
                   "on est passé de 700~000~$ à 3M€")
        self.check("Le ticket coûte quarante-sept dollars.", "le ticket coûte 47~$")
        self.check("Tu peux faire 100€ ou $100 ou 20K par mois.", "tu peux faire 100~€ ou 100~$ ou 20K par mois")
        self.check("Tu vas faire 20 000 € par mois.", "tu vas faire 20~000~€ par mois")
        self.check("Trois cent mille francs CFA, ou cinq cents francs suisses.",
                   "300~000~FCFA ou 500~CHF")
        self.check("Un milliard de vues et 1,5 million par an.", "1~milliard de vues et 1,5~million par an")

    def test_pourcentages_multiplicateurs_heures(self):
        self.check("Trente-trois pour cent des participantes achètent.", "33~% des participantes achètent")
        self.check("Quatre-vingt-dix-sept pourcent de rétention, 50% de marge.",
                   "97~% de rétention 50~% de marge")
        self.check("Soit fois quatre, ou 10x.", "soit x4 ou x10")
        self.check("Rendez-vous à dix-huit heures trente.", "rendez-vous à 18h30")
        self.check("Ça dure trente minutes.", "ça dure 30~min")

    def test_rangs(self):
        self.check("Numéro un : arrête de poster tous les jours. Étape une, clarifie ton offre.",
                   "n°1 arrête de poster tous les jours étape 1 clarifie ton offre")

    def test_noms_propres_et_sigles(self):
        self.check("Rendez-vous sur Instagram, Eliane vous attend.", "rendez-vous sur Instagram Eliane vous attend")
        self.check("L'IA change tout. Ton CEO le sait, ton KPI aussi.",
                   "l'IA change tout ton CEO le sait ton KPI aussi")
        self.check("Dieu m'a donné cette vision, Jessica. Et Paris m'attend.",
                   "Dieu m'a donné cette vision Jessica et Paris m'attend")
        self.check("Le roi est mort. Notre ROI explose.", "le roi est mort notre ROI explose")

    def test_vocabulaire_de_marque(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as handle:
            handle.write("# noms de la marque\nMastermind Scale\nscale\n")
        try:
            os.environ["VIBE_VOCAB"] = handle.name
            fr = importlib.reload(self.fr)
            self.assertIn("mastermind scale", fr.user_vocabulary())
        finally:
            os.unlink(handle.name)

    def test_horodatage_preserve(self):
        words = [{"word": "Vingt", "start": 0.0, "end": 0.3}, {"word": "mille", "start": 0.3, "end": 0.6},
                 {"word": "euros,", "start": 0.6, "end": 1.0}, {"word": "euh", "start": 1.0, "end": 1.2},
                 {"word": "voilà.", "start": 1.2, "end": 1.5}, {"word": "Pourquoi", "start": 2.0, "end": 2.4},
                 {"word": "?", "start": 2.4, "end": 2.5}]
        out = self.fr.format_words(words)
        self.assertEqual([w["word"] for w in out], [f"20{NB}000{NB}€,", "voilà.", f"pourquoi{NB}?"])
        self.assertEqual((out[0]["start"], out[0]["end"]), (0.0, 1.0))
        self.assertEqual((out[1]["start"], out[1]["end"]), (1.2, 1.5))
        for w in out:
            self.assertIsNotNone(w["start"])
            self.assertGreater(w["end"], w["start"])

    def test_spice_format_delegue_au_francais(self):
        import spice_format
        spice_format = importlib.reload(spice_format)
        self.assertEqual(spice_format.format_caption_text("Vingt mille euros."), f"20{NB}000{NB}€")
        os.environ["VIBE_LANG"] = "en"
        self.assertEqual(spice_format.format_caption_text("two thousand dollars."), "$2,000")

    def test_entrees_vides(self):
        self.assertEqual(self.f(""), "")
        self.assertEqual(self.fr.format_words([]), [])
        self.assertEqual(self.f("Euh..."), "")


class CoupeTests(unittest.TestCase):
    """Mots parasites et fins de phrase."""

    def setUp(self):
        self.old = os.environ.get("VIBE_LANG")
        os.environ["VIBE_LANG"] = "fr"
        self.fillers = load(ROOT / "skills/edit/scripts/detect_fillers.py", "detect_fillers_fr")
        self.ending = load(SHARED / "ending_check.py", "ending_check_fr")

    def tearDown(self):
        if self.old is None:
            os.environ.pop("VIBE_LANG", None)
        else:
            os.environ["VIBE_LANG"] = self.old

    @staticmethod
    def words(text, gaps=None):
        gaps = gaps or {}
        out, t = [], 0.0
        for i, w in enumerate(text.split()):
            t += gaps.get(i, 0.02)
            out.append({"word": w, "start": round(t, 3), "end": round(t + 0.25, 3)})
            t += 0.25
        return out

    def matches(self, text, gaps=None):
        return [c["match"] for c in self.fillers.detect(self.words(text, gaps), 0.04, 0.08)]

    def test_hesitations_coupees(self):
        self.assertEqual(self.matches("je pense euh que c'est bien"), ["euh"])

    def test_tic_coupe_mais_usage_reel_garde(self):
        self.assertIn("tu vois", self.matches("c'est simple tu vois il suffit de vendre"))
        self.assertEqual(self.matches("vous savez que le marché change"), [])
        self.assertEqual(self.matches("tu sais pourquoi ça marche"), [])

    def test_debut_de_phrase_uniquement(self):
        self.assertIn("[sent-init] du coup", self.matches("Du coup j'ai lancé mon offre."))
        self.assertEqual(self.matches("j'ai lancé du coup mon offre"), [])
        self.assertEqual(self.matches("Alors que tout le monde poste"), [])
        self.assertEqual(self.matches("Voilà pourquoi ça marche"), [])

    def test_fin_de_phrase(self):
        ok, _ = self.ending.ends_complete("modèle.", [])
        self.assertTrue(ok)
        ok, reason = self.ending.ends_complete("et", [{"word": "ensuite"}])
        self.assertFalse(ok)
        ok, _ = self.ending.ends_complete("c'est", [{"word": "simple"}])
        self.assertFalse(ok)
        verdict, _ = self.ending.tail_only_verdict([{"word": "tu"}, {"word": "as"}, {"word": "besoin"}, {"word": "de"}])
        self.assertEqual(verdict, "fail")
        verdict, _ = self.ending.tail_only_verdict([{"word": "d'un"}, {"word": "modèle."}])
        self.assertEqual(verdict, "ok")

    def test_les_accents_ne_sont_pas_effaces(self):
        self.assertEqual(self.ending._norm("Événement,"), "événement")

    def test_anglais_intact(self):
        os.environ["VIBE_LANG"] = "en"
        en = load(ROOT / "skills/edit/scripts/detect_fillers.py", "detect_fillers_en")
        self.assertIn("um", en.SINGLE_FILLERS)
        self.assertNotIn("euh", en.SINGLE_FILLERS)
        cuts = [c["match"] for c in en.detect(self.words("I think um that you know it works"), 0.04, 0.08)]
        self.assertEqual(cuts, ["um", "you know"])


class AuditTests(unittest.TestCase):
    """Le texte incrusté et le texte dit doivent se comparer à égalité."""

    @classmethod
    def setUpClass(cls):
        cls.old = os.environ.get("VIBE_LANG")
        os.environ["VIBE_LANG"] = "fr"
        cls.check = load(ROOT / "skills/audit-captions/scripts/check.py", "audit_captions_fr")

    @classmethod
    def tearDownClass(cls):
        if cls.old is None:
            os.environ.pop("VIBE_LANG", None)
        else:
            os.environ["VIBE_LANG"] = cls.old

    def test_equivalences(self):
        n = self.check.normalize_tokens
        pairs = [
            ("j'ai généré vingt mille euros en trois jours", f"j'ai généré 20{NB}000{NB}€ en 3 jours"),
            ("trois millions d'euros soit fois quatre", "3M€ soit x4"),
            ("à dix-huit heures trente", "à 18h30"),
            ("trente-trois pour cent", f"33{NB}%"),
            ("vingt K par mois", "20K par mois"),
            ("euh est-ce que ça marche", "est-ce que ça marche"),
        ]
        for spoken, burned in pairs:
            self.assertEqual(n(spoken), n(burned), spoken)

    def test_un_equivaut_a_1(self):
        self.assertTrue(self.check.tokens_equivalent("un", "1"))
        self.assertTrue(self.check.tokens_equivalent("20000", "20000"))


class RenduTests(unittest.TestCase):
    """Découpage des écrans : phrases respectées, pas d'écran fini sur un mot-outil."""

    def cues(self, lang_code):
        words = [{"word": w, "start": s, "end": e} for w, s, e in [
            ("j'ai", 0.0, 0.2), ("généré", 0.22, 0.6), (f"20{NB}000{NB}€", 0.62, 1.2), ("avec", 1.22, 1.4),
            ("un", 1.42, 1.5), ("événement", 1.52, 2.0), ("virtuel", 2.02, 2.4), ("à", 2.42, 2.5),
            (f"47{NB}$.", 2.52, 3.0), (f"33{NB}%", 3.1, 3.6), ("des", 3.62, 3.7),
            ("participantes", 3.72, 4.3), ("ont", 4.32, 4.4), ("rejoint", 4.42, 4.8),
            ("le", 4.82, 4.9), ("Club.", 4.92, 5.3)]]
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            (temp / "w.json").write_text(json.dumps({"words": words}))
            env = dict(os.environ, VIBE_LANG=lang_code)
            subprocess.run([sys.executable, str(CAPTIONS / "generate_spice.py"), str(temp / "w.json"),
                            "--preset", str(ROOT / "skills/caption-clips/presets/spice.json"),
                            "--out", str(temp / "c.ass")], check=True, env=env, capture_output=True)
            import re
            seen = []
            for line in (temp / "c_text.ass").read_text(encoding="utf-8").splitlines():
                if line.startswith("Dialogue"):
                    text = re.sub(r"\{[^}]*\}", "", line.split(",", 9)[9]).strip()
                    if not seen or seen[-1] != text:
                        seen.append(text)
            return seen

    def test_cesure_francaise(self):
        cues = self.cues("fr")
        weak = {"un", "une", "le", "la", "les", "des", "de", "avec", "à", "ont"}
        for cue in cues:
            self.assertNotIn(cue.split(" ")[-1].lower(), weak, cues)
        self.assertFalse(any("$" in c and "%" in c for c in cues), cues)   # deux phrases, deux écrans
        self.assertTrue(all("." not in c and "," not in c.replace("1,5", "") for c in cues), cues)
        self.assertEqual(" ".join(cues).split(), "j'ai généré 20 000 € avec un événement virtuel à "
                         "47 $ 33 % des participantes ont rejoint le Club".split())


if __name__ == "__main__":
    unittest.main()
