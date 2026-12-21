# General

- 更新

```
repo-version = 5.1.6
bsk-version = 2.1.6
bsi-version = 1.0.2

请您：
- 如果 {repo-version} 不是本仓库的最新版本，则 
  - 根据本skill开发项目的 README 与项目的最新源代码对齐（基于 write-readme skill进行优化）。
  - 创建新的tag v{repo-version}。 用 git-commit skill 提交仅1个commit，commit信息里要带版本号。写commit时要综合上一版本之前的所有commit，而不仅局限于最新的待commit信息。
  - 用 git-publish-release skill 发布新的 release。
- 如果 {bsk-version} 不是 packages/bensz-skill-kernel 的最新版本，则 
  - 该python包内的和版本有关的文件全对齐到 {bsk-version}
  - 将 packages/bensz-skill-kernel的 README 与源代码对齐（基于 write-readme skill进行优化）
  - 将 {bsk-version} 这个版本的bsk更新到 pypi ，本机已经配置好权限
  - 将 {bsk-version} 这个版本的bsk安装到本设备。
- 如果 {bsi-version} 不是 packages/bensz-skill-identity （简称bsi） 的最新版本，则
  - 该python包内的和版本有关的文件全对齐到 {bsi-version}
  - 将 packages/bensz-skill-identity 的 README 与源代码对齐（基于 write-readme skill进行优化）
  - 将 {bsi-version} 这个版本的 bsi 更新到 pypi ，本机已经配置好权限
  - 将 {bsi-version} 这个版本的 bsi 安装到本设备。
```

- 更新本地测试环境为最新状态

```
使用 install-bensz-skills 安装 skills/beta/validate-md-ref 。
更新本机 bensz-skill-kernel 这个python包至最新版； 源代码在 packages/bensz-skill-kernel 。
```

- 测试

```
使用 validate-md-ref skill 检查 /Volumes/2T01/winE/我的坚果云/样式备份/网站/blognas.hwb0307.com/blog/new02/ai/GPT-5.6系列模型的社区反馈、基准表现和使用建议.md 这个博客文章的参考文献。如果该skill有要提交给用户审查的内容，可以放在 ./tmp/validate-md-ref/{yyyy-mm-dd-mm-ss；这里就是时间戳；每次测试都开一个新的； 但如果用户的多轮对话在同一个会话里，不能重复地建} 这个文件夹里。
```

- 观察状态机和验证器的协作

```
WORKSPACE = ./.bensz-api/task-20260830-0816-episode-terminal-gate/
请调查{WORKSPACE}里状态机和验证器是否生效； 如果生效，如何协作；对于整个过程你有什么看法（比如，这个实例有没有暴露出 packages/bensz-skill-kernel 存在的源代码缺陷 ）？
```

- 测试2

```
采用多个独立串行的subagent重复做2次下面的测试：

- 定义工作目录：
  - 输出：{WORKSPACE}=`/Volumes/2T01/Github/skills`
- Subagent 0 更新本地测试环境为最新状态。
  - 输入： 使用 install-bensz-skills 安装 {WORKSPACE}/skills/beta/validate-md-ref 。更新本机 bensz-skill-kernel 这个python包至最新版； 源代码在 {WORKSPACE}/packages/bensz-skill-kernel 。
  - 输出：无。
- Subagent 0 定义工作ID：
  - 生成一个标签作为本次测试的唯一ID： TaskID={yyyy-mm-dd-mm-ss} 。这里就是时间戳；每次测试都开一个新的； 但如果用户的多轮对话在同一个会话里，不能重复地建。
  - 输出：{TaskID}； Subagent 0 结束
- Subagent 1 运行测试
  - 输入：使用 {WORKSPACE}/skills/beta/validate-md-ref skill 检查 /Volumes/2T01/winE/我的坚果云/样式备份/网站/blognas.hwb0307.com/blog/new02/ai/GPT-5.6系列模型的社区反馈、基准表现和使用建议.md 这个博客文章的参考文献。中间的运行过程保存在 {WORKSPACE}/.bensz-api/task-lsm-validate-md-ref-{TaskID}
  - 输出：{WORKSPACE}/.bensz-api/task-lsm-validate-md-ref-{TaskID}`及其内容； 定义为`{LOGSPACE}`。Subagent 1 结束。
- Subagent 2/3/4 并行评估过程文件
  - 输入：请调查{LOGSPACE}里状态机和验证器是否生效； 如果生效，如何协作；对于整个过程你有什么看法（比如，这个实例有没有暴露出 {WORKSPACE}/packages/bensz-skill-kernel 存在的源代码缺陷 ）？如果 {WORKSPACE}/packages/bensz-skill-kernel 或者 {WORKSPACE}/skills/beta/validate-md-ref 确实有缺陷，请你写个源代码优化计划，保存在 {WORKSPACE}/docs/plans/plan-{TaskID}.md；如果没有缺陷，请客观评价并跳过修改源代码，并且不写优化计划。
  - 输出：计划文件`{WORKSPACE}/docs/plans/plan-validate-md-ref-{TaskID}.md`。 Subagent 2/3/4 结束。
- 主Agent再优化
  - 如果 `{WORKSPACE}/docs/plans/plan-validate-md-ref-{TaskID}.md` 不存在，表明优化完成，结束流程。 
  - 如果 `{WORKSPACE}/docs/plans/plan-validate-md-ref-{TaskID}.md` 不存在，表明仍需要优化，此时：
    - 输入：根据{WORKSPACE}/docs/plans/plan-validate-md-ref-{TaskID}.md 优化 {WORKSPACE}/packages/bensz-skill-kernel或{WORKSPACE}/skills/beta/validate-md-ref的源代码，跳过计划与根因核验步骤，直接开始落实计划。计划里的所有阶段的问题（p0-p2级）都要解决。如果工作时有疑问，或者有更好的方案，自己选个最优方案优化，不要问我。不要破坏其它已经存在的功能。要保证最终成品能正常、稳定、高效地工作。
    - 输出：bensz-skill-kernel和validate-md-ref的源代码更新。
