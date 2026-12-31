---
name: git-commit
description: 当用户明确要求提交 Git 改动、生成 Conventional Commits 提交信息或评估提交拆分方案时使用。
metadata:
  author: Bensz Conan
  short-description: 按项目范围提交 Git 改动或生成 Conventional Commits 信息
  keywords:
    - git-commit
    - git commit
    - conventional commit
    - commit message
category: normal
---

# Git Commit

## 目标

用 Git 分析当前工作区的变更。用户要求提交时，默认创建 **一个 commit** 并自动推送。工作区外的变化只在结束时提醒。仅要求生成信息或评估拆分时只读，不暂存、提交或推送。本技能不负责创建发行版或发布标签。

## 流程

### 输入

读取用户的提交意图、明确指定的目录或文件、宿主提供的当前项目根目录、调用时的原始工作目录和可选参数。按 `config.yaml` 的 `modes` 执行。提交数量和文件范围分别判断，要求拆分不扩大范围，要求提交整个仓库也默认只提交一次。

### 执行步骤

#### 确定工作区和 Git 状态

1. 在切换目录前锁定范围。优先采用用户明确指定的范围，否则用编辑器或宿主的当前项目根目录。宿主未提供时用调用时的原始工作目录。多根工作区无法确定活动项目、路径不明确或跨仓库时先询问，不自行合并。
2. 用 `git -C "<工作区>" rev-parse --is-inside-work-tree`、`--show-toplevel` 和 `--show-prefix` 分别确认工作树、仓库根和工作区前缀。仓库根只用于定位，不能据此向上扩大范围。工作区本身就是仓库根，或用户明确指定全仓时，才按整仓处理。普通的“全部提交”指当前工作区内的全部候选改动。
3. 以下命令默认从锁定的工作区执行，`-- .` 代表该目录及其子目录。指定更小范围时换成经核实的精确路径列表。按路径组件核对归属，拒绝越界路径、借符号链接越界和嵌套仓库。文件名按字面量传参，使用 `git --literal-pathspecs`、`--` 和独立参数或 NUL 分隔，禁止拼接 shell 命令。
4. 不在工作树内则停止并提示选择仓库或按需初始化。检查分支、冲突和进行中的合并、变基或挑拣操作，未完成则保留现场并提示先处理。用 `git symbolic-ref -q HEAD` 区分当前分支与 detached HEAD，后者须提示风险并等确认。没有首个提交的分支也可正常工作。

#### 选择和暂存范围内变更

- 先用仓库根的 `git --no-optional-locks status --porcelain=v1 -z -uall --renames` 检查范围外是否有变化。只取状态和路径，按仓库相对路径核对重命名两端。未暂存移动可能显示为删除和新文件，发现疑似跨界移动或无法安全区分归属时先停止确认，不单独提交移动的一端。范围外变化不参与内容分析、提交信息或拆分。
- 只读检查 `git --no-optional-locks status --porcelain=v1 -z -uall -- .`、`git diff --cached -- .`、`git diff -- .` 和 `git ls-files --others --exclude-standard -z -- .`。只根据**范围内**的暂存情况决定是否补齐。
- 先应用选项和排除项。`--no-all` 只用范围内已有暂存，`--no-untracked` 不自动加入新文件。始终排除敏感文件和任务临时产物，有排除项时用逐项核准的路径替代 `.`。若无符合条件的变更，报告无需提交并提醒范围外变化，立即结束。不得转而提交其他暂存项、创建空提交或推送。
- 仅生成信息或评估分组时，按下文规则只读预览并返回。需要提交时，先从仓库根用 `git diff --cached --raw --no-abbrev --no-renames -z` 记录范围外暂存项的路径、模式和对象 ID，并记下原 HEAD（首提交为无）。
- **自动模式**按范围内暂存情况选择操作，`--no-all` 跳过这一步。
  - 没有已暂存改动时，用 `git add -A -- .` 暂存范围内变更。传入 `--no-untracked` 时改用 `git add -u -- .`。
  - 已有暂存时，保留用户选择的暂存版本，只补齐允许的未跟踪文件（排除同路径已有暂存删除的重建文件）。列表非空时用 `git --literal-pathspecs add -- <精确路径列表>`，不顺带加入其他未暂存修改。
- **审核模式**（`--review`）下，先展示范围内的候选文件，确认暂存方式和是否加入新文件，遵守相同的范围和排除选项，提交前再确认消息。

#### 确定提交数量

默认把选中内容合成一个提交，跨模块、混合类型、改动量大和 `--review` 均不触发拆分。只有用户明确要求分多次提交或接受具体分组方案时，才按组分别执行下文流程。仅在用户要求评估或拆分时参考 `split_thresholds`、功能独立性、类型和可回滚性。每组限定精确路径，不自动拆分同一文件的不同片段。

#### 生成提交信息

仅根据本次选中内容生成消息。多种改动选主类型，正文概括其他要点。

