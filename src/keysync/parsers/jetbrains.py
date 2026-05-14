"""
JetBrains IDE keyboard shortcut parser.

Parses keymap XML files from IntelliJ IDEA, PyCharm, WebStorm, etc.
"""

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional
import platform

from keysync.models import KeyBinding, EditorType
from keysync.parsers.base import BaseParser


class JetBrainsParser(BaseParser):
    """
    Parser for JetBrains IDE keymaps.
    
    Handles parsing keymap XML files from:
    - IntelliJ IDEA
    - PyCharm
    - WebStorm
    - PhpStorm
    - GoLand
    - Rider
    - CLion
    - Android Studio
    """
    
    @property
    def editor_type(self) -> EditorType:
        """Return the editor type."""
        return EditorType.JETBRAINS
    
    @property
    def default_config_paths(self) -> list[Path]:
        """Return default JetBrains keymap locations."""
        system = platform.system()
        home = Path.home()
        
        paths = []
        
        if system == "Darwin":  # macOS
            config_dir = home / "Library/Application Support/JetBrains"
        elif system == "Windows":
            config_dir = Path.home() / "AppData/Roaming/JetBrains"
        else:  # Linux
            config_dir = home / ".config/JetBrains"
        
        # Add paths for all JetBrains IDE versions
        if config_dir.exists():
            for ide_dir in config_dir.iterdir():
                if ide_dir.is_dir():
                    keymap_dir = ide_dir / "keymaps"
                    if keymap_dir.exists():
                        for keymap_file in keymap_dir.glob("*.xml"):
                            paths.append(keymap_file)
        
        # Also check for custom keymaps
        for path in paths:
            custom_path = path.parent / "custom.xml"
            if custom_path.exists():
                paths.insert(0, custom_path)
        
        return paths
    
    def parse(self, config_path: Optional[Path] = None) -> list[KeyBinding]:
        """
        Parse JetBrains keymap XML file.
        
        JetBrains keymap format:
        <keymap version="1" name="Custom" parent="$default">
            <action id="SaveDocument">
                <keyboard-shortcut first-keystroke="ctrl S" />
            </action>
        </keymap>
        
        Args:
            config_path: Optional custom path to keymap XML
            
        Returns:
            List of KeyBinding objects
        """
        config_path = self.find_config(config_path)
        
        tree = ET.parse(config_path)
        root = tree.getroot()
        
        bindings = []
        
        for action in root.findall(".//action"):
            action_id = action.get("id")
            if not action_id:
                continue
            
            for shortcut in action.findall("keyboard-shortcut"):
                keystroke = shortcut.get("first-keystroke")
                if not keystroke:
                    continue
                
                # Skip disabled shortcuts
                if shortcut.get("remove") == "true":
                    continue
                
                binding = KeyBinding(
                    action=action_id,
                    keys=self.normalize_key(keystroke),
                    context=self._get_context(shortcut),
                    description=action_id,
                    source_editor="jetbrains",
                )
                bindings.append(binding)
            
            # Handle second keystroke (two-step shortcuts)
            second_keystroke = action.find(".//keyboard-shortcut[@second-keystroke]")
            if second_keystroke is not None:
                first = second_keystroke.get("first-keystroke", "")
                second = second_keystroke.get("second-keystroke", "")
                if first and second:
                    binding = KeyBinding(
                        action=action_id,
                        keys=f"{self.normalize_key(first)} {self.normalize_key(second)}",
                        description=action_id,
                        source_editor="jetbrains",
                    )
                    bindings.append(binding)
        
        return bindings
    
    def normalize_key(self, key: str) -> str:
        """
        Normalize JetBrains key notation.
        
        JetBrains uses: "ctrl shift S" (space-separated)
        We convert to: "Ctrl+Shift+S"
        """
        parts = key.split()
        normalized = []
        
        for part in parts:
            # Handle modifier keys
            if part.lower() == "ctrl":
                normalized.append("Ctrl")
            elif part.lower() == "shift":
                normalized.append("Shift")
            elif part.lower() == "alt":
                normalized.append("Alt")
            elif part.lower() == "meta":
                normalized.append("Cmd")
            elif len(part) == 1:
                normalized.append(part.upper())
            else:
                normalized.append(part)
        
        return "+".join(normalized)
    
    def _get_context(self, shortcut: ET.Element) -> Optional[str]:
        """Extract context information from a shortcut element."""
        # JetBrains uses various attributes for context
        context_map = {
            "editor": "editorTextFocus",
            "browser": "browser",
            "project": "projectView",
        }
        
        # Check for context attributes
        for attr in ["context", "place", "use-shortcut-of"]:
            value = shortcut.get(attr)
            if value:
                return context_map.get(value, value)
        
        return None
