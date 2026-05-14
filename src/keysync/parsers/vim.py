"""
Vim/Neovim keyboard shortcut parser.

Parses .vimrc and init.vim/init.lua files for keyboard mappings.
"""

import re
from pathlib import Path
from typing import Optional
import platform

from keysync.models import KeyBinding, EditorType
from keysync.parsers.base import BaseParser


class VimParser(BaseParser):
    """
    Parser for Vim/Neovim keybindings.
    
    Handles parsing:
    - .vimrc
    - init.vim (Neovim)
    - init.lua (Neovim, limited support)
    """
    
    # Regex patterns for parsing vim mappings
    MAP_PATTERN = re.compile(
        r'^(nore)?map\s+'
        r'(?:(<silent>)\s+)?'
        r'(?:(<buffer>)\s+)?'
        r'(?:(<nowait>)\s+)?'
        r'(?:(<special>)\s+)?'
        r'([^\s]+)\s+'  # LHS (key)
        r'(.+)$',       # RHS (command)
        re.IGNORECASE
    )
    
    LEADER_MAP_PATTERN = re.compile(
        r'^let\s+mapleader\s*=\s*[\'"](.+)[\'"]',
        re.IGNORECASE
    )
    
    # Specific mode map patterns
    MODE_MAP_PATTERNS = {
        "n": re.compile(r'^n(nore)?map\s+(\S+)\s+(.+)$', re.IGNORECASE),
        "i": re.compile(r'^i(nore)?map\s+(\S+)\s+(.+)$', re.IGNORECASE),
        "v": re.compile(r'^v(nore)?map\s+(\S+)\s+(.+)$', re.IGNORECASE),
        "x": re.compile(r'^x(nore)?map\s+(\S+)\s+(.+)$', re.IGNORECASE),
        "s": re.compile(r'^s(nore)?map\s+(\S+)\s+(.+)$', re.IGNORECASE),
        "c": re.compile(r'^c(nore)?map\s+(\S+)\s+(.+)$', re.IGNORECASE),
        "o": re.compile(r'^o(nore)?map\s+(\S+)\s+(.+)$', re.IGNORECASE),
        "t": re.compile(r'^t(nore)?map\s+(\S+)\s+(.+)$', re.IGNORECASE),
    }
    
    @property
    def editor_type(self) -> EditorType:
        """Return the editor type."""
        return EditorType.VIM
    
    @property
    def default_config_paths(self) -> list[Path]:
        """Return default vim config locations."""
        home = Path.home()
        
        paths = [
            # Vim
            home / ".vimrc",
            home / ".vim/vimrc",
            # Neovim
            home / ".config/nvim/init.vim",
            home / ".config/nvim/init.lua",
        ]
        
        return paths
    
    def parse(self, config_path: Optional[Path] = None) -> list[KeyBinding]:
        """
        Parse Vim/Neovim configuration file.
        
        Vim mapping format:
        nnoremap <leader>w :w<CR>
        inoremap jk <Esc>
        
        Args:
            config_path: Optional custom path to vim config
            
        Returns:
            List of KeyBinding objects
        """
        config_path = self.find_config(config_path)
        
        bindings = []
        leader = "\\"  # Default leader
        
        with open(config_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Find leader setting
        leader_match = self.LEADER_MAP_PATTERN.search(content)
        if leader_match:
            leader = leader_match.group(1)
        
        lines = content.split("\n")
        
        for line in lines:
            line = line.strip()
            
            # Skip comments and empty lines
            if not line or line.startswith('"') or line.startswith("#"):
                continue
            
            # Try to parse as a mapping
            binding = self._parse_line(line, leader)
            if binding:
                bindings.append(binding)
        
        return bindings
    
    def _parse_line(self, line: str, leader: str) -> Optional[KeyBinding]:
        """Parse a single vim config line."""
        # Check mode-specific mappings first
        for mode, pattern in self.MODE_MAP_PATTERNS.items():
            match = pattern.match(line)
            if match:
                noremap = match.group(1) is not None
                lhs = match.group(2)
                rhs = match.group(3)
                
                return KeyBinding(
                    action=self._extract_action(rhs),
                    keys=self.normalize_key(lhs.replace("<leader>", leader)),
                    context=f"mode:{mode}",
                    description=f"{mode}map: {rhs}",
                    source_editor="vim",
                )
        
        # Check generic map command
        match = self.MAP_PATTERN.match(line)
        if match:
            lhs = match.group(6)
            rhs = match.group(7)
            
            return KeyBinding(
                action=self._extract_action(rhs),
                keys=self.normalize_key(lhs.replace("<leader>", leader)),
                description=f"map: {rhs}",
                source_editor="vim",
            )
        
        return None
    
    def _extract_action(self, rhs: str) -> str:
        """Extract a meaningful action name from the RHS of a mapping."""
        # Remove leading colon for commands
        if rhs.startswith(":"):
            cmd = rhs[1:].split("<")[0].strip()  # Remove <CR> etc.
            return f"vim:{cmd}"
        
        # Handle special keys
        if rhs.startswith("<"):
            return f"vim:key:{rhs}"
        
        return f"vim:{rhs}"
    
    def normalize_key(self, key: str) -> str:
        """
        Normalize Vim key notation.
        
        Vim uses: <C-s>, <leader>, <CR>, etc.
        We convert to: Ctrl+S, Leader, Enter, etc.
        """
        # Handle special keys
        special_keys = {
            "<CR>": "Enter",
            "<ESC>": "Escape",
            "<TAB>": "Tab",
            "<SPACE>": "Space",
            "<BS>": "Backspace",
            "<DEL>": "Delete",
            "<UP>": "Up",
            "<DOWN>": "Down",
            "<LEFT>": "Left",
            "<RIGHT>": "Right",
            "<PAGEUP>": "PageUp",
            "<PAGEDOWN>": "PageDown",
            "<HOME>": "Home",
            "<END>": "End",
            "<INSERT>": "Insert",
            "<F1>": "F1", "<F2>": "F2", "<F3>": "F3", "<F4>": "F4",
            "<F5>": "F5", "<F6>": "F6", "<F7>": "F7", "<F8>": "F8",
            "<F9>": "F9", "<F10>": "F10", "<F11>": "F11", "<F12>": "F12",
            "<LEADER>": "Leader",
        }
        
        key_upper = key.upper()
        if key_upper in special_keys:
            return special_keys[key_upper]
        
        # Handle modifier combinations like <C-s>, <M-x>, <D-p>
        modifier_pattern = re.compile(r"<([CMD])-([^>]+)>", re.IGNORECASE)
        match = modifier_pattern.match(key)
        if match:
            mod = match.group(1).upper()
            key_part = match.group(2)
            
            mod_map = {
                "C": "Ctrl",
                "A": "Alt",
                "M": "Alt",
                "D": "Cmd",
            }
            
            return f"{mod_map.get(mod, mod)}+{key_part.upper()}"
        
        # Handle combined modifiers like <C-S-p>
        combined_pattern = re.compile(r"<([CMA])-([S])-([^>]+)>", re.IGNORECASE)
        match = combined_pattern.match(key)
        if match:
            mod1 = match.group(1).upper()
            mod2 = match.group(2).upper()
            key_part = match.group(3)
            
            mod_map = {"C": "Ctrl", "A": "Alt", "M": "Alt", "S": "Shift"}
            
            return f"{mod_map.get(mod1, mod1)}+Shift+{key_part.upper()}"
        
        # Plain key
        return key.upper() if len(key) == 1 else key
