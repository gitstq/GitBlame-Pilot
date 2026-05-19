<p align="center">
  <a href="#-简体中文">简体中文</a> &nbsp;|&nbsp;
  <a href="#-繁體中文">繁體中文</a> &nbsp;|&nbsp;
  <a href="#english">English</a>
</p>

---

# 🎉 简体中文

<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue.svg" alt="Version">
  <img src="https://img.shields.io/badge/python-3.8%2B-green.svg" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License">
  <img src="https://img.shields.io/badge/dependencies-0-ff69b4.svg" alt="Zero Dependencies">
</p>

<p align="center">
  <strong>GitBlame-Pilot</strong> — 轻量级 Git Blame 智能分析与代码归属可视化引擎
</p>

<p align="center">
  一行命令，洞察每一行代码的"前世今生" 🔍
</p>

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **智能 Git Blame 分析** | 支持文件、目录、仓库三级粒度，精准追踪每一行代码的归属 |
| 🗺️ **代码归属热力图** | 终端 TUI + HTML 报告双模式，代码所有权一目了然 |
| 📊 **贡献者活跃度统计** | 多维度统计贡献者行为，趋势变化尽在掌握 |
| 🕰️ **代码老化检测** | 自动标记长期未修改的"遗产代码"，技术债无处遁形 |
| 🏥 **团队协作健康度评分** | 四维度评分体系（作者多样性、Bus Factor、所有权分布、代码新鲜度），A+ 到 D 等级一目了然 |
| 📄 **多格式报告输出** | 终端彩色输出、暗色主题 HTML、JSON、Markdown，满足各种场景 |

### 🌟 差异化亮点

- **零外部依赖** — 纯 Python 标准库实现，`pip install` 即装即用，无需折腾环境
- **内置 TUI 交互式仪表盘** — 6 个标签页，终端里也能享受可视化体验
- **代码老化检测与"遗产代码"预警** — 超过阈值自动标红，技术债管理不再靠感觉
- **团队协作健康度多维评分** — 不只是数字，而是可量化的团队协作健康画像
- **增量分析，大型仓库秒级响应** — 智能缓存机制，分析百万行代码也从容
- **暗色主题 HTML 报告** — 开发者友好的视觉风格，直接丢进浏览器就能看

---

## 🚀 快速开始

### 环境要求

- **Python** >= 3.8
- **Git**（需要系统已安装 `git` 命令）
- **无其他外部依赖** 🎉

### 安装

**方式一：从 PyPI 安装（推荐）**

```bash
pip install gitblame-pilot
```

**方式二：从源码安装**

```bash
git clone https://github.com/gitstq/GitBlame-Pilot.git
cd GitBlame-Pilot
pip install -e .
```

### 验证安装

```bash
gitblame-pilot --version
# 输出: gitblame-pilot 1.0.0
```

### 三分钟上手

```bash
# 1. 分析当前目录的代码归属（终端彩色输出）
gitblame-pilot analyze .

# 2. 生成 HTML 报告
gitblame-pilot analyze . --format html -o report.html

# 3. 启动交互式 TUI 仪表盘
gitblame-pilot dashboard

# 4. 查看团队健康度评分
gitblame-pilot health

# 5. 检测超过 180 天未修改的"遗产代码"
gitblame-pilot aging . --threshold 180d
```

---

## 📖 详细使用指南

### `analyze` — 智能分析

对指定路径执行 Git Blame 分析，支持多种输出格式。

```bash
# 基本用法：分析当前目录
gitblame-pilot analyze .

# 分析指定文件
gitblame-pilot analyze src/main.py

# 分析指定目录
gitblame-pilot analyze src/

# 输出为 HTML 报告
gitblame-pilot analyze . --format html -o blame_report.html

# 输出为 JSON（方便后续处理）
gitblame-pilot analyze . --format json -o blame_data.json

# 输出为 Markdown
gitblame-pilot analyze . --format markdown -o blame_report.md

# 排除特定文件
gitblame-pilot analyze . --exclude '*.min.js' 'vendor/*' '__pycache__/*'

# 只分析指定时间之后的提交
gitblame-pilot analyze . --since 2024-01-01

# 分析指定分支
gitblame-pilot analyze . --branch develop

# 忽略空白变更
gitblame-pilot analyze . --ignore-whitespace
```

