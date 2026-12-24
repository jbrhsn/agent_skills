"""Changes whose voice is heard in a recording and leaves words, rhythm and melody as they are. For Malayalam, where no
free model clones a voice well by itself: a Malayalam voice reads the line, and this puts the user's voice over it.

The network is the tone colour converter of OpenVoice V2, cut down to what a conversion needs.
OpenVoice: Copyright 2024 MyShell.ai, MIT licence, https://github.com/myshell-ai/OpenVoice

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation
files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy,
modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the
Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice
shall be included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY
OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR
PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR
THE USE OR OTHER DEALINGS IN THE SOFTWARE.
"""
import numpy as np
import torch
from scipy.signal import resample_poly
from torch import nn
from torch.nn import functional as F

RATE, FFT, HOP, BINS = 22050, 1024, 256, 513
WIDTH, TONE = 192, 256                             # channels inside, and numbers that describe a voice
NOISE = 0.3


class Gated(nn.Module):
    """Convolutions that listen to a description of the voice."""

    def __init__(self, layers):
        super().__init__()
        self.cond_layer = nn.Conv1d(TONE, 2 * WIDTH * layers, 1)
        self.in_layers = nn.ModuleList(nn.Conv1d(WIDTH, 2 * WIDTH, 5, padding=2) for _ in range(layers))
        self.res_skip_layers = nn.ModuleList(nn.Conv1d(WIDTH, WIDTH * (1 if i == layers - 1 else 2), 1) for i in range(layers))

    def forward(self, x, voice):
        total, hints = 0, self.cond_layer(voice).chunk(len(self.in_layers), 1)
        for layer, skip, hint in zip(self.in_layers, self.res_skip_layers, hints):
            a, b = (layer(x) + hint).chunk(2, 1)
            y = skip(torch.tanh(a) * torch.sigmoid(b))
            if y.shape[1] > WIDTH:
                x, y = x + y[:, :WIDTH], y[:, WIDTH:]
            total = total + y
        return total


class Encoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.pre, self.enc, self.proj = nn.Conv1d(BINS, WIDTH, 1), Gated(16), nn.Conv1d(WIDTH, 2 * WIDTH, 1)

    def forward(self, x, voice):
        mean, spread = self.proj(self.enc(self.pre(x), voice)).chunk(2, 1)
        return mean + torch.randn_like(mean) * NOISE * torch.exp(spread)


class Coupling(nn.Module):
    def __init__(self):
        super().__init__()
        self.pre, self.enc, self.post = nn.Conv1d(WIDTH // 2, WIDTH, 1), Gated(4), nn.Conv1d(WIDTH, WIDTH // 2, 1)

    def forward(self, x, voice, sign):
        a, b = x.chunk(2, 1)
        return torch.cat([a, b + sign * self.post(self.enc(self.pre(a), voice))], 1)


class Flow(nn.Module):
    """Takes a voice out of the sound; backwards, it puts one in."""

    def __init__(self):
        super().__init__()
        self.flows = nn.ModuleList(Coupling() if i % 2 == 0 else nn.Identity() for i in range(8))   # the odd ones turn the channels over

    def out(self, x, voice):
        for step in self.flows[::2]:
            x = step(x, voice, 1).flip(1)
        return x

    def into(self, x, voice):
        for step in reversed(self.flows[::2]):
            x = step(x.flip(1), voice, -1)
        return x


class Block(nn.Module):
    def __init__(self, width, size):
        super().__init__()
        make = lambda gaps: nn.ModuleList(nn.Conv1d(width, width, size, dilation=d, padding=(size - 1) * d // 2) for d in gaps)
        self.convs1, self.convs2 = make((1, 3, 5)), make((1, 1, 1))

    def forward(self, x):
        for a, b in zip(self.convs1, self.convs2):
            x = x + b(F.leaky_relu(a(F.leaky_relu(x, 0.1)), 0.1))
        return x


class Decoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv_pre, self.cond = nn.Conv1d(WIDTH, 512, 7, padding=3), nn.Conv1d(TONE, 512, 1)
        self.ups = nn.ModuleList(nn.ConvTranspose1d(512 >> i, 256 >> i, 2 * u, u, padding=u // 2) for i, u in enumerate((8, 8, 2, 2)))
        self.resblocks = nn.ModuleList(Block(256 >> i, size) for i in range(4) for size in (3, 7, 11))
        self.conv_post = nn.Conv1d(32, 1, 7, padding=3, bias=False)

    def forward(self, x, voice):
        x = self.conv_pre(x) + self.cond(voice)
        for i, up in enumerate(self.ups):
            x = up(F.leaky_relu(x, 0.1))
            x = sum(block(x) for block in self.resblocks[3 * i:3 * i + 3]) / 3
        return torch.tanh(self.conv_post(F.leaky_relu(x)))


class Describer(nn.Module):
    """A recording to the numbers that describe its voice."""

    def __init__(self):
        super().__init__()
        sizes = [1, 32, 32, 64, 64, 128, 128]
        self.layernorm = nn.LayerNorm(BINS)
        self.convs = nn.ModuleList(nn.Conv2d(a, b, 3, 2, 1) for a, b in zip(sizes, sizes[1:]))
        self.gru, self.proj = nn.GRU(128 * 9, 128, batch_first=True), nn.Linear(128, TONE)

    def forward(self, x):
        x = self.layernorm(x.transpose(1, 2))[:, None]
        for conv in self.convs:
            x = F.relu(conv(x))
        return self.proj(self.gru(x.transpose(1, 2).flatten(2))[1][0])[..., None]


class Overlay(nn.Module):
    def __init__(self, folder):
        super().__init__()
        self.enc_q, self.flow, self.dec, self.ref_enc = Encoder(), Flow(), Decoder(), Describer()
        saved = torch.load(folder / "converter" / "checkpoint.pth", map_location="cpu", weights_only=True)["model"]
        for name in [n for n in saved if n.endswith(".weight_g")]:        # stored as length and direction; joined it is an ordinary layer
            v = saved.pop(name[:-1] + "v")
            saved[name[:-2]] = v * saved.pop(name) / v.flatten(1).norm(dim=1).view(-1, *[1] * (v.dim() - 1))
        self.load_state_dict(saved)
        self.eval()

    @staticmethod
    def picture(wav, rate):
        """The sound as the network reads it."""
        shared = np.gcd(RATE, rate)
        wav = torch.tensor(np.asarray(resample_poly(wav, RATE // shared, rate // shared), dtype="float32"))
        edge = (FFT - HOP) // 2
        if len(wav) < 2 * edge:
            wav = F.pad(wav, (0, 2 * edge - len(wav)))
        wav = F.pad(wav[None, None], (edge, edge), mode="reflect")[0]
        return torch.sqrt(torch.stft(wav, FFT, HOP, FFT, torch.hann_window(FFT), center=False, return_complex=True).abs() ** 2 + 1e-6)

    @torch.inference_mode()
    def describe(self, wav, rate):
        return self.ref_enc(self.picture(wav, rate))

    @torch.inference_mode()
    def convert(self, wav, rate, source, target, seed):
        """The same speech with the voice `target` instead of `source`, at the rate it came in."""
        torch.manual_seed(seed)
        nobody = torch.zeros_like(source)
        sound = self.flow.out(self.enc_q(self.picture(wav, rate), nobody), source)
        out = self.dec(self.flow.into(sound, target), nobody)[0, 0].numpy()
        shared = np.gcd(RATE, rate)
        return resample_poly(out, rate // shared, RATE // shared).astype("float32")
