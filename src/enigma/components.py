"""Pièces de la machine : rotors, réflecteur et tableau de connexions.

En interne, une lettre est un entier de 0 (A) à 25 (Z). Chaque pièce est une permutation
précalculée : la traverser revient à lire une case de table.
"""

from __future__ import annotations

from collections.abc import Iterable

from .catalog import GREEK_ROTORS, REFLECTORS, ROTORS, THIN_REFLECTORS

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
SIZE = len(ALPHABET)


def to_index(value: str | int) -> int:
    """Convertit une lettre (« C ») ou un indice (2) en indice de 0 à 25."""
    if isinstance(value, str) and len(value) == 1 and value.upper() in ALPHABET:
        return ALPHABET.index(value.upper())
    if isinstance(value, int) and not isinstance(value, bool) and 0 <= value < SIZE:
        return value
    raise ValueError(f"Lettre A-Z ou entier 0-25 attendu, reçu {value!r}.")


class Rotor:
    """Rotor câblé, avec son réglage d'anneau (Ringstellung) et sa position courante."""

    def __init__(self, name: str, ring: str | int = 0, position: str | int = 0) -> None:
        spec = ROTORS.get(name) or GREEK_ROTORS.get(name)
        if spec is None:
            raise ValueError(f"Rotor inconnu : {name!r}.")
        self.name = name
        self.ring = to_index(ring)
        self.position = to_index(position)
        self._notches = frozenset(map(ALPHABET.index, spec.notches))
        self._forward, self._backward = self._build_tables(spec.wiring)

    def _build_tables(self, wiring: str) -> tuple[list[bytes], list[bytes]]:
        """Précalcule les deux sens de traversée pour chacune des 26 positions.

        Un rotor décalé de `shift` crans reçoit le courant sur le contact `i + shift`, et
        le contact de sortie est lui aussi décalé : sortie = câblage[i + shift] - shift.
        """
        forward, backward = [], []
        for position in range(SIZE):
            shift = position - self.ring
            table = [
                (ALPHABET.index(wiring[(i + shift) % SIZE]) - shift) % SIZE for i in range(SIZE)
            ]
            forward.append(bytes(table))
            backward.append(bytes(map(table.index, range(SIZE))))
        return forward, backward

    @property
    def at_notch(self) -> bool:
        """Vrai si le prochain pas de ce rotor entraîne aussi son voisin de gauche."""
        return self.position in self._notches

    @property
    def forward(self) -> bytes:
        """Permutation de l'aller (de droite à gauche) à la position courante."""
        return self._forward[self.position]

    @property
    def backward(self) -> bytes:
        """Permutation du retour (de gauche à droite) à la position courante."""
        return self._backward[self.position]

    def step(self) -> None:
        self.position = (self.position + 1) % SIZE

    def __repr__(self) -> str:
        return f"Rotor({self.name!r}, ring={self.ring}, position={self.position})"


class Reflector:
    """Réflecteur (Umkehrwalze) : renvoie le courant dans les rotors par un autre contact."""

    def __init__(self, name: str) -> None:
        wiring = REFLECTORS.get(name) or THIN_REFLECTORS.get(name)
        if wiring is None:
            raise ValueError(f"Réflecteur inconnu : {name!r}.")
        self.name = name
        self.table = bytes(map(ALPHABET.index, wiring))

    def __repr__(self) -> str:
        return f"Reflector({self.name!r})"


class Plugboard:
    """Tableau de connexions (Steckerbrett) : échange des lettres deux à deux."""

    def __init__(self, pairs: str | Iterable[str] = "") -> None:
        """Accepte « AV BS CG » ou une liste de paires ["AV", "BS", "CG"]."""
        self.pairs = [p.upper() for p in (pairs.split() if isinstance(pairs, str) else pairs)]
        table = list(range(SIZE))
        for pair in self.pairs:
            if len(pair) != 2 or pair[0] == pair[1]:
                raise ValueError(f"Une paire relie deux lettres différentes, reçu {pair!r}.")
            a, b = map(to_index, pair)
            if table[a] != a or table[b] != b:
                raise ValueError(f"Une lettre de {pair!r} est déjà branchée.")
            table[a], table[b] = b, a
        self.table = bytes(table)

    def __repr__(self) -> str:
        return f"Plugboard({' '.join(self.pairs)!r})"