**适用场景**：代码审查前了解文件归属、接手新项目时快速摸底、生成定期代码归属报告。

### `dashboard` — 交互式 TUI 仪表盘

在终端中启动全屏交互式仪表盘，包含 **6 个标签页**，支持键盘导航。

```bash
# 启动仪表盘（默认分析当前目录）
gitblame-pilot dashboard

# 指定仓库路径
gitblame-pilot dashboard /path/to/repo

# 排除特定目录
gitblame-pilot dashboard . --exclude 'node_modules/*' '.git/*'
```

**仪表盘标签页**：
- 📊 总览 — 仓库级别的 Blame 统计概览
- 🔥 热力图 — 文件级代码归属热力图
- 👥 贡献者 — 贡献者排行榜与活跃度
- 📈 趋势 — 提交与贡献趋势图
- 🕰️ 老化 — 代码老化分布
- 🏥 健康 — 团队协作健康度评分

### `stats` — 仓库统计

快速查看仓库级别的 Blame 统计数据。

```bash
# 终端输出
gitblame-pilot stats

# JSON 格式输出
gitblame-pilot stats --format json

# 指定路径
gitblame-pilot stats /path/to/repo
```

### `aging` — 代码老化检测

检测长期未修改的"遗产代码"，帮助识别技术债。

```bash
# 默认检测超过 180 天未修改的代码
gitblame-pilot aging .

# 自定义阈值
gitblame-pilot aging . --threshold 90d    # 90 天
gitblame-pilot aging . --threshold 6m     # 6 个月
gitblame-pilot aging . --threshold 1y     # 1 年

# 输出 HTML 报告
gitblame-pilot aging . --threshold 180d --format html -o aging_report.html

# 输出 JSON
gitblame-pilot aging . --threshold 180d --format json
```

**适用场景**：技术债评估、重构优先级排序、遗留代码治理。

### `contributors` — 贡献者统计

分析贡献者的代码所有权和活跃度。

```bash
# 显示 Top 20 贡献者（默认）
gitblame-pilot contributors

# 显示 Top 10
gitblame-pilot contributors --top 10

# 显示 Top 50
gitblame-pilot contributors --top 50

# JSON 格式
gitblame-pilot contributors --top 10 --format json
```

### `health` — 团队协作健康度评分

从四个维度评估团队协作健康度，输出 **A+ 到 D** 的综合评级。

```bash
# 终端输出
gitblame-pilot health

# JSON 格式
gitblame-pilot health --format json
```

**评分维度**：

| 维度 | 说明 |
|------|------|
| 🎨 **作者多样性** | 代码是否由多人共同维护，避免"单点故障" |
| 🚌 **Bus Factor** | 如果关键成员离开，项目能否正常运转 |
| 📐 **所有权分布** | 代码归属是否均衡，是否存在"代码领地" |
| 🌿 **代码新鲜度** | 代码库整体的更新频率和活跃程度 |

**适用场景**：团队管理复盘、项目交接评估、开源项目健康度巡检。

---

## 💡 设计思路与迭代规划

### 设计哲学

> **"让每一行代码都有迹可循，让每一次协作都透明可见。"**

GitBlame-Pilot 的核心理念是 **轻量、零依赖、开箱即用**。我们不追求大而全的分析平台，而是聚焦于 Git Blame 这一个切入点，做到极致。

- **纯标准库**：不引入任何第三方依赖，安装即用，不会与你的项目环境产生冲突
- **终端优先**：开发者最熟悉的环境就是终端，TUI 仪表盘让分析过程无需离开命令行
- **增量分析**：通过智能缓存机制，大型仓库也能秒级响应，不会让你等得抓狂
- **多维视角**：不只是"谁写了这行代码"，更是"团队协作是否健康"、"代码是否在老化"

### 迭代规划

**v1.0（当前版本）**
- ✅ 核心 Blame 分析引擎
- ✅ 终端 TUI 交互式仪表盘
- ✅ 多格式报告输出（终端/HTML/JSON/Markdown）
- ✅ 代码老化检测
- ✅ 团队协作健康度评分
- ✅ 贡献者统计

**v1.1（规划中）**
- 🔲 Git 远程仓库 URL 自动识别与贡献者头像展示
- 🔲 增量分析缓存持久化
- 🔲 自定义评分权重配置

