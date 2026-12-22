"""L'interface, pilotée par de vrais événements clavier et souris."""

import pytest

from enigma import EnigmaMachine

tk = pytest.importorskip("tkinter")

from enigma.gui import HEIGHT, KEYS, SOCKETS, WIDTH, EnigmaApp  # noqa: E402


@pytest.fixture
def app():
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("aucun écran disponible")
    root.geometry(f"{WIDTH}x{HEIGHT}")
    app = EnigmaApp(root)
    root.update()
    yield app
    root.destroy()


def click(app, x, y):
    px, py = map(round, app.pt(x, y))
    app.canvas.event_generate("<Motion>", x=px, y=py)
    app.canvas.event_generate("<Button-1>", x=px, y=py)
    app.canvas.event_generate("<ButtonRelease-1>", x=px, y=py)
    app.root.update()


def type_key(app, letter, repeat=0):
    for _ in range(1 + repeat):
        app.root.event_generate(f"<KeyPress-{letter}>")
    app.root.event_generate(f"<KeyRelease-{letter}>")
    app.root.update()


def test_typing_on_the_physical_keyboard(app):
    app.root.focus_force()
    app.root.update()
    for letter in "aaaa":
        type_key(app, letter)
        app.release()
    type_key(app, "a", repeat=5)  # touche maintenue : une seule lettre
    assert (app.input, app.output) == ("AAAAA", "BDZGO")


def test_clicking_keys_and_plugs(app):
    click(app, *SOCKETS["A"])
    click(app, *SOCKETS["Q"])
    assert app.cables == ["AQ"]
    click(app, *KEYS["A"])
    expected = EnigmaMachine(["I", "II", "III"], plugboard="AQ").encipher("A")
    assert app.output == expected
    click(app, *SOCKETS["Q"])  # recliquer retire le câble
    assert app.cables == []


def test_turning_a_rotor_sets_the_start_position(app):
    click(app, 690 + 29, 162)
    assert app.start == app.machine.positions == "AAB"
    click(app, 690 + 29, 84)
    assert app.start == "AAA"


def test_replay_recovers_the_message(app):
    app.toggle_model()
    app.turn_ring(3, 5)
    app.type_text("Rendez-vous demain")
    app.replay()
    assert app.output == "RENDEZVOUSDEMAIN"


def test_choosing_a_mounted_rotor_swaps_both(app):
    app.choose_rotor(0, "III")
    assert app.rotors == ["III", "II", "I"]


def test_switching_model_back_and_forth(app):
    app.toggle_model()
    assert (len(app.machine.positions), app.reflector) == (4, "UKW BRUNO")
    app.toggle_model()
    assert (app.machine.positions, app.rings, app.reflector) == ("AAA", "AAA", "UKW B")
