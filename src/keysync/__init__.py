"""
KeySync - Cross-editor keyboard shortcut synchronization tool.

A CLI tool that helps developers sync their keyboard shortcuts across
different editors and IDEs like VSCode, JetBrains, Vim, and Emacs.
"""

__version__ = "1.0.0"
__author__ = "SOLO Agent"
__license__ = "MIT"

from keysync.models import KeyBinding, KeyBindingProfile
from keysync.manager import KeySyncManager

__all__ = ["KeyBinding", "KeyBindingProfile", "KeySyncManager", "__version__"]