**v2.0（远期规划）**
- 🔲 Web UI 可视化面板
- 🔲 CI/CD 集成（GitHub Actions / GitLab CI 插件）
- 🔲 代码归属变化历史追踪
- 🔲 多仓库对比分析

---

## 📦 打包与部署指南

### 从源码构建

```bash
# 克隆仓库
git clone https://github.com/gitstq/GitBlame-Pilot.git
cd GitBlame-Pilot

# 安装构建工具
pip install build

# 构建 wheel 和 sdist
python -m build

# 生成的包在 dist/ 目录下
ls dist/
# gitblame_pilot-1.0.0-py3-none-any.whl
# gitblame-pilot-1.0.0.tar.gz
```

### 发布到 PyPI

```bash
# 安装 twine
pip install twine

# 上传到 PyPI（需要 PyPI 账号和 API Token）
twine upload dist/*
```

### 在项目中集成

```bash
# 作为开发依赖安装
pip install gitblame-pilot

# 或添加到 requirements.txt / pyproject.toml
# requirements.txt:
echo "gitblame-pilot>=1.0.0" >> requirements.txt

# pyproject.toml:
# [project.dependencies]
# "gitblame-pilot" = ">=1.0.0"
```

### Docker 部署（可选）

```dockerfile
FROM python:3.8-slim
RUN pip install gitblame-pilot
WORKDIR /repo
ENTRYPOINT ["gitblame-pilot"]
```

```bash
# 构建镜像
docker build -t gitblame-pilot .

# 运行分析
docker run -v $(pwd):/repo gitblame-pilot analyze /repo --format html -o /repo/report.html
```

---

## 🤝 贡献指南

我们欢迎各种形式的贡献！无论是提交 Bug、改进文档，还是贡献新功能。

### 如何贡献

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feature/your-awesome-feature`
3. 提交改动：`git commit -m 'Add some awesome feature'`
4. 推送分支：`git push origin feature/your-awesome-feature`
5. 提交 **Pull Request**

### 开发环境搭建

```bash
git clone https://github.com/gitstq/GitBlame-Pilot.git
cd GitBlame-Pilot
pip install -e .

# 运行测试
python -m pytest tests/
```

### 代码规范

- 遵循 **PEP 8** 编码规范
- 编写单元测试，确保测试通过
- 提交信息使用清晰的描述
- 保持 **零外部依赖** 的原则

### 提交 Issue

- 🐛 **Bug 报告**：请附上复现步骤、期望行为、实际行为和环境信息
- 💡 **功能建议**：请描述使用场景和期望的行为
- 📖 **文档改进**：错别字、表述不清、缺失内容都可以提

---

## 📄 开源协议

本项目基于 **[MIT License](LICENSE)** 开源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

<p align="center">
  用 ❤️ 打造，由 <a href="https://github.com/gitstq">gitstq</a> 维护
</p>

---
---

# 🎉 繁體中文

<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue.svg" alt="Version">
  <img src="https://img.shields.io/badge/python-3.8%2B-green.svg" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License">
  <img src="https://img.shields.io/badge/dependencies-0-ff69b4.svg" alt="Zero Dependencies">
</p>

<p align="center">
  <strong>GitBlame-Pilot</strong> — 輕量級 Git Blame 智慧分析與程式碼歸屬視覺化引擎
</p>

<p align="center">
  一行指令，洞察每一行程式碼的「前世今生」 🔍
</p>

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **智慧 Git Blame 分析** | 支援檔案、目錄、倉庫三級粒度，精準追蹤每一行程式碼的歸屬 |
| 🗺️ **程式碼歸屬熱力圖** | 終端 TUI + HTML 報告雙模式，程式碼所有權一目了然 |
| 📊 **貢獻者活躍度統計** | 多維度統計貢獻者行為，趨勢變化盡在掌握 |
| 🕰️ **程式碼老化偵測** | 自動標記長期未修改的「遺產程式碼」，技術債無處遁形 |
| 🏥 **團隊協作健康度評分** | 四維度評分體系（作者多樣性、Bus Factor、所有權分佈、程式碼新鮮度），A+ 到 D 等級一目了然 |
| 📄 **多格式報告輸出** | 終端彩色輸出、暗色主題 HTML、JSON、Markdown，滿足各種場景 |

### 🌟 差異化亮點

- **零外部依賴** — 純 Python 標準函式庫實作，`pip install` 即裝即用，無需折騰環境
- **內建 TUI 互動式儀表板** — 6 個分頁，終端裡也能享受視覺化體驗
- **程式碼老化偵測與「遺產程式碼」預警** — 超過閾值自動標紅，技術債管理不再靠感覺
- **團隊協作健康度多維評分** — 不只是數字，而是可量化的團隊協作健康畫像
- **增量分析，大型倉庫秒級回應** — 智慧快取機制，分析百萬行程式碼也從容
- **暗色主題 HTML 報告** — 開發者友善的視覺風格，直接丟進瀏覽器就能看

---

## 🚀 快速開始

### 環境需求

- **Python** >= 3.8
- **Git**（系統需已安裝 `git` 指令）
- **無其他外部依賴** 🎉

### 安裝

**方式一：從 PyPI 安裝（推薦）**

```bash
pip install gitblame-pilot
```

**方式二：從原始碼安裝**

```bash
git clone https://github.com/gitstq/GitBlame-Pilot.git
cd GitBlame-Pilot
pip install -e .
```

### 驗證安裝

```bash
gitblame-pilot --version
# 輸出: gitblame-pilot 1.0.0
```

### 三分鐘上手

```bash
# 1. 分析當前目錄的程式碼歸屬（終端彩色輸出）
gitblame-pilot analyze .

