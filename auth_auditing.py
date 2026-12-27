"""
modules/auth_auditing.py

Menu [02]. Covers Hydra, Medusa, Ncrack, and Patator -- live,
network-facing credential brute-forcing tools. These carry a higher
risk profile than passive discovery (account lockouts, IDS/IPS
alerts, and real legal exposure if the target isn't yours), so this
module surfaces an extra warning before the tool list, on top of the
per-run authorization confirmation tool_manager already enforces.
"""

import config
from modules import tool_manager

WARNING = (
    "These tools send live login attempts over the network. Even "
    "\"testing\" traffic can trigger account lockouts, alert a SOC, or "
    "break a production service. Use them only against systems you own "
    "or are explicitly authorized to test, and only at a rate your "
    "authorization allows."
)


def run() -> None:
    tool_manager.browse_category(
        "auth_auditing",
        config.CATEGORIES["auth_auditing"],
        extra_warning=WARNING,
    )
