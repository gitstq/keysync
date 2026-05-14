"""
KeySync CLI - Command-line interface for keyboard shortcut synchronization.

A powerful CLI tool that helps developers sync their keyboard shortcuts
across different editors and IDEs.
"""

from pathlib import Path
from typing import Optional
from enum import Enum

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

from keysync import __version__
from keysync.models import EditorType
from keysync.manager import KeySyncManager, SyncResult

app = typer.Typer(
    name="keysync",
    help="🔄 Cross-editor keyboard shortcut synchronization tool",
    add_completion=False,
)

console = Console()


class EditorEnum(str, Enum):
    """Available editor types for CLI."""
    vscode = "vscode"
    jetbrains = "jetbrains"
    vim = "vim"
    neovim = "neovim"
    emacs = "emacs"


def get_editor_type(editor: EditorEnum) -> EditorType:
    """Convert CLI enum to EditorType."""
    mapping = {
        EditorEnum.vscode: EditorType.VSCODE,
        EditorEnum.jetbrains: EditorType.JETBRAINS,
        EditorEnum.vim: EditorType.VIM,
        EditorEnum.neovim: EditorType.NEOVIM,
        EditorEnum.emacs: EditorType.EMACS,
    }
    return mapping[editor]


def version_callback(value: bool) -> None:
    """Show version and exit."""
    if value:
        console.print(f"[bold cyan]KeySync[/bold cyan] version {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        "-v",
        callback=version_callback,
        is_eager=True,
        help="Show version and exit",
    ),
) -> None:
    """
    🔄 KeySync - Cross-editor keyboard shortcut synchronization tool.
    
    Sync your keyboard shortcuts across VSCode, JetBrains, Vim, Emacs, and more!
    """
    pass


@app.command()
def status() -> None:
    """
    📊 Show current KeySync status and configuration.
    
    Displays information about saved profiles and current configuration.
    """
    manager = KeySyncManager()
    manager.show_status()


@app.command()
def import_from(
    editor: EditorEnum = typer.Argument(
        ...,
        help="Editor to import keybindings from",
    ),
    config_path: Optional[Path] = typer.Option(
        None,
        "--path",
        "-p",
        help="Custom path to editor config file",
    ),
    profile_name: Optional[str] = typer.Option(
        None,
        "--name",
        "-n",
        help="Name for the imported profile",
    ),
) -> None:
    """
    📥 Import keyboard shortcuts from an editor.
    
    Parses the editor's keybinding configuration and creates a KeySync profile.
    
    Examples:
        keysync import-from vscode
        keysync import-from jetbrains --path ~/my-keymap.xml
        keysync import-from vim --name "my-vim-keys"
    """
    manager = KeySyncManager()
    editor_type = get_editor_type(editor)
    
    try:
        with console.status(f"[bold green]Importing from {editor.value}..."):
            profile = manager.import_from_editor(editor_type, config_path)
        
        if profile_name:
            profile.name = profile_name
        
        # Save the profile
        manager.save_profile()
        
        console.print(Panel(
            f"[bold green]✓ Successfully imported![/bold green]\n\n"
            f"Profile: [cyan]{profile.name}[/cyan]\n"
            f"Bindings: [yellow]{len(profile.bindings)}[/yellow]",
            title="Import Complete",
            border_style="green",
        ))
        
        # Show preview
        if profile.bindings:
            table = Table(title="Sample Bindings (first 10)")
            table.add_column("Action", style="cyan")
            table.add_column("Keys", style="green")
            
            for binding in profile.bindings[:10]:
                table.add_row(binding.action, binding.keys)
            
            console.print(table)
            
            if len(profile.bindings) > 10:
                console.print(f"[dim]... and {len(profile.bindings) - 10} more bindings[/dim]")
        
    except FileNotFoundError as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        console.print(f"[dim]Try specifying the config path with --path[/dim]")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(1)