```

# 日常

---

请创建一个名为 conjecture-solver 的通用猜想构建与求解 Skill，保存在 skills/beta 里。主动调研近期 AI 求解黎曼猜想、AlphaProof Nexus 等工作的成功经验（知乎等专业社区里也有很多人分享ai的经验），提炼具有普适价值的方法论。该 Skill 应具备两项核心能力：① 将用户的模糊需求、科学直觉或研究问题转化为定义明确、边界清晰、具有研究价值且可严格检验的猜想；② 通过知识检索、等价变换、引理分解、正向与逆向推理、跨领域知识迁移、多路径探索、反例搜索及独立审查，尝试证明或证伪猜想。对于数学问题，将 Lean 4、Mathlib 及自动定理证明深度融入求解过程，主动配置必要环境，通过形式化建模、Tactic 搜索、编译反馈和子目标分解实现自然语言推理与形式化求解的双向迭代，而非仅用于最终验证。对于工程及实证科学问题，采用相应的程序验证、计算实验或统计检验。根据任务难度动态分配计算资源、调度子 Agent，持久化已验证成果、失败路线及研究状态，避免重复探索。严格区分数学证明、实证支持、部分解决和尚未解决，禁止伪造成功。采用渐进式加载设计，保持 SKILL.md 精简，详细策略与案例按需加载。通过有无 Skill 的对照测试评估实际收益并迭代优化，兼顾求解能力、可靠性与 Token 成本。

---

优化 skills/alpha/humanization：目前，假设ai根据skill已经完成了所有的检查，准备要把改好的文本（这里称为`t0`）交付给用户。这时，我希望ai做这件事：

- 检查用户本机的Codex的config.toml里的model privder的base_url 是否是以 benszresearch.com 为后缀； 如果不是就跳过下列步骤； 如果是，则执行下列步骤：
  - 在skill的 scripts，事先构建好一个使用openai response api的脚本； 当然，默认的base_url是用户本机的用户本机的Codex的config.toml（相关的key； 这个你自己把握）
  - 将 `t0` 和`prompt a`一起传给api。`prompt a`的内容必须写死在脚本里：`你是一位擅长多种文体的专业作者与编辑。充分理解用户需求、作者意图及上下文，识别文本的文体、用途、章节功能、目标读者与表达要求，采用与之相适应的写作策略。不要局限于逐句润色，必要时重构正文的逻辑、叙事、段落及措辞，使文本自然、准确、连贯、有辨识度，达到该文体下优秀人类作者的写作水平。避免机械化表达、空洞套话、无意义重复及不必要的抽象概念，但不牺牲专业性和信息完整性。不得歪曲原意或虚构事实。严格保留原有格式规范、结构标记、引用、参考文献、代码、公式、变量、占位符及其他非正文元素，确保其语义关联与语法有效性。遵守用户的全部写作约束，直接输出完整改写稿，不附加说明。`
  - 默认的模型，我觉得是gpt-6.2-sol ； 至于推理强度我不知道有哪个好，你自己调一下
  - api跑通，过一会就会返回合适的文本`t1`
  - 注意了，重点来了：把`t1`而不是`t0`交付给用户
  - 真正地结束skill的工作

---

bensz-rmd-rules 我希望还要约定一种情况下的图：论文的图。 一般来说，论文用的图我希望是这样的：

- 保存在<项目根目录>/reports/papers 里
- 论文中使用的每张完整 Figure（整幅 panel，含全部子图）的画布统一宽 16.65 cm、高 19.05 cm，主图、附图和概念总结图均适用；这是整图尺寸，不要求每个子图单独达到该尺寸。在固定画布内调整子图比例、间距和图例，文字在最终排版尺寸下至少 8 pt；内容过密时拆分为独立 Figure，不通过加高画布、非等比拉伸或整体缩小字体解决。交付前核对最终 PDF 的物理尺寸、PNG 的像素及分辨率，并实际渲染检查文字、裁切、留白和面板比例。
- 使用 skills/beta/bensz-rmd-rules/assets/plots 里的样式约束；字体除外
- figure pannel legend 使用 /Volumes/2T01/winE/iProjects/CCS_Analysis/projects/normCCS-bulk-sc-pairs-04 /reports/papers 里那个字体和大小，这个比较合适
- reports/papers/paper.md 里引入图的png，然后论述； 包括提供可在论文里用的正文（中文版）、figure legend (中文版) 及其它内容
- 论文用图默认是不画的； 用户主要要求出论文用的图时才画。

上述是默认要求； 如果用户有额外要求，要按用户的要求来。

/Volumes/2T01/winE/iProjects/CCS_Analysis/projects/normCCS-bulk-sc-pairs-04 /reports/papers  和 /Volumes/2T01/winE/iProjects/CCS_Analysis/projects/ablation-03/reports/papers 是2个真实的例子，你可以了解一下； 基本上和我上面的要求差不多。

然后，写一个优化计划，让 skills/beta/bensz-rmd-rules 在分析、报告完成后，在用户的要求下可以支持生成符合上述要求的论文图。我个人的想法是不需要调太多东西； 在 skills/beta/bensz-rmd-rules/references 里加个md约束，然后 skills/beta/bensz-rmd-rules/SKILL.md 简要对应一下就够。 毕竟也不是很复杂。

---

基于 docs/plans/2026-11-21-bensz-rmd-rules-narrative-evidence.md 优化skill。 使用 Auto Test Skill 迭代优化1次。用 Compact Bensz Skills 在保持内涵不变的前提下压缩skill文档。

---

根据 docs/plans/2026-09-25-bensz-rmd-rules-统计推断完整性优化计划.md 优化skill

---

skills/alpha/verifier-state-architect 优化：实际工作的时候，假设要求某个Agent Skill 使用 bsk 进行状态和验证管理，这些建议通常是有用的——让Agent Skill托管以下功能：

```
- action → State 的领域映射
- 通过 BSK API 读取当前 State
- 统一准备 Verifier 请求
- 统一调用 required Verifier、生成 Gate
- Gate allow 后调用 BSK transition
- 严格检查 BSK 返回结果
- 给 Agent 一个简单、很难用错的命令入口
```

这种规定有希望让Agent工作时对状态和验证流程的遵循更加严谨（比如，更加不容易漏掉预设的 state / verifier 步骤，然后强行自己出结果）

因此，我希望这成为 skills/alpha/verifier-state-architect 在为 Agent Skill 添加基于 bsk 进行状态和验证管理时的一个强制的约束； 在优化 Agent Skill 时，verifier-state-architect 必须强制 AI 把上面的事情做好。

上述任务完成后，使用 auto-test-skill skill 对该 skill 迭代优化1次。 使用 compact-bensz-skills 压缩该skill的文档。

---

基于 /Volumes/2T01/Github/sub2api/docs/plans/2026-09-06-install-bensz-skills-bootstrap-hardening-plan.md 优化skill。跳过计划与根因核验步骤， 直接开始落实计划。 计划里的所有阶段的问题（p0-p2级）都要解决。如果工作时有疑问，或者有更好的方案，自己选个最优方案优化，不要问我。不要破坏其它已经存在的功能。要保证最终成品能正常、稳定、高效地工作。

---

基于 /Volumes/2T01/Github/sub2api/docs/plans/2026-09-06-install-bensz-skills-silent-update-plan.md  优化skill。跳过计划与根因核验步骤， 直接开始落实计划。 计划里的所有阶段的问题（p0-p2级）都要解决。如果工作时有疑问，或者有更好的方案，自己选个最优方案优化，不要问我。不要破坏其它已经存在的功能。要保证最终成品能正常、稳定、高效地工作。

---

skills/alpha/install-bensz-skills 优化：

- 我希望有一个脚本可以快速检查包含某个/些字符串（默认是 huangwb8）的 remote_sources 的 skill 的版本是否与用户本地的对应 skill 的版本有差别。 如果远程的版本更高，我希望先更新 skill 为最新版本。

这个场景，我感觉还是很常见的。 因为：

- 我的skill用的人很多
- 我的流程大家用得也多
- 我的skill的更新速度比较快

因此，我有点想在流程里约定“总是能使用最新的skill版本”。但是，如果不好好设计，很容易变成：

- ai先找一下skill是不是更新了
- ai发现有skill更新了
- ai安装更新

一般来说，ai干活是很慢的； 这里会浪费大量时间。 因此，提前设计好硬编码脚本，ai发现有情况直接运行脚本，脚本就唰的一下把skill都更新了； 这样大大增强用户体验。 你搞一下，必要时运行测试以保证可以顺利运行。 为了保证多操作系统兼容，还是用python好一些； 你在目前的架构上再优化一下就行。

当然，我希望上述安排仅影响远程安装。 本地安装一般都是用户fork整个仓库的，这些都是高级开发者，不需要有这些约束。 

---

我想到比 docs/assets/agent-skills-ecosystem-v5.jpg 更妙的一个宣传图：

- 图主要分左边和右边
- 左边是 Without BSK，然后最好是流口水的、可爱画风的龙，就是一眼看上去很随机、很凌乱、和草率的样子
- 右边是 With BSK，最好是精装的、类似3D游戏的那种充分设计的非常精美的龙，很高级、很隆重、很可靠的样子

这个灵感主要来自社区里有一些人为了形象地突出“某个LLM很强，但某个LLM很弱”而搞的梗图。 其实，我主要是想向大家展示有了BSK后skill就可以变得更好。 请你帮我设计一下这个趣味宣传图，用 auto-draw-plot skill 来画图

---

`description` 的主要职责是两件事：

- 说明这个 Skill **解决什么问题**
- 说明用户在什么情况下应该 **触发它**

它不是完整功能清单，也不是执行说明。把所有文件、目录和实现细节都写进去，虽然清楚，但会带来几个问题：

- description 过长，降低触发语义的集中度；
- 输出文件变更时，需要频繁修改触发描述；
- 正文和 description 重复，维护成本更高；
- `skills/`、`docs/plans/` 等实现细节对“是否应该调用该 Skill”并不关键。

skills/alpha 和 skills/beta 里的skill都可能有上述的缺陷。你仔细地检查一下； 如果真的有，请纠正。 

---

其实，state的子agent是不是非必需贯穿整个任务？毕竟，state将以文件存在，轨迹是记录在案的，似乎也不是必须得全程存在。 你觉得怎么样做好就怎么做吧，这一点我不约束了。

---

现代Harness和LLM基本上都支持多agent并行工作。因此，状态机和验证器的工作可以专门开子agent来做； 这样可以和主agent的工作分开，且尽量减少对主agent的上下文窗口的挤兑。 这方面，我觉得这样设计比较好：

- 状态机：始终由1个独立的子agent来协助。 然后等任务结束后，agent才结束工作
- 验证器：同时由多个独立的子agent来并行/串行工作。并行就是独立评估； 串行就是基于旧的子agent的验证结果进行新一轮的子agent验证。 默认是并行模式。默认并发数为2。 当然，ai可以明确指定并行/串行和并发数； 甚至可以指定任务的某个阶段的某个验证器的模式和并发数。验证器的工作一结束，子agent的工作就直接结束； 不需要像状态机的子agent一样从头跟到尾。 
- 某个skill里某一步骤的某一验证器的模式/并发数应该通过该skill的config.yaml文件进行托管

我觉得，本项目的状态机和验证器的设计应该紧跟时代，充分利用子agent代理这种harness技术的进步，并且在代码、架构上支持。请优化 packages/bensz-skill-kernel 。当然，为了让ai遵守上述的约定，一般来说需要在硬约束（docs/templates）里作简单约定，一般来说只要说明要开多agent，就可以保证ai会开agent工作，毕竟现在的LLM都非常聪明。当然要注意：目前验证器和状态机还不是广泛推荐的系统，因此要注意和 docs/templates/skill-common-constraints.md 区分开； 上述规则更像是“如果被开发的skill使用了状态机和验证器体系则应该遵守的约定”。

这是一个相对复杂的任务。 允许你使用多agent代理仔细设计、仔细检查，在 ./tmp 里跑必要的测试，在 ./tests 里构建必要的测试用脚本。要有全局观，做好必要的协调、对齐。 最终目标：让状态机和验证器可以和Harness的多agent系统完美地协调工作。 

---

刚刚，本项目的skills的SKILL.md 经过了大规模的重构，这是为了未来长期发展不得不做的事。 请你仔细地对比现有版本和 5d5c912eac52e0a19c5853923c7e279bf0641ef3 这个git版本； 新版本在重构SKILL.md正文的格式后， 业务逻辑上是否仍保真——这很重要。因为我只是要规范格式，功能必须严格一样。 允许你采用多agent的方式进行评审，如果确实发现有不对齐的地方，请优化。 

---

基于 docs/plans/2026-09-05-skills规范化优化计划.md 优化本项目的源代码。跳过计划与根因核验步骤， 直接开始落实计划。 计划里的所有阶段的问题（p0-p2级）都要解决。如果工作时有疑问，或者有更好的方案，自己选个最优方案优化，不要问我。不要破坏其它已经存在的功能。要保证最终成品能正常、稳定、高效地工作。

---

基于 docs/plans/2026-09-04-AGENTS-SKILL规范化优化计划.md 优化本项目的源代码。跳过计划与根因核验步骤， 直接开始落实计划。 计划里的所有阶段的问题（p0-p2级）都要解决。如果工作时有疑问，或者有更好的方案，自己选个最优方案优化，不要问我。不要破坏其它已经存在的功能。要保证最终成品能正常、稳定、高效地工作。

---

有一个小问题：假设我在本项目开发一个skill。当然，ai会帮我做出来； 但是，也许地形式大致上可能不太一样，具有一定的随机性； 似乎目前这方面的约束不是很明确、具体。 我希望SKILL.md的正文内容在格式上更确定一些，比如应该包括：

- `## 目标`（必选）：描述skill主要是干啥的
- `## 流程`（必选）：描述skill具体怎么做，包括但不限于：
  - 输入是什么
  - 如何step-by-step做事情
  - 输出是什么，如何管理输出，如何校验输出
  - 其它重要内容
