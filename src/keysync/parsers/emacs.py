"""
Emacs keyboard shortcut parser.

Parses .emacs and init.el files for keyboard bindings.
"""

import re
from pathlib import Path
from typing import Optional
import platform

from keysync.models import KeyBinding, EditorType
from keysync.parsers.base import BaseParser


class EmacsParser(BaseParser):
    """
    Parser for Emacs keybindings.
    
    Handles parsing:
    - .emacs
    - init.el
    - .emacs.d/init.el
    """
    
    # Regex patterns for parsing Emacs bindings
    GLOBAL_SET_KEY = re.compile(
        r'\(global-set-key\s+'
        r'(?:kbd\s+)?"([^"]+)"\s+'
        r'\'([^\)]+)\)'
    )
    
    LOCAL_SET_KEY = re.compile(
        r'\(local-set-key\s+'
        r'(?:kbd\s+)?"([^"]+)"\s+'
        r'\'([^\)]+)\)'
    )
    
    DEFINE_KEY = re.compile(
        r'\(define-key\s+'
        r'(\S+)\s+'
        r'(?:kbd\s+)?"([^"]+)"\s+'
        r'\'([^\)]+)\)'
    )
    
    # Mode-specific keymaps
    MODE_MAPS = {
        "c-mode-map": "c",
        "c++-mode-map": "cpp",
        "python-mode-map": "python",
        "js-mode-map": "javascript",
        "org-mode-map": "org",
        "markdown-mode-map": "markdown",
        "emacs-lisp-mode-map": "elisp",
    }
    
    @property
    def editor_type(self) -> EditorType:
        """Return the editor type."""
        return EditorType.EMACS
    
    @property
    def default_config_paths(self) -> list[Path]:
        """Return default Emacs config locations."""
        home = Path.home()
        
        paths = [
            home / ".emacs",
            home / ".emacs.d/init.el",
            home / ".config/emacs/init.el",
        ]
        
        return paths
    
    def parse(self, config_path: Optional[Path] = None) -> list[KeyBinding]:
        """
        Parse Emacs configuration file.
        
        Emacs binding format:
        (global-set-key (kbd "C-x C-s") 'save-buffer)
        (define-key python-mode-map (kbd "C-c C-c") 'comment-region)
        
        Args:
            config_path: Optional custom path to Emacs config
            
        Returns:
            List of KeyBinding objects
        """
        config_path = self.find_config(config_path)
        
        bindings = []
        
        with open(config_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Parse global-set-key
        for match in self.GLOBAL_SET_KEY.finditer(content):
            keys = match.group(1)
            action = match.group(2)
            
            binding = KeyBinding(
                action=self._normalize_action(action),
                keys=self.normalize_key(keys),
                description=f"Emacs: {action}",
                source_editor="emacs",
            )
            bindings.append(binding)
        
        # Parse local-set-key
        for match in self.LOCAL_SET_KEY.finditer(content):
            keys = match.group(1)
            action = match.group(2)
            
            binding = KeyBinding(
                action=self._normalize_action(action),
                keys=self.normalize_key(keys),
                context="local",
                description=f"Emacs local: {action}",
                source_editor="emacs",
            )
            bindings.append(binding)
        
        # Parse define-key
        for match in self.DEFINE_KEY.finditer(content):
            keymap = match.group(1)
            keys = match.group(2)
            action = match.group(3)
            
            context = self.MODE_MAPS.get(keymap, keymap)
            
            binding = KeyBinding(
                action=self._normalize_action(action),
                keys=self.normalize_key(keys),
                context=f"mode:{context}",
                description=f"Emacs ({keymap}): {action}",
                source_editor="emacs",
            )
            bindings.append(binding)
        
        return bindings
    
    def _normalize_action(self, action: str) -> str:
        """Normalize an Emacs action name."""
        # Remove package prefixes
        if ":" in action:
            action = action.split(":")[-1]
        
        # Convert to a more readable format
        action = action.replace("-", "_")
        
        return f"emacs:{action}"
    
    def normalize_key(self, key: str) -> str:
        """
        Normalize Emacs key notation.
        
        Emacs uses: "C-x C-s", "M-x", "s-p"
        We convert to: "Ctrl+X Ctrl+S", "Alt+X", "Cmd+P"
        """
        # Split on spaces for key sequences
        parts = key.split()
        normalized_parts = []
        
        for part in parts:
            # Handle modifier combinations
            if "-" in part and len(part) >= 2:
                mod = part[0]
                key_char = part[2:] if len(part) > 2 else part[1]
                
                mod_map = {
                    "C": "Ctrl",
                    "M": "Alt",
                    "s": "Cmd",
                    "S": "Shift",
                }
                
                if mod in mod_map:
                    normalized_parts.append(f"{mod_map[mod]}+{key_char.upper()}")
                else:
                    normalized_parts.append(part.upper())
            else:
                # Single key
                if len(part) == 1:
                    normalized_parts.append(part.upper())
                else:
                    # Special key names
                    special = {
                        "RET": "Enter",
                        "SPC": "Space",
                        "TAB": "Tab",
                        "ESC": "Escape",
                        "DEL": "Delete",
                        "BS": "Backspace",
                        "RET": "Return",
                    }
                    normalized_parts.append(special.get(part.upper(), part))
        
        return " ".join(normalized_parts)
