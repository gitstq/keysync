"""
Base parser interface for keyboard shortcut parsers.

Defines the common interface that all editor-specific parsers must implement.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from keysync.models import KeyBinding, EditorType


class BaseParser(ABC):
    """
    Abstract base class for keyboard shortcut parsers.
    
    Each editor-specific parser must implement this interface to handle
    parsing the editor's keyboard shortcut configuration files.
    """
    
    @property
    @abstractmethod
    def editor_type(self) -> EditorType:
        """Return the editor type this parser handles."""
        pass
    
    @property
    @abstractmethod
    def default_config_paths(self) -> list[Path]:
        """
        Return the default paths where this editor stores its keybinding config.
        
        Returns a list of paths to check, in order of preference.
        """
        pass
    
    def find_config(self, custom_path: Optional[Path] = None) -> Path:
        """
        Find the configuration file to parse.
        
        Args:
            custom_path: Optional custom path provided by the user
            
        Returns:
            Path to the configuration file
            
        Raises:
            FileNotFoundError: If no configuration file can be found
        """
        if custom_path:
            if custom_path.exists():
                return custom_path
            raise FileNotFoundError(f"Config file not found: {custom_path}")
        
        for path in self.default_config_paths:
            if path.exists():
                return path
        
        raise FileNotFoundError(
            f"No {self.editor_type.value} config found. "
            f"Searched: {[str(p) for p in self.default_config_paths]}"
        )
    
    @abstractmethod
    def parse(self, config_path: Optional[Path] = None) -> list[KeyBinding]:
        """
        Parse keyboard shortcuts from the editor's configuration.
        
        Args:
            config_path: Optional custom path to the config file.
                        If not provided, uses the default location.
            
        Returns:
            List of KeyBinding objects parsed from the configuration
        """
        pass
    
    @staticmethod
    def normalize_key(key: str) -> str:
        """
        Normalize a key string to a standard format.
        
        Converts various key notations to a consistent format:
        - "ctrl+s" -> "Ctrl+S"
        - "Cmd+Shift+P" -> "Cmd+Shift+P"
        - "<C-s>" -> "Ctrl+S"
        """
        # Handle Vim-style notation
        if key.startswith("<") and key.endswith(">"):
            key = key[1:-1]
            parts = key.split("-")
            normalized_parts = []
            for part in parts:
                if part.lower() == "c":
                    normalized_parts.append("Ctrl")
                elif part.lower() == "d":
                    normalized_parts.append("Cmd")
                elif part.lower() == "m":
                    normalized_parts.append("Alt")
                elif part.lower() == "s":
                    normalized_parts.append("Shift")
                else:
                    normalized_parts.append(part.upper())
            return "+".join(normalized_parts)
        
        # Handle Emacs-style notation
        if "-" in key and len(key) <= 10:
            parts = key.split("-")
            normalized_parts = []
            for part in parts:
                if part.lower() == "c":
                    normalized_parts.append("Ctrl")
                elif part.lower() == "m":
                    normalized_parts.append("Alt")
                elif part.lower() == "s":
                    normalized_parts.append("Cmd")
                elif part.lower() == "s" and len(parts) > 2:
                    normalized_parts.append("Shift")
                else:
                    normalized_parts.append(part.upper())
            return "+".join(normalized_parts)
        
        # Already in standard format, just ensure proper capitalization
        parts = key.split("+")
        return "+".join(p.capitalize() for p in parts)
