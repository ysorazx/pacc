from src.pacman.config.loader import FilterValidateExtract
from src.pacman.app import Game
from argparse import ArgumentParser
from pathlib import Path


class Parse_arguments:
    def __init__(self):
        self.Parser = ArgumentParser("pacman", "pacman.py config.json", "pacman game")
        self.Parser.add_argument("config")

    def run(self):
        args = self.Parser.parse_args()
        path = Path(args.config)
        return path


def main():
    parcer = Parse_arguments()
    path = parcer.run()
    f_v_e = FilterValidateExtract(path)
    data = f_v_e.prossess()
    game = Game(data)
    game.run()


if __name__ == "__main__":
    main()
