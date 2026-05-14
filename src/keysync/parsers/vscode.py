"""
VSCode keyboard shortcut parser.

Parses keybindings.json files from Visual Studio Code and VSCode-based editors.
"""

import json
from pathlib import Path
from typing import Optional
import platform

from keysync.models import KeyBinding, EditorType
from keysync.parsers.base import BaseParser


class VSCodeParser(BaseParser):
    """
    Parser for Visual Studio Code keybindings.
    
    Handles parsing keybindings.json files from:
    - VS Code
    - VSCodium
    - Cursor
    - Other VSCode-based editors
    """
    
    @property
    def editor_type(self) -> EditorType:
        """Return the editor type."""
        return EditorType.VSCODE
    
    @property
    def default_config_paths(self) -> list[Path]:
        """Return default VSCode keybindings.json locations."""
        system = platform.system()
        home = Path.home()
        
        paths = []
        
        if system == "Darwin":  # macOS
            paths.extend([
                home / "Library/Application Support/Code/User/keybindings.json",
                home / "Library/Application Support/VSCodium/User/keybindings.json",
                home / "Library/Application Support/Cursor/User/keybindings.json",
            ])
        elif system == "Windows":
            appdata = Path.environ.get("APPDATA", home / "AppData/Roaming")
            paths.extend([
                Path(appdata) / "Code/User/keybindings.json",
                Path(appdata) / "VSCodium/User/keybindings.json",
                Path(appdata) / "Cursor/User/keybindings.json",
            ])
        else:  # Linux and others
            paths.extend([
                home / ".config/Code/User/keybindings.json",
                home / ".config/VSCodium/User/keybindings.json",
                home / ".config/Cursor/User/keybindings.json",
            ])
        
        return paths
    
    def parse(self, config_path: Optional[Path] = None) -> list[KeyBinding]:
        """
        Parse VSCode keybindings.json file.
        
        VSCode keybindings format:
        [
            {
                "key": "ctrl+s",
                "command": "workbench.action.files.save",
                "when": "editorTextFocus"
            }
        ]
        
        Args:
            config_path: Optional custom path to keybindings.json
            
        Returns:
            List of KeyBinding objects
        """
        config_path = self.find_config(config_path)
        
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        bindings = []
        
        for item in data:
            # Skip entries without key or command
            if "key" not in item or "command" not in item:
                continue
            
            # Skip removed keybindings (indicated by "-" command)
            if item.get("command") == "-":
                continue
            
            binding = KeyBinding(
                action=item["command"],
                keys=self.normalize_key(item["key"]),
                context=item.get("when"),
                description=item.get("command"),  # VSCode uses command as description
                source_editor="vscode",
                when=item.get("when"),
            )
            bindings.append(binding)
        
        return bindings
    
    def normalize_key(self, key: str) -> str:
        """
        Normalize VSCode key notation.
        
        VSCode uses lowercase with + separators: "ctrl+shift+p"
        We convert to: "Ctrl+Shift+P"
        """
        parts = key.split("+")
        normalized = []
        
        for part in parts:
            # Handle special keys
            special_keys = {
                "ctrl": "Ctrl",
                "cmd": "Cmd",
                "alt": "Alt",
                "shift": "Shift",
                "meta": "Cmd",
                "win": "Win",
            }
            
            if part.lower() in special_keys:
                normalized.append(special_keys[part.lower()])
            elif len(part) == 1:
                normalized.append(part.upper())
            else:
                # Handle special keys like "enter", "escape", etc.
                normalized.append(part.capitalize())
        
        return "+".join(normalized)
