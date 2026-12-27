#!/usr/bin/env python3
"""
main.py -- HEX FRY entry point.

Flow: banner + boot animation -> one-time legal/ethical gate ->
main menu loop. Each numbered option dispatches to its module;
Ctrl+C anywhere returns cleanly to the shell instead of a traceback.
"""

import sys

import banner
import config
from modules import hash_auditing, system_info, tool_manager, web_discovery
from modules import auth_auditing
from utils import colors, menu

MAIN_MENU_OPTIONS = [
    ("01", "Web Discovery Tools"),
    ("02", "Authentication Auditing Tools"),
    ("03", "Password & Hash Auditing"),
    ("04", "Installed Tools"),
    ("05", "System Information"),
    ("06", "Dependency Manager"),
    ("07", "Help & Documentation"),
    ("00", "Exit"),
]

DISPATCH = {
    "01": web_discovery.run,
    "1": web_discovery.run,
    "02": auth_auditing.run,
    "2": auth_auditing.run,
    "03": hash_auditing.run,
    "3": hash_auditing.run,
    "04": tool_manager.installed_tools_screen,
    "4": tool_manager.installed_tools_screen,
    "05": system_info.run,
    "5": system_info.run,
    "06": tool_manager.dependency_manager,
    "6": tool_manager.dependency_manager,
}

HELP_TEXT = [
    f"{config.APP_NAME} is a menu-driven launcher and status dashboard for "
    "ten third-party security-auditing tools. It does not reimplement "
    "their attack logic -- it detects what's installed, shows real "
    "version/documentation info, and can hand off to the real binary "
    "with arguments you supply.",

    "Navigation: type a menu number and press Enter. '0' or '00' always "
    "goes back a level. Ctrl+C returns you to the main menu (or exits, "
    "from the main menu) without a crash.",

    "[01]-[03] group the ten tools by purpose: web content discovery, "
    "live authentication auditing, and offline hash auditing. Selecting "
    "a tool shows its description, install status, live version, and a "
    "safe example command; if it's installed, you can also run it.",

    "[04] is a quick read-only status table for all ten tools. [06] is "
    "action-oriented: it shows what's missing and can attempt to "
    "install it, with every command shown before it runs.",

    f"Full details, platform notes, and the project's legal/ethical "
    "stance live in README.md in the project root.",
]


def show_help() -> None:
    colors.clear_screen()
    menu.print_title("Help & Documentation")
    menu.print_panel("Overview", HELP_TEXT)
    menu.pause()


def main_menu_loop() -> None:
    while True:
        colors.clear_screen()
        banner.show_banner()
        menu.print_menu(
            "Main Menu",
            MAIN_MENU_OPTIONS,
            footer="Select an option by number.",
        )
        choice = menu.prompt()

        if choice in ("00", "0", "exit", "quit"):
            print(colors.muted("Exiting HEX FRY. Stay authorized out there."))
            return
        if choice == "07" or choice == "7":
            show_help()
            continue

        action = DISPATCH.get(choice)
        if action is None:
            print(colors.error("Invalid selection."))
            menu.pause()
            continue

        try:
            action()
        except KeyboardInterrupt:
            print(colors.warning("\nReturning to main menu..."))
            menu.pause()


def main() -> int:
    colors.clear_screen()
    banner.show_banner()
    banner.boot_sequence()

    if not banner.show_disclaimer_gate():
        print(colors.muted("\nAuthorization not confirmed -- exiting."))
        return 1

    try:
        main_menu_loop()
    except KeyboardInterrupt:
        print(colors.muted("\n\nInterrupted. Exiting HEX FRY."))
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
