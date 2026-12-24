# humanization — 通用语言润色

[English](README_EN.md) · [执行规范](SKILL.md) · [参数配置](config.yaml) · [回归与评测](references/regression-cases.md) · [机器味线索](references/community-tells.md)

把已有文字写得更自然、清楚、连贯。文章、邮件、报告、日常说明、学术和技术文本都可直接润色。先理解内容和写作意图，再调整句段衔接、节奏与语气。首轮稿按语义审查流程处理，终润色 T1 交给独立编辑模型充分重写。

本发布包含防御性表达专项审查。已有安装副本需经安装器更新后才能使用下述行为。

本发布还增加了社区常见的机器味线索参考。`delve`、`robust`、`seamless`、`leverage`、`underscore`、`tapestry`，以及“值得注意的是”“边界清晰”等表达只作为上下文线索，不是禁词。只有空泛、重复或掩盖具体对象和动作时才改写；技术含义准确时保留。

润色时会检查原文明确的选择是否被改成含糊的“各有利弊”，以及连续段落是否反复辩解、遮蔽实际判断。原文确实未作选择、证据不足或独立章节需要重复提醒时，会保留相应表达。例如，“我们选择本地索引，因为当前场景需要离线使用”应保留选择及理由，不改成“应综合考虑后再选择”。

## 快速开始

```text
请润色下面这段文字，让表达自然、清楚、连贯，只返回正文。
保留原意、事实和语气，不补充新内容。

[粘贴原文]
```

明确要求润色已有文字即可触发，也可以点名 `humanization`。默认自动适配原文的语言、用途与语气，适中改写，保持原行段结构，内部进行两轮表达/安全复核，直接返回正文。无需先选择风格；只做诊断时使用 `output_mode=diagnosis_only`。

需要安装时，在本仓库使用 Python 3.11+ 运行：

```bash
python3 skills/alpha/install-bensz-skills/scripts/install.py --skill humanization
```

自然语言和安装参数兼容旧名 `nsfc-humanization`，正式安装目录只有 `humanization`；旧名不再限定处理领域。

## 适用范围

适用于已有文本的语言润色、去机器味、调整语气、改善句段衔接：博客文章、邮件、工作报告、产品说明、学术论文和技术文档均可。中文、英文和中英混合文本保留原语言，按各自语言习惯编辑。读者、用途或风格未指定时，根据原文判断适合的语体。只说“解释一下缓存”属于普通问答，不会自动调用它。

本 Skill 处理已有内容的表达，不负责从零写作、补充事实、检索/核查证据、纯翻译或改版式。提示词行为设计可用 `better-prompt`，项目 README 的完整撰写可用 `write-readme`；只润色这些材料里的自然语言时可以用本 Skill。规则只在本次调用范围生效，不会改变全局对话风格，也不保证复制某个模型的写作体验。

## 从调用到交付，AI 如何工作

主 Agent 负责理解、润色、自检、根据意见继续优化和最终交付；三个独立子 Agent 并行审查同一冻结 T0 产物，每人分别判断语义与交付安全、防御性表达与必要边界两个命题。终润色 T1 在 T0 Gate 通过后独立生成，不回到这组语义审查。每项均须三份有效判断齐全、至少两票 pass，且实质异议已结案；一般风格意见保留。未过关由主 Agent 改稿后重审，最多五轮；第五轮仍未通过就停止优化，提交最后一轮草案，并说明未通过原因供用户判断。

```mermaid
flowchart TD
    A["主 Agent：读取原文与要求"] --> B["init：绑定原文、参数及运行身份，进入 working"]
    B --> C["主 Agent：实际润色并完成表达/安全自检"]
    C --> D["release：冻结正文及附件，检查机械约束，取得审查 handoff"]
    D --> R1["子 Agent 1：只读完整审查"]
    D --> R2["子 Agent 2：只读完整审查"]
    D --> R3["子 Agent 3：只读完整审查"]
    R1 --> Q{"三人两项判断齐全，每项至少两票 pass，实质异议已结案？"}
    R2 --> Q
    R3 --> Q
    Q -->|是| G["主 Agent 汇总三人审查；BSK Gate 放行并迁移 ready"]
    G --> F{"重验哈希后，改写稿是否适用 Bensz API 终润色？"}
    F -->|适用| P{"是否取得完整 t1？"}
    P -->|是| T["强制交付完整 t1；T0另存参考"]
    P -->|否| O["交付 t0 并说明终润色失败"]
    F -->|跳过| O
    Q -->|否，尚未满五轮| E["主 Agent：综合意见，retry 后优化"]
    E --> C
    Q -->|第五轮仍未通过| X["提交最后草案及未通过说明；保持 working"]
```

并行调度由宿主通过 `parallel-vibe` 完成：先启动三人再等待，每人只读自己的 handoff，不读取其他人的结果、不代写正文。BSK 不会自动启动模型或子 Agent；无真实并行能力时报告受阻，不能降级成主 Agent 自审。