@app.command()
def export_to(
    editor: EditorEnum = typer.Argument(
        ...,
        help="Editor to export keybindings to",
    ),
    output_path: Optional[Path] = typer.Option(
        None,
        "--output",
        "-o",
        help="Custom output path for the exported config",
    ),
    profile: Optional[str] = typer.Option(
        None,
        "--profile",
        "-p",
        help="Profile to export (uses current profile if not specified)",
    ),
) -> None:
    """
    📤 Export keyboard shortcuts to an editor format.
    
    Converts the KeySync profile to the target editor's keybinding format.
    
    Examples:
        keysync export-to vscode
        keysync export-to jetbrains --output ~/my-keymap.xml
        keysync export-to vim --profile my-keys
    """
    manager = KeySyncManager()
    editor_type = get_editor_type(editor)
    
    try:
        # Load profile if specified
        if profile:
            manager.load_profile(profile)
        
        if not manager.profile:
            console.print("[bold red]Error:[/bold red] No profile loaded")
            console.print("[dim]Import a profile first or specify one with --profile[/dim]")
            raise typer.Exit(1)
        
        with console.status(f"[bold green]Exporting to {editor.value}..."):
            result_path = manager.export_to_editor(editor_type, output_path)
        
        console.print(Panel(
            f"[bold green]✓ Successfully exported![/bold green]\n\n"
            f"Output: [cyan]{result_path}[/cyan]\n"
            f"Bindings: [yellow]{len(manager.profile.bindings)}[/yellow]",
            title="Export Complete",
            border_style="green",
        ))
        
        console.print(f"\n[dim]💡 Tip: Copy the output file to your {editor.value} config directory[/dim]")
        
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(1)


@app.command()
def sync(
    source: EditorEnum = typer.Argument(
        ...,
        help="Source editor to sync from",
    ),
    target: EditorEnum = typer.Argument(
        ...,
        help="Target editor to sync to",
    ),
    source_path: Optional[Path] = typer.Option(
        None,
        "--from-path",
        "-f",
        help="Custom path to source config",
    ),
    target_path: Optional[Path] = typer.Option(
        None,
        "--to-path",
        "-t",
        help="Custom path for target config",
    ),
) -> None:
    """
    🔄 Sync keyboard shortcuts between two editors.
    
    Imports from the source editor and exports to the target editor in one step.
    
    Examples:
        keysync sync vscode jetbrains
        keysync sync vim vscode --from-path ~/.vimrc
        keysync sync emacs vim
    """
    manager = KeySyncManager()
    source_type = get_editor_type(source)
    target_type = get_editor_type(target)
    
    try:
        with console.status(f"[bold green]Syncing {source.value} → {target.value}..."):
            result = manager.sync(
                source_type,
                target_type,
                source_path,
                target_path,
            )
        
        if result.success:
            console.print(Panel(
                f"[bold green]✓ Sync Complete![/bold green]\n\n"
                f"Source: [cyan]{source.value}[/cyan]\n"
                f"Target: [cyan]{target.value}[/cyan]\n"
                f"Imported: [yellow]{result.imported_count}[/yellow] bindings\n"
                f"Exported: [yellow]{result.exported_count}[/yellow] bindings",
                title="Sync Result",
                border_style="green",
            ))
            
            if result.conflicts:
                console.print(f"\n[bold yellow]⚠ Conflicts detected:[/bold yellow]")
                for b1, b2 in result.conflicts[:5]:
                    console.print(f"  [yellow]{b1.keys}[/yellow]: {b1.action} ↔ {b2.action}")
                if len(result.conflicts) > 5:
                    console.print(f"  [dim]... and {len(result.conflicts) - 5} more[/dim]")
            
            if result.warnings:
                for warning in result.warnings:
                    console.print(f"[yellow]Warning:[/yellow] {warning}")
        else:
            console.print(f"[bold red]✗ Sync failed[/bold red]")
            for error in result.errors:
                console.print(f"[red]Error:[/red] {error}")
            raise typer.Exit(1)
        
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(1)


@app.command()
def list_profiles() -> None:
    """
    📋 List all saved KeySync profiles.
    
    Shows all profiles that have been created or imported.
    """
    manager = KeySyncManager()
    profiles = manager.list_profiles()
    
    if not profiles:
        console.print("[yellow]No profiles found.[/yellow]")
        console.print("[dim]Import a profile with: keysync import-from <editor>[/dim]")
        return
    
    table = Table(title="Saved Profiles")
    table.add_column("#", style="dim")
    table.add_column("Profile Name", style="cyan")
    
    for i, name in enumerate(profiles, 1):
        table.add_row(str(i), name)
    
    console.print(table)


