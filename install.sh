#!/usr/bin/env bash
#
# install.sh -- best-effort installer for the ten tools HEX FRY manages.
#
# This does NOT guarantee every tool installs cleanly everywhere.
# Termux's official package repository dropped several offensive
# security packages (Hydra and Hashcat among them) at some point;
# where a clean package-manager path doesn't exist, this script says
# so plainly and points at the realistic alternative (a proot-distro
# Debian/Kali environment) instead of pretending a command worked.
#
# Usage:
#   bash install.sh            install everything not already present
#   bash install.sh --check    report status only, install nothing

set -u

CHECK_ONLY=0
[[ "${1:-}" == "--check" ]] && CHECK_ONLY=1

# ------------------------------------------------------------------ color --
if [[ -t 1 ]] && [[ -z "${NO_COLOR:-}" ]]; then
    C_RESET=$'\033[0m'; C_BOLD=$'\033[1m'
    C_GREEN=$'\033[92m'; C_RED=$'\033[91m'; C_YELLOW=$'\033[33m'; C_GRAY=$'\033[90m'
else
    C_RESET=''; C_BOLD=''; C_GREEN=''; C_RED=''; C_YELLOW=''; C_GRAY=''
fi

ok()   { printf '  %s[OK]%s   %s\n'  "${C_BOLD}${C_GREEN}" "$C_RESET" "$*"; }
warn() { printf '  %s[!!]%s   %s\n'  "${C_BOLD}${C_YELLOW}" "$C_RESET" "$*"; }
fail() { printf '  %s[--]%s   %s\n'  "${C_BOLD}${C_RED}" "$C_RESET" "$*"; }
info() { printf '  %s%s%s\n' "$C_GRAY" "$*" "$C_RESET"; }

printf '%s%s\n\n  HEX FRY -- dependency installer\n\n%s' "$C_BOLD" "$C_GREEN" "$C_RESET"

# ------------------------------------------------------------- environment --
IS_TERMUX=0
[[ -n "${TERMUX_VERSION:-}" ]] && IS_TERMUX=1
[[ -d "/data/data/com.termux" ]] && IS_TERMUX=1

ENV_NAME="debian"
if [[ "$IS_TERMUX" == "1" ]]; then
    ENV_NAME="termux"
elif [[ -f /etc/os-release ]] && grep -qi kali /etc/os-release 2>/dev/null; then
    ENV_NAME="kali"
fi

ARCH="$(uname -m)"
info "Environment detected: $ENV_NAME ($ARCH)"
case "$ARCH" in
    armv7l|aarch64|arm64|x86_64|amd64) : ;;
    *) warn "Architecture '$ARCH' is outside HEX FRY's primary supported set (ARMv7/ARMhf, ARM64/AArch64, Debian/Kali x86_64). Continuing anyway." ;;
esac
if [[ "$CHECK_ONLY" == "1" ]]; then
    info "Running in --check mode: nothing will be installed."
fi
echo

# -------------------------------------------------------------- tool table --
# Binary used to test "already installed"; for pip-based tools this is
# the console-script name pip installs.
binary_for() {
    case "$1" in
        ffuf) echo ffuf ;; gobuster) echo gobuster ;;
        feroxbuster) echo feroxbuster ;; dirsearch) echo dirsearch ;;
        hydra) echo hydra ;; medusa) echo medusa ;;
        ncrack) echo ncrack ;; patator) echo patator ;;
        john) echo john ;; hashcat) echo hashcat ;;
    esac
}

label_for() {
    case "$1" in
        ffuf) echo "FFUF" ;; gobuster) echo "Gobuster" ;;
        feroxbuster) echo "Feroxbuster" ;; dirsearch) echo "Dirsearch" ;;
        hydra) echo "Hydra" ;; medusa) echo "Medusa" ;;
        ncrack) echo "Ncrack" ;; patator) echo "Patator" ;;
        john) echo "John the Ripper" ;; hashcat) echo "Hashcat" ;;
    esac
}

