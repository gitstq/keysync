"""Tests for KeySync models."""

import pytest
from pathlib import Path
import tempfile

from keysync.models import (
    KeyBinding,
    KeyBindingProfile,
    EditorType,
    KeyBindingAction,
)


class TestKeyBinding:
    """Tests for KeyBinding class."""
    
    def test_create_keybinding(self):
        """Test creating a basic keybinding."""
        binding = KeyBinding(
            action="save",
            keys="Ctrl+S",
        )
        
        assert binding.action == "save"
        assert binding.keys == "Ctrl+S"
        assert binding.context is None
        assert binding.description is None
    
    def test_keybinding_to_dict(self):
        """Test converting keybinding to dictionary."""
        binding = KeyBinding(
            action="save",
            keys="Ctrl+S",
            context="editor",
            description="Save file",
        )
        
        data = binding.to_dict()
        
        assert data["action"] == "save"
        assert data["keys"] == "Ctrl+S"
        assert data["context"] == "editor"
        assert data["description"] == "Save file"
    
    def test_keybinding_from_dict(self):
        """Test creating keybinding from dictionary."""
        data = {
            "action": "save",
            "keys": "Ctrl+S",
            "context": "editor",
        }
        
        binding = KeyBinding.from_dict(data)
        
        assert binding.action == "save"
        assert binding.keys == "Ctrl+S"
        assert binding.context == "editor"
    
    def test_normalize_keys_vim(self):
        """Test normalizing keys for Vim."""
        binding = KeyBinding(
            action="save",
            keys="Ctrl+S",
        )
        
        vim_keys = binding.normalize_keys(EditorType.VIM)
        # Vim format should contain C and S for Ctrl+Shift
        assert "C" in vim_keys or "Ctrl" in vim_keys


class TestKeyBindingProfile:
    """Tests for KeyBindingProfile class."""
    
    def test_create_profile(self):
        """Test creating a basic profile."""
        profile = KeyBindingProfile(
            name="test-profile",
            description="Test profile",
        )
        
        assert profile.name == "test-profile"
        assert profile.description == "Test profile"
        assert len(profile.bindings) == 0
    
    def test_add_binding(self):
        """Test adding a binding to profile."""
        profile = KeyBindingProfile(name="test")
        binding = KeyBinding(action="save", keys="Ctrl+S")
        
        profile.add_binding(binding)
        
        assert len(profile.bindings) == 1
        assert profile.bindings[0].action == "save"
    
    def test_remove_binding(self):
        """Test removing a binding from profile."""
        profile = KeyBindingProfile(name="test")
        profile.add_binding(KeyBinding(action="save", keys="Ctrl+S"))
        profile.add_binding(KeyBinding(action="open", keys="Ctrl+O"))
        
        result = profile.remove_binding("save")
        
        assert result is True
        assert len(profile.bindings) == 1
        assert profile.bindings[0].action == "open"
    
    def test_find_binding(self):
        """Test finding a binding in profile."""
        profile = KeyBindingProfile(name="test")
        profile.add_binding(KeyBinding(action="save", keys="Ctrl+S"))
        
        binding = profile.find_binding("save")
        
        assert binding is not None
        assert binding.keys == "Ctrl+S"
    
    def test_find_conflicts(self):
        """Test finding conflicting keybindings."""
        profile = KeyBindingProfile(name="test")
        profile.add_binding(KeyBinding(action="save", keys="Ctrl+S"))
        profile.add_binding(KeyBinding(action="save_all", keys="Ctrl+S"))  # Conflict!
        profile.add_binding(KeyBinding(action="open", keys="Ctrl+O"))
        
        conflicts = profile.find_conflicts()
        
        assert len(conflicts) == 1
        assert conflicts[0][0].action == "save"
        assert conflicts[0][1].action == "save_all"
    
    def test_save_and_load_json(self):
        """Test saving and loading profile as JSON."""
        profile = KeyBindingProfile(
            name="test-profile",
            description="Test description",
        )
        profile.add_binding(KeyBinding(action="save", keys="Ctrl+S"))
        
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "test.json"
            profile.save(path)
            
            loaded = KeyBindingProfile.load(path)
            
            assert loaded.name == "test-profile"
            assert loaded.description == "Test description"
            assert len(loaded.bindings) == 1
            assert loaded.bindings[0].action == "save"
    
    def test_save_and_load_yaml(self):
        """Test saving and loading profile as YAML."""
        profile = KeyBindingProfile(
            name="test-profile",
            description="Test description",
        )
        profile.add_binding(KeyBinding(action="save", keys="Ctrl+S"))
        
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "test.yaml"
            profile.save(path, format="yaml")
            
            loaded = KeyBindingProfile.load(path)
            
            assert loaded.name == "test-profile"
            assert len(loaded.bindings) == 1


class TestEditorType:
    """Tests for EditorType enum."""
    
    def test_editor_types(self):
        """Test that all expected editor types exist."""
        assert EditorType.VSCODE.value == "vscode"
        assert EditorType.JETBRAINS.value == "jetbrains"
        assert EditorType.VIM.value == "vim"
        assert EditorType.NEOVIM.value == "neovim"
        assert EditorType.EMACS.value == "emacs"
