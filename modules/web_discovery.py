"""
modules/web_discovery.py

Menu [01]. Covers FFUF, Gobuster, Feroxbuster, and Dirsearch -- tools
that enumerate content on a web server you're authorized to assess.
Delegates the actual browse/detail/run flow to tool_manager so the
logic lives in one place.
"""

import config
from modules import tool_manager


def run() -> None:
    tool_manager.browse_category(
        "web_discovery",
        config.CATEGORIES["web_discovery"],
    )