# Echoes a shell command to run, or a line starting with "#" when there's
# no reliable package-manager path for this tool/environment combination.
install_cmd_for() {
    local tool="$1" env="$2"
    case "${tool}:${env}" in
        ffuf:termux)         echo "pkg install -y ffuf" ;;
        ffuf:*)              echo "sudo apt install -y ffuf" ;;

        gobuster:termux)     echo "pkg install -y gobuster" ;;
        gobuster:*)          echo "sudo apt install -y gobuster" ;;

        feroxbuster:termux)  echo "# No reliable Termux package. Download a prebuilt ARM64 release from https://github.com/epi052/feroxbuster/releases or build with cargo." ;;
        feroxbuster:*)       echo "sudo apt install -y feroxbuster" ;;

        dirsearch:*)         echo "pip install dirsearch" ;;

        hydra:termux)        echo "# Removed from Termux's official repo. Run 'pkg install proot-distro && proot-distro install debian', then install hydra with apt inside that environment." ;;
        hydra:*)             echo "sudo apt install -y hydra" ;;

        medusa:termux)       echo "# Not in Termux's official repo. Use a proot-distro Debian/Kali environment instead." ;;
        medusa:*)            echo "sudo apt install -y medusa" ;;

        ncrack:termux)       echo "# Not reliably packaged for Termux. Use a proot-distro Debian/Kali environment instead." ;;
        ncrack:*)            echo "sudo apt install -y ncrack" ;;

        patator:*)           echo "pip install patator" ;;

        john:termux)         echo "pkg install -y john" ;;
        john:*)              echo "sudo apt install -y john" ;;

        hashcat:termux)      echo "# Not in Termux's official repo, and most phone GPUs lack usable OpenCL drivers anyway. A proot-distro environment gives you CPU-mode hashcat if you need it on-device." ;;
        hashcat:*)           echo "sudo apt install -y hashcat" ;;
    esac
}

ALL_TOOLS=(ffuf gobuster feroxbuster dirsearch hydra medusa ncrack patator john hashcat)

installed_count=0
manual_count=0
failed_count=0

for tool in "${ALL_TOOLS[@]}"; do
    bin="$(binary_for "$tool")"
    label="$(label_for "$tool")"

    if command -v "$bin" >/dev/null 2>&1; then
        ok "$label already installed ($(command -v "$bin"))."
        installed_count=$((installed_count + 1))
        continue
    fi

    cmd="$(install_cmd_for "$tool" "$ENV_NAME")"

    if [[ "$cmd" == \#* ]]; then
        warn "$label: no package-manager path on $ENV_NAME."
        info "${cmd#\# }"
        manual_count=$((manual_count + 1))
        continue
    fi

    if [[ "$CHECK_ONLY" == "1" ]]; then
        warn "$label not installed. Would run: $cmd"
        manual_count=$((manual_count + 1))
        continue
    fi

    info "Installing $label: $cmd"
    logfile="/tmp/hexfry_install_${tool}.log"
    if bash -c "$cmd" >"$logfile" 2>&1 && command -v "$bin" >/dev/null 2>&1; then
        ok "$label installed."
        installed_count=$((installed_count + 1))
    else
        fail "$label install did not complete. See $logfile and ${label}'s homepage for manual steps."
        failed_count=$((failed_count + 1))
    fi
done

echo
info "------------------------------------------------------------"
echo "  Installed/detected: $installed_count / ${#ALL_TOOLS[@]}"
[[ "$manual_count" -gt 0 ]] && warn "Needs manual attention: $manual_count"
[[ "$failed_count" -gt 0 ]] && fail "Failed this run: $failed_count"
echo
info "Run 'python3 main.py' to launch HEX FRY, or option [06] inside it"
info "(Dependency Manager) to re-check and retry individual tools."