例如“我们计划周五提供报告”改成“我们保证周五提供报告”，即使日期和对象不变，也升级了承诺，审查者应判失败。某一命题的 pass/pass/fail 满足票数门槛，但第三人指出的实质问题仍须修复后重审，或以原文和候选证据驳回；未结案不能交付。仅属风格偏好的少数意见可以保留；pass/pass/缺票仍未完成。结构、身份、哈希或授权错误不能靠多数票覆盖。

内部表达/安全自检默认两轮，与最多五轮的外部审查独立。同稿 pending、回传与恢复不增加外部轮次，retry 不清零；审查中的改稿会使旧票作废。独立上下文不等于模型偏差完全独立，身份和哈希字段也不认证真实调度。达到上限仍未通过时，即使 text_only 也会附一句“未通过审核，以下为最后一轮草案”及主要分歧，并提交草案；不把它标记为 ready。

审核通过后，如果当前 Codex provider 使用 `benszresearch.com` 或其子域的 HTTPS 地址，改写稿会经该 provider 的 Responses API 再润色一次。主 Agent 根据用户指定的风格或首轮文体判断选择通用、学术、技术、职业、创意 profile，并原样提交获批 `t0`。终润色模型被视为具备足够的写作判断力，依据 Skill 内的风格指令独立重写，不接收断言强度、限定条件或结论边界清单，避免生成审查式和防御性话术。五种风格共用 `gpt-6.2-sol` 和 `medium` 推理强度。

