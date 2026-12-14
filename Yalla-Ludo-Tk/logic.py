# logic.py - قواعد اللعبة والذكاء الاصطناعي (من غير أي رسم)
import random

START = {"red": 0, "green": 13, "yellow": 26, "blue": 39}
SAFE = [0, 8, 13, 21, 26, 34, 39, 47]
STARS = [8, 21, 34, 47]
SETS = {1: ["red", "yellow"], 2: ["red", "green", "yellow"], 3: ["red", "green", "yellow", "blue"]}

# [صف, عمود] لكل خانة في المسار الرئيسي (52 خانة)
MAIN = [[6, 1], [6, 2], [6, 3], [6, 4], [6, 5], [5, 6], [4, 6], [3, 6], [2, 6], [1, 6], [0, 6], [0, 7], [0, 8],
        [1, 8], [2, 8], [3, 8], [4, 8], [5, 8], [6, 9], [6, 10], [6, 11], [6, 12], [6, 13], [6, 14], [7, 14],
        [8, 14], [8, 13], [8, 12], [8, 11], [8, 10], [8, 9], [9, 8], [10, 8], [11, 8], [12, 8], [13, 8],
        [14, 8], [14, 7], [14, 6], [13, 6], [12, 6], [11, 6], [10, 6], [9, 6], [8, 5], [8, 4], [8, 3],
        [8, 2], [8, 1], [8, 0], [7, 0], [6, 0]]
HOMEP = {"red": [[7, i] for i in range(1, 6)], "green": [[i, 7] for i in range(1, 6)],
         "yellow": [[7, i] for i in range(13, 8, -1)], "blue": [[i, 7] for i in range(13, 8, -1)]}
HOUSE = {"red": [0, 0], "green": [0, 9], "yellow": [9, 9], "blue": [9, 0]}
SPOT = [[2, 2], [2, 4], [4, 2], [4, 4]]
FIN = {"red": [7.5, 6.5], "green": [6.5, 7.5], "yellow": [7.5, 8.5], "blue": [8.5, 7.5]}


class Token:
    def __init__(self, color, n):
        self.color, self.n = color, n
        self.p = -1      # -1 البيت | 0-50 المسار | 51-55 المسار النهائي | 56 وصل
        self.d = -1      # المكان المعروض (للأنيميشن)


class Player:
    def __init__(self, color, human):
        self.color, self.human = color, human
        self.name = "You (Red)" if human else "Bot " + color.capitalize()
        self.tokens = [Token(color, i) for i in range(4)]

    def finished(self):
        return sum(1 for t in self.tokens if t.p == 56)


def new_players(opponents):
    return [Player(c, i == 0) for i, c in enumerate(SETS[opponents])]


def track(t, p=None):
    p = t.p if p is None else p
    return -1 if p < 0 or p > 50 else (START[t.color] + p) % 52


def can_move(t, v):
    if t.p == 56:
        return False
    return v == 6 if t.p < 0 else t.p + v <= 56


def valid_tokens(player, v):
    return [t for t in player.tokens if can_move(t, v)]


def enemy_at(players, idx, color):
    return any(track(o) == idx for q in players if q.color != color for o in q.tokens)


def capture(t, players):
    idx = track(t)
    if idx < 0 or idx in SAFE:
        return False
    hit = False
    for q in players:
        if q.color != t.color:
            for o in q.tokens:
                if track(o) == idx:
                    o.p = o.d = -1
                    hit = True
    return hit


def choose(player, valid, v, players, level):
    if level == "easy":
        return random.choice(valid)

    def score(t):
        to = 0 if t.p < 0 else t.p + v
        idx = (START[t.color] + to) % 52 if to <= 50 else -1
        s = to * 0.4 + random.random()
        if t.p < 0: s += 30
        if to == 56: s += 45
        if 50 < to < 56: s += 12
        if idx >= 0:
            s += 14 if idx in SAFE else (60 if enemy_at(players, idx, t.color) else 0)
        return s
    return max(valid, key=score)
