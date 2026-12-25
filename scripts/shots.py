#!/usr/bin/env python3
"""Screenshots of the Kernal Studio manual, taken without a human.

    scripts/shots.py status                    what the changes of the IDE may have outdated
    scripts/shots.py status --since REV        what the changes since this commit of the IDE outdate
    scripts/shots.py check                     languages, pictures and labels agree (run by the CI)
    scripts/shots.py take [--stale] [--lang en,fr] [NAME...]
    scripts/shots.py reviewed PAGE...|--all    the text of these pages is up to date

Everything comes from manuals/kernal-studio/: `manual.toml` (languages), `shots.toml` (pages
and shots), `demo/` (sample projects). `shots.lock.toml` keeps the commit of Kernal Studio each
page was reviewed at and each shot was taken at.

Each shot runs the IDE in its own X server (never the user's screen) and its own home folder
(/home/demo, never the user's configuration, no network). The labels typed in the search box
are written in English in shots.toml and translated with the catalogs of the IDE. A new
picture replaces the old one only if it shows something else.

Needs: Xvfb, xdotool, bwrap, Python 3.11+ with Pillow, the ROMs named in the c64.toml of Kernal
Studio. KERNAL_STUDIO=/path and STARDRIFT=/path if they are not next to this repository.
"""

import argparse
import concurrent.futures
import fnmatch
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
import unicodedata
from pathlib import Path

try:
    from PIL import Image, ImageChops, ImageGrab
except ImportError:
    Image = None  # Only `take` needs it.

REPO = Path(__file__).resolve().parent.parent
MANUAL = REPO / "manuals" / "kernal-studio"
STUDIO = Path(os.environ.get("KERNAL_STUDIO", REPO.parent / "kernal-studio")).resolve()
STARDRIFT = Path(os.environ.get("STARDRIFT", REPO.parent / "StarDrift")).resolve()
LOCK = MANUAL / "shots.lock.toml"
BINARY = STUDIO / "target" / "release" / "c64-ide"

SCALE = 2  # The packs show figures at half their size.
SCREEN = (1280, 800)  # Points. Coordinates of shots.toml are in points too.
MAX_WIDTH = 1700  # Pixels: the width of a page of the documentation.
SAME = 60  # Pixels that may differ between two pictures of the same thing.
WORKERS = 5
FIRST_DISPLAY = 120
MENUS = ("File", "Edit", "View", "Project", "Tools", "Emulator", "Help")
NOT_SHOWN = ("README.md", "LICENSE.md", ".gitignore")
SHARED_SETTINGS = ("project.toml", "build.toml", ".gitignore")


def load(path):
    return tomllib.loads(path.read_text(encoding="utf-8"))


def languages():
    """The languages of the manual: the only list there is."""
    return list(load(MANUAL / "manual.toml")["title"])


def manifest():
    m = load(MANUAL / "shots.toml")
    return m["page"], m["shot"]


# --- what is outdated -------------------------------------------------------


def git(*args):
    return subprocess.run(
        ["git", "-C", str(STUDIO), *args], capture_output=True, text=True
    )


def head():
    return git("rev-parse", "HEAD").stdout.strip()


_changed = {}


def changed_since(commit):
    """Files of the IDE changed since a commit, uncommitted ones included."""
    if commit not in _changed:
        r = git("diff", "--name-only", commit) if commit else None
        if r is None or r.returncode:
            _changed[commit] = None  # Unknown commit: everything may have changed.
        else:
            new = git("ls-files", "--others", "--exclude-standard").stdout
            _changed[commit] = (r.stdout + new).split("\n")
    return _changed[commit]


def outdated(commit, uses):
    files = changed_since(commit)
    if files is None:
        return ["(never recorded)"]
    return [f for f in files if f and any(fnmatch.fnmatch(f, u) for u in uses)]


def read_lock():
    lock = load(LOCK) if LOCK.exists() else {}
    return {"pages": lock.get("pages", {}), "shots": lock.get("shots", {})}


def write_lock(lock):
    out = ["# Written by scripts/shots.py: commits of kernal-studio. Do not edit.\n"]
    for table in ("pages", "shots"):
        out.append(f"\n[{table}]\n")
        for key, value in sorted(lock[table].items()):
            out.append(f"{json.dumps(key)} = {json.dumps(value)}\n")
    LOCK.write_text("".join(out), encoding="utf-8")


