"""
modules/hash_auditing.py

Menu [03]. Covers John the Ripper and Hashcat -- offline hash
crackers. These operate on hash material you already possess (e.g.
exported from your own system during an audit, or a CTF challenge
file) rather than attacking a live service, which is a different risk
profile than modules/auth_auditing.py. The reminder below reflects
that: authorization still matters (don't crack hashes you have no
right to), but there's no live target or lockout risk.
"""

import config
from modules import tool_manager

WARNING = (
    "Only crack hashes you're authorized to possess and test -- e.g. "
    "your own system's exports, a signed engagement's deliverables, or "
    "a CTF challenge file."
)


def run() -> None:
    tool_manager.browse_category(
        "hash_auditing",
        config.CATEGORIES["hash_auditing"],
        extra_warning=WARNING,
    )