# 2. 生成 HTML 報告
gitblame-pilot analyze . --format html -o report.html

# 3. 啟動互動式 TUI 儀表板
gitblame-pilot dashboard

# 4. 查看團隊健康度評分
gitblame-pilot health

# 5. 偵測超過 180 天未修改的「遺產程式碼」
gitblame-pilot aging . --threshold 180d
```

---

## 📖 詳細使用指南

### `analyze` — 智慧分析

對指定路徑執行 Git Blame 分析，支援多種輸出格式。

```bash
# 基本用法：分析當前目錄
gitblame-pilot analyze .

# 分析指定檔案
gitblame-pilot analyze src/main.py

# 分析指定目錄
gitblame-pilot analyze src/

# 輸出為 HTML 報告
gitblame-pilot analyze . --format html -o blame_report.html

# 輸出為 JSON（方便後續處理）
gitblame-pilot analyze . --format json -o blame_data.json

# 輸出為 Markdown
gitblame-pilot analyze . --format markdown -o blame_report.md

# 排除特定檔案
gitblame-pilot analyze . --exclude '*.min.js' 'vendor/*' '__pycache__/*'

# 只分析指定時間之後的提交
gitblame-pilot analyze . --since 2024-01-01

# 分析指定分支
gitblame-pilot analyze . --branch develop

# 忽略空白變更
gitblame-pilot analyze . --ignore-whitespace
```

**適用場景**：程式碼審查前了解檔案歸屬、接手新專案時快速摸底、產生定期程式碼歸屬報告。

### `dashboard` — 互動式 TUI 儀表板

在終端中啟動全螢幕互動式儀表板，包含 **6 個分頁**，支援鍵盤導航。

```bash
# 啟動儀表板（預設分析當前目錄）
gitblame-pilot dashboard

# 指定倉庫路徑
gitblame-pilot dashboard /path/to/repo

# 排除特定目錄
gitblame-pilot dashboard . --exclude 'node_modules/*' '.git/*'
```

**儀表板分頁**：
- 📊 總覽 — 倉庫級別的 Blame 統計總覽
- 🔥 熱力圖 — 檔案級程式碼歸屬熱力圖
- 👥 貢獻者 — 貢獻者排行榜與活躍度
- 📈 趨勢 — 提交與貢獻趨勢圖
- 🕰️ 老化 — 程式碼老化分佈
- 🏥 健康 — 團隊協作健康度評分

### `stats` — 倉庫統計

快速查看倉庫級別的 Blame 統計資料。

```bash
# 終端輸出
gitblame-pilot stats

# JSON 格式輸出
gitblame-pilot stats --format json

# 指定路徑
gitblame-pilot stats /path/to/repo
```

### `aging` — 程式碼老化偵測

偵測長期未修改的「遺產程式碼」，幫助識別技術債。

```bash
# 預設偵測超過 180 天未修改的程式碼
gitblame-pilot aging .

