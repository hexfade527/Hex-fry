#!/usr/bin/env bash
#
# HEX FRY - best-effort installer for its ten managed security tools.
#
# Usage:
#   bash install.sh             Install supported tools
#   bash install.sh --check     Check status only
#   bash install.sh --update    Update available package-managed tools
#
# Notes:
# - Package availability varies by OS release and CPU architecture.
# - Unsupported packages are reported; this script does not fake success.
# - Use security-testing tools only in systems and labs you are authorized to test.

set -Eeuo pipefail

APP_NAME="HEX FRY"
MODE="install"
case "${1:-}" in
  "") MODE="install" ;;
  --check) MODE="check" ;;
  --update) MODE="update" ;;
  -h|--help)
    printf 'Usage: bash install.sh [--check|--update]\n'
    exit 0
    ;;
  *)
    printf 'Unknown option: %s\nUsage: bash install.sh [--check|--update]\n' "$1" >&2
    exit 2
    ;;
esac

# Colors
if [[ -t 1 && -z "${NO_COLOR:-}" ]]; then
  RESET=$'\033[0m'; BOLD=$'\033[1m'
  GREEN=$'\033[92m'; RED=$'\033[91m'; YELLOW=$'\033[33m'; GRAY=$'\033[90m'
else
  RESET=''; BOLD=''; GREEN=''; RED=''; YELLOW=''; GRAY=''
fi

ok()   { printf '  %s[OK]%s   %s\n' "${BOLD}${GREEN}" "$RESET" "$*"; }
warn() { printf '  %s[!!]%s   %s\n' "${BOLD}${YELLOW}" "$RESET" "$*"; }
fail() { printf '  %s[--]%s   %s\n' "${BOLD}${RED}" "$RESET" "$*"; }
info() { printf '  %s%s%s\n' "$GRAY" "$*" "$RESET"; }

printf '\n%s%s%s\n' "$BOLD" "$APP_NAME -- installer" "$RESET"
printf '%s\n\n' '----------------------------------------'

# Detect environment
IS_TERMUX=0
if [[ -n "${TERMUX_VERSION:-}" || -d "/data/data/com.termux" ]]; then
  IS_TERMUX=1
fi

ENV_NAME="linux"
if (( IS_TERMUX )); then
  ENV_NAME="termux"
elif [[ -r /etc/os-release ]]; then
  # shellcheck disable=SC1091
  . /etc/os-release
  case "${ID:-} ${ID_LIKE:-}" in
    *kali*) ENV_NAME="kali" ;;
    *debian*|*ubuntu*) ENV_NAME="debian" ;;
  esac
fi

ARCH="$(uname -m 2>/dev/null || printf unknown)"
PKG_ARCH="unknown"
if command -v dpkg >/dev/null 2>&1; then
  PKG_ARCH="$(dpkg --print-architecture 2>/dev/null || printf unknown)"
fi

info "Environment: $ENV_NAME"
info "Kernel architecture: $ARCH"
info "Package architecture: $PKG_ARCH"
info "Mode: $MODE"
echo

# Tool metadata: tool|binary|package-name
TOOLS=(
  "ffuf|ffuf|ffuf"
  "gobuster|gobuster|gobuster"
  "feroxbuster|feroxbuster|feroxbuster"
  "dirsearch|dirsearch|dirsearch"
  "hydra|hydra|hydra"
  "medusa|medusa|medusa"
  "ncrack|ncrack|ncrack"
  "patator|patator|patator"
  "john|john|john"
  "hashcat|hashcat|hashcat"
)

# Termux packages known to be plausible candidates. Each is still checked
# against the repository before installation.
termux_package_for() {
  case "$1" in
    ffuf) echo ffuf ;;
    gobuster) echo gobuster ;;
    john) echo john ;;
    dirsearch) echo dirsearch ;;
    *) return 1 ;;
  esac
}

# Debian/Kali package names. Availability is checked with apt-cache first.
apt_package_for() {
  case "$1" in
    ffuf) echo ffuf ;;
    gobuster) echo gobuster ;;
    feroxbuster) echo feroxbuster ;;
    dirsearch) echo dirsearch ;;
    hydra) echo hydra ;;
    medusa) echo medusa ;;
    ncrack) echo ncrack ;;
    patator) echo patator ;;
    john) echo john ;;
    hashcat) echo hashcat ;;
    *) return 1 ;;
  esac
}

