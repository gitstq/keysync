<div align="center">

# 🔄 KeySync

**Cross-Editor Keyboard Shortcut Synchronization Tool**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

**Sync your keyboard shortcuts across VSCode, JetBrains, Vim, Emacs, and more!**

[English](#-english) | [简体中文](#-简体中文) | [繁體中文](#-繁體中文)

</div>

---

<a name="-english"></a>
## 🇺🇸 English

### 🎉 Introduction

**KeySync** is a powerful CLI tool that helps developers synchronize their keyboard shortcuts across different editors and IDEs. No more reconfiguring the same shortcuts when switching between VSCode, JetBrains IDEs, Vim, Emacs, and other editors!

**Key Features:**
- 🔄 **One-Click Sync** - Import from one editor, export to another
- 📥 **Multi-Editor Support** - VSCode, JetBrains, Vim/Neovim, Emacs
- 🔍 **Conflict Detection** - Find and resolve keybinding conflicts
- 💾 **Profile Management** - Save and manage multiple keybinding profiles
- 🎯 **Smart Mapping** - Intelligent conversion between editor formats

### ✨ Core Features

| Feature | Description |
|---------|-------------|
| **Import** | Parse keybindings from VSCode, JetBrains, Vim, Emacs |
| **Export** | Convert to any supported editor format |
| **Sync** | One-command sync between editors |
| **Profiles** | Save and manage multiple configurations |
| **Conflicts** | Detect and highlight conflicting shortcuts |

### 🚀 Quick Start

#### Requirements
- Python 3.10 or higher
- pip package manager

#### Installation

```bash
# Install from PyPI (recommended)
pip install keysync

# Or install from source
git clone https://github.com/gitstq/keysync.git
cd keysync
pip install -e .
```

#### Basic Usage

```bash
# Show status
keysync status

# Import from VSCode
keysync import-from vscode

# Import from Vim
keysync import-from vim --path ~/.vimrc

# Export to JetBrains
keysync export-to jetbrains

# Sync between editors
keysync sync vscode jetbrains

# List saved profiles
keysync list-profiles

# Check for conflicts
keysync conflicts my-profile
```

### 📖 Detailed Usage Guide

#### Importing Keybindings

```bash
# Import from VSCode (auto-detect config location)
keysync import-from vscode

# Import from custom path
keysync import-from jetbrains --path ~/my-keymap.xml

# Import with custom profile name
keysync import-from vim --name "my-vim-keys"
```

#### Exporting Keybindings

```bash
# Export current profile to VSCode format
keysync export-to vscode

# Export to custom location
keysync export-to vim --output ~/.config/nvim/keysync.vim

# Export specific profile
keysync export-to emacs --profile my-keys
```

#### Profile Management

```bash
# Create new empty profile
keysync create my-profile --description "My custom keys"

# Show profile details
keysync show my-profile

# Delete a profile
keysync delete old-profile

# List all profiles
keysync list-profiles
```

### 💡 Design Philosophy

KeySync was built to solve a common pain point: **developers who use multiple editors spend too much time reconfiguring keyboard shortcuts**. 

The tool uses a unified intermediate format that can be converted to any supported editor's native format, making it easy to maintain consistent muscle memory across different development environments.

### 📦 Supported Editors

| Editor | Import | Export | Notes |
|--------|--------|--------|-------|
| VSCode | ✅ | ✅ | keybindings.json |
| VSCodium | ✅ | ✅ | Same format as VSCode |
| Cursor | ✅ | ✅ | Same format as VSCode |
| JetBrains IDEs | ✅ | ✅ | keymap XML format |
| Vim | ✅ | ✅ | .vimrc format |
| Neovim | ✅ | ✅ | init.vim format |
| Emacs | ✅ | ✅ | init.el format |

### 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<a name="-简体中文"></a>
## 🇨🇳 简体中文

### 🎉 项目介绍

**KeySync** 是一款强大的命令行工具，帮助开发者在不同编辑器和 IDE 之间同步键盘快捷键。再也不用在 VSCode、JetBrains IDE、Vim、Emacs 等编辑器之间重复配置快捷键了！

**核心亮点：**
- 🔄 **一键同步** - 从一个编辑器导入，导出到另一个编辑器
- 📥 **多编辑器支持** - 支持 VSCode、JetBrains、Vim/Neovim、Emacs
- 🔍 **冲突检测** - 发现并解决快捷键冲突
- 💾 **配置管理** - 保存和管理多个快捷键配置
- 🎯 **智能映射** - 编辑器格式之间的智能转换

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| **导入** | 解析 VSCode、JetBrains、Vim、Emacs 的快捷键配置 |
| **导出** | 转换为任意支持的编辑器格式 |
| **同步** | 一条命令在编辑器之间同步 |
| **配置文件** | 保存和管理多个配置 |
| **冲突检测** | 检测并高亮冲突的快捷键 |

### 🚀 快速开始

#### 环境要求
- Python 3.10 或更高版本
- pip 包管理器

#### 安装

```bash
# 从 PyPI 安装（推荐）
pip install keysync

# 或从源码安装
git clone https://github.com/gitstq/keysync.git
cd keysync
pip install -e .
```

#### 基本使用

```bash
# 查看状态
keysync status

# 从 VSCode 导入
keysync import-from vscode

# 从 Vim 导入
keysync import-from vim --path ~/.vimrc

# 导出到 JetBrains
keysync export-to jetbrains

# 在编辑器之间同步
keysync sync vscode jetbrains

# 列出已保存的配置
keysync list-profiles

# 检查冲突
keysync conflicts my-profile
```

### 📖 详细使用指南

#### 导入快捷键

```bash
# 从 VSCode 导入（自动检测配置位置）
keysync import-from vscode

# 从自定义路径导入
keysync import-from jetbrains --path ~/my-keymap.xml

# 使用自定义配置名称导入
keysync import-from vim --name "my-vim-keys"
```

#### 导出快捷键

```bash
# 将当前配置导出为 VSCode 格式
keysync export-to vscode

# 导出到自定义位置
keysync export-to vim --output ~/.config/nvim/keysync.vim

# 导出指定配置
keysync export-to emacs --profile my-keys
```

#### 配置管理

```bash
# 创建新的空配置
keysync create my-profile --description "我的自定义快捷键"

# 显示配置详情
keysync show my-profile

# 删除配置
keysync delete old-profile

# 列出所有配置
keysync list-profiles
```

### 💡 设计思路

KeySync 旨在解决一个常见痛点：**使用多个编辑器的开发者花费太多时间重新配置键盘快捷键**。

该工具使用统一的中间格式，可以转换为任何支持编辑器的原生格式，使得在不同开发环境之间保持一致的肌肉记忆变得简单。

### 📦 支持的编辑器

| 编辑器 | 导入 | 导出 | 备注 |
|--------|------|------|------|
| VSCode | ✅ | ✅ | keybindings.json |
| VSCodium | ✅ | ✅ | 与 VSCode 格式相同 |
| Cursor | ✅ | ✅ | 与 VSCode 格式相同 |
| JetBrains IDE | ✅ | ✅ | keymap XML 格式 |
| Vim | ✅ | ✅ | .vimrc 格式 |
| Neovim | ✅ | ✅ | init.vim 格式 |
| Emacs | ✅ | ✅ | init.el 格式 |

### 🤝 贡献指南

欢迎贡献代码！请随时提交 Pull Request。

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开 Pull Request

### 📄 开源协议

本项目采用 MIT 协议开源 - 详见 [LICENSE](LICENSE) 文件。

---

<a name="-繁體中文"></a>
## 🇹🇼 繁體中文

### 🎉 專案介紹

**KeySync** 是一款強大的命令列工具，幫助開發者在不同編輯器和 IDE 之間同步鍵盤快速鍵。再也不用在 VSCode、JetBrains IDE、Vim、Emacs 等編輯器之間重複設定快速鍵了！

**核心亮點：**
- 🔄 **一鍵同步** - 從一個編輯器匯入，匯出到另一個編輯器
- 📥 **多編輯器支援** - 支援 VSCode、JetBrains、Vim/Neovim、Emacs
- 🔍 **衝突檢測** - 發現並解決快速鍵衝突
- 💾 **設定管理** - 儲存和管理多個快速鍵設定
- 🎯 **智慧映射** - 編輯器格式之間的智慧轉換

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| **匯入** | 解析 VSCode、JetBrains、Vim、Emacs 的快速鍵設定 |
| **匯出** | 轉換為任意支援的編輯器格式 |
| **同步** | 一條命令在編輯器之間同步 |
| **設定檔** | 儲存和管理多個設定 |
| **衝突檢測** | 檢測並高亮衝突的快速鍵 |

### 🚀 快速開始

#### 環境要求
- Python 3.10 或更高版本
- pip 套件管理器

#### 安裝

```bash
# 從 PyPI 安裝（推薦）
pip install keysync

# 或從原始碼安裝
git clone https://github.com/gitstq/keysync.git
cd keysync
pip install -e .
```

#### 基本使用

```bash
# 查看狀態
keysync status

# 從 VSCode 匯入
keysync import-from vscode

# 從 Vim 匯入
keysync import-from vim --path ~/.vimrc

# 匯出到 JetBrains
keysync export-to jetbrains

# 在編輯器之間同步
keysync sync vscode jetbrains

# 列出已儲存的設定
keysync list-profiles

# 檢查衝突
keysync conflicts my-profile
```

### 📖 詳細使用指南

#### 匯入快速鍵

```bash
# 從 VSCode 匯入（自動檢測設定位置）
keysync import-from vscode

# 從自訂路徑匯入
keysync import-from jetbrains --path ~/my-keymap.xml

# 使用自訂設定名稱匯入
keysync import-from vim --name "my-vim-keys"
```

#### 匯出快速鍵

```bash
# 將當前設定匯出為 VSCode 格式
keysync export-to vscode

# 匯出到自訂位置
keysync export-to vim --output ~/.config/nvim/keysync.vim

# 匯出指定設定
keysync export-to emacs --profile my-keys
```

#### 設定管理

```bash
# 建立新的空設定
keysync create my-profile --description "我的自訂快速鍵"

# 顯示設定詳情
keysync show my-profile

# 刪除設定
keysync delete old-profile

# 列出所有設定
keysync list-profiles
```

### 💡 設計思路

KeySync 旨在解決一個常見痛點：**使用多個編輯器的開發者花費太多時間重新設定鍵盤快速鍵**。

該工具使用統一的中間格式，可以轉換為任何支援編輯器的原生格式，使得在不同開發環境之間保持一致的肌肉記憶變得簡單。

### 📦 支援的編輯器

| 編輯器 | 匯入 | 匯出 | 備註 |
|--------|------|------|------|
| VSCode | ✅ | ✅ | keybindings.json |
| VSCodium | ✅ | ✅ | 與 VSCode 格式相同 |
| Cursor | ✅ | ✅ | 與 VSCode 格式相同 |
| JetBrains IDE | ✅ | ✅ | keymap XML 格式 |
| Vim | ✅ | ✅ | .vimrc 格式 |
| Neovim | ✅ | ✅ | init.vim 格式 |
| Emacs | ✅ | ✅ | init.el 格式 |

### 🤝 貢獻指南

歡迎貢獻程式碼！請隨時提交 Pull Request。

1. Fork 本儲存庫
2. 建立特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交變更 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 開啟 Pull Request

### 📄 開源授權

本專案採用 MIT 授權條款開源 - 詳見 [LICENSE](LICENSE) 檔案。

---

<div align="center">

**Made with ❤️ by SOLO Agent**

</div>
