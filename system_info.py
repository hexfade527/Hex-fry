"""
modules/system_info.py

Menu [05]. Reports real, freshly-probed facts about the host: OS,
architecture, Termux/distro detection, and whether the current
architecture is one HEX FRY actively supports (ARMv7/ARMhf,
ARM64/AArch64, or a Debian/Kali x86_64 box). Unsupported architectures
get a clear warning rather than a silent assumption of compatibility.
"""

from utils import checker, colors, menu


def run() -> None:
    colors.clear_screen()
    menu.print_title("System Information")

    snap = checker.system_snapshot()

    print(f"  {colors.heading('Operating System:')}   {snap['os_name']} {snap['os_release']}")
    if snap["distro"]:
        print(f"  {colors.heading('Distribution:')}      {snap['distro']}")
    print(f"  {colors.heading('Termux:')}            {'Yes' if snap['is_termux'] else 'No'}")
    print(f"  {colors.heading('Architecture:')}      {snap['machine']}  ({snap['arch_friendly']})")
    print(f"  {colors.heading('Python:')}            {snap['python_version']}")
    cols, rows = snap["terminal_size"]
    print(f"  {colors.heading('Terminal size:')}     {cols} x {rows}")
    menu.print_rule()

    print(colors.heading("Primary & supported platforms"))
    for p in ["Termux (Android)", "ARMv7 / ARMhf", "ARM64 / AArch64",
              "Debian Linux", "Kali Linux"]:
        print(f"  - {p}")
    menu.print_rule()

    if snap["arch_supported"]:
        print(colors.success(f"This architecture ({snap['arch_friendly']}) is supported."))
    else:
        print(colors.danger(
            f"WARNING: '{snap['machine']}' is not one of HEX FRY's "
            "primary supported architectures. Tool availability and "
            "prebuilt binaries for FFUF/Gobuster/Feroxbuster/etc. may be "
            "limited or require building from source."
        ))

    menu.pause()
