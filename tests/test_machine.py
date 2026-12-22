import random

import pytest

from enigma import EnigmaMachine, Plugboard
from enigma.catalog import GREEK_ROTORS, REFLECTORS, ROTORS, THIN_REFLECTORS
from enigma.cli import main
from enigma.components import ALPHABET


def random_machine_settings(rng):
    rotors = rng.sample(list(ROTORS), 3)
    reflectors = REFLECTORS
    if rng.random() < 0.5:
        rotors.insert(0, rng.choice(list(GREEK_ROTORS)))
        reflectors = THIN_REFLECTORS
    letters = rng.sample(ALPHABET, 20)
    return dict(
        rotors=rotors,
        reflector=rng.choice(list(reflectors)),
        rings=rng.choices(ALPHABET, k=len(rotors)),
        positions=rng.choices(ALPHABET, k=len(rotors)),
        plugboard=[a + b for a, b in zip(letters[::2], letters[1::2], strict=True)],
    )


def positions_after_each_key(machine, count):
    seen = []
    for _ in range(count):
        machine.encipher("A")
        seen.append(machine.positions)
    return seen


def test_double_step():
    machine = EnigmaMachine(["I", "II", "III"], positions="ADU")
    assert positions_after_each_key(machine, 5) == ["ADV", "AEW", "BFX", "BFY", "BFZ"]


def test_two_notch_rotor():
    machine = EnigmaMachine(["I", "II", "VI"], positions="AAL")
    assert positions_after_each_key(machine, 2) == ["AAM", "ABN"]


def test_greek_rotor_never_moves():
    machine = EnigmaMachine(["GAMMA", "VI", "VII", "VIII"], "UKW CASAR", positions="KZZZ")
    machine.encipher("A" * 20_000)
    assert machine.positions[0] == "K"


@pytest.mark.parametrize("seed", range(25))
def test_reciprocal_and_consistent_with_trace(seed):
    rng = random.Random(seed)
    settings = random_machine_settings(rng)
    plaintext = "".join(rng.choices(ALPHABET, k=1500))
    machine = EnigmaMachine(**settings)
    ciphertext = ""
    for letter in plaintext:
        enciphered = machine.encipher(letter)
        # Le chemin pas à pas (sans cache) doit donner le même résultat.
        assert ALPHABET[machine.trace(letter)[-1]] == enciphered
        assert enciphered != letter  # faiblesse célèbre : jamais chiffrée en elle-même
        ciphertext += enciphered
    machine.reset()
    assert machine.encipher(ciphertext) == plaintext


def test_changing_positions_invalidates_cache():
    machine = EnigmaMachine(["I", "II", "III"])
    machine.encipher("HELLO")
    machine.positions = "XYZ"
    fresh = EnigmaMachine(["I", "II", "III"], positions="XYZ")
    assert machine.encipher("HELLO") == fresh.encipher("HELLO")


def test_other_characters_are_copied_without_stepping():
    machine = EnigmaMachine(["I", "II", "III"])
    assert machine.encipher(" 123, é!") == " 123, É!"
    assert machine.positions == "AAA"


@pytest.mark.parametrize(
    "arguments",
    [
        dict(rotors=["I", "II"]),
        dict(rotors=["I", "I", "II"]),
        dict(rotors=["I", "II", "IX"]),
        dict(rotors=["BETA", "II", "III"]),
        dict(rotors=["BETA", "I", "II", "III"], reflector="UKW B"),
        dict(rotors=["I", "II", "III"], reflector="UKW BRUNO"),
        dict(rotors=["I", "II", "III"], reflector="UKW Z"),
        dict(rotors=["I", "II", "III"], positions="AA"),
        dict(rotors=["I", "II", "III"], positions=[0, 0, 26]),
        dict(rotors=["I", "II", "III"], rings="AAAA"),
    ],
)
def test_impossible_assemblies_are_rejected(arguments):
    with pytest.raises(ValueError):
        EnigmaMachine(**arguments)


@pytest.mark.parametrize("pairs", ["A", "AA", "A1", "AB AC", "ABC"])
def test_invalid_plugs_are_rejected(pairs):
    with pytest.raises(ValueError):
        Plugboard(pairs)


def test_cli(capsys):
    assert main(["AAAAA", "--rings", "02 02 02"]) == 0
    assert capsys.readouterr().out == "EWTYX\n"
