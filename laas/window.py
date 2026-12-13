"""The game window: picture of the place, the story and a line to type in.

The game runs in a thread of its own; the two sides talk through queues.
"""
import queue
import re
import threading
import tkinter as tk
from tkinter import font as tkfont, messagebox

from . import pictures
from .ids import Hero
from .session import Session

TITLE = "Die Drachen von Laas"
PROMPT = "~ "
ZOOM = 2
STORY_ROWS = 14
STORY_COLUMNS = 70
FONT = ("Consolas", 13)
INK, PAPER, FAINT = "#d0d0d0", "#000000", "#808080"
POLL_MS = 30
LOGO_MS = 5700
CLOSING_MS = 1500
FUNCTION_WORDS = ("sieh", "exits", "zustand", "inventory", "spelf", "printer", "credits", "grafik",
                  "save", "load")           # what F1 to F10 type
HERO_NAMES = {Hero.SMIRGA: "Smirga", Hero.ASZHANTI: "Aszhanti"}
OTHER_HERO = {Hero.SMIRGA: Hero.ASZHANTI, Hero.ASZHANTI: Hero.SMIRGA}
SHIFT = 0x0001                              # bit of the modifier state of a key
# a word the texts divide for the narrow screen of the original ("Fach- werk", but not "Ein- und")
DIVIDED_WORD = re.compile(r"(?<=[a-zäöüß])- (?!und |oder )(?=[a-zäöüß])")


class Console:
    """What a `Session` talks to. Its methods are called by the thread of the game."""

    def __init__(self):
        self.to_window, self.typed, self.seen = queue.Queue(), queue.Queue(), queue.Queue()
        self.session = None

    def show(self, text):
        self.to_window.put(("text", text))

    def read(self):
        self.to_window.put(("prompt", self.situation()))
        return self.typed.get()

    def picture(self, number):
        """Shows a picture until a key is pressed."""
        self.to_window.put(("look", number))
        self.seen.get()

    def situation(self):
        """Title of the place, name of the leading hero and its picture (0: keep the last one)."""
        game = self.session.game
        room = game.data.rooms[game.state.room]
        return room.title, HERO_NAMES.get(game.state.party.leader, ""), room.picture if self.session.pictures else 0