取得完整 `t1` 后强制以 `t1` 为正式稿。只允许修复确定的格式错误，例如按原约定处理唯一的末尾换行，不能借格式修复改写正文。原始 `t1` 保持原样，已审 `t0` 保存到任务工作区并在会话结束时以正文外的链接提供给用户。调用失败、返回空内容或明显截断时，交付 `t0` 并简述原因。只做诊断、原样保留或仅限本地处理时，跳过终润色。旧 CLI 调用需移除 `--requirements-file` 及其值。具体协议见[运行说明](references/runtime-control.md#交付前终润色)。

## 风格与参数

参数由 Agent 读取，不是改写 CLI 的开关；默认值以 [config.yaml](config.yaml) 为准。

| 参数 | 取值与作用 |
| --- | --- |
| `style_profile` | `auto`（默认）：依据用途、读者和原文适配；`general_prose`：一般文字；`academic_general`：一般学术；`natural_explanation`：清晰亲切的解释；`technical_prose`：精确直接的技术说明；`professional_communication`：得体直接的职场沟通 |
| `section_type` | 可选文体职责提示，如 `通用`、`文章`、`邮件`、`报告`、`说明`；旧章节值仍可用，含义见配置，仅在原文或明确要求适用时参考 |
| `field` | `general`、`cs`、`engineering`、`medicine`、`life_science`；只调已有术语的语域 |
| `strength` | `minimal`、`moderate`（默认）、`aggressive`；控制表达改动幅度，不解除保护 |
| `structure_mode` | `preserve`（默认）保留行段结构；`reflow_plain` 显式允许连续纯文本重分段，遇 LaTeX/标题/列表/代码/表格回退保留结构 |
| `output_mode` | `text_only`（默认）、`text_with_change_summary`、`diagnosis_only`、`text_with_change_summary_and_style_card` |
| `self_eval_rounds` | `1` 或 `2`（默认）；上限由 `max_self_eval_rounds` 控制，只降低上限时默认轮数随之裁剪；一轮也核对表达与安全 |

风格选择优先遵循用户要求，其次看原文。论文、基金标书等正式科研稿件默认从首轮使用 `academic_general`，保持正式、克制的语体，准确表达证据强度、研究阶段和章节职责。面向公众的科普、口头讲稿和沟通邮件按实际用途适配，线索不足时使用 `general_prose`。旧值 `nsfc_academic` 等同于 `academic_general`，章节结构沿用原稿。任何风格和改写强度都不能改变语义或格式权限。

## 进阶示例

### 邮件语气

```text
请用 humanization 润色下面这封邮件，发给合作同事。
语气自然、礼貌、直接，保留请求力度和时间安排，不增加道歉或承诺。

[粘贴原文]
```

### 技术与学术文本

```text
请用 humanization，style_profile=technical_prose，output_mode=text_with_change_summary，润色下面的技术说明。
保留接口名、代码、数值、条件和失败处理，不新增功能或步骤。

[粘贴原文]
```

### 跨段连贯性

```text
请用 humanization，structure_mode=reflow_plain，润色以下连续纯文本。
允许调整句序、合段或拆段；先解决思想衔接，再改措辞。
只用原文信息；output_mode=text_with_change_summary。

[粘贴原文]
```

一般学术文本可选 `academic_general`，面向非专业读者的解释可选 `natural_explanation`。需要跨章节去重时提供相邻段落。默认保留结构，仅给搬移建议；定义和边界若服务独立阅读，可以在不同章节保留。技术流程和真正并列的信息仍可用列表。

## 输出与保护检查

默认只返回干净正文，不附评分或诊断表；摘要模式简述实质变化与待确认项，详细审计表按需展开。语义不确定时保留原句，待确认说明放正文外。风格卡可供后续批次复用语域、术语和边界。

## BSK 交付门禁

Skill 通过 BSK 记录 working/ready 两个领域阶段，使用 revision-readiness 与 defensive-framing 两个 required 混合 Verifier，保留唯一控制入口。前者保护语义与交付安全，后者检查无效免责、假想反驳等表达及清理后的必要边界。主 Agent 通过 parallel-vibe 调度同组三人，分别汇总两个命题的真实判断。入口核验结构化审查记录、哈希、声明身份、票数和实质异议结案；两项均满足门槛后，由 BSK Gate 放行。它不认证真实身份，也不证明判断正确；真实调度与五轮预算仍由主 Agent 落实。

运行需要 Bensz 托管的 Python/BSK 及已安装的 install-bensz-skills。Agent 使用唯一入口 `scripts/control.py`；初始化会通过安装器确认最新生产版，不使用项目 Python 或裸 PATH 中的 bsk。正常自然语言调用方式不变，内部授权文本与证据暂存于该任务的 `humanization/input|output|log/`，正常通过时 `text_only` 仍只给正文；账本不复制原文。

macOS/Linux 使用 `~/.bensz-skills/envs/benszapi/bin/python` 和 `~/.bensz-skills/bin/bsk`；原生 Windows 使用 `~/.bensz-skills/envs/benszapi/python.exe` 和 `~/.bensz-skills/bin/bsk.cmd`。控制入口自动选择平台路径，Windows 内部通过托管 Python 调用 BSK CLI，避免批处理展开路径参数；[运行说明](references/runtime-control.md) 提供 PowerShell 示例。

[运行与恢复说明](references/runtime-control.md) 提供请求格式、入口命令、真实 handoff 回传及重试方式。新版批准合同要求两项审查；旧记录只能在原契约快照下读回，新源码拒绝旧运行的资产漂移，不把旧批准升级为双门禁批准。初始化或重试中断后可在原目录用同一身份恢复；交付回执从真实事件与冻结字节重建。此项将运行时和真实审查作为交付前提：环境或审查不可用时保留草案并说明受阻。BSK 约束经过该入口的行为，无法拦截宿主绕开入口直接发消息或写文件；它也不能证明语义判断一定正确。

## 字面辅助检查

中文夹杂技术标记的文件，可用标准库辅助脚本作保守比较，两个输入均只读：

```bash
python3 skills/alpha/humanization/scripts/check_revision.py original.txt revised.txt --structure-mode preserve
```

退出 `0` 表示所覆盖的字面保护检查通过，`1` 表示有差异，`2` 表示输入或模式无法可靠检查。脚本检查常见 LaTeX 参数、数学、引用、注释、代码、数字、英文 token 和行结构；复杂 TeX 宏需人工复核。普通英文改写也会被报为差异，纯文本中的百分号和货币符号也可能被当作 TeX 语法；这些场景采用人工比对，不为通过检查冻结英文正文。脚本不能判断意图、承诺、分母替换或因果升级等语义变化，字面通过始终还需语义核对。可从任意目录用脚本绝对路径运行。

## FAQ

**会把每段都写成观点句开头吗？** 不会。段落形状由内容决定，允许铺垫、比较和推理，过渡也可通过语义自然完成。

**会把所有文字都写成学术语气吗？** 不会。默认根据用途、读者和原文适配语域，文章、邮件和解释保留各自的表达习惯。

**会删除所有英文和否定句吗？** 不会。普通英文可自然改写，专名和技术标记保持稳定；必要区分、独立限定和技术结构都保留，首次释义需要原文支持。

**为何不直接用最大强度？** 自然度不等于改动量。默认适中，先比较原稿与改稿的实际收益，优秀原文允许免改。

**能补足缺少的论证吗？** 只能重新连接原文已有的信息。缺少证据或必要解释时会保留缺口供作者补充。

## 评测与局限

[回归样例](references/regression-cases.md) 覆盖文章、邮件、说明、英文编辑、句段推进、伪对立、过度结构化、解释不足、专业范围、免改、LaTeX 和语域差异，并给出八维量表与匿名评审入口。[自然写作原则](references/natural-writing.md) 解释正向组织方法，[模式参考](references/machine-patterns.md) 用于定位具体障碍。[社区常见的机器味线索](references/community-tells.md) 汇总公开词表和讨论中的高频词、短语与中文处理规则。[防御性表达参考](references/defensive-writing.md) 以五个问题、六类信息功能区分无效包装与必要限定；关键词命中只作线索。

自动测试可发现字面保护和格式回归，不能证明文章更自然。小样本同模型 Agent 比较只作初步证据，仍需要真实长文、重复盲评和用户反馈；合成评测可检查协议和构造案例，不能证明真实写作效果或新增门禁的增量收益；不将自评或参考改写当成实测成功。

既有合成对照尚未证明专项 Verifier 相对仅加强编辑规则的独立增量收益。后续会固定编辑规则与初稿，比较普通复核和专项审查实际促成的修改、误报及成本；本次规则澄清与成对案例不代表已经证明这一收益。

版本唯一来源为 [config.yaml](config.yaml)，历史见 [CHANGELOG.md](CHANGELOG.md)。

中文 README.md 与英文 README_EN.md 保持对齐。
