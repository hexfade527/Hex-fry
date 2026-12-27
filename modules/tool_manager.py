"""
modules/tool_manager.py

The shared engine behind menu options [01]-[04] and [06]. The three
category modules (web_discovery, auth_auditing, hash_auditing) are thin
wrappers that call browse_category() with their own category key and
any category-specific warning text -- this is the one place that knows
how to render a tool's detail screen, build a command, and execute it,
so that logic exists once instead of three times.
"""

import shlex
import subprocess
import textwrap

import config
from utils import checker, colors, menu


def _wrapped(text: str) -> list:
    return textwrap.wrap(text, menu.width()) or [""]


def _status_for(tool_key: str) -> checker.ToolStatus:
    return checker.check_tool(tool_key, config.TOOLS[tool_key])


# --------------------------------------------------------------- [04] -----

def installed_tools_screen() -> None:
    colors.clear_screen()
    menu.print_title("Installed Tools")
    print(colors.muted("Live detection -- every row below is a real check "
                        "against your PATH, run just now.\n"))

    statuses = checker.check_all(config.TOOLS)
    found = 0
    for cat_key, cat_title in config.CATEGORIES.items():
        print(colors.heading(cat_title))
        for key, cfg in config.tools_in_category(cat_key).items():
            st = statuses[key]
            found += int(st.installed)
            print(menu.status_line(cfg["name"], st.installed, st.version))
        print()

    print(colors.muted(f"{found}/{len(config.TOOLS)} tools detected on this system."))
    menu.pause()


# --------------------------------------------------------------- [06] -----

def dependency_manager() -> None:
    colors.clear_screen()
    menu.print_title("Dependency Manager")

    snap = checker.system_snapshot()
    env_label = "Termux" if snap["is_termux"] else (snap["distro"] or snap["os_name"])
    print(colors.heading(f"Environment: {env_label}"))
    print(menu.status_line("apt/apt-get", snap["has_apt"]))
    print(menu.status_line("pkg (Termux)", snap["has_pkg"]))
    print(menu.status_line("pip", snap["has_pip"]))
    print(menu.status_line("git", snap["has_git"]))
    print(menu.status_line("go", snap["has_go"]))
    print(menu.status_line("proot-distro", snap["has_proot_distro"]))
    menu.print_rule()

    statuses = checker.check_all(config.TOOLS)
    missing = [k for k, st in statuses.items() if not st.installed]

    if not missing:
        print(colors.success("All 10 tools are already detected on this system."))
        menu.pause()
        return

    print(colors.warning(f"{len(missing)} tool(s) not detected:"))
    for key in missing:
        print(f"  - {config.TOOLS[key]['name']}")
    print()

    if snap["is_termux"] and not snap["has_proot_distro"]:
        print(colors.muted(
            "Tip: several auditing tools are not in Termux's official "
            "repository. 'pkg install proot-distro' gives you a full "
            "Debian/Kali userland where normal apt installs of those "
            "tools work."
        ))
        print()

    if menu.confirm("Attempt to install the missing tools now?"):
        env_key = "termux" if snap["is_termux"] else (
            "kali" if snap["distro"] and "kali" in snap["distro"].lower() else "debian"
        )
        for key in missing:
            _attempt_install(key, env_key)
    menu.pause()


def _attempt_install(tool_key: str, env_key: str) -> None:
    cfg = config.TOOLS[tool_key]
    command = cfg["install"].get(env_key)
    print(f"\n{colors.heading(cfg['name'])}")
    if not command or command.strip().startswith("#"):
        print(colors.warning("  No reliable package-manager install path here."))
        if command:
            print(colors.muted(f"  {command.lstrip('# ').strip()}"))
        print(colors.muted(f"  See: {cfg['homepage']}"))
        return

    print(colors.muted(f"  $ {command}"))
    if not menu.confirm("  Run this command now?"):
        print(colors.muted("  Skipped."))
        return
    try:
        subprocess.run(command, shell=True, check=False)
    except Exception as exc:
        print(colors.error(f"  Install command failed to run: {exc}"))
        return

    if checker.find_binary(cfg["binaries"]):
        print(colors.success(f"  {cfg['name']} is now detected."))
    else:
        print(colors.warning(f"  Still not detected -- see {cfg['homepage']} "
                              "for manual installation."))


