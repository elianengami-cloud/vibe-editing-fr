"""Suites livrées dans les skills, rattachées à la commande documentée `pytest tests -q`.

Avant, deux suites vivaient hors de `tests/` et n'étaient jamais lancées : la spec des
sous-titres anglais (caption-clips) a ainsi échoué en silence. Chacune tourne ici dans un
processus séparé, avec son propre `VIBE_LANG`, pour ne pas polluer les autres tests.

Lancer :  python3 -m pytest tests/test_skill_suites.py -q
"""
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUITES = {
    "sous-titres (spec anglaise)": ROOT / "skills" / "caption-clips" / "scripts" / "test_spice_format.py",
    "livraison Frame.io + Monday": ROOT / "skills" / "monday" / "scripts" / "test_delivery.py",
}


class SkillSuites(unittest.TestCase):
    def test_suites_passent(self):
        for label, script in SUITES.items():
            with self.subTest(suite=label):
                self.assertTrue(script.is_file(), f"suite introuvable : {script}")
                env = {k: v for k, v in os.environ.items() if k != "VIBE_LANG"}
                proc = subprocess.run(
                    [sys.executable, str(script)], cwd=script.parent, env=env,
                    capture_output=True, text=True, timeout=300,
                )
                self.assertEqual(
                    proc.returncode, 0,
                    f"{label} échoue :\n{proc.stdout[-3000:]}\n{proc.stderr[-3000:]}",
                )


if __name__ == "__main__":
    unittest.main()