def pictures_of(page, lang):
    """Shots a page shows, in order."""
    path = MANUAL / lang / f"{page}.md"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    return re.findall(r"\]\(images/([a-z0-9-]+)\.png\)", text)


def uses_of(name, shots, pages):
    """Sources a shot depends on: its own list, or those of its pages."""
    if "uses" in shots[name]:
        return shots[name]["uses"]
    first = languages()[0]
    return sorted({u for p, d in pages.items() if name in pictures_of(p, first) for u in d["uses"]})


def stale_shots(langs, pages, shots):
    lock = read_lock()["shots"]
    for name in shots:
        uses = uses_of(name, shots, pages)
        for lang in langs:
            entry = lock.get(f"{lang}/{name}", "")
            commit, _, definition = entry.partition(" ")
            why = outdated(commit, uses)
            if definition != fingerprint(shots[name], lang):
                why = ["shots.toml or demo/"] + why
            if not (MANUAL / lang / "images" / f"{name}.png").exists():
                why = ["(no picture)"]
            if why:
                yield name, lang, why


def fingerprint(shot, lang):
    """Changes when the definition of a shot or its sample project does."""
    import hashlib

    h = hashlib.sha256(json.dumps(shot, sort_keys=True).encode())
    project = shot.get("project", "stardrift")
    if project:
        for path in project_files(project, lang):
            h.update(path[1].read_bytes())
    return h.hexdigest()[:12]


def status(langs, pages, shots):
    lock = read_lock()["pages"]
    print("Pages to read again (sources changed since the last review):")
    none = True
    for page, d in pages.items():
        why = outdated(lock.get(page, ""), d["uses"])
        if why:
            none = False
            print(f"  {page}: {', '.join(why[:6])}{' …' if len(why) > 6 else ''}")
            if lock.get(page) and changed_since(lock[page]) is not None:
                print(f"      git -C {STUDIO} diff {lock[page][:12]} -- {' '.join(why[:6])}")
    if none:
        print("  none")
    print("Shots to take again (scripts/shots.py take --stale):")
    stale = {}
    for name, lang, why in stale_shots(langs, pages, shots):
        stale.setdefault((name, tuple(why)), []).append(lang)
    for (name, why), ls in stale.items():
        print(f"  {name} [{','.join(ls)}]: {', '.join(why[:4])}{' …' if len(why) > 4 else ''}")
    if not stale:
        print("  none")
    problems = check(langs, pages, shots)
    for p in problems:
        print(f"PROBLEM: {p}")
    return 1 if problems else 0


def unknown_labels(lang, pages):
    """Menu paths (**File ▸ Settings…**) that the interface does not have, after a label has
    changed. The paths of other programs start with a word it does not know: left out."""
    texts = catalog(lang)
    known = {bare(t) for t in (texts if lang == "en" or not texts else texts.values())}
    known |= {bare(t) for t in catalog("fr")} if lang == "en" else set()
    out = []
    for page in pages:
        path = MANUAL / lang / f"{page}.md"
        for menu in re.findall(r"\*\*([^*\n]* ▸ [^*\n]*)\*\*", path.read_text()) if path.is_file() else []:
            parts = [bare(t) for t in menu.split(" ▸ ")]
            if parts[0] in known:
                out += [f'{lang}/{page}.md: "{menu}": no label "{t}"' for t in parts if t not in known]
    return sorted(set(out))


def status_since(rev, pages, shots):
    """What the changes since a commit of the IDE outdate, whatever was reviewed or taken."""
    if changed_since(rev) is None:
        raise SystemExit(f"{rev}: unknown commit of {STUDIO}")
    for title, uses in (
        ("Pages to read again:", {p: d["uses"] for p, d in pages.items()}),
        ("Pictures to take again:", {n: uses_of(n, shots, pages) for n in shots}),
    ):
        found = [(name, outdated(rev, u)) for name, u in uses.items()]
        found = [(name, why) for name, why in found if why]
        if found:
            print(title)
        for name, why in found:
            print(f"  {name}: {', '.join(why[:4])}{' …' if len(why) > 4 else ''}")
    return 0