##### 格式规范

遵循 Conventional Commits 规范：

```
[<emoji>] <type>(<scope>)?: <subject>

<body>

<footer>
```

##### 类型（type）

详见 config.yaml 中的 `commit_types` 定义。

##### Emoji 映射（使用 --emoji 时）

详见 config.yaml 中的 `emoji_map` 定义。

##### 自动识别 type 和 scope

**type 自动识别**：根据改动内容自动识别（如新增功能 → feat，修复缺陷 → fix）

**scope 自动识别**：
- 取改动文件的最上层模块名（如改动 `src/auth/login.ts` → scope 为 `auth`）
- 如跨越多个模块，省略 scope（如 `feat: add user feature`）
- 用户可通过 `--scope` 参数覆盖自动识别的 scope

##### 内容要求

- **主题行**：首行 ≤ 72 字符，祈使语气，使用动词开头
- **正文**：
  - 必须在 subject 之后空一行
  - 使用列表格式，每项以 `-` 开头
  - 每项必须使用动词开头的祈使句
  - 禁止使用冒号分隔的格式（如 "Feature: description"）
  - 说明变更的动机、实现要点或影响范围（3 项以内为宜）
- **脚注**：
  - 必须在 Body 之后空一行
  - 破坏性变更：`BREAKING CHANGE: <description>`
  - 其它采用 git trailer 格式（如 `Closes #123`）

##### 破坏性变更检测与处理

**检测规则**（满足任一条件即为破坏性变更）：
- 删除了公开 API（函数、类、方法）
- 修改了公开 API 的签名（参数、返回值）
- 修改了配置文件的格式
- 删除了配置项或改变了配置项的语义
- 数据库 schema 变更（不兼容旧版本）

**处理方式**：
- 在 type 后添加感叹号标记，如 `feat(api)!: redesign authentication API`
- 在脚注中说明 `BREAKING CHANGE: <description>`
- 用户要求拆分时，优先将破坏性变更独立成组

##### 语言选择

按以下优先级**动态检测**提交信息语言：

1. **用户明确指定**：通过 `--lang zh` 或 `--lang en` 参数临时切换语言
2. **选定范围最近 5 次 commit 的主体语言**：
   - 执行 `git log -n 5 --pretty=%s -- .` 获取最近 5 次提交的主题行
   - 统计各语言出现次数，以**多数为准**（如 3 次中文 + 2 次英文 → 使用中文）
   - 平局时（如 2 次 + 2 次 + 1 次其他）优先使用设备默认语言
3. **设备默认语言**（当范围内无提交历史时）：
   - 检测环境变量 `$LANG`（macOS/Linux）或系统语言设置
   - 如检测到 `zh_CN`、`zh_TW`、`zh_HK` 等 → 使用简体中文
   - 其他情况 → 使用英文

**检测示例**：
```bash
# 获取最近 5 次 commit 主题
git log -n 5 --pretty=%s -- .

# 检测设备语言
echo $LANG  # 例如：zh_CN.UTF-8 → 中文；en_US.UTF-8 → 英文
```

#### 隔离暂存内容并提交

暂存区由整个仓库共享。仅限制 `git add` 不足以隔离提交。先从仓库根列出全部暂存路径（`git diff --cached --no-renames --name-only -z`），与本次选中的路径逐项比较。

1. 用 `git write-tree` 取得当前索引快照。**只要存在本次未选的暂存项**（含其他工作区或其他组），必须隔离索引。为本次提交选择一个全新、不存在的临时文件路径，只为下列隔离命令设置绝对路径环境变量 `GIT_INDEX_FILE`，不覆盖真实索引或修改全局环境。
   - 用 `git read-tree HEAD` 初始化临时索引，首提交用 `git read-tree --empty`。
   - 在工作区执行 `git restore --staged --source=<快照树ID> -- .`，仅把选中路径的索引版本复制到临时索引，包括删除。仅提交部分文件、有排除项或分组时，必须将 `.` 替换为本次选中的精确路径。保留相同的临时环境直到完成该次提交。
   - 如果所有暂存内容都已选中，可直接使用真实索引。不得用 `git commit --only <路径>` 代替索引快照，它可能带入同一文件未暂存的片段。
2. 在将要提交的索引中，从仓库根用 `git diff --cached --no-renames --name-only -z` 核对**全部**路径与本组清单一致，再核对选中内容与快照一致，用 `git write-tree` 记下实际待提交树 ID。无差异、出现额外路径、HEAD 或候选内容变化、隔离失败时停止，禁止退回全仓提交。
3. 如用户指定 `--amend`，先确认原提交未推送且不涉及范围外路径。在同一索引环境执行 `git commit -F -`，通过标准输入传入消息，按请求附加 `-S`、`--no-verify`、`--signoff`、`--amend` 等参数。不得使用 `-a`。提交后退出临时环境，用真实索引核查结果。每次显式拆分都以最新 HEAD 为基准重复核验。
4. 从仓库根用 `git diff-tree --root --no-commit-id --no-renames --name-only -r -z HEAD` 核对新提交路径，确认 `git rev-parse "HEAD^{tree}"` 与预期树一致、父提交与原 HEAD 一致、范围外暂存项与原记录一致。`--amend` 改用原 HEAD 与新 HEAD 比较本次增量并核对原父链。异常时停止后续提交和推送。

