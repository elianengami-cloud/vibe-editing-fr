#!/usr/bin/env python3
"""Vibe Editing — diagnostic de la machine + plan d'installation.

Vérifie ce qui est déjà installé et affiche les commandes EXACTES pour installer
UNIQUEMENT ce qui manque. On le lance, on installe ce qu'il liste, on le relance,
jusqu'à lire PRÊT. Code de sortie 0 = prêt, 1 = quelque chose à installer.
"""
import platform
import shutil, subprocess, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "lib" / "_shared"))
G = "\033[92m"; R = "\033[91m"; Y = "\033[93m"; X = "\033[0m"
def mark(b): return f"{G}OK{X}" if b else f"{R}MANQUANT{X}"
def has(c): return shutil.which(c) is not None
def pyimp(m):
    try: __import__(m); return True
    except Exception: return False

sys_need, pip_need, notes = [], [], []
crit_ok = True

print("\n  Vibe Editing — diagnostic de la machine\n  " + "-" * 44)

# ── langue ──
try:
    import lang
    language = lang.code()
except Exception:
    language = "fr"
label = {"fr": "français", "en": "anglais"}.get(language, language)
print(f"  langue des vidéos        {G}{label}{X}   {Y}(changer : onboard.py language fr|en){X}")
print("  " + "-" * 44)

# ── outils système ──
ffmpeg, ffprobe = has("ffmpeg"), has("ffprobe")
libass = False
if ffmpeg:
    try:
        out = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
        libass = "subtitles" in out
    except Exception:
        pass
print(f"  ffmpeg + libass          {mark(ffmpeg and ffprobe and libass)}")
if not (ffmpeg and ffprobe and libass): sys_need.append("ffmpeg"); crit_ok = False
ytd = has("yt-dlp"); print(f"  yt-dlp (lien vidéo)      {mark(ytd)}")
if not ytd: sys_need.append("yt-dlp"); crit_ok = False
tess = has("tesseract"); print(f"  tesseract (audit)        {mark(tess)}  {Y}(facultatif){X}")
if not tess: sys_need.append("tesseract")
rcl = has("rclone"); print(f"  rclone (Google Drive)    {mark(rcl)}  {Y}(facultatif){X}")
if not rcl: sys_need.append("rclone")

# ── dépendances Python ──
print("  " + "-" * 44)
deps_missing = False
for mod in ["numpy", "cv2", "PIL", "scipy", "librosa", "soundfile", "requests"]:
    ok = pyimp(mod); print(f"  py:{mod:<21} {mark(ok)}")
    if not ok: deps_missing = True; crit_ok = False
if deps_missing: pip_need.append("-r requirements.txt")

# ── ressources livrées ──
print("  " + "-" * 44)
font = any((ROOT / "skills/caption-clips/fonts").glob("*.ttf")) or \
       any((ROOT / "skills/caption-clips/fonts/free_font").glob("*.otf"))
yunet = (ROOT / "skills/horizontal-to-vertical/scripts/yunet.onnx").exists()
print(f"  polices des sous-titres  {mark(font)}")
print(f"  modèle visage (yunet)    {mark(yunet)}")
crit_ok &= font and yunet
if not font: notes.append("polices des sous-titres absentes — retélécharge le kit")
if not yunet: notes.append("modèle visage yunet.onnx absent — retélécharge le kit")

# ── connexions ──
print("  " + "-" * 44)
from vibe_credentials import load_keys
load_keys()
def keyset(name):
    return bool(os.environ.get(name))
aai = keyset("ASSEMBLYAI_API_KEY")
groq = keyset("GROQ_API_KEY")
print(f"  AssemblyAI (transcription) {mark(aai)}   {Y}(obligatoire pour /edit){X}")
print(f"  Gemini (écoute audio)      {mark(keyset('GEMINI_API_KEY'))}   {Y}(recommandé){X}")
print(f"  Groq (audit / secours)     {mark(groq)}   {Y}(facultatif){X}")
crit_ok &= aai
if not aai: notes.append("Ouvre ONBOARDING.md : connecte AssemblyAI avec onboard.py set ASSEMBLYAI_API_KEY")
print(f"  choix éditoriaux           {mark(True)}   {Y}(ton agent ; aucune clé de modèle en plus){X}")

# ── verdict + plan d'installation ──
print("  " + "-" * 44)
if crit_ok:
    print(f"  {G}OUTILS LOCAUX PRÊTS{X} — les connexions gardent leur propre vérification ; lance :  "
          f"/edit <ton lien>   (ou ./bin/vibe-editing \"<lien>\")\n")
    sys.exit(0)

print(f"  {R}PAS ENCORE PRÊT{X} — installe UNIQUEMENT ce qui manque :\n")
if sys_need:
    tools = list(dict.fromkeys(sys_need))
    system = platform.system()
    if system == "Darwin":
        if not has("brew"):
            print("    # Homebrew d'abord : /bin/bash -c \"$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"")
        print(f"    brew install {' '.join(tools)}")
    elif system == "Windows":
        win = {"ffmpeg": "Gyan.FFmpeg", "yt-dlp": "yt-dlp.yt-dlp", "tesseract": "UB-Mannheim.TesseractOCR",
               "rclone": "Rclone.Rclone"}
        for t in tools:
            print(f"    winget install {win[t]}")
    else:
        apt = {"ffmpeg": "ffmpeg", "tesseract": "tesseract-ocr tesseract-ocr-fra", "rclone": "rclone"}
        pkgs = " ".join(apt[t] for t in tools if t in apt)
        if pkgs:
            print(f"    sudo apt-get install -y {pkgs}")
        if "yt-dlp" in tools:
            print("    pip install yt-dlp")
if pip_need:
    print(f"    cd {ROOT} && python3 -m venv .venv && source .venv/bin/activate \\")
    print(f"        && pip install {' '.join(dict.fromkeys(pip_need))}")
for n in notes:
    print(f"    ! {n}")
print(f"\n  Puis relance :  python3 {Path(__file__).name}\n")
sys.exit(1)
