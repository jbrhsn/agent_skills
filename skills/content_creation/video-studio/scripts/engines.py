"""The models that speak, one class per model. Each gives sound at 24 kHz and knows nothing about scripts, pauses or files.

To add a language to Tiny: a model entry in needs.json, its name in LANGUAGES, and its letters in SCRIPTS.
"""

import json
import os
import re
import sys
import time

import numpy as np

import mozhi
from narrate import SR, estimate_seconds, even, trim
from repo_env import die, find_model, model_spec

LANGUAGES = {"English": "en", "Malayalam": "ml", "Tamil": "ta", "Hindi": "hi"}
SCRIPTS = {"Malayalam": "\u0d00-\u0d7f", "Tamil": "\u0b80-\u0bff", "Hindi": "\u0900-\u097f"}
SUGGESTED = ["Easton", "Juniper", "Hugh"]          # a lively man, a warm woman, a calm British man
STYLES = {"book": 3, "talk": 4, "news": 10, "happy": 8, "sad": 12, "surprise": 14, "anger": 1, "fear": 7}
SPEAKER = {"Tamil": 18}                            # the voice of the Rasa model that has styles
MOZHI = {                                          # Malayalam voices: what they are, and their acted styles
    "Arjun": ("man, lively", ["talk", "happy", "sad", "surprise", "anger", "fear", "disgust"]),
    "Vishnu": ("man", ["talk", "happy", "sad", "anger", "fear", "disgust"]),
    "Sooraj": ("man", ["talk"]), "Kannan": ("man", ["talk"]), "Manu": ("man", ["talk"]),
    "Thara": ("woman, lively", ["talk", "happy", "sad", "surprise", "anger", "fear", "disgust"]),
    "Nila": ("woman", ["talk", "sad", "anger"]), "Veena": ("woman", ["talk", "fear"]), "Kili": ("woman", ["talk", "fear"]),
}
CREDIT = {
    "tiny": "Voice: Indic Tiny TTS by Sulabh Katiyar (https://huggingface.co/sulabhkatiyar), trained on the Rasa dataset by AI4Bharat. CC BY 4.0.",
    "rasa": "Voice: vits_rasa_13 by AI4Bharat (https://huggingface.co/ai4bharat/vits_rasa_13), ONNX version by MatiasLin. CC BY 4.0.",
    "mozhi": mozhi.CREDIT,
}


def model(root, folder):
    return find_model(root, model_spec(folder)) or die(f"the model {folder} is missing; run setup with --language for the language of the script")


