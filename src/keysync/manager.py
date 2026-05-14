"""
KeySync Manager - Core synchronization logic.

This module provides the main manager class for coordinating
keyboard shortcut synchronization across different editors.
"""

from pathlib import Path
from typing import Optional
from dataclasses import dataclass, field

from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from keysync.models import (
    KeyBinding,
    KeyBindingProfile,
    EditorType,
)
from keysync.parsers import (
    VSCodeParser,
    JetBrainsParser,
    VimParser,
    EmacsParser,
)
from keysync.exporters import (
    VSCodeExporter,
    JetBrainsExporter,
    VimExporter,
    EmacsExporter,
)

console = Console()


@dataclass
class SyncResult:
    """Result of a sync operation."""
    success: bool
    imported_count: int = 0
    exported_count: int = 0
    conflicts: list[tuple[KeyBinding, KeyBinding]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class KeySyncManager:
    """
    Main manager class for KeySync.
    
    Handles importing, exporting, and synchronizing keyboard shortcuts
    across different editors and IDEs.
    """
    
    # Mapping of editor types to their parsers and exporters
    PARSERS = {
        EditorType.VSCODE: VSCodeParser,
        EditorType.JETBRAINS: JetBrainsParser,
        EditorType.VIM: VimParser,
        EditorType.NEOVIM: VimParser,
        EditorType.EMACS: EmacsParser,
    }
    
    EXPORTERS = {
        EditorType.VSCODE: VSCodeExporter,
        EditorType.JETBRAINS: JetBrainsExporter,
        EditorType.VIM: VimExporter,
        EditorType.NEOVIM: VimExporter,
        EditorType.EMACS: EmacsExporter,
    }
    
    # Action mappings between editors
    # Maps canonical action names to editor-specific command names
    ACTION_MAPPINGS = {
        EditorType.VSCODE: {
            "save": "workbench.action.files.save",
            "save_all": "workbench.action.files.saveAll",
            "open_file": "workbench.action.files.openFile",
            "new_file": "workbench.action.files.newUntitledFile",
            "close_file": "workbench.action.closeActiveEditor",
            "undo": "undo",
            "redo": "redo",
            "cut": "editor.action.clipboardCutAction",
            "copy": "editor.action.clipboardCopyAction",
            "paste": "editor.action.clipboardPasteAction",
            "select_all": "editor.action.selectAll",
            "find": "actions.find",
            "find_replace": "editor.action.startFindReplaceAction",
            "goto_line": "workbench.action.gotoLine",
            "goto_file": "workbench.action.quickOpen",
            "toggle_comment": "editor.action.commentLine",
            "format_code": "editor.action.formatDocument",
            "delete_line": "editor.action.deleteLines",
            "duplicate_line": "editor.action.copyLinesDownAction",
            "move_line_up": "editor.action.moveLinesUpAction",
            "move_line_down": "editor.action.moveLinesDownAction",
            "toggle_terminal": "workbench.action.terminal.toggleTerminal",
            "toggle_sidebar": "workbench.action.toggleSidebarVisibility",
            "next_tab": "workbench.action.nextEditor",
            "prev_tab": "workbench.action.previousEditor",
            "close_tab": "workbench.action.closeActiveEditor",
            "command_palette": "workbench.action.showCommands",
            "quick_open": "workbench.action.quickOpen",
        },
        EditorType.JETBRAINS: {
            "save": "SaveDocument",
            "save_all": "SaveAll",
            "open_file": "OpenFile",
            "new_file": "NewFile",
            "close_file": "CloseContent",
            "undo": "Undo",
            "redo": "Redo",
            "cut": "EditorCut",
            "copy": "EditorCopy",
            "paste": "EditorPaste",
            "select_all": "SelectAll",
            "find": "Find",
            "find_replace": "Replace",
            "goto_line": "GotoLine",
            "goto_file": "GotoFile",
            "toggle_comment": "CommentByLineComment",
            "format_code": "ReformatCode",
            "delete_line": "EditorDeleteLine",
            "duplicate_line": "DuplicateLine",
            "move_line_up": "MoveLineUp",
            "move_line_down": "MoveLineDown",
            "toggle_terminal": "ActivateTerminalToolWindow",
            "next_tab": "NextTab",
            "prev_tab": "PreviousTab",
            "close_tab": "CloseContent",
            "command_palette": "GotoAction",
            "quick_open": "GotoFile",
            "search_everywhere": "SearchEverywhere",
        },
        EditorType.VIM: {
            "save": ":w",
            "save_all": ":wa",
            "open_file": ":e",
            "new_file": ":enew",
            "close_file": ":q",
            "undo": "u",
            "redo": "<C-r>",
            "find": "/",
            "find_replace": ":s/",
            "goto_line": ":",
            "next_tab": "gt",
            "prev_tab": "gT",
            "close_tab": ":q",
        },
        EditorType.EMACS: {
            "save": "save-buffer",
            "save_all": "save-some-buffers",
            "open_file": "find-file",
            "new_file": "find-file",
            "close_file": "kill-buffer",
            "undo": "undo",
            "find": "isearch-forward",
            "find_replace": "query-replace",
            "goto_line": "goto-line",
        },
    }
    
    def __init__(self, config_dir: Optional[Path] = None):
        """
        Initialize the KeySync manager.
        
        Args:
            config_dir: Optional custom configuration directory.
                       If not provided, uses the default platform-specific location.
        """
        if config_dir:
            self.config_dir = config_dir
        else:
            import platformdirs
            self.config_dir = Path(platformdirs.user_config_dir("keysync"))
        
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.profiles_dir = self.config_dir / "profiles"
        self.profiles_dir.mkdir(parents=True, exist_ok=True)
        
        # Current active profile
        self._profile: Optional[KeyBindingProfile] = None
    
    @property
    def profile(self) -> Optional[KeyBindingProfile]:
        """Get the current profile."""
        return self._profile
    
    @profile.setter
    def profile(self, value: KeyBindingProfile) -> None:
        """Set the current profile."""
        self._profile = value
    
    def create_profile(
        self,
        name: str,
        description: str = "",
        editor_type: Optional[str] = None,
    ) -> KeyBindingProfile:
        """
        Create a new empty profile.
        
        Args:
            name: Profile name
            description: Profile description
            editor_type: Primary editor type for this profile
            
        Returns:
            The created profile
        """
        profile = KeyBindingProfile(
            name=name,
            description=description,
            editor_type=editor_type,
        )
        self._profile = profile
        return profile
    
    def load_profile(self, name: str) -> KeyBindingProfile:
        """
        Load a profile by name.
        
        Args:
            name: Profile name to load
            
        Returns:
            The loaded profile
            
        Raises:
            FileNotFoundError: If the profile doesn't exist
        """
        profile_path = self.profiles_dir / f"{name}.json"
        if not profile_path.exists():
            profile_path = self.profiles_dir / f"{name}.yaml"
        
        if not profile_path.exists():
            raise FileNotFoundError(f"Profile '{name}' not found")
        
        self._profile = KeyBindingProfile.load(profile_path)
        return self._profile
    
    def save_profile(self, name: Optional[str] = None, format: str = "json") -> Path:
        """
        Save the current profile.
        
        Args:
            name: Optional new name for the profile
            format: Output format ('json' or 'yaml')
            
        Returns:
            Path to the saved profile file
        """
        if not self._profile:
            raise ValueError("No profile to save")
        
        profile_name = name or self._profile.name
        self._profile.name = profile_name
        
        ext = ".yaml" if format == "yaml" else ".json"
        profile_path = self.profiles_dir / f"{profile_name}{ext}"
        
        self._profile.save(profile_path, format)
        return profile_path
    
    def list_profiles(self) -> list[str]:
        """
        List all saved profiles.
        
        Returns:
            List of profile names
        """
        profiles = []
        for path in self.profiles_dir.iterdir():
            if path.suffix in (".json", ".yaml", ".yml"):
                profiles.append(path.stem)
        return sorted(profiles)
    
    def delete_profile(self, name: str) -> bool:
        """
        Delete a profile by name.
        
        Args:
            name: Profile name to delete
            
        Returns:
            True if the profile was deleted, False if it didn't exist
        """
        for ext in (".json", ".yaml", ".yml"):
            profile_path = self.profiles_dir / f"{name}{ext}"
            if profile_path.exists():
                profile_path.unlink()
                return True
        return False
    
    def import_from_editor(
        self,
        editor_type: EditorType,
        config_path: Optional[Path] = None,
    ) -> KeyBindingProfile:
        """
        Import keyboard shortcuts from an editor.
        
        Args:
            editor_type: Type of editor to import from
            config_path: Optional custom path to the editor's config
            
        Returns:
            A new profile with the imported shortcuts
        """
        parser_class = self.PARSERS.get(editor_type)
        if not parser_class:
            raise ValueError(f"Unsupported editor type: {editor_type}")
        
        parser = parser_class()
        bindings = parser.parse(config_path)
        
        profile = KeyBindingProfile(
            name=f"{editor_type.value}_imported",
            description=f"Imported from {editor_type.value}",
            editor_type=editor_type.value,
            bindings=bindings,
        )
        
        self._profile = profile
        return profile
    
    def export_to_editor(
        self,
        editor_type: EditorType,
        output_path: Optional[Path] = None,
        profile: Optional[KeyBindingProfile] = None,
    ) -> Path:
        """
        Export keyboard shortcuts to an editor format.
        
        Args:
            editor_type: Type of editor to export to
            output_path: Optional custom output path
            profile: Profile to export (uses current profile if not specified)
            
        Returns:
            Path to the exported config file
        """
        profile = profile or self._profile
        if not profile:
            raise ValueError("No profile to export")
        
        exporter_class = self.EXPORTERS.get(editor_type)
        if not exporter_class:
            raise ValueError(f"Unsupported editor type: {editor_type}")
        
        exporter = exporter_class()
        return exporter.export(profile, output_path)
    
    def sync(
        self,
        source_editor: EditorType,
        target_editor: EditorType,
        source_path: Optional[Path] = None,
        target_path: Optional[Path] = None,
    ) -> SyncResult:
        """
        Synchronize shortcuts from one editor to another.
        
        Args:
            source_editor: Editor to import from
            target_editor: Editor to export to
            source_path: Optional custom source config path
            target_path: Optional custom target config path
            
        Returns:
            SyncResult with details of the operation
        """
        result = SyncResult(success=True)
        
        try:
            # Import from source
            profile = self.import_from_editor(source_editor, source_path)
            result.imported_count = len(profile.bindings)
            
            # Check for conflicts
            result.conflicts = profile.find_conflicts()
            
            # Export to target
            self.export_to_editor(target_editor, target_path, profile)
            result.exported_count = len(profile.bindings)
            
            # Add warnings for conflicts
            if result.conflicts:
                result.warnings.append(
                    f"Found {len(result.conflicts)} keybinding conflicts"
                )
            
        except Exception as e:
            result.success = False
            result.errors.append(str(e))
        
        return result
    
    def show_profile(self, profile: Optional[KeyBindingProfile] = None) -> None:
        """
        Display a profile in a formatted table.
        
        Args:
            profile: Profile to display (uses current profile if not specified)
        """
        profile = profile or self._profile
        if not profile:
            console.print("[yellow]No profile loaded[/yellow]")
            return
        
        # Show profile info
        console.print(Panel(
            f"[bold]{profile.name}[/bold]\n"
            f"{profile.description}\n"
            f"Editor: {profile.editor_type or 'Universal'}\n"
            f"Bindings: {len(profile.bindings)}",
            title="KeySync Profile",
            border_style="blue",
        ))
        
        # Create bindings table
        table = Table(title="Keyboard Shortcuts")
        table.add_column("Action", style="cyan")
        table.add_column("Keys", style="green")
        table.add_column("Context", style="yellow")
        table.add_column("Description", style="dim")
        
        for binding in sorted(profile.bindings, key=lambda b: b.action):
            table.add_row(
                binding.action,
                binding.keys,
                binding.context or "-",
                binding.description or "-",
            )
        
        console.print(table)
        
        # Show conflicts if any
        conflicts = profile.find_conflicts()
        if conflicts:
            console.print("\n[bold red]⚠ Conflicts Detected:[/bold red]")
            for b1, b2 in conflicts:
                console.print(f"  [yellow]{b1.keys}[/yellow]: {b1.action} ↔ {b2.action}")
    
    def show_status(self) -> None:
        """Show the current status of KeySync."""
        table = Table(title="KeySync Status")
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="green")
        
        table.add_row("Config Directory", str(self.config_dir))
        table.add_row("Profiles Directory", str(self.profiles_dir))
        table.add_row("Saved Profiles", str(len(self.list_profiles())))
        
        if self._profile:
            table.add_row("Current Profile", self._profile.name)
            table.add_row("Bindings Count", str(len(self._profile.bindings)))
        else:
            table.add_row("Current Profile", "[dim]None[/dim]")
        
        console.print(table)
