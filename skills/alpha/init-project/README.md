# Init Project

这个 skill 用来为当前项目初始化标准化的 AI 协作文档和基础仓库文件，适合新项目起步或已有项目补齐指令体系；它只应该在当前项目目录内工作，不应越界修改其它目录。

## 用法

### 最推荐用法

```text
请使用 init-project skill 为本项目进行初始化。
输入：当前项目根目录
输出：`AGENTS.md`、`CLAUDE.md`、`README.md`、`CHANGELOG.md`、`.gitignore`、`docs/`、`docs/plans/`
```

### 进阶用法

```text
请使用 init-project skill 为本项目进行初始化。
输入：当前项目根目录
输出：标准化项目指令与说明文档
另外，还有下列参数约束：
- 尽量保留已有内容
- 默认语言自动检测
- 不修改当前目录之外的文件
```

## 能做什么

- 为项目生成 `AGENTS.md`、`CLAUDE.md`、`README.md`、`CHANGELOG.md`、`.gitignore`，并初始化 `docs/` 与 `docs/plans/`。
- 不默认创建项目根目录 `skills/`；已有目录与内容会保留。
- 把 `AGENTS.md` 作为跨平台通用指令的单一真相来源。
- 让 `CLAUDE.md` 成为面向 Claude Code 的轻量适配层。
- 自动分析项目结构、项目类型和默认语言。
- 兼容 Windows GBK 等非 UTF-8 控制台；状态符号无法显示时会安全转义，不会把真实业务失败误报为成功。
- 默认启用 BAC 贡献记录：检查 Python 环境和 `bac` 包，必要时安装，并初始化 `docs/contribution.bac`。
- 默认配置 Codex / Claude Code 项目级 `UserPromptSubmit` hook，先保存原始用户输入，再用 `input_event_hash` 关联 AI 理解；支持 `auto`、`manual`、`off` 捕获模式和临时 smoke test。
- 不适合拿来扫描父目录、批量改多个项目，或无边界地覆盖已有文件。

## 使用示例

### 示例 1：初始化一个新项目

```text
请使用 init-project skill 为本项目进行初始化。
输入：当前项目根目录
输出：完整的项目指令文件与说明文档
```

### 示例 2：为已有项目补齐协作文档

```text
请使用 init-project skill 初始化这个已有仓库。
输入：当前项目根目录
输出：`AGENTS.md`、`CLAUDE.md`、`README.md`、`CHANGELOG.md`、`.gitignore`、`docs/`、`docs/plans/`
另外，还有下列参数约束：
- 尽量保留已有 README 的有效信息
- 不破坏现有项目结构
```

### 示例 3：只补某一类文档

```text
请使用 init-project skill 为本项目补齐说明文档。
输入：当前项目根目录
输出：README 或 CHANGELOG
另外，还有下列参数约束：
- 只更新 README
```

## 输出

- `AGENTS.md`：跨平台通用项目指令，应该被长期维护。
- `CLAUDE.md`：Claude Code 适配层，核心内容应与 `AGENTS.md` 保持一致。
- `README.md`：项目介绍、快速开始和目录说明。
- `CHANGELOG.md`：项目变更记录。
- `.gitignore`：默认的安全与项目类型忽略规则。
- `docs/`：项目文档根目录。
- `docs/plans/`：计划文档固定目录；其余 `docs/` 文档在代码变化时也应及时同步更新。
- `docs/contribution.bac`：默认 BAC 贡献托管文件；用户可通过 `--bac-file` 指定其它项目内路径。

## 配置

- 配置文件：`init-project/config.yaml`
- 关键配置节：
  - `language_mapping`
  - `bac_contribution`
  - `agents_required_sections`
  - `claude_required_sections`
  - `readme_required_sections`
  - `changelog_required_sections`
- 这个 skill 的默认定位是“完整初始化”，不是只生成一份孤立文档。

## 备选用法（脚本/硬编码）

如果你想直接在命令行下执行项目初始化，脚本入口最方便。

### 自动分析当前目录并生成文件

```bash
python3 init-project/scripts/generate.py --auto
```

### 自动分析并覆盖已有文件

```bash
python3 init-project/scripts/generate.py --auto --overwrite
```

### 只生成部分文档

```bash
python3 init-project/scripts/generate.py --auto --only-readme
python3 init-project/scripts/generate.py --auto --only-changelog
```

### 跳过部分输出

```bash
python3 init-project/scripts/generate.py \
  --auto \
  --skip-readme \
  --skip-changelog \
  --skip-gitignore
```

### BAC 贡献记录

```bash
# 默认开启：检查/安装 bac，并初始化 docs/contribution.bac
python3 init-project/scripts/generate.py --auto

# 指定项目内的其它 BAC 文件
python3 init-project/scripts/generate.py --auto --bac-file docs/audit/contribution.bac

# 随时显式关闭 BAC 初始化步骤
python3 init-project/scripts/generate.py --auto --disable-bac

# 只生成手动输入捕获协议
python3 init-project/scripts/generate.py --auto --bac-input-capture-mode manual

# 保留账本但关闭运行时输入捕获
python3 init-project/scripts/generate.py --auto --disable-bac-input-capture
```

关闭后，生成的 `AGENTS.md` 会明确 BAC 当前未启用，不再保留“默认且强制”的启用态指令。

BAC 基于 <https://github.com/huangwb8/bensz-auto-contribution>，用于客观记录人类与 AI 的协作过程和证据，不替代最终署名、责任或合规判断。

`auto` 模式会安全合并 `.codex/hooks.json` 和 `.claude/settings.json`，保留用户 hook 并避免重复追加。当前 BAC 版本没有 `bac input doctor` 时，脚本使用等价的本地检查，并报告 hook、原文保存、幂等重试和 `bac verify` smoke test 状态。

## 常见问题

### Q：`AGENTS.md` 和 `CLAUDE.md` 到底谁是主文件？

A：`AGENTS.md` 是单一真相来源；`CLAUDE.md` 是平台适配层。维护时应优先保证 `AGENTS.md` 的口径正确。

### Q：它会不会改到当前项目目录之外？

A：不应该。这个 skill 的边界就是“当前目录内生成或更新项目文件”。

### Q：既然是自动化，是不是可以放心覆盖任何已有文件？

A：不能这么理解。自动化不等于无脑覆盖。是否覆盖应由你显式决定，例如使用 `--overwrite`。

### Q：为什么 `.gitignore` 也算初始化结果的一部分？

A：因为它直接关系到项目安全和仓库整洁度，尤其能防止敏感文件、系统文件和缓存文件被误提交。
