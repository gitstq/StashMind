<p align="center">
  <img src="assets/logo.png" alt="StashMind Logo" width="200">
</p>

<h1 align="center">🗂️ StashMind</h1>

<p align="center">
  <strong>Lightweight Git Stash Intelligent Management Engine</strong><br>
  <em>轻量级 Git Stash 智能管理引擎</em>
</p>

<p align="center">
  <a href="#-english">English</a> • 
  <a href="#-简体中文">简体中文</a> • 
  <a href="#-繁體中文">繁體中文</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.8+-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/platform-linux%20%7C%20macos%20%7C%20windows-lightgrey.svg" alt="Platform">
  <img src="https://img.shields.io/badge/dependencies-zero-orange.svg" alt="Dependencies">
</p>

---

## 🇬🇧 English

### 🎉 Introduction

**StashMind** is a powerful, lightweight CLI tool designed to revolutionize how you manage Git stashes. Built with pure Python and zero external dependencies, it provides an intuitive TUI dashboard, smart search capabilities, tag management, and comprehensive stash analytics.

**Why StashMind?**
- 😫 **Frustrated with `git stash list`?** - Hard to read, no search, no organization
- 🔍 **Can't find that stash you made last week?** - Smart search to the rescue
- 📦 **Too many stashes to manage?** - Tags and filters keep you organized
- 📊 **Need insights on your stash habits?** - Statistics and analytics built-in

**Inspired by:** The need for better stash management in daily development workflows. Native Git stash commands are powerful but lack user-friendly interfaces for visualization and organization.

### ✨ Core Features

| Feature | Description |
|---------|-------------|
| 📋 **TUI Dashboard** | Beautiful terminal interface with real-time updates |
| 🔍 **Smart Search** | Fuzzy search across messages, branches, and tags |
| 🏷️ **Tag Management** | Organize stashes with custom tags and colors |
| 📊 **Diff Preview** | View changes with detailed statistics (+/- lines) |
| 🌿 **Branch Tracking** | See which branch each stash belongs to |
| 💾 **Export/Import** | Backup stashes to JSON format |
| 📈 **Statistics** | Comprehensive analytics and insights |
| 🔄 **Multi-Repo** | Manage stashes across multiple repositories |
| ⌨️ **Rich CLI** | Full-featured command-line interface |
| 📦 **Zero Dependencies** | Pure Python, no external packages needed |

### 🚀 Quick Start

#### Requirements
- Python 3.8 or higher
- Git installed and configured

#### Installation

```bash
# Install from PyPI (recommended)
pip install stashmind

# Or install from source
git clone https://github.com/gitstq/StashMind.git
cd StashMind
pip install -e .
```

#### Basic Usage

```bash
# Launch interactive TUI dashboard
stashmind

# List all stashes
stashmind list

# Show stash details
stashmind show 0

# Create new stash
stashmind create "Work in progress on feature X"

# Apply stash
stashmind apply 0

# Pop stash (apply and drop)
stashmind pop 0

# Drop stash
stashmind drop 0

# Search stashes
stashmind search "feature"

# Add tag to stash
stashmind tag 0 urgent

# Show statistics
stashmind stats

# Export stashes
stashmind export -o backup.json
```

### 📖 Detailed Usage Guide

#### Interactive TUI Dashboard

Launch the interactive dashboard for a visual overview:

```bash
stashmind
```

The TUI provides:
- Real-time stash list with age and statistics
- Keyboard navigation and commands
- Quick actions (apply, drop, tag)
- Repository information panel

#### Search & Filter

```bash
# Basic search
stashmind search "bugfix"

# Filter by branch
stashmind list --branch main

# Filter by tag
stashmind list --tag urgent

# Filter by age (within N days)
stashmind list --days 7
```

#### Tag Management

```bash
# Add tag to stash
stashmind tag 0 urgent

# Remove tag
stashmind untag 0 urgent

# Create tag definition
stashmind tags --create urgent --color red --desc "Urgent items"

# List all tags
stashmind tags
```

#### Statistics & Analytics

```bash
# Show comprehensive statistics
stashmind stats

# Output as JSON
stashmind stats --json
```