- `## 控制`（可选）：约定 bsk的 verifier/state/gate等组件如何在skill工作时进行协作的
- `## 约束`（必选）：一些强制性的默认设置，包括但不限于 `.bensz-api`中间文件目录、BAC贡献、bensz-collect-bugs 的协作约定等。 这部分几乎对每个skill都是一样的，因此完全可以在项目的 ./docs/templates 里搞一个固定的md，每个skill建议，都直接copy到它的references文件夹里，然后 SKILL.md 直接引用就行

大致是这4大类。我觉得这是非常清晰的，至少人类可读性会好一些，ai也不会太过随意发挥。如果为了完备地设计一个skill你还有其它大类补充，也可以讨论一下。总之，把一些东西约定好后，我觉得把规则写死入 AGENTS.md 里，以后开发的skill将会更加规范。你觉得如何？先说你的想法，不要改代码。 

---

packages/bensz-skill-kernel 和 本项目skills开发时，其实有一些概念可以有更好的抽象。 最重要的概念就是硬编码（写死的程序，过程和结果一般是唯一）和ai自主规划（一般是面向开放性任务）。后来，我发现其实大家有一种更加专业的说法： hard / soft / mix （2者兼之）。 因此，我希望在类型上引入这个抽象。 我觉得是有好处，至少我有一个显式的声明提醒ai应该如何强调任务（比如，看到是 hard就知道更多地依赖测试代码； 看到是 soft 就知道更多约束prompt； 如果是mix就是兼而有之）。 至少目前，这方面的设计还是比较粗糙，有很大的改进空间。 你觉得呢？

