"""Project paths that do not depend on the launch directory."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FONT_TITLE = ROOT / "assets" / "fonts" / "PAC-FONT.TTF"
FONT_PIXEL = ROOT / "assets" / "fonts" / "Pixel-Game.otf"
