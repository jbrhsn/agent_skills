"""Mozhi-TTS, the Malayalam voices. Used for ready-made voices and for the user's own. Writes numbers and English words in Malayalam by itself."""
import os
import sys

import numpy as np

from repo_env import die, find_model, model_spec

NAME = "mozhi-tts v4 351ad9e"
MELODY = [1.0, 1.25, 0.8, 1.5]                     # its takes sound alike, so each one moves the melody more or less
ACTED = {"happy": "happy", "sad": "sad", "surprise": "surprised", "anger": "angry", "fear": "fearful", "disgust": "disgusted"}
CREDIT = "Voice: Mozhi-TTS by Nuhman PK (https://huggingface.co/nuhmanpk/mozhi-tts-v1), CC BY-SA 4.0. The voice is AI-generated."


class Mozhi:
    def __init__(self, root, floor=0):
        """floor: Hz below which the voice does not go. Lower notes are lifted gently, the rest of the melody stays."""
        found = {f: find_model(root, model_spec(f)) or die(f"the model {f} is missing; run setup with --language Malayalam")
                 for f in ("mozhi-tts-code", "mozhi-tts-v1")}
        sys.path.insert(0, str(found["mozhi-tts-code"] / "src"))
        from mozhi_tts import engine
        # The half-size files, straight from our folder: its own way to use them puts links into the user's home folder.
        engine.SPLIT_A, engine.SPLIT_B = (os.path.join("onnx", f"split_{p}_fp16.onnx") for p in "ab")
        if floor:
            plain = engine._edit_f0_np

            def lifted(pitch, *how):
                pitch = np.array(plain(pitch, *how), dtype="float64")
                voiced = pitch > 40
                above = 12 * np.log2(pitch[voiced] / floor)                    # in semitones
                pitch[voiced] = floor * 2 ** (2 * np.logaddexp(0, above / 2) / 12)
                return pitch.astype("float32")
            engine._edit_f0_np = lifted
        self.tts = engine.MozhiTTS(str(found["mozhi-tts-v1"]), device="cpu", threads=2, backend="onnx")

    def speak(self, text, voice, take=0, style="book", pace=0.0):
        k = MELODY[take % len(MELODY)]
        self.tts._vpros[voice] = {"k": k, "e_k": 1 + (k - 1) / 2}
        return self.tts(text, voice=voice, emotion=ACTED.get(style), style="conversational" if style == "talk" else None, speed=1 + pace)[0]