is_installed() {
  local binary="$1"
  command -v "$binary" >/dev/null 2>&1
}

run_pkg_install() {
  local package="$1"
  if (( IS_TERMUX )); then
    pkg install -y "$package"
  else
    if [[ "$(id -u)" -eq 0 ]]; then
      apt-get install -y "$package"
    elif command -v sudo >/dev/null 2>&1; then
      sudo apt-get install -y "$package"
    else
      warn "Root or sudo is required to install $package."
      return 1
    fi
  fi
}

run_pkg_update() {
  if (( IS_TERMUX )); then
    pkg update -y
    pkg upgrade -y
  else
    if [[ "$(id -u)" -eq 0 ]]; then
      apt-get update
      apt-get upgrade -y
    elif command -v sudo >/dev/null 2>&1; then
      sudo apt-get update
      sudo apt-get upgrade -y
    else
      warn "Root or sudo is required for system updates."
      return 1
    fi
  fi
}

# Check package manager availability.
if (( IS_TERMUX )); then
  if ! command -v pkg >/dev/null 2>&1; then
    fail "Termux was detected, but 'pkg' is unavailable."
    exit 1
  fi
else
  if ! command -v apt-get >/dev/null 2>&1; then
    fail "This installer currently supports Termux and Debian/Kali with apt."
    info "Detected environment: $ENV_NAME"
    exit 1
  fi
fi

if [[ "$MODE" == "install" || "$MODE" == "update" ]]; then
  info "Refreshing package indexes..."
  if ! run_pkg_update; then
    warn "Package index update failed; continuing with best-effort checks."
  fi
  echo
fi

installed_count=0
manual_count=0
failed_count=0

for entry in "${TOOLS[@]}"; do
  IFS='|' read -r tool binary _ <<< "$entry"

  if is_installed "$binary"; then
    if [[ "$MODE" == "update" ]]; then
      # System package managers update packages as part of upgrade above.
      ok "$tool is installed: $(command -v "$binary")"
    else
      ok "$tool already installed: $(command -v "$binary")"
    fi
    installed_count=$((installed_count + 1))
    continue
  fi

  if [[ "$MODE" == "check" ]]; then
    warn "$tool is not installed."
    manual_count=$((manual_count + 1))
    continue
  fi

  package=""
  if (( IS_TERMUX )); then
    package="$(termux_package_for "$tool" 2>/dev/null || true)"
    if [[ -z "$package" ]]; then
      warn "$tool: no supported Termux package mapping in this installer."
      info "Use a compatible Debian/Kali environment if the package is available there."
      manual_count=$((manual_count + 1))
      continue
    fi
    if ! pkg show "$package" >/dev/null 2>&1; then
      warn "$tool: package '$package' is not available in the enabled Termux repositories."
      manual_count=$((manual_count + 1))
      continue
    fi
  else
    package="$(apt_package_for "$tool" 2>/dev/null || true)"
    if [[ -z "$package" ]] || ! apt-cache show "$package" >/dev/null 2>&1; then
      warn "$tool: package is not available in the configured apt repositories."
      manual_count=$((manual_count + 1))
      continue
    fi
  fi

  info "Installing $tool (package: $package)..."
  log_file="${TMPDIR:-/tmp}/hexfry_install_${tool}.log"
  if run_pkg_install "$package" >"$log_file" 2>&1 && is_installed "$binary"; then
    ok "$tool installed successfully."
    installed_count=$((installed_count + 1))
  else
    fail "$tool installation failed or its executable was not found."
    info "Log: $log_file"
    failed_count=$((failed_count + 1))
  fi
done

echo
info "----------------------------------------"
printf '  Detected/installed: %d / %d\n' "$installed_count" "${#TOOLS[@]}"
(( manual_count == 0 )) || warn "Needs manual attention / unavailable: $manual_count"
(( failed_count == 0 )) || fail "Failed installations: $failed_count"
echo
info "Run 'python3 main.py' to launch HEX FRY."
info "Use 'bash install.sh --check' to check tool availability."
info "Use 'bash install.sh --update' to update system packages."
info "Only test systems and labs you are authorized to assess."
