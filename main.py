# main.py - Yalla Ludo (Tkinter): صفحة القائمة + صفحة اللعبة
import math
import random
import time
import tkinter as tk
import tkinter.font as tkfont

import logic as L
from sounds import Sfx

CELL, BOARD, OX, OY = 40, 600, 15, 15
W, H = 900, 630
COL = {"red": "#ef4444", "green": "#22c55e", "yellow": "#facc15", "blue": "#3b82f6"}
LIT = {"red": "#fecaca", "green": "#bbf7d0", "yellow": "#fef08a", "blue": "#bfdbfe"}
SHINE = {"red": "#ff9e9e", "green": "#8ef0b0", "yellow": "#fff3a0", "blue": "#a8cbff"}
INK, MUTED, ACC, CARD, DARK = "#eef0ff", "#9aa3d6", "#ffd23f", "#1a1f3d", "#1a1a2e"
PIPS = {1: [4], 2: [0, 8], 3: [0, 4, 8], 4: [0, 2, 6, 8], 5: [0, 2, 4, 6, 8], 6: [0, 2, 3, 5, 6, 8]}
BYSTART = {0: "red", 13: "green", 26: "yellow", 39: "blue"}


class Button:
    def __init__(self, rect, label, action, value=None):
        self.rect, self.label, self.action, self.value = rect, label, action, value
        self.enabled = True

    def hit(self, x, y):
        x1, y1, x2, y2 = self.rect
        return self.enabled and x1 <= x <= x2 and y1 <= y <= y2


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Yalla Ludo - Beat the Bot")
        self.root.resizable(False, False)
        self.c = tk.Canvas(self.root, width=W, height=H, highlightthickness=0, bg="#1a1f3d")
        self.c.pack()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry("+%d+%d" % ((sw - W) // 2, max(0, (sh - H) // 2 - 30)))
        fam = "Segoe UI"
        self.fonts = {k: tkfont.Font(family=fam, size=s, weight="bold")
                      for k, s in [("xs", -14), ("s", -17), ("m", -22), ("l", -36), ("xl", -92)]}
        self.sfx = Sfx()
        self.cfg = {"opp": 1, "lvl": "hard"}
        self.mouse, self.hover = (-1, -1), False
        self.buttons, self.players, self.hits, self.confetti = [], [], [], []
        self.winner, self.state, self.last = None, "menu", time.time()
        self.c.bind("<Button-1>", lambda e: self.click(e.x, e.y))
        self.c.bind("<Motion>", lambda e: setattr(self, "mouse", (e.x, e.y)))
        self.root.bind("<space>", lambda e: self.space())
        self.root.bind("<Escape>", lambda e: self.enter_menu())
        self.enter_menu()
        self.tick()

    # ---------- رسم عام ----------
    def rrect(self, x1, y1, x2, y2, r, tags="dyn", **kw):
        pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2, x2 - r, y2,
               x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        return self.c.create_polygon(pts, smooth=True, tags=tags, **kw)

    def text(self, x, y, s, font, fill, anchor="center", tags="dyn", **kw):
        return self.c.create_text(x, y, text=s, font=self.fonts[font], fill=fill, anchor=anchor, tags=tags, **kw)

    def gradient(self):
        for y in range(0, H, 3):
            k = y / H
            col = "#%02x%02x%02x" % (int(24 + 40 * k), int(26 + 6 * k), int(66 + 24 * k))
            self.c.create_rectangle(0, y, W, y + 3, fill=col, outline=col, tags="st")

    def draw_button(self, b, selected=False, big=False):
        x1, y1, x2, y2 = b.rect
        hov = b.hit(*self.mouse)
        self.hover = self.hover or hov
        if not b.enabled:
            fill, fg = "#32365a", "#6e7396"
        elif big:
            fill, fg = ("#ffaa28" if hov else ACC), DARK
        elif selected:
            fill, fg = ACC, DARK
        else:
            fill, fg = ("#5a6096" if hov else "#3c4273"), INK
        if big and b.enabled:
            self.rrect(x1, y1 + 4, x2, y2 + 4, 16, fill="#b8741a")
        self.rrect(x1, y1, x2, y2, 14, fill=fill)
        self.text((x1 + x2) / 2, (y1 + y2) / 2, b.label, "m" if big else "s", fg)

    def draw_die(self, x, y, size, v):
        self.rrect(x, y + 5, x + size, y + size + 5, size // 5, fill="#c9cde6")
        self.rrect(x, y, x + size, y + size, size // 5, fill="white")
        r = max(3, size // 11)
        for i in PIPS.get(v, []):
            px, py = x + size * (0.22 + 0.28 * (i % 3)), y + size * (0.22 + 0.28 * (i // 3))
            self.c.create_oval(px - r, py - r, px + r, py + r, fill=DARK, outline="", tags="dyn")

    # ---------- صفحة القائمة ----------
    def enter_menu(self):
        self.state, self.winner = "menu", None
        self.c.delete("all")
        self.gradient()
        self.text(W // 2, 245, "Roll the dice. Outsmart the bot. Chase those sixes.", "s", MUTED, tags="st")
        for y, lab in [(306, "Opponents"), (366, "Bot brain"), (426, "Sound")]:
            self.text(W // 2 - 250, y, lab, "m", MUTED, anchor="w", tags="st")
        self.text(W // 2, 580, "Click a token to move it.   Space = roll.   Esc = menu.", "xs", "#6f78b0", tags="st")
        cx, bs = W // 2, []
        for i, (lab, v) in enumerate([("1 Bot", 1), ("2 Bots", 2), ("3 Bots", 3)]):
            bs.append(Button((cx - 20 + i * 120, 285, cx + 88 + i * 120, 327), lab, "opp", v))
        for i, (lab, v) in enumerate([("Chill", "easy"), ("Sneaky", "hard")]):
            bs.append(Button((cx - 20 + i * 120, 345, cx + 88 + i * 120, 387), lab, "lvl", v))
        for i, (lab, v) in enumerate([("On", True), ("Off", False)]):
            bs.append(Button((cx - 20 + i * 120, 405, cx + 88 + i * 120, 447), lab, "snd", v))
        bs.append(Button((cx - 150, 480, cx + 150, 544), "PLAY NOW", "play"))
        self.buttons = bs

    def draw_menu(self):
        t = time.time()
        for i, x in enumerate([W // 2 - 70, W // 2, W // 2 + 70]):
            y = 70 + math.sin(t * 2.4 + i * 0.9) * 10
            self.draw_die(x - 24, y - 24, 48, 1 + (int(t * 1.5) + i * 2) % 6)
        word, cols = "Yalla Ludo", [COL["red"], COL["yellow"], COL["green"], COL["blue"]]
        widths = [self.fonts["xl"].measure(ch) for ch in word]
        x = W // 2 - sum(widths) / 2
        for i, ch in enumerate(word):
            y = 165 + math.sin(t * 3 + i * .5) * 4
            self.text(x + 3, y + 4, ch, "xl", "#0d0f2a", anchor="w")      # ظل
            self.text(x, y, ch, "xl", cols[i % 4], anchor="w")
            x += widths[i]
        for b in self.buttons:
            if b.action == "play":
                self.draw_button(b, big=True)
            else:
                cur = self.sfx.on if b.action == "snd" else self.cfg[b.action]
                self.draw_button(b, selected=(b.value == cur))

    # ---------- صفحة اللعبة ----------
    def enter_game(self):
        self.state = "game"
        self.c.delete("all")
        self.gradient()
        self.draw_board()
        self.rrect(640, 15, 885, 615, 20, tags="st", fill=CARD)
        self.new_game()

    def new_game(self):
        self.players = L.new_players(self.cfg["opp"])
        self.cur, self.face, self.msg = 0, 0, ""
        self.need, self.wait_t, self.movable, self.picked, self.winner = None, 0.0, [], None, None
        self.confetti, self.win_buttons = [], []
        self.gen = self.flow()
        self.buttons = [Button((650, 275, 880, 329), "ROLL", "roll"),
                        Button((650, 560, 720, 600), "Menu", "menu"),
                        Button((730, 560, 800, 600), "New", "new"),
                        Button((810, 560, 880, 600), "Sound", "snd")]

    def flow(self):
        """كل الدور في جينيريتور: yield رقم = استنى ثواني ، yield 'WAIT' = استنى الماوس"""
        while True:
            P = self.players[self.cur]
            sixes = 0
            while True:
                if P.human:
                    self.msg, self.need = "Your turn - roll the dice!", "roll"
                    yield "WAIT"
                else:
                    self.msg = P.name + " is thinking..."
                    yield 0.8
                self.sfx.play("roll")
                for _ in range(8):
                    self.face = random.randint(1, 6)
                    yield 0.07
                v = self.face = random.randint(1, 6)
                if v == 6:
                    self.sfx.play("six")
                sixes = sixes + 1 if v == 6 else 0
                if sixes == 3:
                    self.msg = "Three 6s in a row! Turn lost."
                    yield 1.1
                    break
                valid = L.valid_tokens(P, v)
                if not valid:
                    self.msg = "Rolled %d. No possible moves." % v
                    yield 1.0
                    break
                if P.human and len(valid) > 1:
                    self.msg, self.movable, self.need = "Pick a glowing token to move.", valid, "pick"
                    yield "WAIT"
                    tok, self.movable = self.picked, []
                else:
                    self.msg = "%s rolled %d." % (P.name, v)
                    yield 0.6
                    tok = valid[0] if P.human else L.choose(P, valid, v, self.players, self.cfg["lvl"])
                cap = yield from self.move(tok, v)
                if all(t.p == 56 for t in P.tokens):
                    self.winner = P
                    self.sfx.play("win" if P.human else "lose")
                    if P.human:
                        self.confetti = [[random.uniform(0, W), random.uniform(-H, 0), random.uniform(-1, 1),
                                          random.uniform(2, 5), random.choice(list(COL.values()))] for _ in range(90)]
                    return
                if not (v == 6 or cap or tok.p == 56):
                    break
                self.msg = "Roll again!"
            self.cur = (self.cur + 1) % len(self.players)

    def move(self, t, v):
        start = t.p
        target = 0 if start < 0 else start + v
        if start < 0:
            t.d = 0
            self.sfx.play("exit")
            yield 0.3
        else:
            for s in range(start + 1, target + 1):
                t.d = s
                self.sfx.play("tick")
                yield 0.13
        t.p = target
        cap = L.capture(t, self.players)
        for q in self.players:
            for o in q.tokens:
                o.d = o.p
        if cap:
            self.sfx.play("capture")
            self.msg = "Gotcha! Sent a token back home."
            yield 0.7
        return cap

    def step(self, dt):
        if self.winner or self.need:
            return
        if self.wait_t > 0:
            self.wait_t -= dt
            return
        try:
            r = next(self.gen)
        except StopIteration:
            return
        if isinstance(r, (int, float)):
            self.wait_t = r

    def tok_pos(self, t):
        p = t.d
        if p < 0:
            h, s = L.HOUSE[t.color], L.SPOT[t.n]
            return h[1] + s[1], h[0] + s[0]
        if p == 56:
            return L.FIN[t.color][1], L.FIN[t.color][0]
        c = L.MAIN[L.track(t, p)] if p <= 50 else L.HOMEP[t.color][p - 51]
        return c[1] + .5, c[0] + .5

    def draw_board(self):
        c, g = self.c, lambda col, row: (OX + col * CELL, OY + row * CELL)
        self.rrect(OX, OY, OX + BOARD, OY + BOARD, 16, tags="st", fill="white")
        for color, (r0, c0) in L.HOUSE.items():
            x, y = g(c0, r0)
            self.rrect(x, y, x + 6 * CELL, y + 6 * CELL, 14, tags="st", fill=COL[color])
            self.rrect(x + CELL, y + CELL, x + 5 * CELL, y + 5 * CELL, 12, tags="st", fill="white")
            for a, b in L.SPOT:
                px, py = OX + (c0 + b) * CELL, OY + (r0 + a) * CELL
                c.create_oval(px - 20, py - 20, px + 20, py + 20, fill=LIT[color], outline="", tags="st")
        for i, (r, cc) in enumerate(L.MAIN):
            x, y = g(cc, r)
            self.rrect(x + 2, y + 2, x + CELL - 2, y + CELL - 2, 5, tags="st",
                       fill=COL[BYSTART[i]] if i in BYSTART else "#eef0f8")
            if i in L.STARS:
                pts = []
                for k in range(10):
                    a = -math.pi / 2 + k * math.pi / 5
                    rad = CELL * 0.32 * (1 if k % 2 == 0 else 0.45)
                    pts += [x + CELL / 2 + rad * math.cos(a), y + CELL / 2 + rad * math.sin(a)]
                c.create_polygon(pts, fill="#8b93bd", outline="", tags="st")
        for color, cells in L.HOMEP.items():
            for r, k in cells:
                x, y = g(k, r)
                self.rrect(x + 2, y + 2, x + CELL - 2, y + CELL - 2, 5, tags="st", fill=COL[color])
        a, b, m = 6 * CELL + OX, 9 * CELL + OX, 7.5 * CELL + OX
        a2, b2, m2 = 6 * CELL + OY, 9 * CELL + OY, 7.5 * CELL + OY
        c.create_polygon(a, a2, a, b2, m, m2, fill=COL["red"], outline="", tags="st")
        c.create_polygon(a, a2, b, a2, m, m2, fill=COL["green"], outline="", tags="st")
        c.create_polygon(b, a2, b, b2, m, m2, fill=COL["yellow"], outline="", tags="st")
        c.create_polygon(a, b2, b, b2, m, m2, fill=COL["blue"], outline="", tags="st")

    def draw_tokens(self):
        groups, self.hits = {}, []
        for P in self.players:
            for t in P.tokens:
                groups.setdefault(self.tok_pos(t), []).append(t)
        pulse = 0.5 + 0.5 * math.sin(time.time() * 5.5)
        for (gx, gy), lst in groups.items():
            n = len(lst)
            for i, t in enumerate(lst):
                ang = i / n * 2 * math.pi
                dx, dy = (math.cos(ang) * .22, math.sin(ang) * .22) if n > 1 else (0, 0)
                x, y = OX + (gx + dx) * CELL, OY + (gy + dy) * CELL
                r = CELL * (0.26 if n > 1 else 0.36)
                self.c.create_oval(x - r, y + r * .45, x + r, y + r * 1.1, fill="#b4b4c8", outline="", tags="dyn")
                if t in self.movable:
                    ring = r + 4 + pulse * 4
                    self.c.create_oval(x - ring, y - ring, x + ring, y + ring, outline="white", width=3, tags="dyn")
                self.c.create_oval(x - r, y - r, x + r, y + r, fill=COL[t.color], outline=DARK, width=2, tags="dyn")
                s = r * .32
                self.c.create_oval(x - r * .55 - s, y - r * .55 - s, x - r * .55 + s, y - r * .55 + s,
                                   fill=SHINE[t.color], outline="", tags="dyn")
                self.hits.append((t, x, y, r))

    def draw_game(self):
        self.draw_tokens()
        P = self.players[self.cur]
        self.rrect(655, 30, 870, 78, 12, fill=COL[P.color])
        self.text(762, 54, P.name, "m", DARK if P.color == "yellow" else "white")
        self.draw_die(715, 110, 90, self.face)
        self.buttons[0].enabled = self.need == "roll"
        self.draw_button(self.buttons[0], big=True)
        self.text(660, 350, self.msg, "s", MUTED, anchor="nw", width=215)
        for i, q in enumerate(self.players):
            y = 470 + i * 24
            self.c.create_oval(661, y - 7, 675, y + 7, fill=COL[q.color], outline="", tags="dyn")
            self.text(682, y, q.name, "xs", INK, anchor="w")
            self.text(870, y, "%d/4" % q.finished(), "xs", INK, anchor="e")
        for b in self.buttons[1:]:
            self.draw_button(b)
        if self.winner:
            self.c.create_rectangle(0, 0, W, H, fill="black", stipple="gray50", outline="", tags="dyn")
            x1, y1, x2, y2 = W // 2 - 220, H // 2 - 130, W // 2 + 220, H // 2 + 130
            self.rrect(x1 - 4, y1 - 4, x2 + 4, y2 + 4, 26, fill=ACC)
            self.rrect(x1, y1, x2, y2, 24, fill=CARD)
            me = self.winner.human
            self.text(W // 2, y1 + 70, "You win!" if me else self.winner.name + " wins!", "l", ACC if me else INK)
            self.text(W // 2, y1 + 115, "Absolute legend. The bot is crying." if me else "Revenge match?", "s", MUTED)
            self.win_buttons = [Button((x1 + 40, y1 + 160, x1 + 210, y1 + 214), "Play again", "new"),
                                Button((x1 + 230, y1 + 160, x1 + 400, y1 + 214), "Menu", "menu")]
            for b in self.win_buttons:
                self.draw_button(b, big=True)
            for p in self.confetti:
                p[1] += p[3]
                p[0] += p[2]
                if p[1] > H:
                    p[1] = -10
                self.c.create_rectangle(p[0], p[1], p[0] + 8, p[1] + 12, fill=p[4], outline="", tags="dyn")

    # ---------- أحداث ----------
    def do(self, b):
        self.sfx.play("click")
        if b.action in ("opp", "lvl"):
            self.cfg[b.action] = b.value
        elif b.action == "snd":
            self.sfx.on = b.value if b.value is not None else not self.sfx.on
        elif b.action in ("play", "new"):
            self.enter_game() if self.state == "menu" else self.new_game()
        elif b.action == "menu":
            self.enter_menu()
        elif b.action == "roll" and self.need == "roll":
            self.need = None

    def space(self):
        if self.state == "game" and self.need == "roll":
            self.need = None

    def click(self, x, y):
        pool = self.win_buttons if (self.state == "game" and self.winner) else self.buttons
        for b in pool:
            if b.hit(x, y):
                return self.do(b)
        if self.state == "game" and self.need == "pick":
            best, bd = None, 1e9
            for t, tx, ty, r in self.hits:
                d = math.hypot(tx - x, ty - y)
                if t in self.movable and d <= r * 1.5 and d < bd:
                    best, bd = t, d
            if best:
                self.picked, self.need = best, None

    def tick(self):
        now = time.time()
        dt, self.last = min(now - self.last, 0.1), now
        self.hover = False
        self.c.delete("dyn")
        if self.state == "game":
            self.step(dt)
            self.draw_game()
        else:
            self.draw_menu()
        if self.state == "game" and self.need == "pick":
            self.hover = self.hover or any(t in self.movable and math.hypot(x - self.mouse[0], y - self.mouse[1]) <= r * 1.5
                                           for t, x, y, r in self.hits)
        self.c.config(cursor="hand2" if self.hover else "")
        self.root.after(30, self.tick)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    App().run()
