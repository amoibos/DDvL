"""The game: python -m laas [--ordner PATH] [--spielstaende PATH]"""
import argparse
from pathlib import Path

from . import loader
from .game import Game
from .window import Window

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser(prog="laas", description="Die Drachen von Laas")
    parser.add_argument("--ordner", type=Path, default=ROOT / "original", help="Ordner mit den DOS-Dateien")
    parser.add_argument("--spielstaende", type=Path, default=ROOT / "saves")
    options = parser.parse_args()
    try:
        data = loader.load(options.ordner)
    except FileNotFoundError as missing:
        parser.error(f"{missing.filename} fehlt (siehe original/LIESMICH.md)")
    Window(Game(data), options.ordner, options.spielstaende).run()


if __name__ == "__main__":
    main()