def check(langs, pages, shots):
    """What no build would notice."""
    out = []
    shown = set()
    for lang in langs:
        files = {p.stem for p in (MANUAL / lang).glob("*.md")}
        out += [f"{lang}/{p}.md is missing" for p in sorted(set(pages) - files)]
        out += [f"{lang}/{p}.md has no [page] in shots.toml" for p in sorted(files - set(pages))]
        for page in pages:
            names = pictures_of(page, lang)
            shown |= set(names)
            if names != pictures_of(page, langs[0]):
                out.append(f"{page}: {lang} does not show the same pictures as {langs[0]}")
            out += [f"{lang}/{page}.md: no shot named {n}" for n in names if n not in shots]
        for png in (MANUAL / lang / "images").glob("*.png"):
            if png.stem not in shots:
                out.append(f"{lang}/images/{png.name} is in no shot: delete it")
        out += unknown_labels(lang, pages)
    out += [f"shot {n} is shown nowhere" for n in shots if n not in shown]
    return out


# --- taking a shot ----------------------------------------------------------


def bare(label):
    return label.replace("’", "'").strip().rstrip("…:").strip()


def catalog(lang):
    """English texts of the interface and their translation."""
    texts = {}
    for path in sorted((STUDIO / "c64-i18n" / "locales" / lang).glob("*.toml")):
        texts.update(load(path))
    return texts


def project_files(project, lang):
    """Files of a sample project. "stardrift" is the public demo, next to this repository;
    the others are in demo/. The files of demo/<project>/<lang> (English ones when the
    language has none) replace those of the project."""
    base = MANUAL / "demo" / project
    own = base / lang if (base / lang).is_dir() else base / "en"
    root = STARDRIFT if project == "stardrift" else base / "common"
    if not root.is_dir():
        raise SystemExit(f"{root} is missing (or set STARDRIFT=/path/to/it)")
    found = {}
    for folder in (root, own):
        for path in sorted(folder.rglob("*")) if folder.is_dir() else []:
            name = path.relative_to(folder)
            if path.is_file() and str(name) not in NOT_SHOWN and name.parts[0] not in (".git", "build"):
                if name.parts[0] == ".c64" and name.name not in SHARED_SETTINGS:
                    continue  # Personal state of whoever opened the project.
                found[str(name)] = path
    return sorted(found.items())


def plain(text):
    """Without accents nor signs, which xdotool cannot type: the search box ignores them."""
    text = unicodedata.normalize("NFD", text.replace("…", "").replace("ß", "ss"))
    return "".join(c for c in text if c.isascii()).strip()


def toml_value(v):
    return json.dumps(v, ensure_ascii=False)


ROMS = (
    "kernal basic chargen drive1541 c128_kernal c128_basic_lo c128_basic_hi c128_chargen "
    "plus4_kernal plus4_kernal_ntsc plus4_basic plus4_function_lo plus4_function_hi dos1551"
).split()

PLACES = {
    "left": ["files", "git"],
    "right": ["screen", "cpu", "port", "disasm", "stack", "breakpoints", "watches", "sid",
              "joystick", "vic", "screen80", "drive_cpu", "drive_disasm", "ted"],
    "bottom": ["compiler", "memory", "history", "keyboard", "snapshots", "drive_memory"],
}