# 自訂閾值
gitblame-pilot aging . --threshold 90d    # 90 天
gitblame-pilot aging . --threshold 6m     # 6 個月
gitblame-pilot aging . --threshold 1y     # 1 年

# 輸出 HTML 報告
gitblame-pilot aging . --threshold 180d --format html -o aging_report.html

# 輸出 JSON
gitblame-pilot aging . --threshold 180d --format json
```

**適用場景**：技術債評估、重構優先級排序、遺留程式碼治理。

### `contributors` — 貢獻者統計

分析貢獻者的程式碼所有權和活躍度。

```bash
# 顯示 Top 20 貢獻者（預設）
gitblame-pilot contributors

# 顯示 Top 10
gitblame-pilot contributors --top 10

# 顯示 Top 50
gitblame-pilot contributors --top 50

# JSON 格式
gitblame-pilot contributors --top 10 --format json
```

### `health` — 團隊協作健康度評分

從四個維度評估團隊協作健康度，輸出 **A+ 到 D** 的綜合評級。

```bash
# 終端輸出
gitblame-pilot health

# JSON 格式
gitblame-pilot health --format json
```

**評分維度**：

| 維度 | 說明 |
|------|------|
| 🎨 **作者多樣性** | 程式碼是否由多人共同維護，避免「單點故障」 |
| 🚌 **Bus Factor** | 如果關鍵成員離開，專案能否正常運轉 |
| 📐 **所有權分佈** | 程式碼歸屬是否均衡，是否存在「程式碼領地」 |
| 🌿 **程式碼新鮮度** | 程式碼庫整體的更新頻率和活躍程度 |

**適用場景**：團隊管理回顧、專案交接評估、開源專案健康度巡檢。

---

## 💡 設計思路與迭代規劃

### 設計哲學

> **「讓每一行程式碼都有跡可循，讓每一次協作都透明可見。」**

GitBlame-Pilot 的核心理念是 **輕量、零依賴、開箱即用**。我們不追求大而全的分析平台，而是聚焦於 Git Blame 這一個切入點，做到極致。

- **純標準函式庫**：不引入任何第三方依賴，安裝即用，不會與你的專案環境產生衝突
- **終端優先**：開發者最熟悉的環境就是終端，TUI 儀表板讓分析過程無需離開命令列
- **增量分析**：透過智慧快取機制，大型倉庫也能秒級回應，不會讓你等得抓狂
- **多維視角**：不只是「誰寫了這行程式碼」，更是「團隊協作是否健康」、「程式碼是否在老化」

### 迭代規劃

**v1.0（當前版本）**
- ✅ 核心 Blame 分析引擎
- ✅ 終端 TUI 互動式儀表板
- ✅ 多格式報告輸出（終端/HTML/JSON/Markdown）
- ✅ 程式碼老化偵測
- ✅ 團隊協作健康度評分
- ✅ 貢獻者統計

**v1.1（規劃中）**
- 🔲 Git 遠端倉庫 URL 自動識別與貢獻者頭像展示
- 🔲 增量分析快取持久化
- 🔲 自訂評分權重配置

**v2.0（遠期規劃）**
- 🔲 Web UI 視覺化面板
- 🔲 CI/CD 整合（GitHub Actions / GitLab CI 插件）
- 🔲 程式碼歸屬變化歷史追蹤
- 🔲 多倉庫對比分析

---

## 📦 打包與部署指南

### 從原始碼建構

```bash
# 複製倉庫
git clone https://github.com/gitstq/GitBlame-Pilot.git
cd GitBlame-Pilot

# 安裝建構工具
pip install build

# 建構 wheel 和 sdist
python -m build

# 生成的套件在 dist/ 目錄下
ls dist/
# gitblame_pilot-1.0.0-py3-none-any.whl
# gitblame-pilot-1.0.0.tar.gz
```

### 發佈到 PyPI

```bash
# 安裝 twine
pip install twine