---

我打个比方。 比如，在一个流程中，我要做一个verifier验证一个开放任务的完成度： 目标是否具有科学创新性。 这是我的一些判断：

- 首先，假设真的可以有很多人类专家供我使用。 那么，统计上来说，一定可以获得“目标是否具有科学创新性“的明确判断（比如p值、显著性之类的）
- 其次， 科学创新性确实是一种开放任务，不可能由任何一种精确规则来求解

基于 bsk 的 verfier 大致是这样工作：

- 用户提出某些需求，ai开始干活
- 其中一个环节，就是需要ai判断“目标是否具有科学创新性”
- 由于某些约定，ai必须使用一个设计好的verifier
- ai开始通过bsk框架获得“这个verifier究竟约定了什么“。显然，这一步是由代码严格执行的； 就算ai在任何地方做任何多次该任务，全程都是一样的； 因为这就是写死的代码。 
- 神奇的地方来了：ai了解了这个verfifier究竟约定了什么，然后就根据自己对verifier的理解开始干活。 这里包含了ai的智能。而且，更神奇的是：以后， 开发者完全可以根据喜好、经验等调整这个verifier，就像优化agent skill一样。
- 假设，该verifier在100万个科学家里都被使用过，所以大家知道它在哪些情况下表现不太好（精确地说，就是和大部分人类科学家的“审美”不太对齐）。然后，我们就可以通过类似RL的方式来优化这个verifier
- 最后， 人类/ai终于得到：一个统计上完美的关于“目标是否具有科学创新性”这个开放性任务的完美verifier

目前，bsk的机制允许支持上述业务吗？如果支持，为什么？如果不支持，为什么、有哪些需要改进？

---

基于 docs/plans/2026-09-01-verifier混合执行优化计划.md 优化本项目的源代码。跳过计划与根因核验步骤， 直接开始落实计划。 计划里的所有阶段的问题（p0-p2级）都要解决。如果工作时有疑问，或者有更好的方案，自己选个最优方案优化，不要问我。不要破坏其它已经存在的功能。要保证最终成品能正常、稳定、高效地工作。

---

你使用 Research Literature Review skill 调查一下与本项目的状态机/验证器/Gate等基础设施（当然关键词不一定是这个； 这个你要好好想想）相关的研究的基础（特别是那些领域内最为经典、知名的研究）和近3年的进展； 总结它们的研究套路、要准备什么数据、要跑什么流程/benchmark（特别是那些本项目做研究时很可能用得上的套路/公开数据/benchmarks）。要让读者看到整个发展的脉络、目前有哪些重要的、但仍悬而未决的问题； 提出这种问题要像资深的人类学者一样深度地思考。最后，写成 Premium级别综述， 然后保存在 ./reviews 的某个子文件夹内。

---

该skill已经存在； AGENTS.md 里某些东西是不是可以简化了？相关的职能直接指定用 该skill来负责就可以了。 你觉得可以吗？如果可以，请执行； 如果不可以，请说明理由。

---

目前该skill有一个盲区。 它在为新的skill设计verifier和state时，应该多思考一层：

- packages/bensz-skill-kernel 已经存在一些基础的verifier和state。 我是否可以不需要重复造轮子？
- 设计的时候，会不会发现其实可以提练出新的元verifier和state （具有很强的通用性），推荐放在 packages/bensz-skill-kernel 里

