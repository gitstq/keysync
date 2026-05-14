"""
VSCode keyboard shortcut exporter.

Exports keybindings to VSCode's keybindings.json format.
"""

import json
from pathlib import Path
from typing import Optional
import platform

from keysync.models import KeyBindingProfile, EditorType
from keysync.exporters.base import BaseExporter


class VSCodeExporter(BaseExporter):
    """
    Exporter for Visual Studio Code keybindings.
    
    Exports to keybindings.json format compatible with:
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
    def default_output_path(self) -> Path:
        """Return the default output path for VSCode keybindings."""
        system = platform.system()
        home = Path.home()
        
        if system == "Darwin":  # macOS
            return home / "Library/Application Support/Code/User/keybindings.json"
        elif system == "Windows":
            appdata = Path.environ.get("APPDATA", home / "AppData/Roaming")
            return Path(appdata) / "Code/User/keybindings.json"
        else:  # Linux
            return home / ".config/Code/User/keybindings.json"
    
    def export(
        self,
        profile: KeyBindingProfile,
        output_path: Optional[Path] = None,
    ) -> Path:
        """
        Export a profile to VSCode keybindings.json format.
        
        Output format:
        [
            {
                "key": "ctrl+s",
                "command": "workbench.action.files.save",
                "when": "editorTextFocus"
            }
        ]
        
        Args:
            profile: The profile to export
            output_path: Optional custom output path
            
        Returns:
            Path to the exported file
        """
        output_path = self.prepare_output_path(output_path)
        
        keybindings = []
        
        for binding in profile.bindings:
            keybinding = {
                "key": self._convert_keys(binding.keys),
                "command": binding.action,
            }
            
            if binding.context:
                keybinding["when"] = binding.context
            
            keybindings.append(keybinding)
        
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(keybindings, f, indent=2, ensure_ascii=False)
        
        return output_path
    
    def _convert_keys(self, keys: str) -> str:
        """
        Convert keys to VSCode format.
        
        VSCode uses lowercase with + separators: "ctrl+shift+p"
        """
        parts = keys.split()
        converted_parts = []
        
        for part in parts:
            # Split by + and convert each part
            key_parts = part.split("+")
            vscode_parts = []
            
            for kp in key_parts:
                # Convert to lowercase
                vscode_parts.append(kp.lower())
            
            converted_parts.append("+".join(vscode_parts))
        
        return " ".join(converted_parts)
