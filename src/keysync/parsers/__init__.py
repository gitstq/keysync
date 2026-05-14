"""
Parser modules for importing keyboard shortcuts from various editors.

Each parser handles the specific format and location of keyboard shortcut
configuration files for a particular editor or IDE.
"""

from keysync.parsers.base import BaseParser
from keysync.parsers.vscode import VSCodeParser
from keysync.parsers.jetbrains import JetBrainsParser
from keysync.parsers.vim import VimParser
from keysync.parsers.emacs import EmacsParser

__all__ = [
    "BaseParser",
    "VSCodeParser",
    "JetBrainsParser",
    "VimParser",
    "EmacsParser",
]