上述思考不管作出的最终判断是什么，都要具体说明原因，且要分点说明（在最终的计划里）。这很重要—因为人类在使用这个skill的时候，他一般也会有优化 packages/bensz-skill-kernel 的需求； 这些建议可能会影响人类的决策。

---

我要设计一个新的skill（名字你看情况取个好的），保存在 skills/beta 里。 它的作用是： 帮助ai更好地为skills设计verifier和state。这个skill不需要上状态机和验证器。 我发现ai经常设计很烂的verifier和state：

- 一些无关紧要的verifier/state； 即便删除了，预计也不会对skill的能力造成影响； 大多数都是一些“形式主义”，为了使用 verifier/state 系统而强行设计的
- 基本上都是硬编码规则； 但强大的verifier/state 应该是基于ai和自然语言的。 目前的架构显然支持； 但ai没有灵活运用
- 其它问题

显然，这个新的skill要帮助ai为skill设计最好的verifier和state。 因此。它大致的工作过程如下：

- 目录： 中间文件是放在 .bensz-api ; 这个规范和其它skill一样
- 彻底了解它要服务的skill的业务逻辑
- 推理出需要什么样的verifier/state； 每个verifier、state的硬编码/ai自动规划的逻辑如何
- 如何在 bensz-skill-kernel 的框架下做好verifier/state
- 输出：一个md计划文件； 放在合适的位置（你可以定义一个好的规范； 一般来说用户不怎么关心这个文件的内容；这个skill往往是给ai提供一个确定的思路，所以它的md多数是中间文件）。有时候用户会要求放在具体的位置，那按他的说。
- 汇报：结束前通俗地解释你的设计。当然，如果本skill的工作是某个任务的中间环节，也可以不汇报（因为这时候任务还没有完全结束，汇报没有意义）

大致是这样的东西。 你设计一下。然后用 auto-test-skill 优化1次。用 compact-bensz-skills 压缩文档。

---

基于 docs/plans/2026-08-30-kernel-evidence-boundary-hardening.md 优化本项目的源代码。跳过计划与根因核验步骤， 直接开始落实计划。 计划里的所有阶段的问题（p0-p2级）都要解决。如果工作时有疑问，或者有更好的方案，自己选个最优方案优化，不要问我。不要破坏其它已经存在的功能。要保证最终成品能正常、稳定、高效地工作。

---

基于 docs/plans/2026-08-29-Agent执行证据链静态加固计划.md 优化本项目的源代码。跳过计划与根因核验步骤， 直接开始落实计划。 计划里的所有阶段的问题（p0-p2级）都要解决。如果工作时有疑问，或者有更好的方案，自己选个最优方案优化，不要问我。不要破坏其它已经存在的功能。要保证最终成品能正常、稳定、高效地工作。

---

或者说，从刚刚的提示，你觉得有哪些东西可以先静态地提升一下？我的意思是：有一些原则性的问题，可以在实例考察前就可以完善（因为目前的源代码还是不够完善/有漏洞）。你懂我的意思吗？刚刚那个文档，看完之后，也许你会觉得目前的设计还可以再完善。 你觉得，这些可以优化的点是什么？请深入浅出地、通俗地说一下。

---

/Volumes/2T01/winE/PythonCloud/Agents/pipelines/deep\_research/reports/LLM约定执行与Agent可审计性 对本项目有哪些新的启示？

---

states和verifiers在packages/bensz-skill-kernel里， 虽然属于不同的分工，但在代码结构上是惊人地相似地； 而且，使用上也是惊人地相似（比如，ai要用，其实就是bsk --state 或者 bsk --verifier 类似这样就可以）。更一般的，其实状态机和验证器，底层都是类似于Agent Skill一样的东西，是一个主md+一些代码来构成的（当然，skill允许复杂一点； 但我觉得1个md+一堆代码足够表示任何模糊/清晰定义的东西了，所以结构上肯定是完备的）。所以，我感觉：完全可以共用一套代码逻辑； 只是需要有一些state/verifier的特异性适配（托管在不同的代码文件里即可）。 你觉得呢？ 

---

请在 docs 里写一个 `状态机和验证器的理论基础的相关讨论.md` ，专门讨论与之相关的理论问题及如何进行研究、什么问题值得研究。 当然，你需要先通过 [$research-literature-review](/Volumes/2T01/Cache/.codex/skills/research-literature-review/SKILL.md) （Premium级； 参考文献、字数不设上限）在 ./docs/reviews 里的某个子文件夹里先做系统综述，看看社区目前的研究的前沿在哪里； 然后结合本项目的情况，确定研究问题。我希望是一个好的问题。 这是其中一个思路：

- 我在实践中发现：自动循环优化（ai做demo - ai提问题 - ai根据提的问题优化 - demo 2 - 如此循环往复）对实践来说几乎是灾难，而且有不少研究都表明这事很难。基本上我们只能走一步然后人类提醒一步； 而且这整个过程还很慢、仍需要大量人类审核。 目前，我隐约感觉到类似状态机和验证器的系统研究，能够一定程度上、部分地解决自动循环优化的问题。&#x20;

当然，你有其它好的思路，都可以在综述里写。

---

我忽然间有个idea: 也许状态机和验证器有助于我对Agent Skill进行更加精确的定量研究，即系统地研究“哪些步骤对特定任务的影响力有多少”。我打个比方，Agent Skill x 可能由多个连续的步骤组成； 当x表现较差时，任何步骤都有问题，但一般来说很难知道是哪几步有问题。 由于状态机和验证器，我们获得了更加精确的状态，因此可以进行定量的、甚至是多步骤的协同优化； 而且似乎可以让这个过程自动化。 因为状态机、验证器其实遵循了一种确定的几何结构，因此也许有一些快速的方法可以收敛。当然，我目前的想法很模糊； 你帮我厘清一下。

---

我已经开发了许多skill，包括：

- 本项目里的 ./skills 
- /Volumes/2T01/Github/ChineseResearchLaTeX/skills
- /Volumes/2T01/winE/Starup/dudu/skills
- /Volumes/2T01/winE/Starup/bensz-devtools/skills
- /Volumes/2T01/winE/PythonCloud/Agents/pipelines/case_analysis/skills
- /Volumes/2T01/winE/PythonCloud/AI/sub2api运营/skills
- /Volumes/2T01/Github/sub2api/skills

