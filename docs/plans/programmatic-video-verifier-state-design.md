# Verifier/State 设计计划：programmatic-video

## 结论摘要

为 `programmatic-video` 增加三个面向开放性创作原则的 Skill 专用 Verifier Pack：

- `bensz.video.intent-clarity@1.0.0`：核对陌生观众能否理解片中核心变化及其意义。
- `bensz.video.visual-hierarchy@1.0.0`：核对主体、文字、背景和装饰在目标观看条件下是否形成清晰注意层级。
- `bensz.video.motion-meaning@1.0.0`：核对主要动作、节奏和转场是否表达因果、状态变化和结果。

三个 Pack 使用 `agent` 组件承载语义判断，要求当前简报、成片和观察协议绑定到同一次运行。它们默认在 `config.yaml` 中声明为 `required: false`，用于创意验收和返工提示。现有 `bensz.video.master-conformance` 继续作为技术 required Verifier，`studio.py gate` 的正常入口保持不变。

不新增 State，不修改 BSK。任务工作区、工程结构、成片探测和技术 Gate 仍由现有流程负责，开放性判断由 Pack 契约和 Agent/人工观察完成。

## 业务流程与风险地图

Skill 的创作流程先确定片头到片尾的变化，再设计镜头、渲染、观察和修订。当前技术链能确认帧、时基、音轨、摘要绑定和解码告警，审片单已经提出创意、层级、动作、连续性和声音问题，但这些问题没有可绑定的 Verifier 请求和结果格式。

主要风险如下：

- 片子技术合格，陌生观众仍无法说出发生了什么变化。
- 关键主体、文字或动作被装饰和次要运动抢走注意力。
- 动作存在形式变化，缺少可理解的原因、过程和结果。
- 作者解释替代了成片观察，模型把自我意图误当成观众理解。

Verifier 只要求可观察的原则命题和时间码证据，不把审美偏好压缩为统一分数。最终审美判断保留在 Agent/人工观察及其复核记录中。

## 删除影响测试（含“不接入”结论）

| 候选 | 删除影响 | 结论 |
| --- | --- | --- |
| intent-clarity | 删除后仍有技术 Gate，但无法系统记录陌生观众对核心变化的理解偏差，返工位置缺少绑定证据 | 保留 |
| visual-hierarchy | 删除后仍可人工看片，但目标尺寸、首要注意点和文字可读性无法形成统一的复核入口 | 保留 |
| motion-meaning | 删除后仍可检查帧序和时基，却无法判断运动是否承担叙事和因果职责 | 保留 |
| State | 删除后不损失跨阶段恢复、排他锁或稳定转移，现有工作区和 attempt 已承载生命周期 | 不接入 |
| 统一审美评分器 | 需要把简报、风格和平台差异压成固定分数，容易制造伪精确并误阻塞创作 | 不接入 |
| 版权有效性 Verifier | 可核对字段完整性，无法从本地证据确认许可的法律有效性 | 不接入 |

## Verifier 设计矩阵

| 候选 | 保留/删除 | 稳定命题或状态含义 | AI/脚本分工 | 输入与证据 | Gate/转移 | 失败与人工复核 |
| --- | --- | --- | --- | --- | --- | --- |
| intent-clarity | 保留 | 片中核心变化能被陌生观众独立复述，并与 brief 的对象、结果和意义一致 | AI/人工盲看与语义比较，BSK 绑定证据和结果 | `brief`、`master_video`、`observation_protocol`，可选 `storyboard`、`transcript` | advisory。缺少真实观看或意见无法比较时 `unchecked/uncertain` | 记录误读句、镜号/时间码和最小重写或重剪位置，必要时人工复核 |
| visual-hierarchy | 保留 | 目标观看尺寸下首要主体、文字和动作层级支持当前传播目标 | AI/人工在目标尺寸、静音和关键帧条件下观察，BSK 绑定结果 | `brief`、`master_video`、`viewing_spec`、`keyframes` 或 `contact_sheet` | advisory。观察条件缺失时不放 `pass` | 记录第一注意点、竞争元素、文字或安全区问题及时间码 |
| motion-meaning | 保留 | 主要运动和转场使状态变化、因果链和结果可被看见 | AI/人工按正常速度、慢放和分段观察，BSK 绑定结果 | `brief`、`master_video`、`observation_protocol`、`shot_list` 或 `timeline` | advisory。无法连续观看时 `unchecked/uncertain` | 记录启动、接触、转折、收势和切点位置，给出最小动作或节奏修订 |

## State 设计矩阵与最小状态图

本任务不新增 State。当前 Skill 没有跨人审批、排他阶段或必须持久化的领域生命周期。创作、试渲、修改和审片由任务工作区和工程文件记录，Verifier 结果以当前 `run_id`、`attempt_id`、契约哈希和证据引用绑定。最小状态投影继续由现有工作区与 BSK attempt 记录承担。

## AI/确定性分工与 Evidence Contract

确定性部分由 BSK 负责 Pack 发现、ID/version 校验、契约哈希、evidence refs、handoff 绑定、结果枚举、超时和事件审计。Pack 不读取视频、不访问网络、不把像素或文字硬编码成审美阈值。

语义部分由 `agent` 组件执行。执行者先按 `observation_protocol` 观看成片，再按契约问题给出 `pass`、`fail`、`uncertain` 或 `unchecked`，并返回 `summary`、`findings`、`evidence_refs`、`confidence`、`uncertainties` 和最小修订位置。没有视频/声音观察能力、没有 brief、证据未绑定或只凭作者解释时不得 `pass`。

