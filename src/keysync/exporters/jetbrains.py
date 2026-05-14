"""
JetBrains IDE keyboard shortcut exporter.

Exports keybindings to JetBrains keymap XML format.
"""

import xml.etree.ElementTree as ET
from xml.dom import minidom
from pathlib import Path
from typing import Optional
import platform

from keysync.models import KeyBindingProfile, EditorType
from keysync.exporters.base import BaseExporter


class JetBrainsExporter(BaseExporter):
    """
    Exporter for JetBrains IDE keymaps.
    
    Exports to keymap XML format compatible with:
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
    def default_output_path(self) -> Path:
        """Return the default output path for JetBrains keymap."""
        system = platform.system()
        home = Path.home()
        
        if system == "Darwin":  # macOS
            config_dir = home / "Library/Application Support/JetBrains"
        elif system == "Windows":
            config_dir = Path.home() / "AppData/Roaming/JetBrains"
        else:  # Linux
            config_dir = home / ".config/JetBrains"
        
        # Use a generic path, user may need to move it to the correct IDE folder
        return config_dir / "KeySync_keymap.xml"
    
    def export(
        self,
        profile: KeyBindingProfile,
        output_path: Optional[Path] = None,
    ) -> Path:
        """
        Export a profile to JetBrains keymap XML format.
        
        Output format:
        <keymap version="1" name="KeySync" parent="$default">
            <action id="SaveDocument">
                <keyboard-shortcut first-keystroke="ctrl S" />
            </action>
        </keymap>
        
        Args:
            profile: The profile to export
            output_path: Optional custom output path
            
        Returns:
            Path to the exported file
        """
        output_path = self.prepare_output_path(output_path)
        
        # Create root element
        root = ET.Element("keymap")
        root.set("version", "1")
        root.set("name", profile.name)
        root.set("parent", "$default")
        
        # Group bindings by action
        action_map: dict[str, list] = {}
        for binding in profile.bindings:
            if binding.action not in action_map:
                action_map[binding.action] = []
            action_map[binding.action].append(binding)
        
        # Create action elements
        for action_id, bindings in action_map.items():
            action_elem = ET.SubElement(root, "action")
            action_elem.set("id", action_id)
            
            for binding in bindings:
                shortcut_elem = ET.SubElement(action_elem, "keyboard-shortcut")
                
                keys = self._convert_keys(binding.keys)
                key_parts = keys.split(" ", 1)
                
                shortcut_elem.set("first-keystroke", key_parts[0])
                
                if len(key_parts) > 1:
                    shortcut_elem.set("second-keystroke", key_parts[1])
        
        # Pretty print XML
        xml_str = ET.tostring(root, encoding="unicode")
        dom = minidom.parseString(xml_str)
        pretty_xml = dom.toprettyxml(indent="  ")
        
        # Remove extra blank lines
        lines = [line for line in pretty_xml.split("\n") if line.strip()]
        pretty_xml = "\n".join(lines)
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(pretty_xml)
        
        return output_path
    
    def _convert_keys(self, keys: str) -> str:
        """
        Convert keys to JetBrains format.
        
        JetBrains uses space-separated uppercase: "ctrl shift S"
        """
        parts = keys.split()
        converted_parts = []
        
        for part in parts:
            # Split by + and convert each part
            key_parts = part.split("+")
            jb_parts = []
            
            for kp in key_parts:
                # Handle special cases
                if kp.lower() in ("ctrl", "shift", "alt", "meta"):
                    jb_parts.append(kp.lower())
                else:
                    jb_parts.append(kp.upper())
            
            converted_parts.append(" ".join(jb_parts))
        
        return " ".join(converted_parts)
