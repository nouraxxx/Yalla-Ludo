# sounds.py - أصوات مولّدة بالكود ومن غير أي مكتبات (winsound جاهزة مع ويندوز)
import array
import math
import os
import random
import subprocess
import sys
import tempfile
import wave

RATE = 44100


def _wave(freq, dur, kind="sine", vol=0.3, to=None):
    n, ph, out = int(RATE * dur), 0.0, array.array("h")
    for i in range(n):
        f = freq + (to - freq) * i / n if to else freq
        ph += 2 * math.pi * f / RATE
        if kind == "square":
            s = 1.0 if math.sin(ph) >= 0 else -1.0
        elif kind == "saw":
            s = (ph / (2 * math.pi)) % 1 * 2 - 1
        else:
            s = math.sin(ph)
        out.append(int(s * (1 - i / n) ** 2 * vol * 32767))
    return out


def _save(path, parts):
    data = array.array("h")
    for p in parts:
        data.extend(p)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data.tobytes())


class Sfx:
    def __init__(self):
        self.on, self.files = True, {}
        self.player = None
        if sys.platform == "win32":
            import winsound
            self.winsound = winsound
        elif sys.platform == "darwin":
            self.player = "afplay"
        else:
            self.player = "aplay"
        folder = tempfile.mkdtemp(prefix="yalla_ludo_")
        arp = lambda notes, d, k: [_wave(f, d, k, .25) for f in notes]
        sounds = {
            "click": [_wave(440, .06, "square", .12)],
            "tick": [_wave(620, .05, "sine", .3)],
            "roll": [_wave(random.randint(200, 600), .04, "square", .14) for _ in range(7)],
            "six": arp([784, 988, 1175], .1, "sine"),
            "exit": arp([523, 659, 784], .1, "sine"),
            "capture": [_wave(500, .35, "saw", .25, to=90)],
            "win": arp([523, 659, 784, 1047, 784, 1047, 1319], .16, "sine"),
            "lose": [_wave(330, .7, "saw", .22, to=90)],
        }
        for name, parts in sounds.items():
            self.files[name] = os.path.join(folder, name + ".wav")
            _save(self.files[name], parts)

    def play(self, name):
        if not self.on or name not in self.files:
            return
        try:
            if sys.platform == "win32":
                self.winsound.PlaySound(self.files[name], self.winsound.SND_FILENAME | self.winsound.SND_ASYNC)
            else:
                subprocess.Popen([self.player, self.files[name]],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass        # مفيش صوت: اللعبة تكمل عادي
