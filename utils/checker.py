"""Real-time binary, version, and platform checks for HEX FRY."""
from dataclasses import dataclass
import os
import platform
import re
import shutil
import subprocess

@dataclass
class ToolStatus:
    installed: bool
    version: str = ""
    raw_output: str = ""
    path: str = ""
    check_error: str = ""
    binary_found: str = ""

def find_binary(binaries):
    for binary in binaries:
        found = shutil.which(binary)
        if found:
            return found
    return ""

def _read_version(path, args):
    if not args:
        args = ["--version"]
    try:
        result = subprocess.run(
            [path, *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, timeout=5, check=False
        )
        output = (result.stdout or "").strip()
        if not output:
            return "", ""
        first_line = output.splitlines()[0][:180]
        match = re.search(r"\b\d+(?:\.\d+){1,3}(?:[-+._][\w.-]+)?\b", output)
        return (match.group(0) if match else first_line), first_line
    except (OSError, subprocess.TimeoutExpired) as exc:
        return "", str(exc)

def check_tool(tool_key, cfg):
    path = find_binary(cfg.get("binaries", []))
    if not path:
        return ToolStatus(False, check_error="Executable not found on PATH.")
    version, raw = _read_version(path, cfg.get("version_args", []))
    return ToolStatus(
        True, version=version, raw_output=raw, path=path,
        binary_found=os.path.basename(path)
    )

def check_all(tools):
    return {key: check_tool(key, cfg) for key, cfg in tools.items()}

def system_snapshot():
    is_termux = bool(os.environ.get("TERMUX_VERSION")) or os.path.isdir("/data/data/com.termux")
    distro = ""
    if os.path.isfile("/etc/os-release"):
        try:
            with open("/etc/os-release", encoding="utf-8") as stream:
                for line in stream:
                    if line.startswith("ID="):
                        distro = line.partition("=")[2].strip().strip('"')
                        break
        except OSError:
            pass
    return {
        "is_termux": is_termux,
        "distro": distro,
        "os_name": platform.system() or "Unknown",
        "architecture": platform.machine() or "unknown",
        "python_version": platform.python_version(),
        "has_apt": bool(shutil.which("apt") or shutil.which("apt-get")),
        "has_pkg": bool(shutil.which("pkg")),
        "has_pip": bool(shutil.which("pip") or shutil.which("pip3")),
        "has_git": bool(shutil.which("git")),
        "has_go": bool(shutil.which("go")),
        "has_proot_distro": bool(shutil.which("proot-distro")),
    }
