---
name: init-project
description: 当用户明确要求初始化项目、创建项目指令文件、生成 AGENTS.md，或为已有项目补齐 AI 协作规范时使用。该 Skill 会分析项目结构，并生成或更新适用于当前项目的标准化协作文档与基础目录。
metadata:
  author: Bensz Conan
  short-description: 自动生成 AI 项目指令文档并初始化标准 docs 目录
  keywords:
    - init-project
    - 项目初始化
    - AGENTS.md
    - CLAUDE.md
    - 项目指令
    - 项目规范
    - 自动分析项目
    - 检测项目类型
    - OpenAI Codex
    - Claude Code
    - 跨平台指令
    - "@引用语法"
    - SingleSourceofTruth
---

# Init Project

## 目标

用户要求初始化项目、创建指令文件或补齐 AI 协作规范时使用。本 Skill 分析目标项目并生成或更新标准协作文档和基础目录。

## 输入与边界

输入是目标项目根目录和初始化模式。可选参数包括项目名称/描述、工作流、`--overwrite`、输出开关、`--bac-file`、`--disable-bac`、`--bac-input-capture-mode auto|manual|off`、`--disable-bac-input-capture`。所有写入必须位于当前工作目录及其子目录。输出路径越界、目录不存在或不是目录时立即停止。

`AGENTS.md` 是通用指令唯一维护源。`CLAUDE.md` 仅通过 `@./AGENTS.md` 适配 Claude Code。模板位于 `templates/`，配置位于 `config.yaml`，版本唯一取自 `skill_info.version`。完整初始化创建 `docs/` 与 `docs/plans/`，不默认创建根目录 `skills/`。

## BAC 与输入捕获

默认使用 `bensz-auto-contribution` 的 `bac`，账本默认为 `docs/contribution.bac`。检查 Python 与 `bac`，必要时安装，初始化或验证账本。`--disable-bac` 同时关闭账本和输入捕获。`--bac-file` 必须是项目内路径。

- `auto` 默认安全合并项目内 `.codex/hooks.json` 与 `.claude/settings.json` 的 `UserPromptSubmit` hook，保留原 JSON、顺序和自定义条目，并按稳定命令去重。
- `manual` 不改宿主配置，只在生成文档中提供 `bac input record`、Shell 和本地 MCP 接入协议。
- `off` 不配置 hook，也不要求运行时捕获。只关闭捕获可用 `--disable-bac-input-capture`。
- 宿主先保存原始输入，再用回执中的 `input_event_hash` 关联 AI 理解。公共账本脱敏，授权私有账本可保存原文。密钥、令牌、Cookie 和无关隐私始终禁止写入。
- auto 模式在账本初始化前检查已有 hook JSON。损坏配置不覆盖且不产生部分初始化。随后在临时项目验证原文保存、`recorded_full_text`、幂等重试和 `bac verify`。BAC 尚未提供 `bac input doctor` 时，脚本使用等价本地检查并标明 `doctor: local`。

## 推荐命令

```bash
python3 init-project/scripts/generate.py --auto
python3 init-project/scripts/generate.py --auto --overwrite
python3 init-project/scripts/generate.py --auto --disable-bac
python3 init-project/scripts/generate.py --auto --bac-input-capture-mode manual
python3 init-project/scripts/generate.py --auto --disable-bac-input-capture
```

需要指定项目资料时追加 `--project-name`、`--project-description` 和 `--workflow`。

## 自动流程

1. 校验输出目录。
2. 从 README、标志文件和最多两层目录树分析项目名称、描述、类型和语言。
3. 创建 `docs/`、`docs/plans/`。
4. 按 BAC 配置检查依赖、初始化或验证账本。
5. 按捕获模式执行本地 doctor、hook 合并和临时 smoke test。失败返回非零码，不报告 `capture_ready`。
6. 智能生成或合并 `AGENTS.md`、`CLAUDE.md`，保留用户自定义章节和已有 hook。
7. 按开关生成或更新 `README.md`、`CHANGELOG.md`、`.gitignore`。
8. 输出账本路径、捕获模式、宿主状态、smoke test 和项目分析摘要。


## 合并与安全

已有 `AGENTS.md`、`CLAUDE.md` 或 `.gitignore` 默认保留用户章节、规则和 hook，更新标准部分。历史 `AGENTS.md` 的 `目录结构` 会丢弃，结果不符预期时使用 `--overwrite`。JSON hook 只在项目内以同目录临时文件原子替换。PyYAML 缺失或损坏时使用内置 `.gitignore` 规则。

## 输出与校验

生成 `AGENTS.md`、`CLAUDE.md`，按开关处理 README、CHANGELOG、`.gitignore`，完整模式补齐 `docs/` 与 `docs/plans/`。BAC 使用默认或指定项目内账本。交付前检查必需章节、`@./AGENTS.md`、BAC/捕获状态、hook 幂等、`recorded_full_text`、敏感规则、CHANGELOG 和路径边界。

## 失败与恢复

Windows GBK 等非 UTF-8 控制台只转义不可编码的装饰字符，业务异常和退出码照常传播。BAC 安装、导入、初始化或验证失败时停止并提示 `--disable-bac`。hook JSON 损坏、命令不可执行或 smoke test 失败时不覆盖原配置、不伪装成功，修复后重试。语言检测失败回退简体中文，项目类型无法识别使用通用模板，PyYAML 缺失使用默认配置。

## 约束

<!-- BEGIN COMMON CONSTRAINTS -->
<!-- Source-Hash: sha256:15120201e9e0c7569517261d57ecefb63ac279c26ed13876f8e95b6dc35854d3 -->
<!-- Template-ID: skill-common-constraints; Template-Version: 1; Sync-Policy: exact-block -->

### 公共硬约束

本块由 `docs/templates/skill-common-constraints.md` 统一维护；每个 `SKILL.md` 的 `## 约束` 必须逐字同步本块，不得在副本中改写公共规则。

- 任务需要落盘时，使用唯一的 `./.bensz-api/task-{yyyymmdd-hhmm}-{简短描述}/` 根目录；共享材料放入 `shared/`，Skill 专属材料放入该 Skill 的 `input/`、`output/`、`log/`。
- 正式交付物、源代码和正式计划按项目约定保存，不写入任务工作区；未经授权不覆盖、删除、迁移或远程写入。
- 项目维护变更检查 BAC 可用性并记录需求、AI 产出、工具结果、文件改动和验证摘要；BAC 只做过程审计，不替代署名、责任或合规判断。
- 不记录 API Key、访问令牌、密码、Cookie、环境/凭据文件、私有 Prompt、身份信息、本地用户名、主机名或不必要的大体积原始数据。
- 文件路径必须规范化并限制在授权项目范围内；外部 URL、子进程和网络访问遵循最小权限，防止路径遍历、SSRF 和命令注入。
- Skill 版本唯一记录在自身 `config.yaml:skill_info.version`；公开 API、协议、目录或配置变更同步文档与 `CHANGELOG.md`。
- `bensz-collect-bugs` 是一个 Agent Skill；仅将 Bensz Agent Skill 或 Bensz 基础设施本身的设计缺陷交给它。先脱敏写入 `~/.bensz-skills/bugs/`，当前任务不中断，只有用户明确要求才公开上报，禁止直接修改用户已安装的 Skill 源码。

<!-- End of canonical common constraints. -->
<!-- END COMMON CONSTRAINTS -->
