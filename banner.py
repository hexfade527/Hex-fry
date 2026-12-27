"""HEX FRY banner, startup sequence, and authorization gate."""
import time
import config
from utils import colors, menu

BANNER = r"""
  _    _ ________   __  ______ _______     __
 | |  | |  ____\ \ / / |  ____|  __ \ \   / /
 | |__| | |__   \ V /  | |__  | |__) \ \_/ /
 |  __  |  __|   > <   |  __| |  _  / \   /
 | |  | | |____ / . \  | |    | | \ \  | |
 |_|  |_|______/_/ \_\ |_|    |_|  \_\ |_|

             HEX FRY v1.0.0 -- Modular Security Auditing Console
==============================================================================
"""

def show_banner():
    print(colors.colorize(BANNER, colors.BOLD, colors.GREEN), end="")

def boot_sequence(delay=0.02):
    steps = [
        ("Loading color engine...", 25),
        ("Reading tool registry...", 50),
        ("Probing environment...", 75),
        ("Preparing menu system...", 100),
    ]
    for label, percent in steps:
        filled = percent // 4
        bar = "#" * filled + "-" * (25 - filled)
        print(f"  [{bar}] {percent:3d}%  {label}")
        if delay:
            time.sleep(delay)
    print(colors.success("  Preparing menu system... done."))
    print()

def show_disclaimer_gate():
    show_banner()
    menu.print_title("Legal & Ethical Use")
    menu.print_panel("Authorized Use Only", [
        f"{config.APP_NAME} is a launcher and status dashboard for third-party tools.",
        "Use these tools only on systems, networks, and accounts you own or have",
        "explicit written authorization to assess. Some tools can disrupt services,",
        "trigger account lockouts, or expose sensitive data.",
        "This confirmation is a reminder, not a substitute for permission.",
    ])
    try:
        answer = input(colors.colorize(
            "\nType 'yes' to confirm authorized use and continue: ",
            colors.BOLD, colors.PRIMARY
        )).strip().lower()
    except (EOFError, KeyboardInterrupt):
        return False
    return answer == "yes"