#### 自动推送

仅在本次有成功提交且全部核验通过后执行。Git 按分支推送，可能包含该分支此前尚未推送的提交。

- **自动模式**：提交成功后直接执行 `git push`（除非传入 `--no-push`）
- **审核模式**：提交成功后询问是否推送
- **推送前检查**：
  - 检查当前分支是否有上游分支：`git rev-parse --abbrev-ref --symbolic-full-name @{u}`
  - 如无上游分支：自动执行 `git push -u origin <branch>` 设置上游并推送
  - 如有上游分支：直接执行 `git push`
- **推送失败处理**：
  - 如推送被拒绝（远程有新提交）：提示用户先拉取（`git pull --rebase`）后再推送
  - 如无推送权限：提示用户检查远程仓库配置

#### 使用参数

##### 模式控制

- `--review`：启用审核模式（在关键决策点暂停，等待用户确认）
- `--no-all`：只提交范围内已有暂存，不自动补齐任何文件
- `--no-untracked`：在自动/审核模式下不自动处理未跟踪文件（避免把“新文件”自动加入暂存区）

##### 提交控制

- `--no-verify`：跳过本地 Git 钩子
- `--no-push`：提交后不自动推送（仅本地提交）
- `--amend`：修补上一次提交（⚠️ 危险操作：仅在未推送的本地分支使用，已推送的分支使用会导致历史不一致）
- `--signoff`：附加 `Signed-off-by` 行

##### 内容控制

- `--emoji`：在提交信息中包含 emoji 前缀
- `--scope <scope>`：指定提交信息中的模块名，不改变文件范围
- `--type <type>`：强制提交类型
- `--lang <zh|en>`：临时指定提交信息语言（覆盖自动检测）

### 输出

#### 输出示例

##### 使用 emoji

```
✨ feat(ui): add user authentication flow

- implement Google and GitHub third-party login
- add user authorization callback handling
- improve login state persistence logic

Closes #42
```

##### 不使用 emoji

```
feat(auth): add OAuth2 login flow

- implement Google and GitHub third-party login
- add user authorization callback handling
- improve login state persistence logic
```

##### 包含破坏性变更

```
feat(api)!: redesign authentication API

- migrate from session-based to JWT authentication
- update all endpoint signatures
- remove deprecated login methods

BREAKING CHANGE: authentication API has been completely redesigned, all clients must update their integration
```

##### 同仓库多项目示例

VS Code 打开 `repo/web/`，`web/` 有多项修改，`repo/api/` 有已暂存和未暂存的文件。用户说“提交 Git 改动”，只为 `web/` 创建一次提交。成功后可回复“已提交并推送 web 的 1 个 commit。工作区外还有变动，已保留原状。”若只有 `api/` 有变化，回复“当前工作区无需提交。工作区外还有变动，未处理。”

### 输出管理

报告实际范围、提交数量、短哈希及消息、钩子和推送结果。结束时只读复查范围外状态。如有变动，简短提醒用户自行处理，不展开文件内容。临时索引放在本任务 `git-commit/output/`，用完仅清理本次创建的临时文件，不将其加入提交。

### 校验

核对默认最多新增一个提交，全部路径在授权范围内，部分暂存与外部暂存保持预期。确认 Conventional Commits 格式、主题不超过 72 字符、正文原则上不超过 3 项。核对实际 hook、commit 和 push 结果，未执行的动作如实标明。

### 失败与恢复

遇到冲突、隔离或核验失败、钩子拒绝、提交或推送失败时保留工作现场，说明已完成的动作和原因。先核对 HEAD，已有成功提交时不重复提交。禁止为隔离或恢复而清空暂存区、操作外部路径、自动 stash、reset 或强推。若确需撤销，先说明影响并征得授权，已推送的提交优先考虑 `git revert`。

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

### Skill 专属约束

#### 重要约束

- **仅使用 Git**：不调用任何包管理器/构建命令
- **尊重钩子**：默认执行本地 Git 钩子；使用 `--no-verify` 可跳过
- **默认推送**：提交成功后默认自动 push；使用 `--no-push` 可跳过
- 只有明确要求提交且本次提交验证通过才进入推送流程。审核模式先询问，传入 `--no-push` 时跳过且不再询问。仅生成信息或评估拆分不得产生提交或推送。
- **不改源码内容**：不改写工作树文件，不暂存、取消暂存或提交工作区外的改动
- **安全提示**：在 rebase/merge 冲突、detached HEAD 等状态下会先提示处理/确认再继续