class Window:
    def __init__(self, game, folder, saves):
        self.folder = folder
        self.console = Console()
        self.session = self.console.session = Session(game, self.console, saves)
        self.images = {}
        self.place_picture = 0          # picture of the last place which had one
        self.waiting = False            # is the game waiting for a line?
        self.looking = False            # is a picture shown until a key is pressed?
        self.openings = []              # the screens before the game: (pixels, milliseconds or None)
        self.in_opening = False         # is one of them on the screen?
        self.timer = None
        self.build()

    def build(self):
        self.root = tk.Tk()
        self.root.title(TITLE)
        self.root.configure(bg=PAPER)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        font = tkfont.Font(family=FONT[0], size=FONT[1])
        self.status = tk.Label(self.root, font=font, bg=INK, fg=PAPER, anchor="w")
        self.status.pack(fill="x")
        self.canvas = tk.Canvas(self.root, width=pictures.WIDTH * ZOOM, height=pictures.HEIGHT * ZOOM,
                                bg=PAPER, highlightthickness=0)
        self.canvas.pack()
        line = tk.Frame(self.root, bg=PAPER)
        line.pack(side="bottom", fill="x", padx=8, pady=(0, 8))
        tk.Label(line, text=PROMPT, font=font, bg=PAPER, fg=FAINT).pack(side="left")
        self.entry = tk.Entry(line, font=font, bg=PAPER, fg=INK, insertbackground=INK, relief="flat")
        self.entry.pack(side="left", fill="x", expand=True)
        self.story = tk.Text(self.root, font=font, width=STORY_COLUMNS, height=STORY_ROWS, bg=PAPER, fg=INK,
                             wrap="word", relief="flat", highlightthickness=0, padx=8, pady=8,
                             state="disabled", takefocus=False)
        self.story.pack(fill="both", expand=True)
        self.story.tag_configure("typed", foreground=FAINT)
        self.root.bind_all("<Key>", self.key)
        self.entry.focus_set()

    # ---- pictures ---------------------------------------------------------------------------------

    def draw(self, pixels):
        self.canvas.delete("all")
        if pixels is None:
            return
        header = b"P6 %d %d 255\n" % (pictures.WIDTH, pictures.HEIGHT)
        self.image = tk.PhotoImage(data=header + pixels, format="PPM").zoom(ZOOM)
        self.canvas.create_image(0, 0, anchor="nw", image=self.image)

    def room_picture(self, number):
        if not number:
            return None
        if number not in self.images:
            self.images[number] = pictures.room_picture(self.folder, number)
        return self.images[number]

    def next_opening(self):
        """Publisher logo and title picture, then the game begins."""
        if self.timer:
            self.root.after_cancel(self.timer)
            self.timer = None
        if not self.openings:
            self.in_opening = False
            self.draw(None)
            threading.Thread(target=self.play, daemon=True).start()
            return
        pixels, milliseconds = self.openings.pop(0)
        self.in_opening = True
        self.draw(pixels)
        if milliseconds:
            self.timer = self.root.after(milliseconds, self.next_opening)

    # ---- the game ---------------------------------------------------------------------------------

    def show_title_line(self, title, hero):
        self.status.configure(text=f" {title:<40}   {hero:<8}          (c) 1991 ATTIC")

    def play(self):
        try:
            self.session.run()
            self.console.to_window.put(("end", None))
        except Exception as failure:            # reported in the window, the thread would swallow it
            self.console.to_window.put(("error", failure))

    def write(self, text, *tags):
        self.story.configure(state="normal")
        self.story.insert("end", text + "\n", tags)
        self.story.see("end")
        self.story.configure(state="disabled")

    def poll(self):
        while not self.console.to_window.empty():
            kind, value = self.console.to_window.get()
            if kind == "text":
                self.write(DIVIDED_WORD.sub("", value))
            elif kind == "prompt":
                title, hero, picture = value
                self.show_title_line(title, hero)
                if picture:
                    self.place_picture = picture
                self.draw(self.room_picture(self.place_picture))
                self.waiting = True
            elif kind == "look":
                self.draw(self.room_picture(value))
                self.looking = True
            elif kind == "end":
                self.root.after(CLOSING_MS, self.root.destroy)
                return
            else:
                messagebox.showerror(TITLE, f"Fehler im Spiel: {value!r}")
                self.root.destroy()
                return
        self.root.after(POLL_MS, self.poll)

    # ---- keys -------------------------------------------------------------------------------------

    def key(self, event):
        if self.in_opening:
            self.next_opening()
            return "break"
        if self.looking:
            self.looking = False
            self.draw(self.room_picture(self.place_picture))
            self.console.seen.put(True)
            return "break"
        if event.keysym in ("Return", "KP_Enter"):
            self.submit()
        elif event.keysym == "Escape":
            self.entry.delete(0, "end")
        elif event.keysym == "Insert" and self.waiting:
            self.change_leader()
        elif event.keysym[:1] == "F" and event.keysym[1:].isdigit():
            self.function_key(int(event.keysym[1:]), event.state & SHIFT)
        else:
            return None
        return "break"

    def submit(self):
        if not self.waiting:
            return
        line = self.entry.get()
        self.entry.delete(0, "end")
        self.write(PROMPT + line, "typed")
        self.waiting = False
        self.console.typed.put(line)

    def function_key(self, number, shifted):
        """F1 to F10 give a command; with Shift they type the text assigned to the key."""
        if not 1 <= number <= len(FUNCTION_WORDS):
            return
        if shifted:
            self.entry.insert("end", self.session.game.state.function_keys[number - 1])
        elif self.waiting:
            self.entry.delete(0, "end")
            self.entry.insert(0, FUNCTION_WORDS[number - 1])
            self.submit()

    def change_leader(self):
        party = self.session.game.state.party
        party.leader = OTHER_HERO.get(party.leader, party.leader)
        title, hero, _ = self.console.situation()
        self.show_title_line(title, hero)

    def close(self):
        self.console.typed.put(None)            # ends the game
        self.console.seen.put(True)
        self.root.destroy()

    def run(self):
        logo, title = pictures.logo_picture(self.folder), pictures.title_picture(self.folder)
        self.openings = [screen for screen in ((logo, LOGO_MS), (title, None)) if screen[0]]
        self.root.after(POLL_MS, self.poll)
        self.root.after(1, self.next_opening)
        self.root.mainloop()