# 上傳到 PyPI（需要 PyPI 帳號和 API Token）
twine upload dist/*
```

### 在專案中整合

```bash
# 作為開發依賴安裝
pip install gitblame-pilot

# 或新增到 requirements.txt / pyproject.toml
# requirements.txt:
echo "gitblame-pilot>=1.0.0" >> requirements.txt

# pyproject.toml:
# [project.dependencies]
# "gitblame-pilot" = ">=1.0.0"
```

### Docker 部署（可選）

```dockerfile
FROM python:3.8-slim
RUN pip install gitblame-pilot
WORKDIR /repo
ENTRYPOINT ["gitblame-pilot"]
```

```bash
# 建構映像
docker build -t gitblame-pilot .

# 執行分析
docker run -v $(pwd):/repo gitblame-pilot analyze /repo --format html -o /repo/report.html
```

---

## 🤝 貢獻指南

我們歡迎各種形式的貢獻！無論是提交 Bug、改進文件，還是貢獻新功能。

### 如何貢獻

1. **Fork** 本倉庫
2. 建立特性分支：`git checkout -b feature/your-awesome-feature`
3. 提交變更：`git commit -m 'Add some awesome feature'`
4. 推送分支：`git push origin feature/your-awesome-feature`
5. 提交 **Pull Request**

### 開發環境建置

```bash
git clone https://github.com/gitstq/GitBlame-Pilot.git
cd GitBlame-Pilot
pip install -e .

# 執行測試
python -m pytest tests/
```

### 程式碼規範

- 遵循 **PEP 8** 編碼規範
- 撰寫單元測試，確保測試通過
- 提交資訊使用清晰的描述
- 保持 **零外部依賴** 的原則

### 提交 Issue

- 🐛 **Bug 回報**：請附上重現步驟、期望行為、實際行為和環境資訊
- 💡 **功能建議**：請描述使用場景和期望的行為
- 📖 **文件改進**：錯別字、表述不清、缺失內容都可以提

---

## 📄 開源協議

本專案基於 **[MIT License](LICENSE)** 開源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

<p align="center">
  用 ❤️ 打造，由 <a href="https://github.com/gitstq">gitstq</a> 維護
</p>

---
---

# English

<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue.svg" alt="Version">
  <img src="https://img.shields.io/badge/python-3.8%2B-green.svg" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License">
  <img src="https://img.shields.io/badge/dependencies-0-ff69b4.svg" alt="Zero Dependencies">
</p>

<p align="center">
  <strong>GitBlame-Pilot</strong> — Lightweight Git Blame Intelligent Analysis & Code Attribution Engine
</p>

<p align="center">
  One command to uncover the full story behind every line of code 🔍
</p>

---

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🔍 **Intelligent Git Blame Analysis** | File, directory, and repository-level granularity for precise code attribution tracking |
| 🗺️ **Code Attribution Heatmap** | Dual-mode visualization with terminal TUI and HTML reports — see ownership at a glance |
| 📊 **Contributor Activity Statistics** | Multi-dimensional contributor behavior analysis with trend tracking |
| 🕰️ **Code Aging Detection** | Automatically flag long-unmodified "legacy code" — technical debt has nowhere to hide |
| 🏥 **Team Collaboration Health Score** | Four-dimensional scoring system (Author Diversity, Bus Factor, Ownership Distribution, Code Freshness) with A+ to D ratings |
| 📄 **Multi-Format Report Output** | Colorful terminal output, dark-themed HTML, JSON, and Markdown — one tool, every scenario |

### 🌟 What Sets Us Apart

- **Zero External Dependencies** — Built entirely with Python's standard library. `pip install` and you're good to go. No environment headaches.
- **Built-in Interactive TUI Dashboard** — 6 tabbed views for a full visual experience right inside your terminal
- **Code Aging Detection & "Legacy Code" Alerts** — Auto-highlights code past your threshold, so technical debt management is data-driven, not gut-feel
- **Multi-Dimensional Team Health Scoring** — More than just numbers — it's a quantifiable portrait of your team's collaboration health
- **Incremental Analysis for Instant Results** — Smart caching means even million-line repos respond in seconds
- **Dark-Themed HTML Reports** — Developer-friendly visual style that looks great right in the browser

---

## 🚀 Quick Start

### Prerequisites

- **Python** >= 3.8
- **Git** (the `git` CLI must be available on your system)
- **No other dependencies** 🎉

### Installation

**Option 1: Install from PyPI (Recommended)**

```bash
pip install gitblame-pilot
```

**Option 2: Install from Source**

```bash
git clone https://github.com/gitstq/GitBlame-Pilot.git
cd GitBlame-Pilot
pip install -e .
```

### Verify Installation

```bash
gitblame-pilot --version
# Output: gitblame-pilot 1.0.0
```

### Up and Running in 3 Minutes

```bash
# 1. Analyze code attribution for the current directory (colorful terminal output)
gitblame-pilot analyze .

# 2. Generate an HTML report
gitblame-pilot analyze . --format html -o report.html

# 3. Launch the interactive TUI dashboard
gitblame-pilot dashboard

# 4. Check team collaboration health score
gitblame-pilot health

# 5. Detect "legacy code" untouched for 180+ days
gitblame-pilot aging . --threshold 180d
```

---

## 📖 Detailed Usage Guide

### `analyze` — Intelligent Analysis

Perform Git Blame analysis on a specified path with multiple output formats.

```bash
# Basic usage: analyze the current directory
gitblame-pilot analyze .

# Analyze a specific file
gitblame-pilot analyze src/main.py

# Analyze a specific directory
gitblame-pilot analyze src/

# Output as an HTML report
gitblame-pilot analyze . --format html -o blame_report.html

# Output as JSON (for further processing)
gitblame-pilot analyze . --format json -o blame_data.json

# Output as Markdown
gitblame-pilot analyze . --format markdown -o blame_report.md

# Exclude specific files
gitblame-pilot analyze . --exclude '*.min.js' 'vendor/*' '__pycache__/*'

# Only analyze commits after a specific date
gitblame-pilot analyze . --since 2024-01-01

# Analyze a specific branch
gitblame-pilot analyze . --branch develop

# Ignore whitespace changes
gitblame-pilot analyze . --ignore-whitespace
```

**Best for**: Understanding file ownership before code reviews, quickly onboarding to a new project, generating periodic code attribution reports.

### `dashboard` — Interactive TUI Dashboard

Launch a full-screen interactive terminal dashboard with **6 tabbed views** and keyboard navigation.

```bash
# Launch the dashboard (analyzes the current directory by default)
gitblame-pilot dashboard

# Specify a repository path
gitblame-pilot dashboard /path/to/repo

# Exclude specific directories
gitblame-pilot dashboard . --exclude 'node_modules/*' '.git/*'
```

**Dashboard Tabs**:
- 📊 **Overview** — Repository-level Blame statistics at a glance
- 🔥 **Heatmap** — File-level code attribution heatmap
- 👥 **Contributors** — Contributor leaderboard and activity metrics
- 📈 **Trends** — Commit and contribution trend charts
- 🕰️ **Aging** — Code age distribution
- 🏥 **Health** — Team collaboration health score

### `stats` — Repository Statistics

Quickly view repository-level Blame statistics.

```bash
# Terminal output
gitblame-pilot stats

# JSON format output
gitblame-pilot stats --format json

# Specify a path
gitblame-pilot stats /path/to/repo
```

### `aging` — Code Aging Detection

Detect long-unmodified "legacy code" to help identify technical debt.

```bash
# Default: detect code untouched for 180+ days
gitblame-pilot aging .

# Custom threshold
gitblame-pilot aging . --threshold 90d    # 90 days
gitblame-pilot aging . --threshold 6m     # 6 months
gitblame-pilot aging . --threshold 1y     # 1 year

# Output as an HTML report
gitblame-pilot aging . --threshold 180d --format html -o aging_report.html

# Output as JSON
gitblame-pilot aging . --threshold 180d --format json
```

**Best for**: Technical debt assessment, refactoring prioritization, legacy code governance.

### `contributors` — Contributor Statistics

Analyze contributor code ownership and activity levels.

```bash
# Show Top 20 contributors (default)
gitblame-pilot contributors

# Show Top 10
gitblame-pilot contributors --top 10

# Show Top 50
gitblame-pilot contributors --top 50

# JSON format
gitblame-pilot contributors --top 10 --format json
```

### `health` — Team Collaboration Health Score

Evaluate team collaboration health across four dimensions, with an **A+ to D** overall rating.

```bash
# Terminal output
gitblame-pilot health

# JSON format
gitblame-pilot health --format json
```

**Scoring Dimensions**:

| Dimension | Description |
|-----------|-------------|
| 🎨 **Author Diversity** | Is the code maintained by multiple people, or is there a single point of failure? |
| 🚌 **Bus Factor** | If key members left, could the project continue to function? |
| 📐 **Ownership Distribution** | Is code ownership balanced, or are there "code territories"? |
| 🌿 **Code Freshness** | How frequently is the codebase being updated overall? |

**Best for**: Team retrospective reviews, project handoff assessments, open-source project health audits.

---

## 💡 Design Philosophy & Roadmap

### Design Philosophy

> **"Make every line of code traceable, and every collaboration transparent."**

GitBlame-Pilot's core principle is **lightweight, zero dependencies, ready to use out of the box**. Rather than building an all-in-one analysis platform, we focus on doing one thing — Git Blame — exceptionally well.

- **Pure Standard Library** — No third-party dependencies whatsoever. Install and run without conflicts in any project environment.
- **Terminal-First** — Developers live in the terminal. The TUI dashboard keeps the entire analysis workflow in the command line.
- **Incremental Analysis** — Smart caching ensures even large repositories respond in seconds. No more waiting around.
- **Multi-Dimensional Insights** — It's not just "who wrote this line." It's "is the team collaborating healthily?" and "is the code aging?"

### Roadmap

**v1.0 (Current Release)**
- ✅ Core Blame analysis engine
- ✅ Interactive terminal TUI dashboard
- ✅ Multi-format report output (Terminal/HTML/JSON/Markdown)
- ✅ Code aging detection
- ✅ Team collaboration health scoring
- ✅ Contributor statistics

**v1.1 (Planned)**
- 🔲 Auto-detection of Git remote URLs with contributor avatar display
- 🔲 Persistent incremental analysis cache
- 🔲 Customizable scoring weight configuration

**v2.0 (Long-Term Vision)**
- 🔲 Web UI visualization panel
- 🔲 CI/CD integration (GitHub Actions / GitLab CI plugins)
- 🔲 Code attribution change history tracking
- 🔲 Multi-repository comparison analysis

---

## 📦 Packaging & Deployment Guide

### Building from Source

```bash
# Clone the repository
git clone https://github.com/gitstq/GitBlame-Pilot.git
cd GitBlame-Pilot

# Install build tools
pip install build

# Build wheel and sdist
python -m build

# Built packages are in the dist/ directory
ls dist/
# gitblame_pilot-1.0.0-py3-none-any.whl
# gitblame-pilot-1.0.0.tar.gz
```

### Publishing to PyPI

```bash
# Install twine
pip install twine

# Upload to PyPI (requires a PyPI account and API token)
twine upload dist/*
```

### Integrating into Your Project

```bash
# Install as a development dependency
pip install gitblame-pilot

# Or add to requirements.txt / pyproject.toml
# requirements.txt:
echo "gitblame-pilot>=1.0.0" >> requirements.txt

# pyproject.toml:
# [project.dependencies]
# "gitblame-pilot" = ">=1.0.0"
```

### Docker Deployment (Optional)

```dockerfile
FROM python:3.8-slim
RUN pip install gitblame-pilot
WORKDIR /repo
ENTRYPOINT ["gitblame-pilot"]
```

```bash
# Build the image
docker build -t gitblame-pilot .

# Run analysis
docker run -v $(pwd):/repo gitblame-pilot analyze /repo --format html -o /repo/report.html
```

---

## 🤝 Contributing Guide

We welcome contributions of all kinds! Whether it's filing a bug, improving documentation, or contributing a new feature.

### How to Contribute

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feature/your-awesome-feature`
3. Commit your changes: `git commit -m 'Add some awesome feature'`
4. Push the branch: `git push origin feature/your-awesome-feature`
5. Submit a **Pull Request**

### Setting Up the Development Environment

```bash
git clone https://github.com/gitstq/GitBlame-Pilot.git
cd GitBlame-Pilot
pip install -e .

# Run tests
python -m pytest tests/
```

### Code Standards

- Follow **PEP 8** coding conventions
- Write unit tests and ensure they pass
- Use clear, descriptive commit messages
- Maintain the **zero external dependencies** principle

### Filing Issues

- 🐛 **Bug Reports**: Please include reproduction steps, expected behavior, actual behavior, and environment details
- 💡 **Feature Requests**: Describe your use case and the behavior you'd expect
- 📖 **Documentation Improvements**: Typos, unclear wording, or missing content — all welcome

---

## 📄 License

This project is released under the **[MIT License](LICENSE)**.

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

<p align="center">
  Built with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
