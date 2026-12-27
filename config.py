"""Central configuration and tool registry for HEX FRY."""
APP_NAME = "HEX FRY"
VERSION = "1.0.0"

CATEGORIES = {
    "web_discovery": "Web Content Discovery",
    "auth_auditing": "Authentication Security Auditing",
    "hash_auditing": "Password & Hash Auditing",
}

# Examples are help screens only; use tools solely in authorized labs.
TOOLS = {
    "ffuf": {
        "name": "FFUF", "full_name": "Fuzz Faster U Fool",
        "description": "Fast web content discovery utility for authorized assessments.",
        "homepage": "https://github.com/ffuf/ffuf",
        "platforms": ["Linux", "macOS", "Windows", "Termux (availability varies)"],
        "binaries": ["ffuf"], "version_args": ["-V"], "example": "ffuf -h",
        "category": "web_discovery",
        "install": {"termux": "pkg install -y ffuf", "debian": "apt-get install -y ffuf", "kali": "apt-get install -y ffuf"},
    },
    "gobuster": {
        "name": "Gobuster", "full_name": "Gobuster",
        "description": "Go-based web and DNS discovery utility for authorized assessments.",
        "homepage": "https://github.com/OJ/gobuster",
        "platforms": ["Linux", "macOS", "Windows", "Termux (availability varies)"],
        "binaries": ["gobuster"], "version_args": ["version"], "example": "gobuster --help",
        "category": "web_discovery",
        "install": {"termux": "pkg install -y gobuster", "debian": "apt-get install -y gobuster", "kali": "apt-get install -y gobuster"},
    },
    "feroxbuster": {
        "name": "Feroxbuster", "full_name": "Feroxbuster",
        "description": "Recursive web content discovery utility. Use only on authorized targets.",
        "homepage": "https://github.com/epi052/feroxbuster",
        "platforms": ["Linux, macOS, Windows; ARM support varies"],
        "binaries": ["feroxbuster"], "version_args": ["--version"], "example": "feroxbuster --help",
        "category": "web_discovery",
        "install": {"termux": "# No dependable official Termux package for all architectures.", "debian": "apt-get install -y feroxbuster", "kali": "apt-get install -y feroxbuster"},
    },
    "dirsearch": {
        "name": "Dirsearch", "full_name": "Dirsearch",
        "description": "Python-based web path discovery utility for authorized assessments.",
        "homepage": "https://github.com/maurosoria/dirsearch",
        "platforms": ["Linux", "macOS", "Windows", "Termux with Python"],
        "binaries": ["dirsearch"], "version_args": ["--version"], "example": "dirsearch --help",
        "category": "web_discovery",
        "install": {"termux": "python -m pip install --user dirsearch", "debian": "python3 -m pip install --user dirsearch", "kali": "python3 -m pip install --user dirsearch"},
    },
    "hydra": {
        "name": "Hydra", "full_name": "THC-Hydra",
        "description": "Network authentication auditing utility; login tests can lock accounts or disrupt services.",
        "homepage": "https://github.com/vanhauser-thc/thc-hydra",
        "platforms": ["Linux; package and architecture support vary"],
        "binaries": ["hydra"], "version_args": ["-h"], "example": "hydra -h",
        "category": "auth_auditing",
        "install": {"termux": "# Not reliably available in official Termux repositories.", "debian": "apt-get install -y hydra", "kali": "apt-get install -y hydra"},
    },
    "medusa": {
        "name": "Medusa", "full_name": "Medusa Network Login Auditor",
        "description": "Modular network authentication auditing utility for approved lab testing.",
        "homepage": "https://github.com/jmk-foofus/medusa",
        "platforms": ["Linux; availability varies"],
        "binaries": ["medusa"], "version_args": ["-h"], "example": "medusa -h",
        "category": "auth_auditing",
        "install": {"termux": "# No dependable official Termux package.", "debian": "apt-get install -y medusa", "kali": "apt-get install -y medusa"},
    },
    "ncrack": {
        "name": "Ncrack", "full_name": "Nmap Ncrack",
        "description": "Network authentication auditing utility; use only with explicit authorization.",
        "homepage": "https://nmap.org/ncrack/",
        "platforms": ["Linux; package and architecture support vary"],
        "binaries": ["ncrack"], "version_args": ["--version"], "example": "ncrack --help",
        "category": "auth_auditing",
        "install": {"termux": "# No dependable official Termux package.", "debian": "apt-get install -y ncrack", "kali": "apt-get install -y ncrack"},
    },
    "patator": {
        "name": "Patator", "full_name": "Patator",
        "description": "Modular protocol testing framework; restrict use to authorized lab systems.",
        "homepage": "https://github.com/lanjelot/patator",
        "platforms": ["Linux, macOS, Windows with Python"],
        "binaries": ["patator"], "version_args": ["--help"], "example": "patator --help",
        "category": "auth_auditing",
        "install": {"termux": "python -m pip install --user patator", "debian": "python3 -m pip install --user patator", "kali": "python3 -m pip install --user patator"},
    },
    "john": {
        "name": "John the Ripper", "full_name": "John the Ripper",
        "description": "Password hash auditing suite for hashes you are authorized to assess.",
        "homepage": "https://www.openwall.com/john/",
        "platforms": ["Linux", "macOS", "Windows; build variants differ"],
        "binaries": ["john"], "version_args": ["--list=build-info"], "example": "john --help",
        "category": "hash_auditing",
        "install": {"termux": "pkg install -y john", "debian": "apt-get install -y john", "kali": "apt-get install -y john"},
    },
    "hashcat": {
        "name": "Hashcat", "full_name": "Hashcat",
        "description": "Password hash auditing utility; hardware acceleration requires compatible compute drivers.",
        "homepage": "https://hashcat.net/hashcat/",
        "platforms": ["Linux", "Windows", "macOS; OpenCL support required for acceleration"],
        "binaries": ["hashcat"], "version_args": ["--version"], "example": "hashcat --help",
        "category": "hash_auditing",
        "install": {"termux": "# Official Termux package and mobile OpenCL support are not dependable.", "debian": "apt-get install -y hashcat", "kali": "apt-get install -y hashcat"},
    },
}

def tools_in_category(category_key):
    """Return tools for one menu category, preserving registry order."""
    return {key: cfg for key, cfg in TOOLS.items() if cfg.get("category") == category_key}
