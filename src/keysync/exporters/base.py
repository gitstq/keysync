"""
Base exporter interface for keyboard shortcut exporters.

Defines the common interface that all editor-specific exporters must implement.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from keysync.models import KeyBindingProfile, EditorType


class BaseExporter(ABC):
    """
    Abstract base class for keyboard shortcut exporters.
    
    Each editor-specific exporter must implement this interface to handle
    exporting keyboard shortcuts to the editor's configuration format.
    """
    
    @property
    @abstractmethod
    def editor_type(self) -> EditorType:
        """Return the editor type this exporter handles."""
        pass
    
    @property
    @abstractmethod
    def default_output_path(self) -> Path:
        """Return the default output path for this editor's keybinding config."""
        pass
    
    @abstractmethod
    def export(
        self,
        profile: KeyBindingProfile,
        output_path: Optional[Path] = None,
    ) -> Path:
        """
        Export a profile to the editor's keybinding format.
        
        Args:
            profile: The profile to export
            output_path: Optional custom output path
            
        Returns:
            Path to the exported file
        """
        pass
    
    def prepare_output_path(self, output_path: Optional[Path] = None) -> Path:
        """
        Prepare the output path for export.
        
        Args:
            output_path: Optional custom output path
            
        Returns:
            The path to use for export
        """
        if output_path:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            return output_path
        
        path = self.default_output_path
        path.parent.mkdir(parents=True, exist_ok=True)
        return path
    
    @staticmethod
    def convert_keys_for_editor(
        keys: str,
        target_editor: EditorType,
    ) -> str:
        """
        Convert key notation from one format to another.
        
        Args:
            keys: The key combination in standard format (Ctrl+S)
            target_editor: The editor to convert for
            
        Returns:
            The keys in the target editor's format
        """
        parts = keys.split()
        converted_parts = []
        
        for part in parts:
            if target_editor == EditorType.VSCODE:
                # VSCode uses lowercase: ctrl+s
                converted = part.lower().replace("+", "+")
                converted_parts.append(converted)
            
            elif target_editor == EditorType.JETBRAINS:
                # JetBrains uses space-separated: ctrl S
                converted = part.replace("+", " ")
                converted_parts.append(converted)
            
            elif target_editor in (EditorType.VIM, EditorType.NEOVIM):
                # Vim uses angle brackets: <C-s>
                key_parts = part.split("+")
                vim_mods = {"Ctrl": "C", "Alt": "M", "Cmd": "D", "Shift": "S"}
                vim_parts = []
                key_char = ""
                
                for p in key_parts:
                    if p in vim_mods:
                        vim_parts.append(vim_mods[p])
                    else:
                        key_char = p
                
                if vim_parts:
                    converted_parts.append(f"<{'-'.join(vim_parts)}-{key_char}>")
                else:
                    converted_parts.append(key_char)
            
            elif target_editor == EditorType.EMACS:
                # Emacs uses: C-x, M-x
                key_parts = part.split("+")
                emacs_mods = {"Ctrl": "C", "Alt": "M", "Cmd": "s", "Shift": "S"}
                emacs_parts = []
                key_char = ""
                
                for p in key_parts:
                    if p in emacs_mods:
                        emacs_parts.append(emacs_mods[p])
                    else:
                        key_char = p.lower()
                
                if emacs_parts:
                    converted_parts.append(f"{'-'.join(emacs_parts)}-{key_char}")
                else:
                    converted_parts.append(key_char)
            
            else:
                converted_parts.append(part)
        
        return " ".join(converted_parts)