@app.command()
def show(
    profile_name: Optional[str] = typer.Argument(
        None,
        help="Profile name to show (uses current profile if not specified)",
    ),
) -> None:
    """
    👁️ Show a profile's keyboard shortcuts.
    
    Displays all keybindings in the specified or current profile.
    
    Examples:
        keysync show
        keysync show my-vscode-keys
    """
    manager = KeySyncManager()
    
    try:
        if profile_name:
            manager.load_profile(profile_name)
        
        manager.show_profile()
        
    except FileNotFoundError:
        console.print(f"[bold red]Error:[/bold red] Profile '{profile_name}' not found")
        raise typer.Exit(1)


@app.command()
def create(
    name: str = typer.Argument(
        ...,
        help="Name for the new profile",
    ),
    description: Optional[str] = typer.Option(
        None,
        "--description",
        "-d",
        help="Profile description",
    ),
    editor: Optional[EditorEnum] = typer.Option(
        None,
        "--editor",
        "-e",
        help="Primary editor for this profile",
    ),
) -> None:
    """
    ✨ Create a new empty profile.
    
    Creates a new profile that you can manually add keybindings to.
    
    Examples:
        keysync create my-profile
        keysync create work-keys --description "Keys for work"
        keysync create vim-keys --editor vim
    """
    manager = KeySyncManager()
    
    profile = manager.create_profile(
        name=name,
        description=description or "",
        editor_type=editor.value if editor else None,
    )
    
    manager.save_profile()
    
    console.print(Panel(
        f"[bold green]✓ Profile created![/bold green]\n\n"
        f"Name: [cyan]{profile.name}[/cyan]\n"
        f"Description: [dim]{profile.description or 'None'}[/dim]\n"
        f"Editor: [yellow]{profile.editor_type or 'Universal'}[/yellow]",
        title="Profile Created",
        border_style="green",
    ))


@app.command()
def delete(
    profile_name: str = typer.Argument(
        ...,
        help="Name of the profile to delete",
    ),
    force: bool = typer.Option(
        False,
        "--force",
        "-f",
        help="Skip confirmation prompt",
    ),
) -> None:
    """
    🗑️ Delete a saved profile.
    
    Removes the profile from KeySync's storage.
    
    Examples:
        keysync delete old-profile
        keysync delete old-profile --force
    """
    manager = KeySyncManager()
    
    if not force:
        confirm = typer.confirm(
            f"Are you sure you want to delete profile '{profile_name}'?"
        )
        if not confirm:
            console.print("[yellow]Cancelled.[/yellow]")
            raise typer.Exit(0)
    
    if manager.delete_profile(profile_name):
        console.print(f"[green]✓ Profile '{profile_name}' deleted.[/green]")
    else:
        console.print(f"[bold red]Error:[/bold red] Profile '{profile_name}' not found")
        raise typer.Exit(1)


@app.command()
def conflicts(
    profile_name: Optional[str] = typer.Argument(
        None,
        help="Profile name to check (uses current profile if not specified)",
    ),
) -> None:
    """
    ⚠️ Check for keybinding conflicts in a profile.
    
    Identifies keybindings that use the same key combination.
    
    Examples:
        keysync conflicts
        keysync conflicts my-profile
    """
    manager = KeySyncManager()
    
    try:
        if profile_name:
            manager.load_profile(profile_name)
        
        if not manager.profile:
            console.print("[bold red]Error:[/bold red] No profile loaded")
            raise typer.Exit(1)
        
        conflicts_list = manager.profile.find_conflicts()
        
        if not conflicts_list:
            console.print("[green]✓ No conflicts found![/green]")
            return
        
        console.print(f"[bold yellow]⚠ Found {len(conflicts_list)} conflicts:[/bold yellow]\n")
        
        table = Table()
        table.add_column("Keys", style="yellow")
        table.add_column("Action 1", style="cyan")
        table.add_column("Action 2", style="magenta")
        
        for b1, b2 in conflicts_list:
            table.add_row(b1.keys, b1.action, b2.action)
        
        console.print(table)
        
        console.print(f"\n[dim]💡 Tip: Remove or rebind one of the conflicting shortcuts[/dim]")
        
    except FileNotFoundError:
        console.print(f"[bold red]Error:[/bold red] Profile '{profile_name}' not found")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