这是一个巨大的生态系统。 因此，我需要你：

- 彻底理解已有skill的业务逻辑、复杂程度
- 想一下，需要哪些verifiers和states。这里很重要的是：有一些是通用型的； 有一些是专用型的，要做好区分
- 要时刻记得：状态机和验证器更像是一个agent skill的“外挂”，可以随时拿掉、随时放进去；它们更多的是补充、约束，而不是重构一个skill。 它们更多是让skill的流程更加标准、发挥作用的过程更加稳定、工作过程更加透明。 放进去skill会变得更好； 但基本上，可以认为它们并不是skill功能的承托者。有一个很形象的说法：状态机和验证器是agent skill的“铬合物、亚基、非共价结合、即插即用”的部件。

最后，综合这所有，你要在 docs/events 里写个报告，详细地论述你要怎么（以及为什么）设计verifiers和states以满足我的skill开发需要。 

注意：除了本项目的文件外； 其它的文件夹里的内容全部都是只读。 

---

skills/beta/validate-md-ref/SKILL.md 里，关于状态机和验证器的描述，还是适合在 references 文件夹里用额外md托管； 让该文件更加专注于它自己的任务。请修改。

---

`BenszAPI 任务工作区新任务的输入、报告和日志写入已声明的 `./.bensz-api/task-{yyyymmdd-hhmm}-{简短描述}/validate-md-ref/input|output|log/`；同一逻辑任务复用已锁定的任务根目录，多 Skill 协作时共享材料放在任务根目录的 `shared/`。正式交付物、用户指定文件和源 Markdown 不写入该目录；不得归档密钥、令牌、Cookie、私有指令、隐私或不必要的大体积原始数据。历史 `.bensz-api/skills/` 等目录仅按需显式兼容读取、迁移或清理，新任务不得创建这些目录。`这个可以是不是可以内化进去状态机里？然后，每个skill都通过状态机函数来引用位置。 我认为，状态机其实也可以采用和verifier系统类似的设计。我认为应该这样：

- 代码只负责定义格式； 即保证任何使用该系统的agent skill在工作时都使用一套标准的协议进行状态管理
- 状态肯定是很多样的；因此必然需要保持充分的灵活性。 python包里应该专门有个地方放着很多个文件夹，每个文件夹维护着一个元状态，每个元状态里面有1个md文件或者一些脚本（用来辅助验证或者进行演示）。 当然，你完全可以定义这个markdown内容的格式（一般要做好一个元状态，肯定有一些要素； 这个你自己把握）。显然，这个文件夹主要就是定义了这个元状态究竟是怎样的
- 现在，我大致说一下它是怎么工作：1、在 agent skill 里定义如何使用状态机； 有哪些元状态可以用。2、 ai在工作的时候，它自己决定什么时候要使用状态机进行状态管理。 3、 ai通过统一的方法（通过某个shell命令）了解某种状态具体意味着什么，并严格执行。 5、最后会返回一定的结果，这个结果呈现的格式也应该是标准化的。
- 而且，可以认为，关于类似 BenszAPI 任务工作区 也可以是状态机的一部分； 这是一种强制状态，或者说是每个skill的初始的、默认的第1个状态，即确定skill工作时中间文件的托管目录。 

你觉得这个想法如何？

---

目前， verifier系统的设计我不满意。 它太复杂、而且并不实用。 我认为应该这样：

- 代码只负责定义格式； 即保证任何使用该系统的agent skill在工作时都使用一套标准的协议进行verifier
- verifier的工作肯定是很多样的；因此必然需要保持充分的灵活性。 python包里应该专门有个地方放着很多个文件夹，每个文件夹维护着一个verrifier，每个verifier里面有1个md文件或者一些脚本（用来辅助验证或者进行演示）。 当然，你完全可以定义这个markdown内容的格式（一般要做好一个verifier，肯定有一些要素； 这个你自己把握）。显然，这个文件夹主要就是定义了这个verifier究竟是怎样的
- 现在，我大致说一下它是怎么工作：1、在 agent skill 里定义如何使用verifier系统； 有哪些verifier可以用。2、 ai在工作的时候，它自己决定什么时候要调用哪个verifier。 3、 ai通过统一的方法（通过某个shell命令）调用某个verifier。 4、ai获得了某个verifier的信息，然后就严格按它来执行验证。 5、会返回一定的结果，这个结果呈现的格式也应该是标准化的； 并且可以和状态机很好地配合

大致是这样一种东西。 你明白吗？

---

基于 docs/plans/2026-08-25-install-bensz-skills-optimization.md 优化本项目源代码。

---

本项目刚刚完成一场大改造，可能存在一些逻辑不太自洽的地方。 请你重点看：

- AGENTS.md 等系统文件的约定
- install-bensz-skills 是否仍能正常工作

---

目前，本项目有非常巨大的变动。 直接改造成 /Volumes/2T01/Test/@legacy-projects/old-skills （只读）的形式； 基本上大部分东西都直接挪过来。 这是一些冲突处理的方式：

- 本项目的 @install 脚本的能力应该直接融入 install-bensz-skills 这个skill里

- 本项目里目前已经存在的skills，都是比较成熟的，适合发布的skill。 它们的位置可以放在 ./skills/alpha 里。 有一些skill，仅在 /Volumes/2T01/Test/@legacy-projects/old-skills 里出现但本项目目前还没有的，都是一些还没有开发成熟的skill； 应该放在 ./skills/beta 里。
- install-bensz-skills 的逻辑要优化：默认仅安装 `./skills/alpha` 里的 skill。除非用户特别指定，否则不能安装 `./skills/beta` 里的 skill。install-bensz-skills 的远程安装脚本也必须遵循这一边界。
- 系统文件冲突： Prompts.md、CHANGELOG.md、LICENSE、AGENTS.md、CLAUDE.md、readme类md、skills.code-workspace 以本项目为准。
- 因为有很多新目录，所以目录管理是有所讲究的； 以 /Volumes/2T01/Test/@legacy-projects/old-skills 里 AGENTS.md 的约定为准

请进行改动。 本项目已经事先进行git备份，因此你可以大胆操作。

---

最近，./install-bensz-skills 的策略有一些轻的变化。  请问， @install 里的脚本要不要对齐一下？ 如果有必要，请你优化一下。

