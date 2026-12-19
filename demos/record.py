#!/usr/bin/env python3
"""Record the demos described by the <!--DEMO ... --> blocks in demos/*.md.

Each block is JSON:

    <!--DEMO
    {
      "name": "coding/lh-hover",
      "file": "demos/examples/lsp_demo.lua",
      "cwd": "work/some-clone",          (optional, relative to the sandbox)
      "repo": "https://github.com/x/y",  (optional, cloned once per run)
      "setup": ["<C-w>v"],
      "steps": [
        {"desc": "hover M.setup", "keys": "/setup<CR><Leader>lh", "pause": 3.0}
      ],
      "expect": ["function M.setup(opts"]   (asserted against the cast)
    }
    -->

The recording happens inside bwrap: the config is bound at $HOME/.config/nvim,
plugins come from a throwaway XDG_DATA_HOME, and any repo named by "repo" is
cloned into a fresh /tmp work tree, so no real path ends up in a cast.

    ./demos/record.py                  record everything, then rebuild GIFs
    ./demos/record.py coding           only demos/coding.md
    ./demos/record.py --only lh-hover  one demo, by name fragment
    ./demos/record.py --check          re-verify existing casts, record nothing
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MEDIA = REPO / "demos" / "media"
SANDBOX = Path("/tmp/nvim-demo")
DATA = Path(os.environ.get("NVIM_DATA", Path.home() / ".local/share/nvim"))
COLS, ROWS = 100, 28

BLOCK_RE = re.compile(r"<!--DEMO\s*(\{.*?\})\s*-->", re.S)


# ---------------------------------------------------------------- sandbox


def in_sandbox() -> bool:
    return os.environ.get("NVIM_DEMO_SANDBOX") == "1"


def reexec_in_sandbox() -> None:
    bwrap = [
        "bwrap",
        "--dev-bind", "/", "/",
        "--tmpfs", "/tmp",
        "--bind", str(REPO), f"{SANDBOX}/home/.config/nvim",
        "--bind", str(DATA), f"{SANDBOX}/data/nvim",
        "--dir", f"{SANDBOX}/home",
        "--dir", f"{SANDBOX}/state",
        "--dir", f"{SANDBOX}/cache",
        "--dir", f"{SANDBOX}/work",
        "--chdir", f"{SANDBOX}/home/.config/nvim",
        "--setenv", "HOME", f"{SANDBOX}/home",
        "--setenv", "XDG_DATA_HOME", f"{SANDBOX}/data",
        "--setenv", "XDG_STATE_HOME", f"{SANDBOX}/state",
        "--setenv", "XDG_CACHE_HOME", f"{SANDBOX}/cache",
        "--setenv", "NVIM_DEMO_SANDBOX", "1",
        "--setenv", "PATH", os.environ["PATH"],
        "--setenv", "TERM", os.environ.get("TERM", "xterm-256color"),
        "--",
    ]
    # run the sandbox copy so REPO/__file__ point inside the sandbox
    cmd = bwrap + [sys.executable, f"{SANDBOX}/home/.config/nvim/demos/record.py"] + sys.argv[1:]
    os.execvp(cmd[0], cmd)


# ---------------------------------------------------------------- blocks


def load_blocks() -> list[dict]:
    blocks = []
    for doc in sorted(p for p in (REPO / "demos").glob("*.md") if p.name != "README.md"):
        text = doc.read_text()
        for spec in BLOCK_RE.findall(text):
            data = json.loads(spec)
            assert data.get("name"), f"{doc.name}: block without a name"
            data["doc"] = doc.stem
            blocks.append(data)
    names = [b["name"] for b in blocks]
    dupes = {n for n in names if names.count(n) > 1}
    assert not dupes, f"duplicate demo names: {sorted(dupes)}"
    return blocks


# ---------------------------------------------------------------- tmux


class Tmux:
    def __init__(self, session: str) -> None:
        self.session = session
        subprocess.run(
            ["tmux", "new-session", "-d", "-s", session, "-x", str(COLS), "-y", str(ROWS)],
            check=True,
        )
        subprocess.run(["tmux", "set-option", "-t", session, "status", "off"], check=True)

    def keys(self, *keys: str) -> None:
        # -t must come before the key arguments: tmux stops parsing options at
        # the first non-option word, so a trailing -t would be typed instead
        subprocess.run(["tmux", "send-keys", "-t", self.session, *keys], check=True)

    def text(self, value: str) -> None:
        if value:
            subprocess.run(["tmux", "send-keys", "-t", self.session, "-l", value], check=True)

    def line(self, value: str) -> None:
        self.text(value)
        time.sleep(0.3)
        self.keys("Enter")

    def kill(self) -> None:
        subprocess.run(["tmux", "kill-session", "-t", self.session], capture_output=True)


SPECIAL = {
    "cr": "Enter",
    "esc": "Escape",
    "tab": "Tab",
    "s-tab": "BTab",
    "bs": "BSpace",
    "space": "Space",
    "leader": "Space",
    "del": "DC",
    "up": "Up",
    "down": "Down",
    "left": "Left",
    "right": "Right",
}
TOKEN_RE = re.compile(r"<([^<>]+)>")


def send(tm: Tmux, keys: str) -> None:
    """Send Vim key notation through tmux: text literally, <Key> as key names."""
    pos = 0
    for match in TOKEN_RE.finditer(keys):
        tm.text(keys[pos : match.start()])
        name = match.group(1)
        lower = name.lower()
        if lower in SPECIAL:
            tm.keys(SPECIAL[lower])
        elif lower.startswith("c-"):
            tm.keys("C-" + name[2:])
        elif lower.startswith("a-") or lower.startswith("m-"):
            tm.keys("M-" + name[-1])
        elif lower.startswith("s-"):
            tm.keys(name[2:].upper() if len(name) == 3 else "S-" + name[2:])
        else:
            tm.keys(name)
        pos = match.end()
    tm.text(keys[pos:])


# ---------------------------------------------------------------- recording


def cast_path(name: str) -> Path:
    return MEDIA / (name.replace("/", "-") + ".cast")


def gif_path(name: str) -> Path:
    return MEDIA / (name.replace("/", "-") + ".gif")


def run_preps(blocks: list[dict]) -> None:
    ordered, seen = [], set()
    for b in blocks:
        for cmd in b.get("prep", []):
            if cmd not in seen:
                seen.add(cmd)
                ordered.append(cmd)
    for cmd in ordered:
        print(f"prep       {cmd}", flush=True)
        subprocess.run(["bash", "-c", cmd], cwd=SANDBOX, check=False)


def clone_repos(blocks: list[dict]) -> None:
    for url in {b["repo"] for b in blocks if b.get("repo")}:
        dest = SANDBOX / "work" / url.rstrip("/").rsplit("/", 1)[-1].removesuffix(".git")
        if dest.exists():
            continue
        print(f"clone      {url} -> {dest}", flush=True)
        subprocess.run(
            ["git", "clone", "--depth", "1", "-q", url, str(dest)],
            check=True,
            stdout=subprocess.DEVNULL,
        )


# ---------------------------------------------------------------- trim

ENTER = "\x1b[?1049h"
LEAVE = "\x1b[?1049l"


def trim_cast(path: Path) -> None:
    """Drop the shell prompt, the typed command and the exit sequence.

    A recording runs from "start the shell, type nvim, ... , :qa!, exit", so
    most of it is shell. Keep the span where the full-screen program owns the
    terminal -- from the alternate-screen switch on to the one that gives it
    back, or for shell demos from the screen clear after the PS1 set-up to the
    trailing exit -- and rebase the clock to 0. A cast that is already trimmed
    has no matching end event and is left alone, so this is idempotent.
    """
    lines = [line for line in path.read_text().splitlines() if line.strip()]
    if not lines:
        return
    header = json.loads(lines[0])
    events = []
    for line in lines[1:]:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, list) and len(event) >= 3:
            events.append(event)
    if not events:
        return

    total = events[-1][0] or 1.0
    start = next((i for i, e in enumerate(events) if ENTER in e[2]), None)
    if start is not None:
        stop = next((i for i, e in enumerate(events) if i > start and LEAVE in e[2]), None)
        if stop is None:
            return
    else:
        clears = [
            i
            for i, e in enumerate(events)
            if e[0] <= max(5.0, total * 0.25) and ("\x1b[H\x1b[J" in e[2] or "\x1b[2J" in e[2])
        ]
        exits = [
            i
            for i, e in enumerate(events)
            if e[0] >= total * 0.7 and e[2].lstrip().startswith("exit")
        ]
        if not clears and not exits:
            return
        start = clears[-1] if clears else 0
        stop = exits[0] if exits else len(events)

    kept = events[start:stop]
    # drop the shell prefix inside the first kept event, keep its timestamp
    t0 = kept[0][0]
    head = kept[0][2]
    if ENTER in head:
        kept[0] = [t0, kept[0][1], head[head.index(ENTER) :]]
    out = []
    for event in kept:
        out.append([round(max(0.0, event[0] - t0), 3), event[1], event[2]])

    with path.open("w") as fh:
        fh.write(json.dumps(header) + "\n")
        for event in out:
            fh.write(json.dumps(event) + "\n")


def record(block: dict) -> Path:
    from uuid import uuid4

    out = cast_path(block["name"])
    out.parent.mkdir(parents=True, exist_ok=True)
    cwd = SANDBOX / block.get("cwd", "home/.config/nvim")
    tm = Tmux(f"nvim-demo-{uuid4().hex[:8]}")
    try:
        rel = f"$HOME/.config/nvim/demos/media/{out.name}"
        tm.line(
            f"cd {cwd} && asciinema rec -f asciicast-v2 --overwrite -q {rel} "
            "-c 'bash --noprofile --norc -i'"
        )
        time.sleep(2.0)
        tm.line("PS1='demo \\$ '; clear")
        time.sleep(1.2)
        if block.get("file"):
            tm.line(f"nvim {block['file']}")
            time.sleep(3.5)
        else:
            tm.line("nvim")
            time.sleep(3.0)
        for keys in block.get("setup", []):
            send(tm, keys)
            time.sleep(1.0)
        for step in block["steps"]:
            send(tm, step["keys"])
            time.sleep(step.get("pause", 1.5))
        # leave nvim, then the shell, so asciinema closes cleanly
        tm.keys("Escape", "Escape")
        tm.line(":qa!")
        time.sleep(0.8)
        tm.keys("exit", "Enter")
        time.sleep(1.0)
        tm.keys("exit", "Enter")
        time.sleep(0.8)
    finally:
        tm.kill()
    # asciinema appends its exit event after the shell dies; wait for the file
    # to stop growing, otherwise a trailing event lands after the commit
    last = -1
    for _ in range(50):
        size = out.stat().st_size if out.exists() else 0
        if size == last and size > 0:
            break
        last = size
        time.sleep(0.1)
    trim_cast(out)
    return out


def cast_text(path: Path) -> str:
    text = []
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        # the first line is the asciicast header object, not an event
        if not isinstance(event, list) or len(event) < 3:
            continue
        if event[1] == "o":
            text.append(event[2])
    raw = "".join(text)
    raw = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", raw)
    raw = re.sub(r"\x1b\][^\x07]*\x07", "", raw)
    raw = re.sub(r"\x1b[()][A-Z0-9]|\x1b[=>]", "", raw)
    # nvim emits shift-in/backspace markers between text runs; drop every
    # control character so "func()" is one substring again
    return "".join(ch for ch in raw if ch == "\n" or (" " <= ch < "\x7f"))


def check(block: dict, path: Path) -> tuple[bool, list[str]]:
    if not path.exists():
        return False, ["cast missing"]
    text = cast_text(path)
    missing = [want for want in block.get("expect", []) if want not in text]
    return (not missing), missing


def embed(block: dict) -> None:
    """Make sure exactly one image line follows the block in its .md file."""
    doc = REPO / "demos" / f"{block['doc']}.md"
    text = doc.read_text()
    image = f"![{block['name']}](media/{gif_path(block['name']).name})\n"
    needle = re.search(r'"name"\s*:\s*"' + re.escape(block["name"]) + '"', text)
    if needle is None:
        return
    end = text.index("-->", needle.end()) + len("-->")
    if text[end : end + 1] == "\n":
        end += 1
    rest = re.sub(r"^!\[[^\]]*\]\([^)]*\)\n", "", text[end:])
    doc.write_text(text[:end] + image + rest)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("doc", nargs="?", help="only demos/<doc>.md")
    ap.add_argument("--only", help="only demos whose name contains this")
    ap.add_argument("--check", action="store_true", help="verify casts, record nothing")
    ap.add_argument("--no-gif", action="store_true")
    ap.add_argument("--embed", action="store_true", help="write the image lines into the .md files")
    args = ap.parse_args()

    if not in_sandbox():
        reexec_in_sandbox()
        return 1  # unreachable

    blocks = load_blocks()
    if args.doc:
        blocks = [b for b in blocks if b["doc"] == args.doc]
    if args.only:
        blocks = [b for b in blocks if args.only in b["name"]]
    if not blocks:
        print("no demo blocks matched", file=sys.stderr)
        return 1

    MEDIA.mkdir(parents=True, exist_ok=True)
    if not args.check:
        clone_repos(blocks)
        run_preps(blocks)

    failures = 0
    for block in blocks:
        path = cast_path(block["name"])
        if not args.check:
            print(f"record     {block['name']}", flush=True)
            path = record(block)
            if not args.no_gif:
                subprocess.run(
                    ["agg", "--font-size", "15", str(path), str(gif_path(block["name"]))],
                    check=False,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
        ok, missing = check(block, path)
        if ok:
            print(f"  ok       {block['name']}")
        else:
            failures += 1
            print(f"  FAIL     {block['name']}: missing {missing}")
        if args.embed and ok:
            embed(block)

    print(f"\n{len(blocks) - failures}/{len(blocks)} demos verified")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