class Session:
    """The IDE in its own X server and home folder."""

    def __init__(self, shot, lang, display):
        self.shot, self.lang = shot, lang
        self.display = f":{display}"
        self.texts = catalog(lang)
        self.processes = []
        self.home = Path(tempfile.mkdtemp(prefix="ks-shot-"))

    def tr(self, text):
        if self.lang == "en" or text in self.texts:
            return self.texts.get(text, text)
        raise SystemExit(f"no translation of {text!r} in {self.lang}")

    def __enter__(self):
        try:
            self.prepare()
            self.start()
        except BaseException:
            self.__exit__()
            raise
        return self

    def __exit__(self, *_):
        for p in reversed(self.processes):
            p.terminate()
            try:
                p.wait(5)
            except subprocess.TimeoutExpired:
                p.kill()
        shutil.rmtree(self.home, ignore_errors=True)

    def prepare(self):
        shot, home = self.shot, self.home
        config = home / ".config" / "kernal-studio"
        (config / "doc").mkdir(parents=True)
        for pack in (REPO / "dist").glob("*.ksdoc"):
            shutil.copy(pack, config / "doc")
        roms = load(STUDIO / "c64.toml").get("roms", {})
        (home / "roms").mkdir()
        lines = ["[roms]"]
        for key in ROMS:
            if key in roms:
                name = Path(roms[key]).name
                shutil.copy(roms[key], home / "roms" / name)
                lines.append(f'{key} = "/home/demo/roms/{name}"')
        lines += ["[ide]", f'language = "{self.lang}"', "profile = 1", "check_updates = false"]
        for key, value in shot.get("ide", {}).items():
            lines.append(f"{key} = {toml_value(value)}")
        opened = shot.get("panels", ["files"])
        floating = shot.get("floating", [])
        # The panels open come first in their bar, in the order of the shot.
        order = {
            place: [p for p in opened if p in names] + [p for p in names if p not in opened]
            for place, names in PLACES.items()
        }
        for profile in (1, 2):
            lines += ["[[ide.profiles]]", f"id = {profile}", f"open = {toml_value(opened)}"]
            lines += [f"{place} = {toml_value(names)}" for place, names in order.items()]
            lines.append(f"floating = {toml_value(floating)}")
        (config / "c64.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")

        project = shot.get("project", "stardrift")
        self.project = None
        if project:
            self.project = shot.get("folder", {"stardrift": "StarDrift"}.get(project, project))
            root = home / "projects" / self.project
            for name, path in project_files(project, self.lang):
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(path, target)
            for name, text in shot.get("files", {}).items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text, encoding="utf-8")
            for name, (old, new) in shot.get("replace", {}).items():
                self.replace(root / name, old, new)
            tabs = shot.get("tabs", [])
            if tabs:
                out = ["[view.area]", "focused = true"]
                for i, tab in enumerate(tabs):
                    path, _, line = tab.partition(":")
                    page = "#" in path
                    out += ["[[view.area.tab]]", f'{"page" if page else "path"} = "{path}"']
                    if i == 0:
                        out.append("shown = true")
                    if line:
                        out += [f"cursor = [{line}, 1]"]
                    if page and shot.get("contents"):
                        out.append("contents = true")
                (root / ".c64").mkdir(exist_ok=True)
                (root / ".c64" / "session.toml").write_text("\n".join(out) + "\n")
            if shot.get("git"):
                self.git_history(root)

    def git_history(self, root):
        """A repository with one commit, then the changes of the shot."""
        env = {"PATH": os.environ["PATH"], "HOME": str(self.home),
               "GIT_AUTHOR_DATE": "2026-01-01T12:00:00Z", "GIT_COMMITTER_DATE": "2026-01-01T12:00:00Z"}
        run = lambda *a: subprocess.run(["git", *a], cwd=root, env=env, check=True, capture_output=True)
        for key, value in (("user.name", "Demo"), ("user.email", "demo@example.org"),
                           ("init.defaultBranch", "main")):
            run("config", "--global", key, value)
        (root / ".gitignore").write_text("build/\n")
        run("init")
        run("add", ".")
        run("commit", "-m", "First version")
        for name, (old, new) in self.shot["git"].items():
            self.replace(root / name, old, new)

    @staticmethod
    def replace(path, old, new):
        """Replaces a text of a file; an empty one stands for the whole file."""
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        if old and old not in text:
            raise SystemExit(f"{path.name}: {old!r} not found")
        path.write_text(text.replace(old, new) if old else new, encoding="utf-8")

    def start(self):
        w, h = (v * SCALE for v in SCREEN)
        log = open(self.home / "log", "w")
        self.processes.append(subprocess.Popen(
            ["Xvfb", self.display, "-screen", "0", f"{w}x{h}x24", "-nolisten", "tcp"],
            stdout=log, stderr=log))
        for _ in range(50):
            if Path(f"/tmp/.X11-unix/X{self.display[1:]}").exists():
                break
            time.sleep(0.1)
        env = {
            "PATH": "/usr/bin:/bin", "HOME": "/home/demo", "DISPLAY": self.display,
            "WINIT_X11_SCALE_FACTOR": str(SCALE), "LANG": "C.UTF-8", "LP_NUM_THREADS": "3",
            "XDG_CONFIG_HOME": "/home/demo/.config", "XDG_RUNTIME_DIR": "/tmp",
        }
        command = ["bwrap", "--dev-bind", "/", "/", "--tmpfs", "/home", "--bind", str(self.home),
                   "/home/demo", "--ro-bind", str(BINARY), "/home/demo/.ide", "--unshare-net",
                   "--die-with-parent", "--chdir", "/home/demo", "/home/demo/.ide"]
        if self.project:
            command.append(f"/home/demo/projects/{self.project}")
        self.processes.append(subprocess.Popen(command, env=env, stdout=log, stderr=log))
        for _ in range(100):
            found = self.xdotool("search", "--onlyvisible", "--name", "Kernal Studio", check=False)
            if found:
                break
            time.sleep(0.1)
        else:
            raise SystemExit("the IDE did not start:\n" + (self.home / "log").read_text())
        window = found.split()[-1]
        self.xdotool("windowmove", window, 0, 0)
        self.xdotool("windowsize", window, w, h)
        self.xdotool("windowfocus", window)
        time.sleep(1.5)

    def xdotool(self, *args, check=True):
        r = subprocess.run(["xdotool", *map(str, args)], capture_output=True, text=True,
                           env={**os.environ, "DISPLAY": self.display})
        if check and r.returncode:
            raise SystemExit(f"xdotool {args}: {r.stderr}")
        return r.stdout

    def step(self, text):
        """One step: `key F5`, `type abc`, `tr Memory`, `command Step into`,
        `menu Emulator` (opens a menu of the title bar), `click X Y`,
        `right X Y`, `middle X Y`, `move X Y`, `drag X Y X2 Y2`, `wheel X Y N`, `wait SECONDS`."""
        verb, _, rest = text.partition(" ")
        point = lambda x, y: ("mousemove", int(float(x) * SCALE), int(float(y) * SCALE))
        if verb == "wait":
            time.sleep(float(rest))
            return
        if verb == "key":
            for k in rest.split():
                self.xdotool("key", "--clearmodifiers", k)
                time.sleep(0.15)
        elif verb == "type":
            self.xdotool("type", "--delay", 25, rest)
        elif verb == "tr":
            self.xdotool("type", "--delay", 25, self.tr(rest))
        elif verb == "command":
            # The search box finds every command of the menus by its label.
            self.step("key ctrl+space")
            time.sleep(0.3)
            self.step(f"type {plain(self.tr(rest))}")
            time.sleep(0.4)
            self.step("key Return")
        elif verb == "menu":
            self.step(f"click {self.menu(rest)} 18")
        elif verb in ("click", "right", "middle", "double", "ctrlclick"):
            x, y = rest.split()
            button = {"right": 3, "middle": 2}.get(verb, 1)
            self.xdotool(*point(x, y))
            time.sleep(0.2)
            if verb == "ctrlclick":
                self.xdotool("keydown", "ctrl", "click", 1, "keyup", "ctrl")
            else:
                self.xdotool("click", "--repeat", 2 if verb == "double" else 1, "--delay", 80, button)
        elif verb == "move":
            self.xdotool(*point(*rest.split()))
        elif verb == "drag":
            x, y, x2, y2 = rest.split()
            self.xdotool(*point(x, y), "mousedown", 1)
            time.sleep(0.15)
            for i in range(1, 9):
                self.xdotool(*point(float(x) + (float(x2) - float(x)) * i / 8,
                                    float(y) + (float(y2) - float(y)) * i / 8))
                time.sleep(0.03)
            self.xdotool("mouseup", 1)
        elif verb == "wheel":
            x, y, n = rest.split()
            self.xdotool(*point(x, y))
            self.xdotool("click", "--repeat", abs(int(n)), "--delay", 40, 5 if int(n) > 0 else 4)
        else:
            raise SystemExit(f"unknown step {text!r}")
        time.sleep(0.25)

    def menu(self, name):
        """Middle of the title of a menu: its place depends on the language, so it is read on
        the screen, where wide gaps separate the titles."""
        bar = ImageGrab.grab(xdisplay=self.display).convert("L").crop((0, 8 * SCALE, 640 * SCALE, 28 * SCALE))
        lit = [x for x in range(bar.width) if bar.crop((x, 0, x + 1, bar.height)).getextrema()[1] > 90]
        titles = []
        for x in lit:
            if titles and x - titles[-1][1] < 9 * SCALE:
                titles[-1][1] = x
            else:
                titles.append([x, x])
        start, end = titles[MENUS.index(name)]
        return (start + end) // 2 / SCALE

    def picture(self):
        image = ImageGrab.grab(xdisplay=self.display).convert("RGB")
        if "crop" in self.shot:
            x, y, w, h = (v * SCALE for v in self.shot["crop"])
            image = image.crop((x, y, x + w, y + h))
        if image.width > MAX_WIDTH:
            image = image.resize((MAX_WIDTH, round(image.height * MAX_WIDTH / image.width)),
                                 Image.LANCZOS)
        return image.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


