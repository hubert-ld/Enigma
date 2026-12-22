"""Assemblage des pièces : avance des rotors et chiffrement."""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from .catalog import GREEK_ROTORS, THIN_REFLECTORS
from .components import ALPHABET, SIZE, Plugboard, Reflector, Rotor, to_index


class EnigmaMachine:
    """Machine Enigma à trois rotors (I, M3) ou quatre rotors (M4).

    Rotors, anneaux et positions se donnent de gauche à droite, comme on les lit sur la
    machine : le rotor rapide est le dernier.

    >>> EnigmaMachine(["I", "II", "III"], "UKW B").encipher("AAAAA")
    'BDZGO'
    """

    def __init__(
        self,
        rotors: Sequence[str],
        reflector: str = "UKW B",
        *,
        rings: Sequence[str | int] | None = None,
        positions: Sequence[str | int] | None = None,
        plugboard: str | Iterable[str] = "",
    ) -> None:
        count = len(rotors)
        self._check_assembly(rotors, reflector)
        rings = [0] * count if rings is None else rings
        if len(rings) != count:
            raise ValueError(f"{count} réglages d'anneau attendus.")
        self._rotors = [Rotor(name, ring) for name, ring in zip(rotors, rings, strict=True)]
        self.reflector = Reflector(reflector)
        self.plugboard = Plugboard(plugboard)
        self._core: bytes | None = None
        self.positions = "A" * count if positions is None else positions
        self._start = self.positions

    @staticmethod
    def _check_assembly(rotors: Sequence[str], reflector: str) -> None:
        """Refuse les montages mécaniquement impossibles."""
        if len(rotors) not in (3, 4):
            raise ValueError("La machine utilise trois rotors, ou quatre pour la M4.")
        if len(set(rotors)) != len(rotors):
            raise ValueError("Un même rotor ne peut pas être monté deux fois.")
        is_m4 = len(rotors) == 4
        if [name in GREEK_ROTORS for name in rotors] != [True] * is_m4 + [False] * 3:
            raise ValueError("BETA et GAMMA vont à gauche d'une M4, et nulle part ailleurs.")
        if (reflector in THIN_REFLECTORS) != is_m4:
            raise ValueError("UKW BRUNO et UKW CASAR sont réservés à la M4, qui les exige.")

    # ---------------------------------------------------------------- positions

    @property
    def positions(self) -> str:
        """Lettres visibles dans les fenêtres, de gauche à droite."""
        return "".join(ALPHABET[rotor.position] for rotor in self._rotors)

    @positions.setter
    def positions(self, values: Sequence[str | int]) -> None:
        if len(values) != len(self._rotors):
            raise ValueError(f"{len(self._rotors)} positions attendues.")
        for rotor, position in zip(self._rotors, [to_index(v) for v in values], strict=True):
            rotor.position = position
        self._core = None

    def reset(self) -> None:
        """Revient aux positions données à la construction."""
        self.positions = self._start

    def _step(self) -> None:
        """Avance les rotors d'une frappe, avec l'anomalie du double pas.

        Le cliquet du rotor central s'engage aussi dans sa propre encoche : quand il
        entraîne le rotor gauche, il avance lui-même une seconde fois d'affilée.
        """
        left, middle, right = self._rotors[-3:]
        if middle.at_notch:
            left.step()
            middle.step()
            self._core = None
        elif right.at_notch:
            middle.step()
            self._core = None
        right.step()

    # -------------------------------------------------------------- chiffrement

    def _build_core(self) -> bytes:
        """Compose tout ce qui se trouve à gauche du rotor rapide.

        Ce bloc (rotors lents, réflecteur, rotors lents) ne change qu'environ une frappe
        sur 26 : le garder en mémoire évite de retraverser chaque rotor à chaque lettre.
        """
        core = bytes(range(SIZE))
        slow = self._rotors[:-1]
        tables = [r.forward for r in reversed(slow)]
        tables += [self.reflector.table]
        tables += [r.backward for r in slow]
        for table in tables:
            core = bytes(table[i] for i in core)
        return core

    def encipher(self, text: str) -> str:
        """Chiffre ou déchiffre un texte : Enigma est réciproque.

        Les lettres A-Z sont mises en majuscules. Tout autre caractère est recopié tel quel
        sans faire avancer les rotors.
        """
        plug = self.plugboard.table
        fast = self._rotors[-1]
        output = []
        for char in text.upper():
            index = ord(char) - 65
            if not 0 <= index < SIZE:
                output.append(char)
                continue
            self._step()
            if self._core is None:
                self._core = self._build_core()
            index = self._core[fast.forward[plug[index]]]
            output.append(ALPHABET[plug[fast.backward[index]]])
        return "".join(output)

    def trace(self, letter: str) -> list[int]:
        """Chemin du courant pour une lettre, à la position actuelle, sans avancer.

        Renvoie l'indice de la lettre à chaque étape : entrée, tableau, rotors de droite à
        gauche, réflecteur, rotors de gauche à droite, tableau.
        """
        tables = [self.plugboard.table]
        tables += [r.forward for r in reversed(self._rotors)]
        tables += [self.reflector.table]
        tables += [r.backward for r in self._rotors]
        tables += [self.plugboard.table]
        path = [to_index(letter)]
        for table in tables:
            path.append(table[path[-1]])
        return path

    @property
    def rotors(self) -> tuple[Rotor, ...]:
        """Rotors montés, de gauche à droite. Pour les tourner, passer par `positions`."""
        return tuple(self._rotors)

    def __repr__(self) -> str:
        names = " ".join(rotor.name for rotor in self._rotors)
        return f"<EnigmaMachine {self.reflector.name} | {names} | {self.positions}>"