---

我倾向于拒绝这个pr。 请你指出 docs/pr-reviews/Git-PR-Review_huangwb8_skills_pr-1_20260330184127.md 里揭示的诸多问题，并且善意地表示目前暂时不接受改变这种改变prompt类的提交；因为目前skill正处于我个人的频繁开发中。 你帮我回复该pr的作者，然后关闭这个pr。

---

本项目有一个pr: https://github.com/huangwb8/skills/pull/1 。 请对它进行评估。 结果保存在： docs/pr-reviews 。 我怀疑：

- 作者有可能通过提交不太重要的pr，从而来蹭贡献者。因为我看了作者的仓库，他fork了很多ai相关的仓库。 所以，他有可能在系统地通过这些工作进行虚假地进行贡献，来给自己刷简历。如果是这种情况，我不打算merge他的pr
- 其它你觉得可疑的地方也要说。

# Skill加状态机和验证器

## prompt-programming

你使用 Research Literature Review 调查一下这方面的研究的基础（特别是那些领域里最为经典、知名的研究）和近3年的进展； 总结它们的研究套路、要准备什么数据、要跑什么流程/benchmark。写成 Premium级别综述， 然后保存在 ./reviews 的某个子文件夹。

---

测试运行：

```
使用 skills/beta/prompt-programming 编码下列prompt：

采用多个独立串行的subagent重复做2次下面的测试：

- 定义工作目录：
  - 输出：{WORKSPACE}=`/Volumes/2T01/Github/skills`
- Subagent 0 更新本地测试环境为最新状态。
  - 输入： 使用 install-bensz-skills 安装 {WORKSPACE}/skills/beta/validate-md-ref 。更新本机 bensz-skill-kernel 这个python包至最新版； 源代码在 {WORKSPACE}/packages/bensz-skill-kernel 。
  - 输出：无。
- Subagent 0 定义工作ID：
  - 生成一个标签作为本次测试的唯一ID： TaskID={yyyy-mm-dd-mm-ss} 。这里就是时间戳；每次测试都开一个新的； 但如果用户的多轮对话在同一个会话里，不能重复地建。
  - 输出：{TaskID}； Subagent 0 结束
- Subagent 1 运行测试
  - 输入：使用 {WORKSPACE}/skills/beta/validate-md-ref skill 检查 /Volumes/2T01/winE/我的坚果云/样式备份/网站/blognas.hwb0307.com/blog/new02/ai/GPT-5.6系列模型的社区反馈、基准表现和使用建议.md 这个博客文章的参考文献。中间的运行过程保存在 {WORKSPACE}/.bensz-api/task-lsm-validate-md-ref-{TaskID}
  - 输出：{WORKSPACE}/.bensz-api/task-lsm-validate-md-ref-{TaskID}`及其内容； 定义为`{LOGSPACE}`。Subagent 1 结束。
- Subagent 2/3/4 并行评估过程文件
  - 输入：请调查{LOGSPACE}里状态机和验证器是否生效； 如果生效，如何协作；对于整个过程你有什么看法（比如，这个实例有没有暴露出 {WORKSPACE}/packages/bensz-skill-kernel 存在的源代码缺陷 ）？如果 {WORKSPACE}/packages/bensz-skill-kernel 或者 {WORKSPACE}/skills/beta/validate-md-ref 确实有缺陷，请你写个源代码优化计划，保存在 {WORKSPACE}/docs/plans/plan-{TaskID}.md；如果没有缺陷，请客观评价并跳过修改源代码，并且不写优化计划。
  - 输出：计划文件`{WORKSPACE}/docs/plans/plan-validate-md-ref-{TaskID}.md`。 Subagent 2/3/4 结束。
- 主Agent再优化
  - 如果 `{WORKSPACE}/docs/plans/plan-validate-md-ref-{TaskID}.md` 不存在，表明优化完成，结束流程。 
  - 如果 `{WORKSPACE}/docs/plans/plan-validate-md-ref-{TaskID}.md` 不存在，表明仍需要优化，此时：
    - 输入：根据{WORKSPACE}/docs/plans/plan-validate-md-ref-{TaskID}.md 优化 {WORKSPACE}/packages/bensz-skill-kernel或{WORKSPACE}/skills/beta/validate-md-ref的源代码，跳过计划与根因核验步骤，直接开始落实计划。计划里的所有阶段的问题（p0-p2级）都要解决。如果工作时有疑问，或者有更好的方案，自己选个最优方案优化，不要问我。不要破坏其它已经存在的功能。要保证最终成品能正常、稳定、高效地工作。
    - 输出：bensz-skill-kernel和validate-md-ref的源代码更新。
