# Hex-fry

A modular Python CLI console for Android Termux and Linux that detects,
documents, and launches ten well-known security-auditing tools through
one menu-driven interface. HEX FRY doesn't reimplement any tool's
attack logic itself -- it's a dashboard and launcher that sits on top
of binaries you install separately.

## Legal & Ethical Use

Only point any of these tools at systems, networks, or accounts you
**own or have explicit, written authorization to test**. Unauthorized
access to computer systems is illegal in most jurisdictions. HEX FRY
shows a one-time confirmation on startup and an authorization prompt
before it runs any tool on your behalf, but those prompts are a
reminder, not a substitute for your own judgment and paperwork.

## Tool Collection

| Category | Tools |
|---|---|
| Web Content Discovery | FFUF, Gobuster, Feroxbuster, Dirsearch |
| Authentication Security Auditing | Hydra, Medusa, Ncrack, Patator |
| Password & Hash Auditing | John the Ripper, Hashcat |

Every tool's info screen (inside the app) shows a live install check,
its real installed version, its homepage, supported platforms, and a
safe example command -- all computed at the moment you open it, never
hardcoded.

## Installation

```bash
git clone https://github.com/hexfade527/Hex-fry.git

cd hex-fry

bash install.sh          # attempts to install every tool it can
# or:
bash install.sh --check  # report status only, install nothing
```

`install.sh` is best-effort and says so out loud: it tries a real
install command for each tool, verifies the binary actually appears on
`PATH` afterward, and reports per-tool success/failure rather than
assuming a package manager call worked. See **Platform Notes** below
for why a few tools need an extra step on Termux specifically.

HEX FRY's own interface needs nothing beyond Python's standard library
(see `requirements.txt`). The only `pip` installs involved are for two
of the *managed* tools (Dirsearch, Patator), which are plain Python
packages on every platform.

## Running

```bash
python3 main.py
```

You'll see the banner, a short boot sequence, a one-time legal
confirmation, and then the main menu:

```
[01] Web Discovery Tools
[02] Authentication Auditing Tools
[03] Password & Hash Auditing
[04] Installed Tools
[05] System Information
[06] Dependency Manager
[07] Help & Documentation
[00] Exit
```

`[01]`-`[03]` group the tools by purpose; opening a tool shows its
detail screen and, if it's installed, an option to run it. Running a
tool asks for arguments, shows the exact command it's about to
execute, requires an explicit authorization confirmation, then streams
the real process output live -- nothing is simulated or faked.

## Platform Compatibility

**Primary platform:** Termux on Android.
**Also supported:** ARMv7 / ARMhf, ARM64 / AArch64, Debian Linux, Kali
Linux. `[05] System Information` detects your architecture live and
warns clearly if it falls outside this set, rather than assuming
compatibility.

### Platform notes (please read before relying on install.sh)

Termux's official package repository does not currently carry every
tool in this collection -- its maintainers dropped a number of
offensive-security packages (Hydra and Hashcat among them) from the
default repo some time back. For those:

- **Recommended:** `pkg install proot-distro`, then
  `proot-distro install debian` (or `kali`) to get a full Linux
  userland inside Termux where normal `apt install <tool>` works as
  expected.
- Building the tool from source directly in Termux is usually also
  possible but more involved and varies tool to tool.
- We don't bundle or point you at unofficial third-party Termux `apt`
  repositories for these -- adding an apt source you can't vet is a
  real supply-chain risk to your device, which cuts against the whole
  point of a security toolkit.

Feroxbuster and Ncrack also lack a dependable Termux package; Dirsearch
and Patator, being pure-Python, install cleanly everywhere via `pip`
regardless of OS-level package availability. `[06] Dependency Manager`
shows exactly which bucket each tool falls into on your system and
will attempt the real command for you.

Note for Hashcat specifically: even where it's installed, most phone
GPUs don't expose usable OpenCL drivers, so expect CPU-only
performance on-device.

## Project Structure

```
hex-fry/
├── main.py                   entry point, main menu loop
├── banner.py                 ASCII banner, boot animation, legal gate
├── config.py                 tool registry (single source of truth)
├── requirements.txt
├── install.sh
├── README.md
├── modules/
│   ├── web_discovery.py      [01] FFUF / Gobuster / Feroxbuster / Dirsearch
│   ├── auth_auditing.py      [02] Hydra / Medusa / Ncrack / Patator
│   ├── hash_auditing.py      [03] John the Ripper / Hashcat
│   ├── system_info.py        [05] OS / arch / Termux detection
│   └── tool_manager.py       [04][06] shared status, install, run engine
└── utils/
    ├── colors.py              black/red/green ANSI theme
    ├── checker.py             binary + version + platform detection
    └── menu.py                menu rendering, prompts, confirmations
```

## Design Notes

- **No fake output, ever.** Install status, versions, and tool output
  all come from real `shutil.which` / `subprocess` calls against your
  actual system -- there is no hardcoded or simulated tool state
  anywhere in the code.
- **No third-party Python dependencies** for the interface itself, to
  keep it light on constrained Termux installs.
- **One registry, not ten copies.** `config.py` is the only place tool
  metadata lives; every menu reads from it instead of duplicating
  tool-specific logic.