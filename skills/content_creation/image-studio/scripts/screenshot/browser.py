"""Drives a headless Chrome, Edge or Chromium. Standard library only."""
import os
import shutil
import struct
import subprocess
import sys
import time
import zlib
from pathlib import Path


import chrome  # noqa: E402
from job import Stop  # noqa: E402


def say(*a):
    try:
        print(*a, flush=True)
    except BrokenPipeError:         # the reader, such as "head", has seen enough; finish the work quietly
        sys.stdout = open(os.devnull, "w")


def find_browser():
    exe = chrome.find_browser()
    if not exe and os.environ.get(chrome.ENV):
        raise Stop(chrome.missing())
    return exe


def run_browser(exe, work, args, page, finished, limit=75):
    """Start headless Chrome, stop as soon as the result is there. Chrome can stay open after it is done."""
    cmd = [exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
           "--disable-extensions", "--disable-background-networking", "--allow-file-access-from-files", "--force-color-profile=srgb",
           f"--user-data-dir={work / 'profile'}", "--virtual-time-budget=8000", *args, page.as_uri()]
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        cmd.insert(1, "--no-sandbox")  # Chrome refuses to start as root without it; the page is a local file
    log = work / "log.txt"
    with open(work / "out.txt", "wb") as out, open(log, "wb") as err:
        p = subprocess.Popen(cmd, stdout=out, stderr=err, stdin=subprocess.DEVNULL)
        end = time.time() + limit
        try:
            while time.time() < end:
                if finished():
                    return
                if p.poll() is not None:
                    time.sleep(.2)
                    if finished():
                        return
                    break
                time.sleep(.15)
        finally:
            if p.poll() is None:
                p.terminate()
                try:
                    p.wait(5)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait()
    why = log.read_text(errors="replace").strip().splitlines()[-3:]
    raise Stop("the browser gave no result. " + (" / ".join(why) or "No message from it.") +
               "\nTry IMAGE_BROWSER=/path/to/another/chrome, or use the check page: sc.py make PAGE.html --check-page")


def crop_png(data, width, height):
    """Keep the top-left width x height pixels. Chrome's window can be a little larger than the canvas."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise Stop("the browser wrote something that is not a PNG.")
    pos, idat, keep, head = 8, [], [], None
    while pos < len(data):
        n, = struct.unpack(">I", data[pos:pos + 4])
        kind, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + n]
        pos += n + 12
        if kind == b"IHDR":
            head = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat.append(body)
        elif kind != b"IEND":
            keep.append((kind, body))
    w, h, depth, colour, _, _, lace = head
    if w < width or h < height:
        raise Stop(f"the picture came out {w}x{h}, smaller than the canvas {width}x{height}. Use --scale 1.")
    if (w, h) == (width, height):
        return data
    if depth != 8 or colour not in (2, 6) or lace:
        raise Stop("the browser wrote an unusual kind of PNG that cannot be cropped.")
    bpp = 3 if colour == 2 else 4
    raw, step = zlib.decompress(b"".join(idat)), w * bpp + 1
    rows = b"".join(raw[y * step:y * step + 1 + width * bpp] for y in range(height))
    chunk = lambda k, b: struct.pack(">I", len(b)) + k + b + struct.pack(">I", zlib.crc32(k + b))
    return data[:8] + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, depth, colour, 0, 0, 0)) + \
        b"".join(chunk(k, b) for k, b in keep) + chunk(b"IDAT", zlib.compress(rows, 7)) + chunk(b"IEND", b"")