Output includes:
- Total stash count
- Files changed, insertions, deletions
- Breakdown by branch
- Breakdown by tag
- Oldest and newest stash dates

#### Export & Backup

```bash
# Export all stashes
stashmind export -o backup.json

# Export specific stashes
stashmind export -i 0 -i 1 -o selected.json

# Export to stdout
stashmind export
```

### 💡 Design Philosophy

**Why Zero Dependencies?**
- Maximum portability - works anywhere Python runs
- No version conflicts or dependency hell
- Faster installation and smaller footprint
- Easier to audit and trust

**Architecture:**
- **Core Module** (`core.py`) - Git operations and data management
- **Models** (`models.py`) - Data structures and serialization
- **TUI** (`tui.py`) - Terminal user interface
- **CLI** (`cli.py`) - Command-line interface

**Future Plans:**
- Web dashboard interface
- Stash templates for common patterns
- Auto-cleanup for old stashes
- Cross-machine synchronization

### 📦 Build & Deployment

```bash
# Build package
python -m build

# Run tests
pytest tests/

# Type checking
mypy stashmind/

# Code formatting
black stashmind/
isort stashmind/
```

### 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'feat: add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

**Commit Convention:** We follow [Conventional Commits](https://www.conventionalcommits.org/)

### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🇨🇳 简体中文

### 🎉 项目介绍

**StashMind** 是一款强大、轻量级的命令行工具，旨在彻底改变您管理 Git Stash 的方式。采用纯 Python 开发，零外部依赖，提供直观的 TUI 仪表板、智能搜索、标签管理和全面的 Stash 分析功能。

**为什么选择 StashMind？**
- 😫 **厌倦了 `git stash list`？** - 难以阅读，无法搜索，无法组织
- 🔍 **找不到上周创建的 Stash？** - 智能搜索来帮忙
- 📦 **Stash 太多难以管理？** - 标签和过滤器让您井井有条
- 📊 **需要了解您的 Stash 习惯？** - 内置统计和分析功能

**灵感来源：** 日常开发工作中对更好 Stash 管理的需求。原生 Git Stash 命令功能强大，但缺乏用户友好的可视化和组织界面。

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📋 **TUI 仪表板** | 美观的终端界面，实时更新 |
| 🔍 **智能搜索** | 在消息、分支和标签中模糊搜索 |
| 🏷️ **标签管理** | 使用自定义标签和颜色组织 Stash |
| 📊 **差异预览** | 查看变更详情和统计数据（+/- 行数） |
| 🌿 **分支追踪** | 显示每个 Stash 所属的分支 |
| 💾 **导出/导入** | 将 Stash 备份为 JSON 格式 |
| 📈 **统计分析** | 全面的数据分析和洞察 |
| 🔄 **多仓库支持** | 跨多个仓库管理 Stash |
| ⌨️ **丰富 CLI** | 功能完整的命令行界面 |
| 📦 **零依赖** | 纯 Python，无需外部包 |

### 🚀 快速开始

#### 环境要求
- Python 3.8 或更高版本
- 已安装并配置 Git

#### 安装方式

```bash
# 从 PyPI 安装（推荐）
pip install stashmind

# 或从源码安装
git clone https://github.com/gitstq/StashMind.git
cd StashMind
pip install -e .
```

#### 基本用法

```bash
# 启动交互式 TUI 仪表板
stashmind

# 列出所有 Stash
stashmind list

# 显示 Stash 详情
stashmind show 0

# 创建新 Stash
stashmind create "功能 X 开发中"

# 应用 Stash
stashmind apply 0

# 弹出 Stash（应用并删除）
stashmind pop 0

# 删除 Stash
stashmind drop 0

# 搜索 Stash
stashmind search "功能"

# 为 Stash 添加标签
stashmind tag 0 紧急

# 显示统计信息
stashmind stats

# 导出 Stash
stashmind export -o backup.json
```

### 📖 详细使用指南

#### 交互式 TUI 仪表板

启动交互式仪表板获得可视化概览：

```bash
stashmind
```

TUI 提供：
- 实时 Stash 列表，显示时间和统计
- 键盘导航和命令
- 快速操作（应用、删除、标签）
- 仓库信息面板

#### 搜索与过滤

```bash
# 基本搜索
stashmind search "修复"

# 按分支过滤
stashmind list --branch main

# 按标签过滤
stashmind list --tag 紧急

# 按时间过滤（最近 N 天）
stashmind list --days 7
```

#### 标签管理

```bash
# 为 Stash 添加标签
stashmind tag 0 紧急

# 移除标签
stashmind untag 0 紧急

# 创建标签定义
stashmind tags --create 紧急 --color red --desc "紧急事项"

# 列出所有标签
stashmind tags
```

#### 统计与分析

```bash
# 显示全面统计信息
stashmind stats

# 输出为 JSON 格式
stashmind stats --json
```

输出包括：
- Stash 总数
- 变更文件数、插入行数、删除行数
- 按分支分布
- 按标签分布
- 最早和最新 Stash 日期

#### 导出与备份

```bash
# 导出所有 Stash
stashmind export -o backup.json

# 导出指定 Stash
stashmind export -i 0 -i 1 -o selected.json

# 输出到标准输出
stashmind export
```

### 💡 设计思路

**为什么零依赖？**
- 最大可移植性 - 任何有 Python 的地方都能运行
- 无版本冲突或依赖地狱
- 更快的安装速度和更小的占用
- 更容易审计和信任

**架构设计：**
- **核心模块** (`core.py`) - Git 操作和数据管理
- **模型** (`models.py`) - 数据结构和序列化
- **TUI** (`tui.py`) - 终端用户界面
- **CLI** (`cli.py`) - 命令行界面

**后续规划：**
- Web 仪表板界面
- 常用模式的 Stash 模板
- 旧 Stash 自动清理
- 跨机器同步

### 📦 打包与部署

```bash
# 构建包
python -m build

# 运行测试
pytest tests/

# 类型检查
mypy stashmind/

# 代码格式化
black stashmind/
isort stashmind/
```

### 🤝 贡献指南

欢迎贡献！请遵循以下步骤：

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开 Pull Request

**提交规范：** 我们遵循 [约定式提交](https://www.conventionalcommits.org/zh-hans/)

### 📄 开源协议

本项目采用 MIT 协议开源 - 详情请查看 [LICENSE](LICENSE) 文件。

---

## 🇹🇼 繁體中文

### 🎉 專案介紹

**StashMind** 是一款強大、輕量級的命令列工具，旨在徹底改變您管理 Git Stash 的方式。採用純 Python 開發，零外部依賴，提供直觀的 TUI 儀表板、智慧搜尋、標籤管理和全面的 Stash 分析功能。

**為什麼選擇 StashMind？**
- 😫 **厭倦了 `git stash list`？** - 難以閱讀，無法搜尋，無法組織
- 🔍 **找不到上週建立的 Stash？** - 智慧搜尋來幫忙
- 📦 **Stash 太多難以管理？** - 標籤和過濾器讓您井井有條
- 📊 **需要了解您的 Stash 習慣？** - 內建統計和分析功能

**靈感來源：** 日常開發工作中對更好 Stash 管理的需求。原生 Git Stash 命令功能強大，但缺乏使用者友善的視覺化和組織介面。

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📋 **TUI 儀表板** | 美觀的終端介面，即時更新 |
| 🔍 **智慧搜尋** | 在訊息、分支和標籤中模糊搜尋 |
| 🏷️ **標籤管理** | 使用自訂標籤和顏色組織 Stash |
| 📊 **差異預覽** | 檢視變更詳情和統計資料（+/- 行數） |
| 🌿 **分支追蹤** | 顯示每個 Stash 所屬的分支 |
| 💾 **匯出/匯入** | 將 Stash 備份為 JSON 格式 |
| 📈 **統計分析** | 全面的資料分析和洞察 |
| 🔄 **多儲存庫支援** | 跨多個儲存庫管理 Stash |
| ⌨️ **豐富 CLI** | 功能完整的命令列介面 |
| 📦 **零依賴** | 純 Python，無需外部套件 |

### 🚀 快速開始

#### 環境需求
- Python 3.8 或更高版本
- 已安裝並設定 Git

#### 安裝方式

```bash
# 從 PyPI 安裝（推薦）
pip install stashmind

# 或從原始碼安裝
git clone https://github.com/gitstq/StashMind.git
cd StashMind
pip install -e .
```

#### 基本用法

```bash
# 啟動互動式 TUI 儀表板
stashmind

# 列出所有 Stash
stashmind list

# 顯示 Stash 詳情
stashmind show 0

# 建立新 Stash
stashmind create "功能 X 開發中"

# 套用 Stash
stashmind apply 0

# 彈出 Stash（套用並刪除）
stashmind pop 0

# 刪除 Stash
stashmind drop 0

# 搜尋 Stash
stashmind search "功能"

# 為 Stash 新增標籤
stashmind tag 0 緊急

# 顯示統計資訊
stashmind stats

# 匯出 Stash
stashmind export -o backup.json
```

### 📖 詳細使用指南

#### 互動式 TUI 儀表板

啟動互動式儀表板獲得視覺化概覽：

```bash
stashmind
```

TUI 提供：
- 即時 Stash 清單，顯示時間和統計
- 鍵盤導航和命令
- 快速操作（套用、刪除、標籤）
- 儲存庫資訊面板

#### 搜尋與過濾

```bash
# 基本搜尋
stashmind search "修復"

# 按分支過濾
stashmind list --branch main

# 按標籤過濾
stashmind list --tag 緊急

# 按時間過濾（最近 N 天）
stashmind list --days 7
```

#### 標籤管理

```bash
# 為 Stash 新增標籤
stashmind tag 0 緊急

# 移除標籤
stashmind untag 0 緊急

# 建立標籤定義
stashmind tags --create 緊急 --color red --desc "緊急事項"

# 列出所有標籤
stashmind tags
```

#### 統計與分析

```bash
# 顯示全面統計資訊
stashmind stats

# 輸出為 JSON 格式
stashmind stats --json
```

輸出包括：
- Stash 總數
- 變更檔案數、插入行數、刪除行數
- 按分支分布
- 按標籤分布
- 最早和最新 Stash 日期

#### 匯出與備份

```bash
# 匯出所有 Stash
stashmind export -o backup.json

# 匯出指定 Stash
stashmind export -i 0 -i 1 -o selected.json

# 輸出到標準輸出
stashmind export
```

### 💡 設計思路

**為什麼零依賴？**
- 最大可攜性 - 任何有 Python 的地方都能執行
- 無版本衝突或依賴地獄
- 更快的安裝速度和更小的佔用
- 更容易審計和信任

**架構設計：**
- **核心模組** (`core.py`) - Git 操作和資料管理
- **模型** (`models.py`) - 資料結構和序列化
- **TUI** (`tui.py`) - 終端使用者介面
- **CLI** (`cli.py`) - 命令列介面

**後續規劃：**
- Web 儀表板介面
- 常用模式的 Stash 範本
- 舊 Stash 自動清理
- 跨機器同步

### 📦 打包與部署

```bash
# 建置套件
python -m build

# 執行測試
pytest tests/

# 類型檢查
mypy stashmind/

# 程式碼格式化
black stashmind/
isort stashmind/
```

### 🤝 貢獻指南

歡迎貢獻！請遵循以下步驟：

1. Fork 本儲存庫
2. 建立功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交變更 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 開啟 Pull Request

**提交規範：** 我們遵循 [約定式提交](https://www.conventionalcommits.org/zh-hant/)

### 📄 開源授權

本專案採用 MIT 授權條款開源 - 詳情請查看 [LICENSE](LICENSE) 檔案。

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>

<p align="center">
  <a href="https://github.com/gitstq/StashMind/stargazers">⭐ Star us on GitHub</a> • 
  <a href="https://github.com/gitstq/StashMind/issues">🐛 Report Bug</a> • 
  <a href="https://github.com/gitstq/StashMind/issues">💡 Request Feature</a>
</p>