每个 Pack 的 `subject` 至少标识作品和目标，`context` 至少包含 brief、观看条件和本轮要求，`evidence` 使用稳定引用：

- `brief`：受众、核心变化、平台和有意的风格取舍。
- `master_video`：本轮编码成片或受信观看入口。
- `observation_protocol`：观看速度、是否盲看、是否静音、目标尺寸和观察者身份。
- `viewing_spec`：目标平台、视口、缩放和字幕/安全区条件。
- `keyframes`、`contact_sheet`、`storyboard`、`shot_list`、`timeline`、`transcript`：按 Pack 需要提供的辅助证据。

证据引用必须来自当前 attempt。Agent 的自评、未打开的路径、旧版审片记录和没有时间码的印象不能替代证据。

## Kernel 对接、Gate、重放与资源边界

三个 Pack 使用现有 `references/verifiers/index.json` 和 `runtime.verifier_roots`。每个 Pack 只有一个必需的 `agent` 组件，`mode: prompt`、`assurance_tier: llm_judge`、`side_effects: none`。宿主可以对同一个 Pack 进行多次独立运行，再由人工或上层 Agent 汇总分歧。BSK 只记录绑定结果，不把模型意见变成通用判断。

`required: false` 表示开放性结果不阻塞普通预览和技术交付。用户要求“终稿验收”或明确要求创意审查时，宿主将对应 Pack 加入本轮 advisory/required 质量 Gate。required 质量 Gate 遇到 `fail`、`uncertain`、`unchecked` 或执行失败时进入拒绝、人工复核或等待，不能静默放行。修改成片后必须建立新 attempt 并重新提交证据。

Agent 组件没有网络、写文件或外部副作用要求。宿主负责提供实际视觉/声音观察能力和最小必要素材。超时、观察能力缺失和证据错绑保留为 `uncertain`、`unchecked` 或 `timed_out`，不推断通过。

## BSK 单一编排入口（适用时）

不适用。目标 Skill 没有 State，新增 Verifier 均为 advisory，现有 `studio.py gate` 仍只负责 required 的 `master-conformance`。开放性审查通过显式 Verifier 请求和 Agent/人工 handoff 执行，不在 BSK 中新增领域编排入口，也不允许把 Pack 目录可发现性当作已执行。

## Kernel 复用与元 Verifier/State 提炼决策

- 直接复用 BSK 的 Contract Pack loader、`agent` handoff、证据快照、结果归一化、Gate 和事件审计。三个命题都依赖视频领域 brief 和观察方式，不能提炼为跨领域通用 Verifier。
- 不修改 Kernel 中央 dispatcher，不把 `intent-clarity`、`visual-hierarchy` 或 `motion-meaning` 写入共享 reducer。删除本 Skill 后，这些命题失去主要意义，符合 Skill 专属 Pack 边界。
- 现有通用 `schema-conformance`、`evidence.provenance` 和技术媒体 Verifier 不能判断观众理解、注意层级或动作意义，因此仅做底层复用，不替代专用 Pack。
- 不新增复合元 Verifier。多个 Pack 的共同部分仅是 BSK 已提供的执行、绑定和审计能力，提炼会把领域语义混入共享结果对象并增加维护耦合。

本地托管运行时状态已通过只读 `runtime-status` 显示可用。依照当前任务的本地权限边界，本轮不执行联网的 `--force-runtime-update`，因此“最新生产版”外部更新未验证；静态加载和本地组件契约检查仍需记录为可验证范围。

## 实施顺序（P0/P1/P2）

- P0：创建三个 `VERIFIER.md`，补齐 `index.json` Pack 元数据和 `config.yaml.runtime.verifiers` advisory 声明，保持 `master-conformance` required 且位于现有技术入口。
- P1：在 `SKILL.md` 控制章节和中英文 README 中写入开放性审查的触发、证据、Gate 和人工复核说明。同步 Skill 版本和 CHANGELOG。
- P1：用托管加载器检查索引、契约、组件类型、目录边界和 `runtime` 解析。检查缺证据、未观察和错绑结果的契约说明。
- P2：增加静态回归测试，核对三个 Pack 的 ID、版本、契约章节、组件声明和 advisory 运行声明。真实 Agent/人工语义执行留作宿主侧验收，不能用合成结果冒充。

## 验收与回归测试

1. 使用 `check_integration.py` 检查目标 Skill 的 Verifier 声明、索引、目录和契约能被托管加载器发现。
2. 使用 BSK Pack loader 解析三个 canonical ID 和版本，确认组件为 `agent`、入口为空、契约哈希稳定。
3. 运行仓库 Skill 结构测试和新增的 Verifier 静态测试。
4. 验证每个契约都定义五个标准二级章节，并明确缺 brief、缺成片、缺观察能力、错绑 evidence 和未完成结果的处理。
5. 在不运行真实模型的条件下，将 Agent 语义执行标记为 `unchecked`。成功/失败的真实 handoff 需要宿主具备视觉或人工观察能力后另行验收。

## 已知不确定性、回退方案和不在范围内的事项

- 本轮没有真实 Agent 或人工观看成片，因此不宣称三个语义 Verifier 已通过业务质量验收。
- 目标 Skill 仍不包含通用的视觉观察宿主，Pack 只提供可绑定的契约和 handoff。
- 不设计统一审美分数、自动色彩审美判断、版权法律判断、State、远程渲染和 Kernel 修改。
- 若宿主暂不支持 Agent handoff，保留现有技术 Gate，开放性审查回退到 `references/review.md` 的独立审片记录，不把缺失执行写成通过。