def same(a, b, tolerance):
    if a.size != b.size:
        return False
    diff = ImageChops.difference(a.convert("RGB"), b.convert("RGB")).convert("L")
    return sum(diff.histogram()[24:]) <= tolerance


def take(name, lang, shot, display, debug):
    with Session(shot, lang, display) as s:
        for step in shot.get("steps", []):
            s.step(step)
        if not shot.get("keep_mouse"):
            s.xdotool("mousemove", SCREEN[0] * SCALE - 1, SCREEN[1] * SCALE - 1)
        time.sleep(0.6)
        image = s.picture()
        if debug:
            (debug / lang).mkdir(parents=True, exist_ok=True)
            ImageGrab.grab(xdisplay=s.display).convert("RGB").resize(SCREEN).save(
                debug / lang / f"{name}.png")
    path = MANUAL / lang / "images" / f"{name}.png"
    if path.exists() and same(Image.open(path), image, shot.get("tolerance", SAME)):
        return "unchanged"
    state = "changed" if path.exists() else "new"
    path.parent.mkdir(parents=True, exist_ok=True)
    data = io.BytesIO()
    image.save(data, "PNG", optimize=True)
    path.write_bytes(data.getvalue())
    return f"{state} ({len(data.getvalue()) // 1024} KB)"


