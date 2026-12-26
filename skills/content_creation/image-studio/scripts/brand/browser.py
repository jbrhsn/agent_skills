"""Takes a picture or a text result from a local page. Standard library only."""
import base64, os, re, shutil, subprocess, tempfile, time
from pathlib import Path
import browser_setup as setup


def find_browser():
    return setup.find_browser()


def _run(html, folder, args, done, limit=60):
    """done(work) returns the result or None. Returns None if no browser is there or it fails."""
    exe = find_browser()
    if not exe:
        return None
    work = Path(tempfile.mkdtemp(prefix="bk-tmp-", dir=Path(folder).resolve()))
    try:
        page = work / "page.html"
        page.write_text(html, encoding="utf-8")
        cmd = [exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--disable-extensions", "--disable-background-networking",
               "--allow-file-access-from-files", "--force-color-profile=srgb", f"--user-data-dir={work / 'profile'}", "--virtual-time-budget=6000",
               *[a.replace("@", str(work)) for a in args], page.as_uri()]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            cmd.insert(1, "--no-sandbox")
        with open(work / "out.txt", "wb") as out, open(work / "err.txt", "wb") as err:
            p = subprocess.Popen(cmd, stdout=out, stderr=err, stdin=subprocess.DEVNULL)
            end = time.time() + limit
            got = None
            while time.time() < end and got is None:
                dead = p.poll() is not None
                time.sleep(.2)
                got = done(work)
                if dead:
                    break
            if p.poll() is None:
                p.terminate()
                try:
                    p.wait(5)
                except subprocess.TimeoutExpired:
                    p.kill(); p.wait()
            return got
    finally:
        for _ in range(5):
            shutil.rmtree(work, ignore_errors=True)
            if not work.exists():
                break
            time.sleep(.3)


def shot(html, folder, w, h):
    """PNG bytes of a page, or None."""
    def done(work):
        f = work / "shot.png"
        return f.read_bytes() if f.exists() and f.read_bytes()[-8:-4] == b"IEND" else None
    return _run(html, folder, [f"--window-size={w},{h}", "--screenshot=@/shot.png"], done)


def as_png(path, folder, most=1200):
    """Any picture a browser can show -> PNG bytes, or None."""
    kind = {"jpg": "jpeg", "svg": "svg+xml"}.get(path.suffix[1:].lower(), path.suffix[1:].lower())
    uri = f"data:image/{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"
    html = f"""<body><script>const i=new Image();i.onload=()=>{{const k={most}/Math.max(i.width,i.height),c=document.createElement('canvas');const q={'k' if kind == 'svg+xml' else 'Math.min(1,k)'};
c.width=Math.round(i.width*q);c.height=Math.round(i.height*q);c.getContext('2d').drawImage(i,0,0,c.width,c.height);document.body.textContent='BKPNG'+c.toDataURL('image/png').split(',')[1]+'END'}};i.src='{uri}'</script>"""

    def done(work):
        m = re.search(rb"BKPNG([A-Za-z0-9+/=]+)END", (work / "out.txt").read_bytes())
        return base64.b64decode(m[1]) if m else None
    return _run(html, folder, ["--dump-dom"], done)
