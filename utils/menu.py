"""Terminal layout, prompts, and menu helpers for HEX FRY."""
import shutil
import textwrap
from utils import colors

def width(default=78):
    try:
        return max(40, min(shutil.get_terminal_size((default, 24)).columns, 100))
    except OSError:
        return default

def print_rule(char="-"):
    print(char * width())

def print_title(title):
    print()
    print(colors.heading(str(title).center(width())))
    print_rule("=")

def print_menu(title, options, footer=None):
    print_title(title)
    for key, label in options:
        print(f"  [{key}] {label}")
    print_rule()
    if footer:
        print(colors.muted(footer))

def prompt(label="hex-fry> "):
    try:
        return input(colors.colorize(label, colors.BOLD, colors.GREEN)).strip()
    except EOFError:
        return "00"

def pause(message="Press Enter to continue..."):
    try:
        input(colors.muted(message))
    except EOFError:
        pass

def confirm(message):
    try:
        answer = input(colors.colorize(f"{message} [y/N]: ", colors.BOLD, colors.YELLOW))
    except EOFError:
        return False
    return answer.strip().lower() in {"y", "yes"}

def status_line(label, installed, version=None):
    badge = colors.ok_badge() if installed else colors.missing_badge()
    suffix = f"  {version}" if installed and version else ""
    return f"  {label:<22} {badge}{suffix}"

def print_panel(title, lines):
    print(colors.heading(f"\n  {title}"))
    print_rule()
    for line in lines:
        for part in textwrap.wrap(str(line), max(30, width() - 4)) or [""]:
            print(f"  {part}")
    print_rule()