def take_all(jobs, shots, debug, build):
    if build:
        subprocess.run(["cargo", "build", "--release", "-q", "-p", "c64-ide"], cwd=STUDIO, check=True)
    displays = list(range(FIRST_DISPLAY, FIRST_DISPLAY + WORKERS))
    commit, lock, failed = head(), read_lock(), 0

    def run(job):
        display = displays.pop()
        try:
            return take(*job, shots[job[0]], display, debug)
        finally:
            displays.append(display)

    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        futures = {pool.submit(run, job): job for job in jobs}
        for f in concurrent.futures.as_completed(futures):
            name, lang = futures[f]
            try:
                print(f"{lang}/{name}: {f.result()}", flush=True)
                lock["shots"][f"{lang}/{name}"] = f"{commit} {fingerprint(shots[name], lang)}"
            except (SystemExit, Exception) as e:
                failed += 1
                print(f"{lang}/{name}: FAILED: {e}", flush=True)
    wanted = {f"{l}/{n}" for l in languages() for n in shots}
    lock["shots"] = {k: v for k, v in lock["shots"].items() if k in wanted}
    write_lock(lock)
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("action", choices=["status", "check", "take", "reviewed"])
    parser.add_argument("names", nargs="*")
    parser.add_argument("--lang", help="languages, separated by commas (default: all)")
    parser.add_argument("--stale", action="store_true", help="only the shots that may be outdated")
    parser.add_argument("--since", metavar="REV", help="status: compare with this commit of the IDE")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--no-build", action="store_true", help="use the IDE as it was last built")
    parser.add_argument("--debug", type=Path, help="also save the whole screens, in points, in this folder")
    a = parser.parse_args()
    pages, shots = manifest()
    langs = a.lang.split(",") if a.lang else languages()
    unknown = [n for n in a.names if n not in (pages if a.action == "reviewed" else shots)]
    unknown += [l for l in langs if l not in languages()]
    if unknown:
        parser.error("unknown: " + ", ".join(unknown))
    if a.action == "check":
        problems = check(langs, pages, shots)
        print("\n".join(f"PROBLEM: {p}" for p in problems) or "The manual is consistent.")
        return 1 if problems else 0
    if a.action == "status" and a.since:
        return status_since(a.since, pages, shots)
    if a.action == "status":
        return status(langs, pages, shots)
    if a.action == "reviewed":
        if not (a.names or a.all):
            parser.error("name the pages, or --all")
        lock = read_lock()
        lock["pages"] = {p: c for p, c in lock["pages"].items() if p in pages}
        lock["pages"].update({p: head() for p in (pages if a.all else a.names)})
        write_lock(lock)
        return 0
    if Image is None:
        parser.error("take needs Pillow (python3-pil)")
    if a.stale:
        jobs = [(n, l) for n, l, _ in stale_shots(langs, pages, shots) if not a.names or n in a.names]
    elif a.names or a.all:
        jobs = [(n, l) for n in (a.names or shots) for l in langs]
    else:
        parser.error("name the shots, or --stale, or --all")
    if not jobs:
        print("Nothing to take.")
        return 0
    return take_all(jobs, shots, a.debug, not a.no_build)


if __name__ == "__main__":
    sys.exit(main())
