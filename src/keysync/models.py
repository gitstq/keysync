"""
Data models for KeySync.

This module defines the core data structures used throughout the application
for representing keyboard shortcuts and profiles.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
from pathlib import Path
import json
import yaml


class EditorType(Enum):
    """Supported editor types."""
    VSCODE = "vscode"
    JETBRAINS = "jetbrains"
    VIM = "vim"
    NEOVIM = "neovim"
    EMACS = "emacs"
    SUBLIME = "sublime"
    ATOM = "atom"


class KeyBindingAction(Enum):
    """Common keybinding actions that can be mapped across editors."""
    SAVE = "save"
    SAVE_ALL = "save_all"
    OPEN_FILE = "open_file"
    NEW_FILE = "new_file"
    CLOSE_FILE = "close_file"
    UNDO = "undo"
    REDO = "redo"
    CUT = "cut"
    COPY = "copy"
    PASTE = "paste"
    SELECT_ALL = "select_all"
    FIND = "find"
    FIND_REPLACE = "find_replace"
    GOTO_LINE = "goto_line"
    GOTO_FILE = "goto_file"
    TOGGLE_COMMENT = "toggle_comment"
    FORMAT_CODE = "format_code"
    INDENT = "indent"
    DEDENT = "dedent"
    DELETE_LINE = "delete_line"
    DUPLICATE_LINE = "duplicate_line"
    MOVE_LINE_UP = "move_line_up"
    MOVE_LINE_DOWN = "move_line_down"
    SPLIT_EDITOR = "split_editor"
    TOGGLE_TERMINAL = "toggle_terminal"
    TOGGLE_SIDEBAR = "toggle_sidebar"
    NEXT_TAB = "next_tab"
    PREV_TAB = "prev_tab"
    CLOSE_TAB = "close_tab"
    REOPEN_TAB = "reopen_tab"
    BUILD = "build"
    RUN = "run"
    DEBUG = "debug"
    GIT_COMMIT = "git_commit"
    GIT_PUSH = "git_push"
    GIT_PULL = "git_pull"
    COMMAND_PALETTE = "command_palette"
    QUICK_OPEN = "quick_open"
    SEARCH_EVERYWHERE = "search_everywhere"


@dataclass
class KeyBinding:
    """
    Represents a single keyboard shortcut binding.
    
    Attributes:
        action: The action this keybinding performs
        keys: The key combination (e.g., "Ctrl+S", "Cmd+Shift+P")
        context: Optional context where this binding applies (e.g., "editor", "terminal")
        description: Human-readable description of the action
        source_editor: The editor this binding was imported from
        when: Optional condition for when this binding applies
    """
    action: str
    keys: str
    context: Optional[str] = None
    description: Optional[str] = None
    source_editor: Optional[str] = None
    when: Optional[str] = None
    
    def to_dict(self) -> dict:
        """Convert the keybinding to a dictionary."""
        return {
            "action": self.action,
            "keys": self.keys,
            "context": self.context,
            "description": self.description,
            "source_editor": self.source_editor,
            "when": self.when,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "KeyBinding":
        """Create a KeyBinding from a dictionary."""
        return cls(
            action=data["action"],
            keys=data["keys"],
            context=data.get("context"),
            description=data.get("description"),
            source_editor=data.get("source_editor"),
            when=data.get("when"),
        )
    
    def normalize_keys(self, target_editor: EditorType) -> str:
        """
        Normalize the key combination for a target editor.
        
        Converts between different key notation styles:
        - VSCode: Ctrl+Shift+P, Cmd+Shift+P
        - JetBrains: Ctrl+Shift+P, Meta+Shift+P
        - Vim: <C-S-P>, <D-S-P>
        - Emacs: C-S-p, s-S-p
        """
        keys = self.keys
        
        # Normalize modifier keys
        modifier_map = {
            "Ctrl": {"vim": "C", "emacs": "C", "jetbrains": "Ctrl", "vscode": "Ctrl"},
            "Cmd": {"vim": "D", "emacs": "s", "jetbrains": "Meta", "vscode": "Cmd"},
            "Alt": {"vim": "M", "emacs": "M", "jetbrains": "Alt", "vscode": "Alt"},
            "Shift": {"vim": "S", "emacs": "S", "jetbrains": "Shift", "vscode": "Shift"},
            "Meta": {"vim": "D", "emacs": "s", "jetbrains": "Meta", "vscode": "Cmd"},
        }
        
        if target_editor in (EditorType.VIM, EditorType.NEOVIM):
            # Convert to Vim notation
            for mod, mappings in modifier_map.items():
                keys = keys.replace(mod + "+", "<" + mappings["vim"] + "-")
            # Wrap final key
            if not keys.startswith("<"):
                keys = "<" + keys + ">"
        
        elif target_editor == EditorType.EMACS:
            # Convert to Emacs notation
            parts = keys.split("+")
            emacs_keys = []
            for part in parts[:-1]:
                for mod, mappings in modifier_map.items():
                    if part == mod:
                        emacs_keys.append(mappings["emacs"])
            emacs_keys.append(parts[-1].lower())
            keys = "-".join(emacs_keys)
        
        return keys


@dataclass
class KeyBindingProfile:
    """
    A collection of keyboard shortcuts that can be synced across editors.
    
    Attributes:
        name: Profile name
        description: Profile description
        editor_type: The primary editor this profile was created for
        bindings: List of keybindings in this profile
        version: Profile version for compatibility checking
    """
    name: str
    description: str = ""
    editor_type: Optional[str] = None
    bindings: list[KeyBinding] = field(default_factory=list)
    version: str = "1.0"
    
    def add_binding(self, binding: KeyBinding) -> None:
        """Add a keybinding to the profile."""
        self.bindings.append(binding)
    
    def remove_binding(self, action: str) -> bool:
        """Remove a keybinding by action name."""
        for i, binding in enumerate(self.bindings):
            if binding.action == action:
                self.bindings.pop(i)
                return True
        return False
    
    def find_binding(self, action: str) -> Optional[KeyBinding]:
        """Find a keybinding by action name."""
        for binding in self.bindings:
            if binding.action == action:
                return binding
        return None
    
    def find_conflicts(self) -> list[tuple[KeyBinding, KeyBinding]]:
        """
        Find keybindings that have conflicting key combinations.
        
        Returns a list of tuples containing conflicting bindings.
        """
        conflicts = []
        key_map: dict[str, list[KeyBinding]] = {}
        
        for binding in self.bindings:
            key = binding.keys.lower()
            if key in key_map:
                for existing in key_map[key]:
                    conflicts.append((existing, binding))
                key_map[key].append(binding)
            else:
                key_map[key] = [binding]
        
        return conflicts
    
    def to_dict(self) -> dict:
        """Convert the profile to a dictionary."""
        return {
            "name": self.name,
            "description": self.description,
            "editor_type": self.editor_type,
            "version": self.version,
            "bindings": [b.to_dict() for b in self.bindings],
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "KeyBindingProfile":
        """Create a KeyBindingProfile from a dictionary."""
        return cls(
            name=data["name"],
            description=data.get("description", ""),
            editor_type=data.get("editor_type"),
            version=data.get("version", "1.0"),
            bindings=[KeyBinding.from_dict(b) for b in data.get("bindings", [])],
        )
    
    def save(self, path: Path, format: str = "json") -> None:
        """Save the profile to a file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        
        data = self.to_dict()
        
        if format == "yaml":
            with open(path, "w", encoding="utf-8") as f:
                yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
        else:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
    
    @classmethod
    def load(cls, path: Path) -> "KeyBindingProfile":
        """Load a profile from a file."""
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        
        if path.suffix in (".yaml", ".yml"):
            data = yaml.safe_load(content)
        else:
            data = json.loads(content)
        
        return cls.from_dict(data)