# --------------------------------------------------------- category browse --

def browse_category(category_key: str, title: str, extra_warning: str = None) -> None:
    tools = config.tools_in_category(category_key)
    tool_keys = list(tools.keys())

    while True:
        colors.clear_screen()
        menu.print_title(title)
        if extra_warning:
            for line in _wrapped(extra_warning):
                print(colors.warning(line))
            print()

        # Keep the category menu clean. Availability is checked only
        # when the user chooses to run a tool.
        for idx, key in enumerate(tool_keys, start=1):
            cfg = tools[key]
            print(f"  [{idx}] {cfg['name']}")
        print(f"  [0] Back to Main Menu")
        menu.print_rule()

        choice = menu.prompt()
        if choice in ("0", "00", ""):
            return
        if not choice.isdigit() or not (1 <= int(choice) <= len(tool_keys)):
            print(colors.error("Invalid selection."))
            menu.pause()
            continue

        tool_key = tool_keys[int(choice) - 1]
        _tool_detail_screen(tool_key)


def _tool_detail_screen(tool_key: str) -> None:
    cfg = config.TOOLS[tool_key]
    while True:
        colors.clear_screen()
        menu.print_title(f"{cfg['name']} -- {cfg['full_name']}")

        for line in _wrapped(cfg["description"]):
            print(f"  {line}")
        print()
        print(f"  {colors.heading('Homepage:')}     {cfg['homepage']}")
        print(f"  {colors.heading('Platforms:')}    {', '.join(cfg['platforms'])}")
        print(f"  {colors.heading('Example:')}")
        print(f"    {colors.muted(cfg['example'])}")
        menu.print_rule()

        print("  [r] Run this tool    [1] Back")
        choice = menu.prompt().lower()
        if choice in ("1", "0", "00", ""):
            return
        if choice == "r":
            # Do not show detection badges in the menu. Still verify that
            # the executable exists before attempting to launch it.
            status = _status_for(tool_key)
            if not status.installed:
                print(colors.warning(
                    f"{cfg['name']} is not installed or is not available in PATH."
                ))
                print(colors.muted(
                    "Open [06] Dependency Manager to review installation options."
                ))
                menu.pause()
                continue
            _run_tool_flow(tool_key, status)


def _run_tool_flow(tool_key: str, status: checker.ToolStatus) -> None:
    cfg = config.TOOLS[tool_key]
    colors.clear_screen()
    menu.print_title(f"Run: {cfg['name']}")
    print(colors.muted(f"Example syntax: {cfg['example']}\n"))
    print("Enter the arguments to pass to the binary (everything after "
          f"'{status.binary_found}'). Leave blank to cancel.\n")

    try:
        raw_args = input(colors.colorize("args> ", colors.BOLD, colors.PRIMARY)).strip()
    except EOFError:
        raw_args = ""
    if not raw_args:
        print(colors.muted("Cancelled."))
        menu.pause()
        return

    try:
        parsed_args = shlex.split(raw_args)
    except ValueError as exc:
        print(colors.error(f"Could not parse arguments: {exc}"))
        menu.pause()
        return

    full_command = [status.path, *parsed_args]
    print()
    print(colors.heading("About to run:"))
    print(f"  $ {' '.join(shlex.quote(p) for p in full_command)}")
    print()
    print(colors.danger(
        "Confirm you have explicit authorization to test every target "
        "named above."
    ))
    if not menu.confirm("Proceed?"):
        print(colors.muted("Cancelled."))
        menu.pause()
        return

    print(colors.muted("\n-- live output below (Ctrl+C to interrupt) --\n"))
    try:
        subprocess.run(full_command)
    except FileNotFoundError:
        print(colors.error("Binary vanished before it could run -- try "
                            "re-checking Installed Tools."))
    except KeyboardInterrupt:
        print(colors.warning("\nInterrupted by user."))
    except Exception as exc:
        print(colors.error(f"Execution failed: {exc}"))
    print(colors.muted("\n-- end of output --"))
    menu.pause()
