"""Ligne de commande : ouvre l'interface, ou chiffre un texte dans le terminal."""

from __future__ import annotations

import argparse
import sys

from .machine import EnigmaMachine


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="enigma",
        description="Simulateur Enigma. Sans argument, ouvre l'interface graphique.",
    )
    parser.add_argument("text", nargs="?", help="texte à chiffrer ou déchiffrer (« - » : stdin)")
    parser.add_argument("--rotors", default="I II III", help="de gauche à droite (%(default)s)")
    parser.add_argument("--reflector", default="UKW B", help="réflecteur (%(default)s)")
    parser.add_argument("--rings", help="anneaux, en lettres (AAA) ou nombres 1-26 (« 1 1 1 »)")
    parser.add_argument("--positions", help="positions initiales, par exemple ABL")
    parser.add_argument("--plugs", default="", help="câbles, par exemple « AM FI NV »")
    return parser


def parse_rings(value: str) -> list[str | int]:
    """« BUL » ou la notation historique « 02 21 12 »."""
    if any(char.isdigit() for char in value):
        return [int(number) - 1 for number in value.split()]
    return list(value)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.text is None:
        try:
            from .gui import run
        except ImportError as error:
            parser.error(f"Tkinter est introuvable ({error}). Voir le README.")
        run()
        return 0
    try:
        machine = EnigmaMachine(
            args.rotors.upper().split(),
            args.reflector.upper(),
            rings=parse_rings(args.rings) if args.rings else None,
            positions=args.positions,
            plugboard=args.plugs,
        )
    except ValueError as error:
        parser.error(str(error))
    text = sys.stdin.read() if args.text == "-" else args.text
    print(machine.encipher(text), end="" if text.endswith("\n") else "\n")
    return 0