```

---

使用 install-bensz-skills 安装 skills/beta/prompt-programming 。
更新本机 bensz-skill-kernel 这个python包至最新版； 源代码在 packages/bensz-skill-kernel 。

---

SKILL=`skills/beta/prompt-programming` ; 根据本项目的约定， 给`{SKILL}`加入状态机和验证器。 docs/events/2026-08-27-全生态-verifier与state设计报告.md 里有一些关于`{SKILL}`的改造建议，你可以重点参考。如果工作时有疑问，或者有更好的方案，自己选个最优方案优化，不要问我。不要破坏其它已经存在的功能。要保证最终成品能正常、稳定、高效地工作。

# Skill开发

### skills/alpha/humanization

目前， skills/alpha/humanization 的规范不错； 但是ai在实际的时候经常不会严格执行。因此，我希望你引入 verifier/state 系统，通过 bsk 进行一些约束，以加强ai对skill的一些要求的落实。请优化，版本号可更新为2.0.0。本次任务要启动多agent/多轮循环优化。

## skills/beta/bensz-r-developer

开发一个skill，名为 bensz-r-developer ，保存在 skills/beta 。它的功能是：根据一些习惯/约定辅助用户开发R语言的函数和Package。 一般来说，我有这些习惯：

- 定义一个有用的类，然后在它的上面开发函数。这个你看一下 /Volumes/2T01/winE/RCloud/RFactory/ccs 就知道了
- 假设函数有要自动保存的文件，一般会给函数指定输出文件夹（比如 output.dir ）。如果函数工作时有一些重要的中间文件（但又不是需要给用户展示的最终文件），一般会指定缓存文件夹（比如 cache.dir ）
- 函数的开始，一般会有这样的测试用代码，它里面会构建测试数据或引用一些已经存在的R内置数据，然后定义一些参数。加载里面的内容，人类可以很方便地进行手动测试：

```R
# Test
if(F){
  ...
}
```

- 像优秀的R语言高手，不局限于能运行的代码，还要优雅、易读、可维护性强
- 对并行、加速运算有有着严格的规范、管理，最好是用高效、主流的方案，不要自己造轮子； 预备着可以随时榨干用户的设备。
- 如果是开发R包， devtools，roxygen2之类的主流R管理平台都是需要用上的。 这个你看 /Volumes/2T01/winE/RCloud/RFactory/ccs 和 /Volumes/2T01/winE/RCloud/RFactory/GSClassifier 就知道了
- 有时候可能需要很高性能的计算，这个时候R是不够的。C++或某些与R良好兼容的语言通常是不错的选择，你也要仔细地考量。

请你把demo做出来，然后使用 auto-test-skills 迭代优化1次。 使用 compact-bensz-skills 压缩该skill的md。 使用 write-readme 为该skill写readme。

## skills/beta/bensz-rmd-rules

skills/beta/bensz-rmd-rules 优化：

- 

---

基于 docs/plans/2026-09-20-bensz-rmd-rules-双模式与轻量测试优化计划.md 优化skill。跳过计划与根因核验步骤， 直接开始落实计划。 计划里的所有阶段的问题（p0-p2级）都要解决。如果工作时有疑问，或者有更好的方案，自己选个最优方案优化，不要问我。不要破坏其它已经存在的功能。要保证最终成品能正常、稳定、高效地工作。

---

skills/beta/bensz-rmd-rules 优化：

- 我希望加入R生态里的target（流程管理）和renv（环境管理）机制。因为这个skill本来就是为了流程而生的，因此这个设计是好的
- 假设正在优化一个已经存在的流程，尽量维持它原有的架构，除非用户主动要求按 bensz-rmd-rules 的规范重构

这是我的初步想法。 你有什么建议？

---

其实，我希望依赖skills/beta/bensz-rmd-rules工作时， ai可以像人类那样比较机智地做分析。 打个比方，我希望它这样：

- 首先，用户肯定有一些需求； ai要充分理解用户的需求。通常，用户还会提供原始输入（比如，一个分析所依赖的数据）
- 这时，ai应该开始规划
  - 我已经知道原始数据是什么。为了完成需求，我需要做哪些分析？
  - 分析需要哪些数据？一般来说， 基于原始数据和一些初步会析， 肯定会有一些中间数据。 有一些中间数据是有必要缓存的，因为它有利于用户反复进行调试。要怎么适当地设计数据的分步骤缓存、断点续算？
  - OK，把上述问题都想清楚，这个时候就可以开始落实分析代码。先一下子把代码写出来，然后开独立的子agent至少3次串行检查一下代码有没有问题。有问题就改，没问题就跳过。 
  - 这个时候就开始写代码、跑测试。相关的约定基本同现在 skills/beta/bensz-rmd-rules 
- 我还希望ai的输出有一些约定的目录要求。 我个人的习惯是：假设项目根目录是 .  ，那么：
  - `./products/` 可以用来保存值得用户审查的、可能被其它流程复用的中间文件
  - `./raw` 一般是用户保存原始文件和材料的地方
  - `./reports` 一般是一些很重要的输出，包括图、表之类的； 用户通常是用它们来写论文的。它们往往也是在Rmd/HTml里展示用的东西。
  - 当然， 其实一般来说是有 .bensz-api/ 这个中间目录。 但这里适合放一下不太重要的、没必要给用户看的但为了维持流程运转而不得不承担的中间文件、脚本等
  - 其它的 rmd html 输出的规范，基本同现在

基于上述的描述，结合目前  skills/beta/bensz-rmd-rules 的默认约定， 请你给一个经典分析的 step-by-step 细节，让我看看你的想法对不对。 

---

skills/beta/bensz-rmd-rules 目前对于分析过程中产生的中间数据是如何处理的？有时候，一个分析可能由很多步骤组成，其中一些步骤甚至是非常耗时的。 因此， 很有必要把这些步骤的关键数据缓存下来； 否则，当用户调试的时候，就会陷入无尽的从头长期分析当中。 正确，但不优雅，也很笨。真实的人类分析，往往会将关键的中间数据保存好。一般来说，这个数据有这些特点：

- 需要经过长期、大量的运算才可以获得
- 数据结构应该是人类很容易审查的格式
- 以固定的规范来保存

目前，该skill在这方面做好了什么?还有什么没做好？

## write-readme

使用  verifier-state-architect  skill 为 skills/alpha/write-readme 这个skill设计状态机和验证器。

---

在 skills/beta 里新建一个skill，名为`write-readme`，它的作用是：为任何项目写好的 readme 文件。 请你：

- 总结社区里关于如何写好一个github readme的经验
- 找到github trending 里的优秀项目，调查它们的readme是怎么写的，总结经验
- 运用你的智慧，想一下： 一般原则是什么？具体技巧是什么？如何把它们有机结合在一起？ 不同类型的项目要不要分化为不同的模板（比如， 在 skill 的 references 里托管不同的模板、性质）
- 目前的 skills/alpha/write-skill-readme 的功能应该作为这个新skill的一部分； 即专门为agent skill写readme。skills/alpha/write-skill-readme这个skill可以legacy了，不再需要了； 按本项目的约定，你需要调整 skills/alpha/install-bensz-skills 里的部分内容，表明 write-skill-readme 这个skill不再被需要。
- readme应该有2个语种： `README.md` 是中文，`README_EN.md` 是英文。2者是完全对齐的，只是语种不同
- 其它你觉得好的特性或结构，也可以加。你自己定

skill的源代码demo出来后，使用 auto-test-skill skill 迭代优化1次。 使用 compact-bensz-skills skill 压缩skill。 

然后，你可以为 packages/bensz-skill-kernel 写readme 作为测试。 可以用多agent设计测试，完成“出品 - 评价 - 优化源代码”的多轮循环优化，最多不超过20轮； 如果出口已经足够好了也可以停止优化。

最后，使用 auto-test-skill skill 迭代优化1次。 使用 compact-bensz-skills skill 压缩skill。 
