"""ANSI color helpers for HEX FRY."""
import os
import sys

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
CYAN = "\033[96m"
GRAY = "\033[90m"
WHITE = "\033[97m"
PRIMARY = CYAN

_ENABLED = sys.stdout.isatty() and "NO_COLOR" not in os.environ and os.environ.get("TERM") != "dumb"

def colorize(text, *styles):
    text = str(text)
    return "".join(styles) + text + RESET if _ENABLED and styles else text

def clear_screen():
    if sys.stdout.isatty():
        os.system("clear")

def success(text): return colorize(text, BOLD, GREEN)
def warning(text): return colorize(text, BOLD, YELLOW)
def error(text): return colorize(text, BOLD, RED)
def danger(text): return colorize(text, BOLD, RED)
def muted(text): return colorize(text, GRAY)
def heading(text): return colorize(text, BOLD, CYAN)
def ok_badge(): return colorize("[AVAILABLE]", BOLD, GREEN)
def missing_badge(): return colorize("[NOT FOUND]", BOLD, RED)
