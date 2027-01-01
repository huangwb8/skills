# skills - 项目指令

本项目是 **Agent Skills 开发流水线**：用于创建、优化和维护高质量、可复用的 AI Agent Skills。所有技能遵循 [Agent Skills 开放标准](https://agentskills.io)，确保在 Claude Code、OpenAI Codex、Cursor 等多个平台间"编写一次，随处使用"。

**核心价值**：
- 提供标准化的技能开发框架和工作流
- 确保技能质量（安全性、可靠性、通用性）
- 支持有机迭代和持续优化

**兼容平台**：Claude Code、OpenAI Codex、Cursor、GitHub、VS Code、Amp、Letta、Goose（详见 [Agent Skills 官方网站](https://agentskills.io)）。

## 目录结构与边界

- `skills/alpha/<skill-name>/`：可发布、默认安装的成熟 Skill；以自身 `SKILL.md` 为识别边界，可包含专属的 `scripts/`、`references/`、`templates/` 和资源文件。
- `skills/beta/<skill-name>/`：尚未成熟的候选 Skill；不进入默认安装源，仅当用户显式指定 beta 源目录时才处理。
- `skills/alpha/auto-draw-plot/`：该 Skill 属于 BenszAPI 生态，在 BenszAPI 源仓库的 `skills/auto-draw-plot/` 协同开发。本项目不承担其功能开发、测试计划或日常维护，仅托管从外部开发源同步的最新可发布源代码，供公开发布与安装发现。除非人类明确表示要修改 `auto-draw-plot` 的源代码或源文件，否则严禁修改该目录及其内容。
- `packages/<project>/`：独立运行时包边界，拥有自己的项目配置、版本、依赖和测试；不得在包内放置领域 Skill 流程。
- `docs/plans/`：正式计划、迁移说明和治理文档；不得在 Skill 目录内新建 `plans/`。
- `tests/`：面向 `packages/` Python 包核心公开 API 及仓库级公开入口（如安装器）的可执行 smoke/integration 测试脚本；不承载测试计划、报告、artifacts、fixture 或运行缓存。
- `tmp/`：测试脚本运行过程的临时承载目录，可包含测试计划、报告、artifacts、fixture 和日志；Python/pytest/Ruff 等运行缓存统一写入 `.bensz-api/`，不得回写到 `tests/` 或 `tmp/`。
- `./.bensz-api/task-{yyyymmdd-hhmm}-{简短描述}/`：本轮任务的输入、过程产物、日志和验证证据；正式交付物不写入其中。

**目录职责规则**：
- 包内单元测试放在对应 `packages/<project>/tests/`；跨包或仓库公开入口测试脚本放在根级 `tests/`；测试运行产物统一写入根级 `tmp/`。
- Skill 目录内不得新建历史计划、测试夹具或运行缓存目录。
- AI 任务级中间材料遵循下方 `.bensz-api` 工作区协议。

### Python 与工具运行产物归档

本仓库的标准开发与完整运行环境统一为 Python 3.11+；本地完整安装器和 `bensz-skill-kernel` 均不得声明或暗示支持更低版本。`skills/alpha/install-bensz-skills/scripts/bootstrap_install.py` 是唯一例外：它作为只依赖标准库的首次/应急远程引导入口，最低支持 Python 3.8，但这一兼容范围不扩展到本地完整安装器、Kernel 或仓库开发流程。Python 3.8–3.10 环境只能使用 bootstrap 安装生产 Skill；需要本地源码安装、开发或 Kernel 时必须升级到 Python 3.11+。

- Python、pytest、Ruff、mypy、coverage、tox/nox、构建工具和新建/临时虚拟环境产生的运行产物必须集中放在当前项目的 `.bensz-api/` 下，不得在仓库根目录或 `packages/<project>/` 留下同类目录。
- 重点包括但不限于：`.ruff_cache/`、`.pytest_cache/`、`.mypy_cache/`、`__pycache__/`、`.tox/`、`.nox/`、`.coverage`、`coverage.xml`、`htmlcov/`、`*.egg-info/`、临时 `build/`/`dist/`、`.venv/` 和 `venv/`。其中可复用的正式构建交付物仍按项目发布约定保存；已有且可能被用户维护的虚拟环境不得未经确认直接迁移，后续新环境统一使用 `.bensz-api/.venv`。
- 仓库级 pytest 使用 `.bensz-api/.pytest_cache`；Ruff 使用 `.bensz-api/.ruff_cache`；包级配置不得回退到 `packages/<project>/.pytest_cache` 或 `packages/<project>/.ruff_cache`。
- 脚本不得把上述路径硬编码到源码树；优先从项目根目录推导 `.bensz-api`，通过工具原生配置或子进程环境变量（如 `RUFF_CACHE_DIR`、`PYTHONPYCACHEPREFIX`）指定路径，并允许用户显式环境变量覆盖。
- 已有历史缓存可安全清理或迁移；验证时应检查运行前后仓库源码目录没有新生成的缓存目录。

## AI 任务中间文件与 Skill 协作工作区

本节定义仓库统一的 `.bensz-api` 任务工作区协议，为需要落盘的 AI 任务提供统一、可审查且不污染项目交付物的中间文件管理。协议只依赖本文件及当前仓库的目录约定，不要求读取其它仓库、绝对路径或外部说明文档；它也不替代具体业务 Skill 的专业流程。

### 任务根目录与生命周期

- 将"本轮"解释为用户发起的一个逻辑任务，而不是一次 HTTP 请求、模型采样或工具 continuation。
- 开始任务时先检查会话历史：若该逻辑任务已公开声明任务根目录，必须无条件复用并恢复该工作区锁，不得重新计算时间戳、描述或冲突后缀。
- 若尚未声明且确实需要落盘，而准确时间、项目根目录或候选目录冲突状态未知，只允许先做一次不改变项目状态的最小只读引导，确认时间、项目根目录、目录冲突和必要 Skill 可用性；不得读取业务数据、调用 Skill、写文件或开始实现。
- 在正式工作、调用任何 Skill 或写入任何中间文件前，只公开声明一次最终目录：`./.bensz-api/task-{yyyymmdd-hhmm}-{简短描述}/`（同一分钟内冲突时用后缀 `-a`、`-b` 区分）。
- 任务根目录一经公开即锁定为该逻辑任务会话内不可变状态；后续 continuation、重复模板注入、智能路由或 Skill 变化都不得更换、重命名或迁移。新增、移除 Skill 或调整用途只能在原根目录下增删对应子目录，并在下一次相关调用前更新用户。
- 一个逻辑任务只能使用一个任务根目录。小型纯文本回答不产生中间文件时，不创建任务目录。

### Skill 透明度与目录边界

- 首次调用任何 Skill 前，必须通过用户可见进度消息逐项报告准确的 Skill 名称及其具体工作，并说明多个 Skill 的调用顺序或协作关系。
- 没有适用 Skill 时，必须明确告知用户本次不调用 Skill 及原因；不能在交付时追溯性补报或把未调用伪装成已调用。
- 为需要落盘的任务建立 `shared/`，并为每个实际调用的 Skill 建立独立边界；任务共享且与任何 Skill 无关的材料放在 `shared/`，Skill 专属材料只放入对应 Skill 子目录。默认目录树：

  ```text
  ./.bensz-api/task-{yyyymmdd-hhmm}-{简短描述}/
  ├── README.md
  ├── shared/{input,output,log}/
  └── {skill名}/{input,output,log}/
  ```

- 只为实际参与的 Skill 创建子目录；单阶段任务不为未调用的 Skill 预建目录。多阶段任务按依赖顺序在同一根目录下增加 Skill 子目录，并在消费者的 `input/` 中用 Markdown 记录相对来源。

### 输入、输出与归档要求

- `input/` 保存输入、参数快照、来源说明和跨 Skill 引用；`output/` 保存草案、临时输出和供后续阶段消费的中间结果；`log/` 保存命令、验证、错误和决策摘要。
- 任务根目录的 `README.md` 默认汇总任务目标、参与 Skill 与顺序、跨 Skill 来源、关键临时产物、正式交付路径和验证摘要，便于人工审查。
- 只有需要完整审计链路的全流程任务才保留完整输入、输出和日志链；其它任务按需求规模采用最小必要落盘方式。
- 正式交付物、用户明确要求保存的文件、计划文档、项目文档和源代码变更不得默认写入 `.bensz-api`；实施、审查、排查等计划类 Markdown 默认保存到 `./docs/plans/`。
- 交付时列出关键输出路径和必要验证证据，不粘贴大文件全文。

### 失败兜底与安全边界

- 若宿主不支持独立的中间进度消息，使用最早可见消息报告 Skill 使用说明；若全程无法发送，最终交付开头补充实际使用的 Skill、具体工作及宿主限制。
- 若原路径或 `.bensz-api` 创建失败，报告已锁定路径、失败原因和应创建的目录树；不得在同一逻辑任务内切换到第二个任务根目录，应停止写入并请求处理。
- 外部工具或远程站点不可用时，保留本地草案和失败摘要，不上传、不覆盖远程状态。固定目录要求须在对应 Skill 子目录的 `README.md` 中记录映射关系。
- 不得把中间文件散落到项目根目录或覆盖已有文件；远程写入、上传、删除、迁移和覆盖必须获得明确授权。敏感信息禁令见"隐私与敏感信息"一节。
- `bensz-collect-bugs` 是一个 Agent Skill，仅用于记录 Bensz Agent Skill 或 Bensz 基础设施本身的设计缺陷（最小复现、影响范围、workaround），不得用于记录用户项目业务问题，也不得污染用户项目交付物。

### 工作区质量门禁

- 检查首次 Skill 调用前是否已逐项播报"Skill 名称 → 具体工作"，无适用 Skill 时是否说明原因；计划变化时是否在下一次相关调用前更新。
- 确认一个逻辑任务至多使用一个不可变任务根目录，且 `shared` 与各 Skill 的 `input`、`output`、`log` 边界清楚、跨 Skill 来源可追溯、敏感信息已排除。
- 检查流程长度、Skill 数量和落盘规模是否与需求匹配，避免过度执行；验证正式交付物未误写入 `.bensz-api`，必要命令与验证证据已留痕。

## 通用协作规范

### 默认语言

除非用户明确要求其他语言，始终使用简体中文与用户对话及撰写文档/说明。

### 联网与搜索

默认优先使用项目内文件与本地上下文；确需联网获取信息时，优先使用本地搜索工具。仅当本地工具不足以满足需求时再使用其它联网手段，并说明原因与保留关键链接。

### 隐私与敏感信息

不得在任何记录、归档或公开上报内容中保留：API Key、访问令牌、密码、Cookie、本地环境文件、凭据文件、完整私有 Prompt、用户隐私（身份信息、邮箱、私密路径等）或不必要的大体积原始数据。默认不收集本地用户名、主机名、工作目录；公开上报前必须脱敏。

### 贡献记录（BAC）

本项目默认且强制启用 [bensz-auto-contribution](https://github.com/huangwb8/bensz-auto-contribution) 的 `bac` 贡献记录，默认托管文件为 `docs/contribution.bac`。项目协作应使用 `bac` 客观记录需求来源、AI 生成内容、工具执行结果、人工确认、文件改动与验证证据。

- 初始化或维护项目时，必须检查 Python 环境、确认 `bac` 可用，并初始化或验证账本；环境未配置好时按 `init-project` 流程补齐依赖。
- 除非项目负责人明确要求暂时关闭，否则不得跳过 BAC 依赖检查、安装、账本初始化或贡献记录。
- BAC 仅用于过程记录和辅助审计，不替代最终署名、责任或合规判断；敏感信息禁令遵循"隐私与敏感信息"一节。

### 修改规范与边界

- 先读取足够上下文，明确输入、输出、兼容性和安全边界，再进行最小范围修改。
- 涉及代码开发或修改时，必须充分考虑 **macOS、Linux、Windows** 的跨操作系统兼容性，覆盖脚本、安装器、运行时包及测试代码；不得把当前开发系统的行为视为所有平台的默认行为。
- 优先采用跨平台标准库和 API；重点检查路径分隔符、盘符与大小写、编码与换行、命令和可执行文件发现、Shell 语法、文件权限与锁、进程及信号行为、依赖可用性。确需平台专属能力时，显式检测平台或能力，提供适用的替代方案或清晰的受限说明，不硬编码单一系统路径或命令假设。
- 按变更风险验证受影响的平台差异；具备条件时执行对应平台的实际测试。无法运行的平台须明确标记未验证，并说明已做的静态检查或模拟测试及其局限，不得以单平台通过宣称三平台兼容。
- 按需使用专门 Skill 或多代理协作；协作结果必须回收、复核并由主流程统一验证。
- 不得遗留已知缺陷，不得以无关重构扩大变更范围，不得破坏既有功能。
- `skills/alpha/auto-draw-plot/` 永远不得修改；唯一例外是人类明确表示要修改 `auto-draw-plot` 的源代码或源文件。本项目仅托管该 Skill 的源代码，不是其开发源项目。
- 修改代码后运行与风险匹配的构建、静态检查或测试，并把验证证据写入变更记录。
- 默认只修改 `skills/alpha/`、`skills/beta/` 与其配套的 `packages/`、`docs/`、`tests/`；`AGENTS.md`、`CLAUDE.md`、`CHANGELOG.md` 和 `docs/contribution.bac` 属于项目治理文件，可在遵守本文件变更记录与 BAC 规则的前提下修改；扩展到其它范围需用户明确授权。
- 修改技能时，优先做语义重排和最小增量修改，保留用户自定义内容；当用户明确要求规范化正文时，允许重构标题和段落位置，但不得用模板壳包裹旧正文，也不得把旧正文整体移到附录来规避重排。

## 核心工作流

当用户提出 Skills 开发相关需求时：

- **任务理解**：理解用户的真实需求和意图，确认任务范围和预期输出，识别可能的依赖和约束。
- **执行流程**：需求确认 → 内容规划 → 撰写/实现 → 校审与测试 → 发布/安装。
- **输出规范**：代码变更遵循项目现有风格，文档更新保持一致性，测试覆盖符合项目标准。

### 对象化最小流程

- **Skill**：读取现有 `SKILL.md`、`config.yaml`、脚本和必要 references → 确认触发边界与输入输出 → 最小修改 → 静态一致性检查 → 轻量测试 → README、CHANGELOG 和 BAC 同步；影响安装发现时再运行安装器回归。
- **Verifier/State 设计与落地（按需）**：开发者明确把目标 Skill 交给 `skills/alpha/verifier-state-architect` 设计/接入时，该 Skill 默认完成删除影响测试、Kernel 复用/提炼判断、最小设计及授权范围内的本地实现；计划先保存到 `docs/plans/` 供 AI 连续执行和人类事后审查，不等待人工审批计划。明确“仅计划/不修改源码”或只读审查时不实现。
- **Verifier/State 实现**：仅在开发者明确要求采用组件时执行，以该 Skill 的计划、下方最小门禁及托管/Kernel/ID 文档为依据；不默认修改 Kernel、系统级安装副本或远程状态，未完成实际验证不得宣称接入生效。

### 状态机与验证器的可选性

状态机、Verifier 及其 Pack/Gate 集成不是普通 Skill 开发的默认必需项。只有开发者在当前任务中明确表示需要使用状态机或验证器时，才纳入相应流程、运行时声明、Pack 资产和专门测试；未明确要求时按普通 Skill 的最小流程处理，不得因仓库已有 Kernel、Pack 或示例而自动接入。由于这两类基础设施仍处于活跃开发阶段、成熟度和兼容性尚在演进，决定采用前应评估实际收益、失败风险与回退方案。

详细字段表和长示例应下沉到 `docs/`；`AGENTS.md` 只保留不可违反的边界、门禁和入口，避免规范与实现长期双写漂移。

新建或修改 Skill 专用 Verifier / State 的托管布局、索引或契约时，必须遵循 [`skills/alpha/verifier-state-architect/references/skill-pack-hosting.md`](skills/alpha/verifier-state-architect/references/skill-pack-hosting.md)。该文件是托管规范的唯一维护入口，统一维护目录、声明与发现、兼容边界和验收要求；`AGENTS.md`、`docs/` 和其它参考只引用它，不保留规范副本。修改规范时同步受影响的检查脚本与引用，规范随该 Skill 发布和安装。

### State/Verifier 共用底层与个性化适配

State 与 Verifier 是两类不同的领域对象，但遵循同一个基本设计逻辑：**共享通用底层，保留个性化上层**。

- **应共享的底层能力**：Contract Pack 目录发现、索引与版本/alias 解析、Markdown 契约加载与哈希、`script`/`agent`/`human` 组件执行边界、证据快照、结果归一化、超时/错误/不确定性处理、敏感信息脱敏、运行身份绑定和事件审计。现有 `packs.py` 是这层的基础；后续扩展应优先在共享层增量提炼，不为 State 或 Verifier 各建一套平行执行框架。
- **必须保留的个性化能力**：State 负责阶段含义、进入/离开条件、状态转移、invariant 和状态快照；Verifier 负责 subject/evidence 命题、组件结果汇总、verdict、required/advisory 与 Gate。共享执行器不得把这些领域语义混入同一个通用结果对象或 Kernel reducer。
- **自然语言、脚本与混合方式均适用两者**：一个 Pack 可以只有自然语言契约，由 Agent 执行；也可以只有确定性 helper；也可以按功能组合脚本、Agent 和人工复核。选择哪种方式由 Pack 的验证/阶段功能决定，不得因为对象名称是 State 或 Verifier 就预设只能使用某一种执行方式。
- **新增能力的审查顺序**：先判断能力是否属于 State/Verifier 共用的执行、证据或审计基础设施；若是，提炼到共享 Pack 层；若只表达状态迁移或验证命题，再放入相应适配器。只有独立注册、版本化且跨场景复用的组件才提升为顶层 Pack/Verifier/State。
- **文档与实现必须同步表达该边界**：`STATE.md`、`VERIFIER.md` 负责个性化契约，`index.json` 和共享运行协议负责机器可读执行元数据；计划、README、教程和测试不得把某一方的实现细节误写成另一方的通用规则。

### BSK 与 State / Verifier Pack 的职责边界

`bensz-skill-kernel`（BSK）只托管 State 与 Verifier 共用的最底层运行基础设施，不托管单个 State 或 Verifier 的个性化判断逻辑。BSK 的职责包括 Pack 目录发现、`index.json` 解析、ID/version/alias 校验、Markdown 契约加载、package data 分发、JSON stdio 执行边界、组件执行计划、hash 绑定、handoff/result 绑定、evidence 快照、状态/判定枚举归一化、Gate 聚合、事件审计与可重放运行协议。

单个 Verifier 的验证命题、判定规则、facts/findings 结构、证据解释、脚本实现、agent/human 执行说明和失败边界，必须优先放在该 Verifier 自己的目录中，例如 `verifiers/<verifier-name>/VERIFIER.md`、`verifiers/<verifier-name>/scripts/`、`verifiers/<verifier-name>/references/`。单个 State 的阶段语义、进入/离开条件、状态转移、invariant、快照字段、脚本实现和人工介入说明，也必须优先放在该 State 自己的目录中，例如 `states/<state-name>/STATE.md`、`states/<state-name>/scripts/`、`states/<state-name>/references/`。

不得因为多个 Pack 都是“简单规则”就把它们集中写入 BSK 的中央 dispatcher、巨大 `if name == ...` 分发函数或按 Pack 名称切换业务语义的共享模块。只有确实跨 State 与 Verifier 复用、且不表达任何具体阶段/验证命题含义的能力，才可以提升到 BSK 共享层；例如请求拆分、evidence 映射、结果包装、stdio main、路径安全解析、hash 计算、组件绑定校验等。

判断一段代码是否应进入 BSK，必须先通过以下门禁：

- 若删除某个具体 Verifier 或 State 后，这段代码就失去主要意义，则它属于该 Pack 自己的子目录。
- 若代码需要知道具体 verifier/state 名称、具体 finding ID、具体 required field、具体状态边或具体业务判定，则它不属于 BSK 共享层。
- 若代码只处理通用协议、存储、执行、绑定、审计、序列化或安全边界，并可被多个 Pack 无语义差异地复用，才可以放入 BSK。
- 新增 State / Verifier 时，默认新建或修改对应 Pack 子目录；不得先修改 Kernel 中央逻辑，除非发现的是通用运行能力缺口。

State 与 Verifier 可以共享同一种 Pack 托管和执行底座，但语义适配必须分层：State 表达生命周期阶段、转移和 invariant；Verifier 表达验证命题、证据、verdict 和 Gate。共享执行器不得把两者的领域语义混成一个通用对象，也不得让 BSK 通过硬编码 Pack 名称承担具体 State 或 Verifier 的判断职责。

### State 与 Verifier Pack 模块化与热插拔边界

State 与 Verifier 的领域功能不同，但采用相同的能力包架构：`states/<state>/`、`verifiers/<verifier>/` 或 Skill 自有的 `references/states/<state>/`、`references/verifiers/<verifier>/` 是独立 Pack 边界；BSK 是这些能力包的发现、加载、执行和审计底座，不是状态业务逻辑或验证命题的宿主。

- 内置 State 与 Verifier 集合均保持扁平布局；`runtime`、`workspace`、领域类型等差异通过 canonical ID、`kind`、`classification` 和 `tags` 表达，不因概念分类新增中间目录，除非项目负责人明确要求整体迁移。
- 每个 State 子目录应承载该状态的大部分特色功能：`STATE.md` 写阶段语义、入口/离开条件、证据和转移解释；确定性检查放在本状态目录的 `scripts/` 或索引声明的组件中；需要 Agent/人工判断时通过 `components`、handoff 和证据契约表达。
- 每个 Verifier 子目录应承载该验证能力的大部分特色功能：`VERIFIER.md` 写验证命题、输入证据、判定与失败边界；确定性规则、事实收集和专属适配放在本 Verifier 的 `scripts/`、`references/` 或索引声明的组件中；需要 Agent/人工判断时同样通过 `components`、handoff 和证据契约表达。
- BSK 的职责以上一节为准；热插拔不得绕过统一的发现、身份、执行、证据绑定、资源限制和审计协议，也不得把 State/Verifier 领域语义下沉到共享加载器或执行器。
- 新增普通 State 或 Verifier 时，默认只新增或修改对应 Pack、所属集合的 `index.json` 和目标 Skill 的 `config.yaml.runtime` 声明，不修改 BSK 系统代码；若必须改 BSK，必须证明该能力是跨多个不相邻 State/Verifier/Skill 复用的基础设施，而不是某个阶段或验证命题的领域规则。
- `runtime.py` 的生命周期 reducer 是稳定、可重放的最小系统投影例外，不承载领域状态扩展；修改内置 runtime 状态或转移时，必须同步 State Pack 契约并运行一致性测试，防止硬编码投影与 Pack 声明漂移。
- Verifier 的通用结果适配和 Gate 聚合可以由 BSK 提供，但只能依据组件的标准字段、`required`/`advisory` 及稳定判定枚举工作；具体 verifier ID、finding ID、required field、证据含义或领域放行规则必须留在对应 Pack 或消费方声明中。修改通用聚合语义时，必须同步 Verifier 契约、事件协议和重放测试。

### Skill 与 BSK 的出品前集成验收

开发或修改涉及 BSK 配合的 Skill 时，交付前必须按实际接入能力与变更风险完成以下检查；不因此要求普通 Skill 接入 State/Verifier，也不为验收新增无实际收益的组件。托管、声明及执行细节沿用上述托管规范。

- **职责与复用**：对照 BSK 现有公开能力，复用通用底层，不另建平行执行器、Gate 或账本；领域规则留在 Skill/Pack，必要的业务编排可保留在 Skill。
- **声明与执行**：核对配置、索引、契约和真实入口一致，状态与验证命题能表达实际业务要求；验证结果必须由后续动作消费，required 未通过或缺失不得放行，advisory 不误阻塞，并检查受控动作是否存在绕过门禁的路径。可发现、可加载或进程退出成功均不等于接入生效。
- **证据与恢复**：核对结果与当前产物、契约及运行身份绑定；产物变更、错绑结果和旧 attempt 不得沿用无效通过。按需验证失败、超时、中断恢复、幂等及事件重放，防止静默放行或重复副作用。
- **安装与边界**：从临时安装副本及无关工作目录验证资源完整、运行时符合托管规范，无开发路径依赖、源码回写或敏感信息泄露；核对路径、子进程及副作用授权边界，不将 BSK 协议门禁宣称为宿主强制拦截或系统沙箱。
- **验收证据**：至少取得成功链路及关键失败反例的实际执行证据，逐项标记通过、失败、未验证或不适用并说明原因，写入变更记录与 BAC；静态检查不能替代运行验证，合成结果不能冒充真实 Agent/人工执行，集成通过不能替代业务质量验收。适用的必需检查失败或未验证时，不得宣称已通过出品验收。

### `VERIFIER.md` 轻量正文骨架

新建或修改 `VERIFIER.md` 时，正文必须依次包含 `## Verification target`、`## Inputs and evidence`、`## Execution`、`## Output and verdicts`、`## Failure and boundaries`；每段都要写入该 Verifier 的真实契约，不得使用空占位或用模板壳包裹旧正文。完整写作提示以 [`docs/templates/verifier-body.md`](docs/templates/verifier-body.md) 为单一维护入口。

带 `index.json` 的 Pack 必须以索引作为 ID、版本、分类、标签、alias、执行模式、保证等级和组件计划的单一来源，`VERIFIER.md` 不重复这些机器元数据；无索引的兼容 Pack 才在 frontmatter 声明身份。迁移后须逐文件对照脚本或 Agent/人工执行契约，核对输入证据、判定枚举、失败/不确定性与副作用边界；结构检查通过不能代替语义复核。

## Kernel 包开发

`packages/bensz-skill-kernel/` 是独立 Python 包。包的公开 API、CLI 和目录化 Pack 资产必须同时保持可发现、可重放和向后兼容。

- Python 版本、包版本、依赖和入口以 `packages/bensz-skill-kernel/pyproject.toml` 为准；运行时仅引入读取 Skill `config.yaml` 所需的 PyYAML，其余能力保持标准库实现，测试依赖不得进入运行时依赖。
- 修改公开 API、CLI 参数、JSON 协议、事件字段、错误类型或退出码时，先判断兼容性，再同步 README、`docs/`、示例和 CHANGELOG；不得只修改实现而留下过时契约。
- 如本次修改涉及 `states/**`、`verifiers/**` 等包内 Markdown、JSON 或脚本资产，必须将其纳入 `pyproject.toml` 的 package data，并用安装后环境验证仍可发现。
- 如本次修改涉及状态或验证运行时，事件和状态投影必须可重放；时间、哈希和 JSON 序列化保持确定性。错误处理应提供稳定的错误类别或状态，不以异常文本作为调用方契约。
- 包内单元测试放在 `packages/bensz-skill-kernel/tests/`；根级 `tests/` 仅用于仓库公开入口或跨包集成测试。测试运行产物统一写入 `tmp/`，不得写入源码或测试目录。

## `awesome-code` 子 Agent 例外

`skills/alpha/awesome-code/agents/` 及其下级目录属于 `skills/alpha/awesome-code` 的内部子 Agent，不是可独立发布、安装或版本化的正式 Skill。其 `SKILL.md` 仅作为 Agent 工作契约使用：

- 不要求 `config.yaml`、Skill 版本号、`skill_info.version`、README、CHANGELOG 或正式 Skill 的发布元数据。
- 不要求包含 `docs/templates/skill-common-constraints.md` 生成的公共硬约束块，也不要求严格遵守下方正式 Skill 的固定正文骨架、模板副本哈希或结构检查器 strict 门禁。
- 可以按子 Agent 的实际职责自由组织 `SKILL.md`、`references/`、`scripts/` 和其它专属资产，但仍须遵守本文件中的安全、隐私、路径、未授权远程写入和用户项目边界要求。
- 子 Agent 的专属流程、参考资料和脚本由父级 `awesome-code` Skill 负责发现与调用；只有将其提升为独立发布 Skill 时，才重新适用正式 Skill 的完整开发规范。

## Skill 开发

### 高质量技能开发原则

**专家可读性与最小充分表达（Less is More）**

用最少的必要信息传递专家判断。领域专家读完 `SKILL.md` 正文，应能迅速说清任务目标、关键步骤、取舍依据和验收标准。

- 优先写领域特有的判断原则和项目要求，省去 AI 已掌握的常识与常规操作。能用一条原则说清的，避免穷举情形。新增限制或例外须有业务需求、已知失败模式或安全风险作为依据。
- 默认省略示例。仅在需要消除歧义或明确特殊格式时，选用尽量少的代表性示例。
- 影响正确性、安全性或可复现性的细节要写足。低频查阅的资料按需放入 `references/`，在正文说明何时查阅。无需为填满章节扩写，也不设字数或压缩比例目标。

**硬编码/AI 功能规划**——合理划分确定性与灵活性的边界：
- 确定性操作（文件解析、数据验证、格式转换）硬编码到 `scripts/`，避免 AI 反复编写相同逻辑
- 启发式判断（需求理解、方案设计、内容生成）交给 AI 动态处理
- 可配置参数（阈值、路径、模板、选项）集中到 `config.yaml`，避免硬编码会变化的业务逻辑

**Skill 脚本路径感知**：skill 安装到 `~/.claude/skills/` 或 `~/.codex/skills/` 后，脚本须基于 `Path(__file__).resolve()` 计算自身根目录（如 `parents[1]`）来访问 `config.yaml`、`assets/`、`references/`；禁止使用 `Path.cwd()`（返回用户工作目录而非 skill 目录）和硬编码绝对路径；跨平台使用 `Path` 对象并显式 `encoding="utf-8"`。

**多轮 AI 自检 + 人类监督 + 轻量测试**：建立可重复的优化循环——AI 自检（静态分析、代码-文档一致性、逻辑推演）→ 人类审查关键决策和变更范围 → 轻量测试验证核心功能（非全面测试，产物按目录约定写入 `tmp/`）→ 在 CHANGELOG.md 记录结果 → 根据测试结果迭代。

**冗余残留错误检查**：每次更新主动清理——合并重复逻辑或相似代码；删除功能后全局搜索并彻底清理引用；保持 YAML frontmatter、SKILL.md、config.yaml 三者一致；版本号只记录在 config.yaml，不在 SKILL.md、README.md 冗余记录；移除未被引用的文件或定义，定期清理 `references/` 中过时的参考文档。

**安全性检查**：检查输入验证（注入攻击、路径遍历）、路径处理规范化（文件路径使用正斜杠，用户提供的路径验证在项目范围内）、敏感信息不泄露到日志或错误消息、文件操作权限合理、网络/系统调用安全（SSRF、命令注入）；脚本错误处理要明确，不推诿给 AI 猜测。

**过度设计与通用性检查**：用 YAGNI/KISS/奥卡姆剃刀审视每个设计决策——只实现当前明确需要的功能，优先最直观的方案，提供合理默认值，不为"未来可能用到"预留扩展点；避免硬编码会过时的时间（用"当前版本"而非具体年份）、场景、平台或语言假设，如需限定场景写入 YAML `description` 而非工作流，提供扩展机制而非写死配置。

### 技能开发流程

**需求确认**：
- 阅读 Prompts.md，确认是否属于"创建/优化 skill"
- 获取 `skill_name`（用户指定或自取 1-3 个候选）

**创建结构**：
- 创建 `{skill_name}/` 目录
- 生成 `SKILL.md`（包含 YAML frontmatter；必须包含 `metadata.author: Bensz Conan`）
- SKILL.md 中必须包含 `bensz-collect-bugs` 约束章节，并明确它是一个用于缺陷留痕与按需上报的 Agent Skill：
  - **适用范围**：仅处理 Bensz Agent Skill 或 Bensz 基础设施本身的设计缺陷（流程漏判、输入契约不完整、环境假设错误等），排除用户数据有误、第三方服务抖动、用户主动改源码、模型偶发波动
  - **隐私保护**：遵循"隐私与敏感信息"一节；默认不收集本地用户名、主机名、工作目录，公开上报前必须脱敏
  - **本地优先**：bug 先记录到 `~/.bensz-skills/bugs/`，当前任务不中断；仅在用户明确要求时才通过本机 `gh` 公开上报（不 clone 仓库，用 `gh api` 按文件路径创建）
  - **禁止就地修 bug**：严禁直接修改用户本地已安装 skills 的源代码来"顺手修 bug"
- 按需添加 `config.yaml`、`scripts/`、`references/`、`assets/`

**质量检查**：按上述原则运行静态自检。对正文和参考资料做**删除测试**。删掉这条规则、步骤或示例，AI 会在哪里做错，专家会更难审查什么？说不出具体影响的，优先合并或删除。保留规定的章节和公共约束块。

**生成用户文档**：
- 使用 `write-readme` skill 生成用户友好的 README.md：README.md 面向使用者说明如何触发和使用技能，SKILL.md 面向 AI 定义执行规范和工作流
- 首次生成时，使用 which-model skill 为 README.md 添加 WHICHMODEL 章节，记录模型选择最佳实践

**测试验证**：按"目录职责规则"在对应 `packages/<project>/tests/` 编写或运行包内测试；仅仓库公开入口和跨包集成测试放在根级 `tests/`。

**系统安装**：运行 `python3 skills/alpha/install-bensz-skills/scripts/install.py`，验证技能在任意项目中可被发现。

### SKILL.md 标准结构

每个 skill 必须包含 `SKILL.md` 文件，格式如下：

```yaml
---
name: skill-name
description: Brief description of what this Skill does and when to use it
metadata:
  author: Bensz Conan
---

# Skill Title（Markdown body）

[技能说明、工作流程、使用指南等]
```

`description` 只说明核心用途和触发条件。文件名、命令参数等细节仅在影响触发判断时写入。正文按下述骨架说明完整执行契约，详细参数以 `config.yaml` 为准。修改时检查触发边界是否完整、两处是否重复，以及执行所需的信息能否从正文直接获得或按明确指引查到。

#### 正文固定骨架（新建或修改 Skill 必须遵守）

正文一级章节按以下顺序组织：

```markdown
## 目标
## 流程
### 输入
### 执行步骤
### 输出
### 输出管理
### 校验
### 失败与恢复
## 控制（按需）
## 约束
```

- `目标` 必须说明用途、触发边界和不负责的范围。
- `流程` 必须包含上述六个三级（`###`）章节，分别说明输入、执行、输出、产物管理、校验和失败恢复。
- `控制` 仅在 `config.yaml` 显式声明 State、Verifier、Gate、Pack 或其它治理组件时出现，并说明组件、调用时机、证据、通过条件和人工介入；普通 Skill 不得因存在 `references/` 目录而被误判为需要控制组件。
- `约束` 必须直接包含由 [`docs/templates/skill-common-constraints.md`](docs/templates/skill-common-constraints.md) 生成的 `BEGIN/END COMMON CONSTRAINTS` 公共块；不得手工改写块内内容。使用根级 [`tests/sync_skill_constraints.py`](tests/sync_skill_constraints.py) 批量同步，使用根级结构检查器校验哈希；Skill 专属限制放在块后的 `### Skill 专属约束`。
- 四段式正文模板见 [`docs/templates/skill-body.md`](docs/templates/skill-body.md)。模板是维护入口；Skill `references/` 副本须记录 `Template-ID` 和 `Source-Hash`，由根级结构检查器验证同步关系。

#### 正文规范化的语义重构门禁

正文规范化不是“加壳过检查”，而是把既有契约重新编排到目标章节。执行迁移时必须遵守：

- 迁移前逐个 Skill 梳理原有内容与新章节的对应关系。保留有效业务规则、判断依据、公开接口（含命令与参数）、安全边界和失败处理。可合并重复说明、删除多余示例。若关键信息只在示例中出现，先将其写成明确规则或保留该示例。
- `docs/templates/skill-body.md` 只提供章节接口和写作提示，不能整段复制为 Skill 正文；模板中的 `{Skill 标题}`、“说明 Skill 的用途”等占位说明必须被真实、Skill 专属内容替换。
- 将保留的内容按语义归入对应章节，禁止把旧正文整体移至附录或 `references/` 规避重排。
- 固定章节下的内容必须回答该 Skill 的真实问题，不能用“沿用原正文”“按现有规则执行”“输出由配置决定”等空泛句子代替已有契约；若原文确实没有该信息，应明确写“本 Skill 不产生该类产物/不支持该路径”，而不是填充模板话术。
- 完成后必须逐 Skill 阅读 diff，至少核对 frontmatter、触发边界、脚本/CLI、配置键、输出路径、State/Verifier ID、安全限制和失败恢复；结构检查通过不能替代语义复核。发现语义遗漏时，回退该 Skill 的迁移，不以“检查器通过”为完成条件。

#### 结构检查与渐进迁移

使用根级 `tests/check_skill_structure.py` 扫描 `skills/alpha/` 和 `skills/beta/`。默认 `--mode report` 只生成缺项清单，适合历史 Skill；新建或已迁移 Skill 使用 `--mode strict` 作为发布门禁。检查器至少验证 frontmatter、章节顺序、流程子章节、公共约束摘要、引用存在性和模板副本哈希。迁移应先报告、再按高频/基础 Skill 小范围调整，保持领域语义不变；报告稳定后再将 strict 接入 CI 或安装前门禁。该检查器是仓库级 Skill 治理测试，不属于任何单个业务 Skill。

#### 专题文档入口

| Skill 场景 | 规范入口 | `AGENTS.md` 职责 |
| --- | --- | --- |
| 中间文件、任务目录、证据和日志 | [`docs/bensz-api-workspace.md`](docs/bensz-api-workspace.md) | 要求统一任务根与敏感信息边界 |
| State、Verifier、Gate 协作 | [`docs/bsk-tutorial.md`](docs/bsk-tutorial.md) | 仅在显式采用时启用，并保持 State/Verifier 分层 |
| State ID / Verifier ID | [`docs/state-id-naming.md`](docs/state-id-naming.md)、[`docs/verifier-id-naming.md`](docs/verifier-id-naming.md) | 采用控制组件时执行 canonical/alias 门禁 |
| `VERIFIER.md` 正文骨架 | [`docs/templates/verifier-body.md`](docs/templates/verifier-body.md) | 固定最小章节顺序、索引分工与语义迁移门禁 |
| 公共 Skill 约束 | [`docs/templates/skill-common-constraints.md`](docs/templates/skill-common-constraints.md) | 规定模板来源、摘要和同步检查 |

### 系统级安装

本仓库的 skills 默认只在"当前 workdir 位于本仓库"时更容易被发现；要确保它们在**任意项目/对话**里都可用，需要将 skills **复制安装**到系统级目录（不使用软链接）。

系统级安装通过两个安装入口实现，二者必须保持业务逻辑对齐：

- **本地开发版**：`skills/alpha/install-bensz-skills/scripts/install.py`，从 `skills/alpha/` 复制安装，功能完整（i18n、配置化、`--skill` 过滤等），是安装逻辑的**单一真理来源**。
- **标准库 bootstrap 版**：`skills/alpha/install-bensz-skills/scripts/bootstrap_install.py`，从 GitHub 拉取 zip 远程安装，仅依赖 Python 标准库，作为本地安装器的远程引导入口。

⚠️ **强制联动**：当 `install-bensz-skills` 发生业务逻辑变更（安装流程、版本控制策略、命令行参数、目标目录约定、manifest 格式等）时，必须检查 `bootstrap_install.py` 是否需要同步对齐，保证两者对 alpha 默认源、manifest 和安装目标的可观测行为一致；仅 Git 缓存与远程拉取实现允许不同。

## Verifier、State 与 Pack 的最小实现门禁

Verifier 使用 `owner.domain.capability`，State 使用 `owner.machine.state`；版本独立维护，重命名使用唯一 `aliases`，历史事件/快照不改写。详细命名规则见 [`docs/verifier-id-naming.md`](docs/verifier-id-naming.md) 与 [`docs/state-id-naming.md`](docs/state-id-naming.md)。

Verifier Pack、内部 Rule/Prompt、输入 Adapter 和运行实例使用不同层级的标识；只有独立注册、版本化和复用的组件才提升为顶层 Verifier。修改命名或契约时同步相关 Kernel、Skill、文档、测试和 `CHANGELOG.md`，并验证 canonical/alias 两条解析路径。

### State ID 与迁移约束

仓库内所有新状态必须遵循 [`docs/state-id-naming.md`](docs/state-id-naming.md)：canonical ID 使用 `owner.machine.state` 格式，官方内置 owner 为 `bensz`，全小写 kebab-case，版本独立记录在 `version`。State ID 描述稳定状态节点，不表示 transition 动作、事件、helper、Verifier 或运行实例；状态 `kind` 也不得写入 ID。

`initial_state`、允许状态集合、入口条件和迁移边引用 canonical State ID；发布后的重命名使用唯一 `aliases`，历史事件/快照不改写，修改契约时同步 Kernel、Skill、文档、测试和 `CHANGELOG.md`。

Pack 的详细设计与审查由 `skills/alpha/verifier-state-architect` 负责；本节只保留实现时不可违反的边界。

### Verifier Pack（仅在显式采用 Verifier 时适用）

- Verifier Pack 至少包含契约文件并与索引一致；可执行入口遵循 JSON-stdio，结果枚举、只读/副作用和超时边界遵循 Kernel 协议。

### State Pack（仅在显式采用状态机时适用）

- State Pack 至少包含状态契约并与索引一致；只有满足契约的成功检查才能持久化转移，领域规则不得写入 Kernel reducer。
- 一份完整的阶段型 `STATE.md` 至少包含以下内容：
  - **状态含义**：说明该阶段已经成立的事实、负责范围，以及它不代表的动作或结果。
  - **进入条件**：列出进入前必须满足的前置条件，并区分 Kernel 可检查的条件与需要 Agent、Adapter、Verifier 或人工确认的条件。
  - **Agent 行动**：说明 Agent 在该阶段必须执行的工作、允许读取/写入的范围、应调用的工具或 Verifier；若只提供状态标记，必须明确写明“无 Agent 操作”。
  - **输入与证据**：说明必需输入、产物、证据引用、快照或事件，以及每项证据由谁产生。
  - **离开条件**：给出可观察、可验收的完成条件，并分别说明成功、失败、不确定、等待或取消时的处理；不能只写“工作完成”或“检查通过”。
  - **转移指引**：解释 frontmatter `transitions` 中每个目标状态的触发条件；正文不得声明未列出的目标，终态必须明确说明没有后继状态。
  - **失败、恢复与回滚**：说明失败证据如何保留、是否允许重试、恢复从哪里开始，以及是否需要新的 run/attempt。
  - **边界与执行归属**：明确哪些内容由 Kernel、helper、Adapter、Agent 或人工执行；自然语言要求未被 Kernel 实现时不得暗示已自动执行。
- 内置系统 State 即使保持领域中立，也必须按上述模板写清“阶段手册”与“通用边界”；领域 Skill 的具体动作仍放在 Skill 自有 State/`SKILL.md`，不得把领域规则硬编码进 Kernel reducer。

### 索引与安全门禁（仅在本次任务涉及 Pack 时适用）

提交前检查索引/契约/入口一致性、canonical/alias 解析、非法输入/超时/越界路径和脱敏；网络、子进程与文件访问遵循最小权限及 SSRF/命令注入防护。

## 变更类型、版本与验证矩阵

| 变更类型 | 版本策略 | 最低验证 |
|---|---|---|
| 文案或实现修复，判断/协议不变 | patch | 原有测试、契约和索引检查 |
| 新增可选字段、证据、标签或迁移能力 | minor | 新旧输入兼容、CLI 和索引测试 |
| 修改输入契约、结果语义、Gate 或迁移边 | major | 迁移说明、回放、兼容和全量测试 |
| canonical ID 重命名 | 新 ID + alias | canonical/alias 双路径，历史事件不改写 |
| 删除字段、State 或 Verifier | major | deprecation、迁移和失败路径测试 |

上表用于评估变更影响与验证范围，不构成 AI 修改版本号的授权；Skill 版本的修改权限以下方“版本号 Single Source of Truth”为准，是否属于较大更新由人类用户判断。

版本来源必须保持分层：Kernel 包版本来自 `packages/bensz-skill-kernel/pyproject.toml`，Skill 版本来自各自 `config.yaml:skill_info.version`，Pack 版本来自对应 `index.json` 或兼容 frontmatter，仓库版本来自 Git tag。

涉及 Kernel、CLI、协议或 Pack 资产的变更，至少运行包内 pytest、Pack discovery/index 一致性、canonical/alias、非法 JSON/超时/越界路径和安装后 package-data 检查；涉及 Skill 安装发现时，再运行安装器回归测试。验证产物写入 `tmp/` 或当前任务工作区，不写入 `tests/` 和 Skill 源目录。

## 变更记录与版本号

**强制规则**：凡是项目更新，必须统一在 `CHANGELOG.md` 记录。记录范围：
- 项目指令文件（CLAUDE.md、AGENTS.md）的任何修改
- 项目结构变更（新增/删除/重命名目录或关键文件）
- 核心工作流程调整
- 工程原则变更
- 影响项目行为的重要配置变更

**记录时机**：修改前先在 `[Unreleased]` 部分草拟，修改后完善变更描述与影响范围，发布时将 `[Unreleased]` 内容移至具体版本号下。

**记录格式**：遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)：

```markdown
## [版本号] - YYYY-MM-DD

### Added（新增）
- 新增了 XXX 功能/章节：用途是 YYY

### Changed（变更）
- 修改了 XXX 章节：原因是 YYY，具体变更内容是 ZZZ

### Fixed（修复）
- 修复了 XXX 问题：表现是 YYY，修复方式是 ZZZ
```

**版本号 Single Source of Truth**：

下述 Skill 版本格式与 AI 修改权限仅适用于 `skills/alpha/`、`skills/beta/` 中正式 Agent Skill 的 `config.yaml:skill_info.version`，不适用于本项目的仓库发布版本、Kernel 包版本或 State/Verifier Pack 版本。

- 仓库发布版本与 `bensz-skill-kernel` 包版本只能由人类用户决定：包括 Git tag、`CHANGELOG.md` 中的仓库级版本条目以及 `packages/bensz-skill-kernel/pyproject.toml` 的 `version` 字段。AI 可以建议版本号，但未经人类明确确认，不得擅自写入、创建或提升。
- 本仓库不维护根级 `config.yaml`：仓库发布版本以 Git tag 为准；项目级 `project_info` 配置仅供需要项目级版本治理的下游仓库参考。
- 各 Skill 版本唯一记录在自身 `config.yaml:skill_info.version`，不在 SKILL.md、README.md 中冗余记录；格式必须为三个非负整数以两个英文句点分隔的 `X.Y.Z`，例如 `1.2.3`，不得附加前缀、预发布标识或构建元数据。
- **Skill 版本修改权限**：AI 修改既有 Skill 版本时，默认只能递增末位修订号，例如 `1.2.3` → `1.2.4`；前两位主版本号、次版本号只有在人类用户明确授权修改时才能变动。日常 AI 优化默认以末位递增记录，是否属于较大更新、是否提升前两位由人类用户判断；AI 可以提出建议，不得自行认定并提升，也不得因末位数值增长而自动向前进位。
- 主版本号、次版本号、修订号的含义参考 [语义化版本](https://semver.org/lang/zh-CN/)；其变更分类不构成 AI 修改前两位的授权。
- 版本号同步顺序：`config.yaml`（唯一来源）→ README.md 等文档引用 → `CHANGELOG.md` 版本条目。
- 技能初始化模板：`config.yaml` 声明 `skill_info.version: 0.1.0`，`CHANGELOG.md` 记录 `[0.1.0] - YYYY-MM-DD` 与 `Added（新增）- 初始化技能，实现核心功能`。

检查技能版本号：`rg -l "^skill_info:" skills/alpha skills/beta -g config.yaml | xargs -I{} sh -c 'grep -A 3 "skill_info:" "{}" | grep version'`

## Codex CLI 特定说明

**文件引用**：使用内联代码使文件路径可点击（如 `src/main.py`、`src/main.py:42`）；每个引用独立成路径，包含起始行号；不要输出刚写的大文件内容，只引用路径。

**代码编辑**：在"修改规范与边界"的基础上，保持类型安全（变更通过构建检查），无效输入早返回（遵循仓库的日志/通知模式）。

**输出格式**：简单确认跳过繁重格式；提供简短的逻辑后续步骤（测试、提交、构建）。

## 工程原则

| 原则 | 核心思想 | 在本项目中的体现 |
|------|----------|------------------|
| **KISS** | Keep It Simple, Stupid | 追求极致简洁，避免过度设计 |
| **YAGNI** | You Aren't Gonna Need It | 只实现当前需要的功能 |
| **DRY** | Don't Repeat Yourself | 相似逻辑应抽象复用 |
| **SOLID** | 面向对象设计五大原则 | 单一职责、开闭原则等 |
| **关注点分离** | Separation of Concerns | 不同层次逻辑应分离 |
| **奥卡姆剃刀** | 如无必要，勿增实体 | 优先选择最简单的解决方案 |
| **最小惊讶原则** | Principle of Least Astonishment | API 行为应符合用户直觉 |
| **早期返回原则** | Early Return | 尽早返回，减少嵌套 |

**原则冲突时的决策优先级**：正确性 > 一切；简洁性 > 灵活性；清晰性 > 性能；扩展性 > 紧凑性。

## 有机更新原则

当需要更新本文档时：

- **理解意图**：理解用户需求背后的意图和在工作流中的本质作用。
- **定位生态位**：每条规则/要求都应找到其在整个文档结构中的"生态位"——它与其他内容的关系、它服务的目标、它影响的其他部分。
- **协调生长**：更新一个部分时，检查并同步更新相关部分——更新工作流步骤时同步更新示例和验证清单；更新输出规范时同步更新引用该规范的其他章节；更新术语定义时全局统一替换；更新本文档后记录 `CHANGELOG.md` 并确保 `CLAUDE.md` 核心内容保持一致。
- **源代码—说明文档同步**：`docs/` 下不属于 `plans/` 或 `events/` 的文档是当前源代码、配置和公开运行协议的说明性视图。发生重要源代码、配置、CLI、协议、目录或公开 API 变更时，AI 必须在同一任务中按需检查这些文档，并同步更新受影响的设置、示例、字段、ID、路径和行为说明；`plans/` 与 `events/` 保留其计划/历史记录属性，不将其当作现行规范强制改写。同步后运行与变更范围匹配的定向一致性检查，并在 `CHANGELOG.md` 记录影响范围。
- **保持呼吸感**：章节之间应有逻辑流动，而非割裂的清单。
- **定期修剪整合**：当某个章节变得过于臃肿时，主动重构。
- **格式规范**：层级标题不使用序号前缀（用 `##` 而非 `## 1)`），Markdown 本身有层级结构，序号是冗余的形式化标记。
