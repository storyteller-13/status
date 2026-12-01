#!/usr/bin/env python3
"""Interactively update the heart stats and current status phrase in index.html."""

from html import escape, unescape
from pathlib import Path
import os
import re
import tempfile
import sys


ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
SCRIPT = ROOT / "scripts" / "script.js"
STATS_START = re.compile(r"(?m)^(\s*const STATS = \[\n)(.*?)(^\s*\];)", re.DOTALL)
STAT_LINE = re.compile(r'^(\s*\["([^"]+)",\s*)([^\]]+)(\],?\s*)$')
STATUS_LINE = re.compile(r'(<p class="status">)(.*?)(</p>)', re.DOTALL)
STAT_EMOJIS = {
    "Spirit": "✨",
    "Vitality": "🌱",
    "Clarity": "🔮",
    "Happiness": "🍓",
    "Optimism": "🌈",
    "Agape": "💖",
    "Eros": "💌",
}
COLORS = {"pink": "\033[95m", "cyan": "\033[96m", "yellow": "\033[93m", "dim": "\033[2m", "reset": "\033[0m"}


def supports_color() -> bool:
    return sys.stdout.isatty() and "NO_COLOR" not in os.environ and os.environ.get("TERM") != "dumb"


def style(text: str, color: str, *, bold: bool = False) -> str:
    if not supports_color():
        return text
    prefix = "\033[1m" if bold else ""
    return f"{prefix}{COLORS[color]}{text}{COLORS['reset']}"


def print_intro() -> None:
    print(style("🌷  STATUS STUDIO  🌷", "pink", bold=True))
    print(style("A little space to tend your heart stats and current status.", "dim"))
    print()


def ask_value(label: str, current: str, valid_current: bool, emoji: str) -> str:
    hint = f"current {current}%" if valid_current else f"invalid current value: {current}"
    while True:
        prompt = style(f"{emoji} {label}", "cyan", bold=True)
        answer = input(f"{prompt} ({hint}; 0–100, Enter keeps): ").strip()
        if not answer:
            return current
        if answer.isdecimal() and 0 <= int(answer) <= 100:
            return str(int(answer))
        print(style("Please enter a whole number from 0 to 100, or press Enter to keep it. 🌼", "yellow"))


def atomic_write(path: Path, content: str) -> None:
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as temp_file:
            temp_file.write(content)
            temp_file.flush()
            os.fsync(temp_file.fileno())
        os.replace(temp_name, path)
    except BaseException:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def main() -> int:
    source = SCRIPT.read_text(encoding="utf-8")
    page = INDEX.read_text(encoding="utf-8")
    stats_match = STATS_START.search(source)
    status_match = STATUS_LINE.search(page)
    if not stats_match or not status_match:
        print(
            "Could not find the STATS array in script.js or current status in index.html.",
            file=sys.stderr,
        )
        return 1

    print_intro()

    stats_body = stats_match.group(2)
    updated_lines = []
    invalid_kept = []
    for line in stats_body.splitlines(keepends=True):
        raw_line = line.rstrip("\n")
        match = STAT_LINE.match(raw_line)
        if not match:
            updated_lines.append(line)
            continue
        prefix, name, raw_value, suffix = match.groups()
        current_value = raw_value.strip()
        valid_current = current_value.isdecimal() and 0 <= int(current_value) <= 100
        value = ask_value(name, current_value, valid_current, STAT_EMOJIS.get(name, "💗"))
        if not value.isdecimal() or not 0 <= int(value) <= 100:
            invalid_kept.append(name)
        updated_lines.append(f"{prefix}{value}{suffix}" + ("\n" if line.endswith("\n") else ""))

    status_text = re.sub(r'<span class="cursor"[^>]*>.*?</span>', "", status_match.group(2), flags=re.DOTALL)
    current_status = unescape(re.sub(r"<[^>]*>", "", status_text)).strip()
    prompt = style("📝 Current status", "yellow", bold=True)
    new_status = input(f"{prompt} ({current_status}; Enter keeps): ").strip()
    if not new_status:
        new_status = current_status

    if invalid_kept:
        names = ", ".join(invalid_kept)
        print(f"Not saved: update invalid heart value(s) for {names}.", file=sys.stderr)
        return 1

    updated_stats = stats_match.group(1) + "".join(updated_lines) + stats_match.group(3)
    source = source[:stats_match.start()] + updated_stats + source[stats_match.end():]
    if new_status != current_status:
        updated_status = (
            status_match.group(1)
            + escape(new_status, quote=False)
            + '<span class="cursor" aria-hidden="true">_</span>'
            + status_match.group(3)
        )
        page = page[:status_match.start()] + updated_status + page[status_match.end():]
    # Atomic replacement keeps either file intact if the process is interrupted.
    atomic_write(SCRIPT, source)
    atomic_write(INDEX, page)
    print(style("\n✨ Your status is all freshened up! 💖", "pink", bold=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