def voices(root, language):
    """[(name, what it is like)], the suggested ones first."""
    if language == "English":
        rows = [json.loads(line) for line in (model(root, "phonon-voices") / "voices.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
        rows = [r for r in rows if r["language"] == "en"]
        rows.sort(key=lambda r: SUGGESTED.index(r["name"]) if r["name"] in SUGGESTED else len(SUGGESTED))
        kind = lambda r: "character" if r["locale"] == "characters" else f"{'British' if r['locale'] == 'en-gb' else 'American'} {'man' if r['gender'] == 'male' else 'woman'}"
        return [(r["name"], f"{kind(r)}. {r['description']}") for r in rows]
    if language == "Malayalam":
        return [(name, about + "; styles: normal, " + ", ".join(styles)) for name, (about, styles) in MOZHI.items()]
    calm = [("female", "woman, calm reading voice"), ("male", "man, calm reading voice")]
    return calm + ([("expressive", "woman, with a style per line: " + ", ".join(STYLES))] if language in SPEAKER else [])


def styles_of(language, voice):
    """The styles a voice can speak. `book` is its plain reading, for the user `normal`."""
    if language == "Malayalam" and voice in MOZHI:
        return ["book"] + MOZHI[voice][1]
    return list(STYLES) if voice == "expressive" else []


def credit(language, voice):
    return None if language == "English" else CREDIT["mozhi" if voice in MOZHI else "rasa" if voice == "expressive" else "tiny"]


class Engine:
    TAKES, CHATTY = 3, False
    MISSING = "run `clips` first"
    take = 0

    def __init__(self, root, language, voice, pace=0.0, paces=None, style="book", styles=None):
        self.root, self.language, self.voice, self.pace, self.paces = root, language, voice, pace, paces or {}
        self.style, self.styles, self.ready = style, styles or {}, False
        self.compute = self.audio = 0.0

    def pace_of(self, line):
        return self.paces.get(line, self.pace)

    def identity(self, line):
        return [self.NAME, self.language, self.voice, self.pace_of(line)]

    def say(self, text, seed, line=None):
        """One clip. A second try when its length shows that the model ran on or stopped early."""
        if not self.ready:
            os.environ["HF_HUB_OFFLINE"] = "1"
            self.load()
            self.ready = True
        want, best = estimate_seconds(text) / (1 + self.pace_of(line)), None
        for n in range(3):
            t = time.time()
            wav = trim(np.asarray(self.make(text, seed + n, line), dtype="float32"))
            self.compute, self.audio = self.compute + time.time() - t, self.audio + len(wav) / SR
            secs = len(wav) / SR
            wrong = "is much longer than its text" if secs > want * 2 + 2 else "is suspiciously short" if secs < want * 0.35 else None
            if best is None or abs(secs - want) < abs(len(best[0]) / SR - want):
                best = (wav, wrong)
            if not wrong:
                break
        wav, wrong = best
        level = even(wav)
        return (wav, "is silent") if level is None else (level, wrong)


class Phonon(Engine):
    """English. It has no emotion setting: the voice, the punctuation, the pace and the choice between takes make the difference."""
    NAME = "phonon-31m-en a924866"

    def load(self):
        import ptts
        ptts.set_num_threads(2)
        # Folders, never names: with a name the library would download into the user's home folder.
        self.tts = ptts.TTS(str(model(self.root, "phonon-31m-en")), lang="en", quant="q8", voice_catalog=str(model(self.root, "phonon-voices")))
        self.now = None

    def make(self, text, seed, line):
        pace = self.pace_of(line)
        if pace != self.now:
            self.tts.set_conditions({"duration_delta": -2 * pace})
            self.now = pace
        return self.tts.synth(text, voice=self.voice, seed=seed)


class Tiny(Engine):
    """Calm voices for Tamil and Hindi. Reads numbers, dates and English words by itself."""
    NAME = "indic-tiny-tts 0.4.4"

    def load(self):
        shared, own = model(self.root, "indic-tiny-tts"), model(self.root, f"indic-tiny-tts-{self.language.lower()}")
        sys.path.insert(0, str(shared))
        from indic_tiny_tts import infer
        infer.VOCODER = str(shared / "vocoder.safetensors")        # one file for all languages; an absolute path wins over the model's folder
        self.tts = infer.TinyTTS(own, device="cpu", threads=1)

    def make(self, text, seed, line):
        return self.tts.synthesize(text, voice=self.voice, speed=1 + self.pace_of(line), seed=seed)


class Rasa(Tiny):
    """Tamil with a style per line. It draws its own random numbers, so every take is different."""
    NAME = "vits-rasa-13 b5afd4e"

    def identity(self, line):
        return super().identity(line) + [self.styles.get(line, self.style)]

    def load(self):
        super().load()                                              # for its reading of numbers and English words
        import onnxruntime
        folder = model(self.root, "vits-rasa-13")
        self.ids = {}
        for row in (folder / "tokens.txt").read_text(encoding="utf-8").split("\n"):
            sign, _, number = row.rpartition(" ")
            if number:
                self.ids[sign or " "] = int(number)
        options = onnxruntime.SessionOptions()
        options.intra_op_num_threads = 4
        self.net = onnxruntime.InferenceSession(str(folder / "model.onnx"), options, providers=["CPUExecutionProvider"])

    def make(self, text, seed, line):
        ids = [0]
        for c in self.tts.normalize(text):
            if c in self.ids:
                ids += [self.ids[c], 0]
        f = lambda v: np.array([v], "float32")
        given = [np.array([ids], "int64"), np.array([len(ids)], "int64"), f(0.667), f(1 / (1 + self.pace_of(line))), f(0.8),
                 np.array([SPEAKER[self.language]], "int64"), np.array([STYLES[self.styles.get(line, self.style)]], "int64")]
        wav = self.net.run(None, dict(zip([i.name for i in self.net.get_inputs()], given)))[0].reshape(-1)
        from scipy.signal import resample_poly
        return resample_poly(wav, 160, 147)                         # 22,050 to 24,000


class Mozhi(Engine):
    """Malayalam, with acted styles. Writes numbers and English words in Malayalam by itself."""
    NAME, MOODS = mozhi.NAME, ["as before", "livelier", "calmer", "very lively"]    # what each melody of mozhi.MELODY does

    def style_of(self, line):
        style = self.styles.get(line, self.style)
        return style if style in styles_of(self.language, self.voice) else "book"

    def identity(self, line):
        return super().identity(line) + [self.style_of(line)]

    def load(self):
        self.tts = mozhi.Mozhi(self.root)

    def make(self, text, seed, line):
        return self.tts.speak(text, self.voice, self.take, self.style_of(line), self.pace_of(line))


def engine(root, language, voice, **how):
    return (Phonon if language == "English" else Mozhi if voice in MOZHI else Rasa if voice == "expressive" else Tiny)(root, language, voice, **how)
