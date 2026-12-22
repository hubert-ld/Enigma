"""Interface graphique Tkinter.

Toute la machine est dessinée sur un seul Canvas, dans un repère logique WIDTH x HEIGHT mis
à l'échelle de la fenêtre. Chaque action modifie l'état, puis `render()` redessine la scène.
"""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from tkinter import font as tkfont

from .catalog import GREEK_ROTORS, REFLECTORS, ROTORS, THIN_REFLECTORS
from .components import ALPHABET, SIZE
from .machine import EnigmaMachine

WIDTH, HEIGHT = 1180, 830
KEY_ROWS = ("QWERTZUIO", "ASDFGHJK", "PYXCVBNML")  # disposition d'origine
KEY_RELEASE_DELAY = 15  # ms, pour ignorer la répétition automatique du clavier sous X11

WOOD, WOOD_EDGE = "#3b2416", "#5a3823"
PANEL, PANEL_EDGE = "#1b1c1f", "#34363b"
METAL, METAL_DARK = "#c9c5b8", "#77746b"
TEXT, MUTED = "#ece6d6", "#9a958a"
AMBER, AMBER_GLOW = "#ffd257", "#6b4d10"
BLUE = "#6cb8ff"
WIRE = "#33363c"
PAPER, INK = "#efe6cd", "#2b2620"
CABLES = (
    "#e4572e", "#4ea5d9", "#f3a712", "#76b041", "#b57edc", "#ef798a", "#2ec4b6",
    "#d4a373", "#8d99ae", "#c5d86d", "#ff9f80", "#5e7ce2", "#e0e0e0",
)  # fmt: skip


def keyboard_positions(x: float, y: float, dx: float, dy: float) -> dict[str, tuple[float, float]]:
    """Centre de chaque touche ; la rangée du milieu est décalée d'une demi-touche."""
    return {
        letter: (x + (column + (row == 1) * 0.5) * dx, y + row * dy)
        for row, letters in enumerate(KEY_ROWS)
        for column, letter in enumerate(letters)
    }


LAMPS = keyboard_positions(118, 262, 72, 58)
KEYS = keyboard_positions(118, 460, 72, 58)
SOCKETS = keyboard_positions(118, 674, 72, 51)


class EnigmaApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title("Enigma")
        root.configure(bg=WOOD)
        height = min(HEIGHT, root.winfo_screenheight() - 140)
        root.geometry(f"{round(height * WIDTH / HEIGHT)}x{height}")
        root.minsize(708, 498)

        self.canvas = tk.Canvas(root, bg=WOOD, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        families = set(tkfont.families(root))
        self.sans = next((f for f in ("Helvetica Neue", "Segoe UI") if f in families), "Helvetica")
        self.mono = next((f for f in ("Menlo", "Consolas") if f in families), "Courier")
        self.scale, self.dx, self.dy = 1.0, 0.0, 0.0

        # Réglages
        self.rotors = ["I", "II", "III"]
        self.rings = "AAA"
        self.reflector = "UKW B"
        self.cables: list[str] = []
        self.pending_plug: str | None = None

        # Message en cours
        self.held: str | None = None  # touche enfoncée
        self.release_job: str | None = None
        self.path: list[int] | None = None
        self.input = self.output = ""
        self.status = ""
        self.rebuild("AAA")

        self.canvas.bind("<Configure>", self.on_resize)
        root.bind("<KeyPress>", self.on_key_press)
        root.bind("<KeyRelease>", self.on_key_release)
        root.bind("<<Paste>>", lambda _: self.paste())
        root.bind("<<Copy>>", lambda _: self.copy())
        root.bind("<Escape>", lambda _: self.restart())
        root.focus_force()

    # ------------------------------------------------------------------- état

    def rebuild(self, start: str) -> None:
        """Remonte la machine après un changement de réglage et commence un message."""
        self.machine = EnigmaMachine(
            self.rotors, self.reflector, rings=self.rings, positions=start, plugboard=self.cables
        )
        self.start = start
        self.clear_message()

    def clear_message(self) -> None:
        self.input = self.output = ""
        self.path = self.held = None
        self.status = "Tapez au clavier ou cliquez sur les touches."

    def restart(self) -> None:
        self.machine.reset()
        self.clear_message()
        self.render()

    def press(self, letter: str) -> None:
        self.held = letter
        self.output += self.machine.encipher(letter)
        self.input += letter
        self.path = self.machine.trace(letter)
        self.status = ""
        self.render()

    def release(self) -> None:
        self.release_job = None
        self.held = None
        self.render()

    def type_text(self, text: str) -> None:
        letters = "".join(c for c in text.upper() if c in ALPHABET)
        if not letters:
            self.status = "Aucune lettre A-Z à chiffrer."
        else:
            self.output += self.machine.encipher(letters)
            self.input += letters
            self.path = self.machine.trace(letters[-1])
            self.status = f"{len(letters)} lettres chiffrées."
        self.held = None
        self.render()

    def paste(self) -> None:
        try:
            self.type_text(self.root.clipboard_get())
        except tk.TclError:
            self.status = "Le presse-papiers ne contient pas de texte."
            self.render()

    def copy(self) -> None:
        if self.output:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.output)
            self.status = "Résultat copié."
            self.render()

    def replay(self) -> None:
        """Repasse le résultat dans la machine remise au départ : on retrouve le message."""
        text = self.output
        if text:
            self.machine.reset()
            self.clear_message()
            self.type_text(text)
            self.status = "Résultat repassé dans la machine : le message d'origine revient."
            self.render()

    def turn_rotor(self, slot: int, delta: int) -> None:
        self.rebuild(self._shifted(self.machine.positions, slot, delta))
        self.render()

    def turn_ring(self, slot: int, delta: int) -> None:
        self.rings = self._shifted(self.rings, slot, delta)
        self.rebuild(self.start)
        self.render()

    @staticmethod
    def _shifted(letters: str, slot: int, delta: int) -> str:
        letter = ALPHABET[(ALPHABET.index(letters[slot]) + delta) % SIZE]
        return letters[:slot] + letter + letters[slot + 1 :]

    def choose_rotor(self, slot: int, name: str) -> None:
        if name in self.rotors:  # déjà monté ailleurs : on permute les deux
            self.rotors[self.rotors.index(name)] = self.rotors[slot]
        self.rotors[slot] = name
        self.rebuild(self.start)
        self.render()

    def choose_reflector(self, name: str) -> None:
        self.reflector = name
        self.rebuild(self.start)
        self.render()

    def toggle_model(self) -> None:
        if len(self.rotors) == 3:
            self.rotors.insert(0, "BETA")
            self.rings, self.reflector = "A" + self.rings, "UKW BRUNO"
            self.rebuild("A" + self.start)
        else:
            self.rotors.pop(0)
            self.rings, self.reflector = self.rings[1:], "UKW B"
            self.rebuild(self.start[1:])
        self.render()

    def click_socket(self, letter: str) -> None:
        """Premier clic : choisit une prise. Second clic : pose le câble."""
        connected = next((pair for pair in self.cables if letter in pair), None)
        if connected:
            self.cables.remove(connected)
            self.pending_plug = None
            self.rebuild(self.start)
        elif self.pending_plug is None:
            self.pending_plug = letter
        elif self.pending_plug == letter:
            self.pending_plug = None
        else:
            self.cables.append(self.pending_plug + letter)
            self.pending_plug = None
            self.rebuild(self.start)
        self.render()

    def unplug_all(self) -> None:
        self.cables.clear()
        self.pending_plug = None
        self.rebuild(self.start)
        self.render()

    # ------------------------------------------------------------- événements

    def on_resize(self, event: tk.Event) -> None:
        self.scale = min(event.width / WIDTH, event.height / HEIGHT)
        self.dx = (event.width - WIDTH * self.scale) / 2
        self.dy = (event.height - HEIGHT * self.scale) / 2
        self.render()

    def on_key_press(self, event: tk.Event) -> None:
        letter = event.char.upper()
        if len(letter) != 1 or letter not in ALPHABET:  # Ctrl/Cmd + lettre n'y passe pas
            return
        if letter == self.held:  # répétition automatique : la touche est restée enfoncée
            if self.release_job:
                self.root.after_cancel(self.release_job)
                self.release_job = None
            return
        if self.release_job:
            self.root.after_cancel(self.release_job)
            self.release_job = None
        self.press(letter)

    def on_key_release(self, event: tk.Event) -> None:
        if self.held and event.keysym.upper() == self.held and not self.release_job:
            self.release_job = self.root.after(KEY_RELEASE_DELAY, self.release)

    # ----------------------------------------------------- primitives de dessin

    def pt(self, *coords: float) -> list[float]:
        """Repère logique vers pixels."""
        return [
            value * self.scale + (self.dy if i % 2 else self.dx) for i, value in enumerate(coords)
        ]

    def text(self, x, y, text, size=12, color=TEXT, weight="normal", mono=False, **options):
        # Taille négative : en pixels, donc identique sur tous les systèmes.
        font = (self.mono if mono else self.sans, -max(6, round(size * self.scale)), weight)
        if "width" in options:
            options["width"] *= self.scale
        return self.canvas.create_text(*self.pt(x, y), text=text, fill=color, font=font, **options)

    def circle(self, x, y, r, **options):
        options["width"] = options.get("width", 1) * self.scale
        return self.canvas.create_oval(*self.pt(x - r, y - r, x + r, y + r), **options)

    def line(self, *coords, width=1.0, **options):
        return self.canvas.create_line(*self.pt(*coords), width=width * self.scale, **options)

    def box(self, x0, y0, x1, y1, radius=8, **options):
        r = radius
        points = (
            x0 + r, y0, x0 + r, y0, x1 - r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y0 + r,
            x1, y1 - r, x1, y1 - r, x1, y1, x1 - r, y1, x1 - r, y1, x0 + r, y1, x0 + r, y1,
            x0, y1, x0, y1 - r, x0, y1 - r, x0, y0 + r, x0, y0 + r, x0, y0,
        )  # fmt: skip
        return self.canvas.create_polygon(*self.pt(*points), smooth=True, **options)

    def panel(self, x0, y0, x1, y1, title):
        self.box(x0, y0, x1, y1, 12, fill=PANEL, outline=PANEL_EDGE)
        self.text(x0 + 16, y0 + 15, title, 11, MUTED, "bold", anchor="w")

    def clickable(self, items: list[int], action: Callable[[], None]) -> None:
        for item in items:
            self.canvas.tag_bind(item, "<Button-1>", lambda _: action())
            self.canvas.tag_bind(item, "<Enter>", lambda _: self.canvas.config(cursor="hand2"))
            self.canvas.tag_bind(item, "<Leave>", lambda _: self.canvas.config(cursor=""))

    def triangle(self, x, y, size, color=TEXT):
        """Flèche vers le bas, ou vers le haut si `size` est négatif."""
        half, tip = abs(size), size * 0.6
        points = self.pt(x - half, y - tip, x + half, y - tip, x, y + tip)
        return self.canvas.create_polygon(*points, fill=color)

    def button(self, x0, y0, x1, y1, label, action, size=12, triangle=False):
        items = [
            self.box(x0, y0, x1, y1, 6, fill="#2c2e33", outline="#4a4d54"),
            self.text((x0 + x1) / 2, (y0 + y1) / 2, label, size),
        ]
        if triangle:
            items.append(self.triangle(x1 - 14, (y0 + y1) / 2, 4, MUTED))
        self.clickable(items, action)

    def menu(self, x0, y0, x1, y1, value, choices, action):
        """Bouton qui ouvre une liste de choix."""

        def popup() -> None:
            popup_menu = tk.Menu(self.root, tearoff=False)
            for choice in choices:
                popup_menu.add_command(label=choice, command=lambda c=choice: action(c))
            x, y = self.pt(x0, y1)
            popup_menu.tk_popup(
                round(self.canvas.winfo_rootx() + x), round(self.canvas.winfo_rooty() + y)
            )

        self.button(x0, y0, x1, y1, value, popup, triangle=True)

    # ------------------------------------------------------------------ scène

    def render(self) -> None:
        self.canvas.delete("all")
        self.canvas.config(cursor="")
        self.box(8, 8, WIDTH - 8, HEIGHT - 8, 18, fill=WOOD, outline=WOOD_EDGE, width=3)
        self.draw_rotors()
        self.draw_lamps()
        self.draw_keyboard()
        self.draw_plugboard()
        self.draw_circuit()
        self.draw_message()

    def draw_rotors(self) -> None:
        self.panel(24, 24, 760, 216, "ROTORS")
        is_m4 = len(self.rotors) == 4
        self.button(40, 62, 172, 90, f"Modèle : {'M4' if is_m4 else 'I / M3'}", self.toggle_model)
        self.text(40, 116, "Réflecteur", 11, MUTED, anchor="w")
        reflectors = THIN_REFLECTORS if is_m4 else REFLECTORS
        self.menu(40, 128, 172, 156, self.reflector, reflectors, self.choose_reflector)
        self.text(40, 197, "Anneaux (Ringstellung)", 11, MUTED, anchor="w")

        for slot, name in enumerate(self.rotors):
            x = 690 - (len(self.rotors) - 1 - slot) * 135
            is_greek = is_m4 and slot == 0
            self.menu(
                x - 52, 34, x + 52, 60, name, GREEK_ROTORS if is_greek else ROTORS,
                lambda choice, s=slot: self.choose_rotor(s, choice),
            )  # fmt: skip
            # Molette crantée et fenêtre
            position = ALPHABET.index(self.machine.positions[slot])
            self.box(x + 14, 68, x + 44, 178, 5, fill=METAL_DARK, outline="#000")
            for i in range(9):
                y = 74 + i * 12
                self.line(x + 16, y, x + 42, y, width=3, fill=METAL if i != 4 else "#efece2")
            self.box(x - 46, 68, x + 8, 178, 6, fill="#0c0d0e", outline=METAL_DARK)
            for offset, size, color in ((-1, 20, "#6a675f"), (1, 20, "#6a675f")):
                letter = ALPHABET[(position + offset) % SIZE]
                self.text(x - 19, 123 + offset * 38, letter, size, color, "bold")
            self.box(x - 42, 101, x + 4, 145, 5, fill=PAPER, outline="#000")
            self.text(x - 19, 123, ALPHABET[position], 32, INK, "bold")
            # Zones cliquables : moitié haute et moitié basse de la molette
            for y, delta in ((84, -1), (162, 1)):
                items = [
                    self.box(x + 15, y - 13, x + 43, y + 13, 4, fill="#2c2e33", outline="#000"),
                    self.triangle(x + 29, y, 6 * delta),
                ]
                self.clickable(items, lambda s=slot, d=delta: self.turn_rotor(s, d))
            # Anneau
            ring = self.rings[slot]
            number = ALPHABET.index(ring) + 1
            self.button(x - 50, 187, x - 28, 207, "−", lambda s=slot: self.turn_ring(s, -1))
            self.text(x, 197, f"{ring} · {number:02}", 11, MUTED)
            self.button(x + 28, 187, x + 50, 207, "+", lambda s=slot: self.turn_ring(s, 1))

    def draw_lamps(self) -> None:
        self.panel(24, 222, 760, 414, "")
        lit = self.output[-1] if self.held and self.output else None
        for letter, (x, y) in LAMPS.items():
            on = letter == lit
            if on:
                self.circle(x, y, 32, fill=AMBER_GLOW, outline="")
            self.circle(
                x, y, 24, fill=AMBER if on else "#2a2a28", outline="#fff0b8" if on else "#55534c",
                width=2,
            )  # fmt: skip
            self.text(x, y, letter, 22, INK if on else "#8f8a7c", "bold")

    def draw_keyboard(self) -> None:
        self.panel(24, 420, 760, 614, "")
        for letter, (x, y) in KEYS.items():
            down = letter == self.held
            offset = 2 if down else 0
            items = [
                self.circle(x, y + 3, 25, fill="#000", outline=""),
                self.circle(x, y + offset, 24, fill="#0e0f10", outline=METAL, width=3),
                self.text(x, y + offset, letter, 20, AMBER if down else TEXT, "bold"),
            ]
            self.clickable(items, lambda k=letter: self.click_key(k))

    def click_key(self, letter: str) -> None:
        if self.release_job:
            self.root.after_cancel(self.release_job)
        self.press(letter)
        self.release_job = self.root.after(350, self.release)

    def draw_plugboard(self) -> None:
        self.panel(24, 620, 760, 806, "TABLEAU DE CONNEXIONS")
        self.text(206, 635, "cliquez deux lettres pour les relier", 11, MUTED, anchor="w")
        if self.cables:
            self.button(672, 626, 748, 645, "Tout ôter", self.unplug_all, 11)
        colors = {
            letter: color
            for pair, color in zip(self.cables, CABLES, strict=False)
            for letter in pair
        }
        if self.pending_plug:
            colors[self.pending_plug] = AMBER
        items = {}
        for letter, (x, y) in SOCKETS.items():
            color = colors.get(letter)
            items[letter] = [
                self.circle(x, y, 21, fill="#101113", outline=color or "#4a4d54", width=3),
                self.circle(x - 5, y + 9, 3, fill=color or "#000", outline=METAL_DARK),
                self.circle(x + 5, y + 9, 3, fill=color or "#000", outline=METAL_DARK),
            ]
        for (a, b), color in zip(self.cables, CABLES, strict=False):
            (xa, ya), (xb, yb) = SOCKETS[a], SOCKETS[b]
            curve = (xa, ya + 9, (xa + xb) / 2, max(ya, yb) + 33, xb, yb + 9)
            for width, fill in ((6, "#000"), (4, color)):
                self.line(
                    *curve, width=width, fill=fill, smooth=True, capstyle="round", state="disabled"
                )
        for letter, (x, y) in SOCKETS.items():  # par-dessus les câbles, pour rester lisible
            items[letter].append(self.text(x, y - 7, letter, 14, TEXT, "bold"))
            self.clickable(items[letter], lambda k=letter: self.click_socket(k))

    def draw_circuit(self) -> None:
        """Câblage interne à la position courante, et chemin de la dernière lettre."""
        self.panel(772, 24, 1156, 452, "CHEMIN DU COURANT")
        self.line(960, 39, 980, 39, width=3, fill=AMBER)
        self.text(985, 39, "aller", 11, MUTED, anchor="w")
        self.line(1040, 39, 1060, 39, width=3, fill=BLUE)
        self.text(1065, 39, "retour", 11, MUTED, anchor="w")

        # Chaque pièce occupe une colonne ; le courant entre à droite, par le clavier.
        parts = [("Tableau", self.machine.plugboard.table)]
        parts += [(rotor.name, rotor.forward) for rotor in reversed(self.machine.rotors)]
        right, left = 1126, 838
        step = (right - left) / len(parts)
        gap = 7
        half = len(parts) + 1
        forward = self.path[:half] if self.path else []
        back = (
            self.path[half:][::-1] if self.path else []
        )  # back[i] : même frontière que forward[i]

        def row(index: int) -> float:
            return 84 + index * 13.8

        for column, (name, table) in enumerate(parts):
            x1 = right - column * step - gap
            x0 = right - (column + 1) * step + gap
            self.box(x0, 74, x1, 439, 4, fill="#131416", outline=PANEL_EDGE)
            self.text((x0 + x1) / 2, 62, name, 11, TEXT, "bold")
            for i in range(SIZE):
                self.line(x1, row(i), x0, row(table[i]), fill=WIRE)
            for path, color in ((forward, AMBER), (back, BLUE)):
                if path:
                    self.line(x1, row(path[column]), x0, row(path[column + 1]), width=3, fill=color)
                    for x, i in ((x1, path[column]), (x0, path[column + 1])):
                        self.circle(x, row(i), 3, fill=color, outline="")
                    if column + 1 < len(parts):
                        y = row(path[column + 1])
                        self.line(x0, y, x0 - 2 * gap, y, width=3, fill=color)

        for i, letter in enumerate(ALPHABET):
            color = MUTED
            if self.path:
                color = {back[0]: BLUE, forward[0]: AMBER}.get(i, MUTED)
            self.text(right + 8, row(i), letter, 11, color, "bold", mono=True)
        self.text(806, 62, self.reflector.removeprefix("UKW "), 11, TEXT, "bold")
        if self.path:
            ya, yb = row(forward[-1]), row(back[-1])
            x = left + gap
            self.line(x, ya, 800, ya, 800, (ya + yb) / 2, width=3, fill=AMBER)
            self.line(800, (ya + yb) / 2, 800, yb, x, yb, width=3, fill=BLUE)

    def draw_message(self) -> None:
        self.panel(772, 458, 1156, 806, "MESSAGE")
        self.text(1140, 473, f"départ {self.start}", 11, MUTED, anchor="e")
        for y, label, content in ((488, "Entrée", self.input), (600, "Sortie", self.output)):
            self.box(788, y, 1140, y + 102, 6, fill=PAPER, outline="#000")
            self.text(798, y + 13, label, 10, "#8a7d62", "bold", anchor="w")
            self.text(1130, y + 13, f"{len(content)} lettres", 10, "#8a7d62", anchor="e")
            self.text(798, y + 26, self.tape(content), 15, INK, "bold", mono=True, anchor="nw")
        self.button(788, 712, 960, 738, "Copier la sortie", self.copy)
        self.button(968, 712, 1140, 738, "Coller et chiffrer", self.paste)
        self.button(788, 744, 960, 770, "Nouveau message", self.restart)
        self.button(968, 744, 1140, 770, "Déchiffrer la sortie", self.replay)
        self.text(964, 788, self.status, 11, MUTED, width=350)

    @staticmethod
    def tape(content: str, per_line: int = 6, lines: int = 4) -> str:
        """Dernières lignes du message, en groupes de cinq lettres comme à l'époque."""
        groups = [content[i : i + 5] for i in range(0, len(content), 5)]
        rows = [" ".join(groups[i : i + per_line]) for i in range(0, len(groups), per_line)]
        return "\n".join(rows[-lines:])


def run() -> None:
    root = tk.Tk()
    EnigmaApp(root)
    root.mainloop()
