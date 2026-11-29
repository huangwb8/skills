# Lean 4 与 Mathlib

## 在首轮建立编译回路

1. **检查实际可用性。** 定位现有 `lean`、`lake` 和 Elan 安装。找到目标项目的 `lean-toolchain`、`lakefile.lean` 或 `lakefile.toml`、`lake-manifest.json`。在受信项目中用 `lake env lean --version` 核对工具链，再编译一个只导入本题所需模块的探针。只有 PATH 缺失时补齐当前进程路径。记录实际 Lean 版本和 Mathlib commit。
2. **缺什么就主动安装什么。** 数学求解需要工具时，Agent 直接执行安装并接着验证。默认在本轮工作区内设置独立的 `ELAN_HOME`、Mathlib 缓存目录和进程级 PATH。缺少 Elan 时，根据操作系统和架构从官方发布页下载、核对发行物并解包，运行 `elan-init -y --no-modify-path --default-toolchain none`。Windows 用对应发行物中的 `elan-init.exe`，在 PowerShell 设置本进程的 `$env:ELAN_HOME` 和 `$env:Path`。通过 `elan toolchain install <工具链ID>` 安装缺失工具链。已有项目使用 `lean-toolchain` 指定的工具链。项目内可用 `lake` 命令验证锁定版本，无项目时用 `lean +<工具链ID> --version`。
3. **配置 Mathlib。** 已声明 Mathlib 的项目按原清单补齐依赖和缓存。没有此依赖但本题需要 Mathlib 时，按下文在任务工作区建立独立的锁定项目。用 `lake exe cache get <模块名>` 获取任务所需模块，避免为 `import Mathlib` 下载整个库。复用同一锁定环境供各路线使用。
4. **编译通过才算可用。** 使用 `lake env lean Probe.lean` 编译包含目标导入和最小定理的探针，记录退出码、版本及复跑入口。环境就绪后继续本轮的建模和求解。

### 创建锁定的 Mathlib 环境

选择 Mathlib 官方稳定标签或已验证的提交，读取同一修订中的 `lean-toolchain`，用该文件指定的工具链替换下文的 `<工具链ID>`。在任务工作区的空目录运行 `lake +<工具链ID> init ConjecturePlayground`。在生成的 `lakefile.toml` 中添加依赖，并替换标签占位。

```toml
[[require]]
name = "mathlib"
git = "https://github.com/leanprover-community/mathlib4.git"
rev = "<Mathlib 标签或提交>"
```

运行 `lake update` 生成依赖锁，核对工具链和实际 Mathlib 提交，再获取需要的模块。Mathlib 版本支持时，可在这次更新的进程环境设置 `MATHLIB_NO_CACHE_ON_UPDATE=1`，将缓存下载留给定向的 `lake exe cache get <模块名>`。保留 `lean-toolchain` 和 `lake-manifest.json` 供复跑。

### 安装失败

区分下载、工具链、链接和模块问题。暂时性下载故障优先重试缺失项，也可尝试同版缓存或可信相容入口。旧版 Mathlib 原生缓存程序有链接错误时，可先构建缓存工具所需模块，再按锁定版本使用解释入口。对 Mathlib v4.19.0，可在工作区项目内运行 `lake env lean --run .lake/packages/mathlib/Cache/Main.lean get Mathlib.Data.Int.Basic`。在预算允许时也可从锁定源码构建。宿主权限、平台或网络仍阻断安装时，保留日志，继续可执行的子目标，并报告哪些检查尚未完成。外来的 Lean 文件、Lake 配置、插件和 tactic 可执行代码，运行前审查并限制其访问范围。

官方入口见 [Elan](https://github.com/leanprover/elan/releases)、[Mathlib 安装指南](https://leanprover-community.github.io/install/project.html)、[Lean 证明验收](https://lean-lang.org/doc/reference/latest/ValidatingProofs/)。

## 用诊断驱动推理

- 先 formalize 类型、域及假设。对照原话检查 `ℕ` 截断减法、`ℤ`、`ℝ` 强制转换、空域或空集、全局实例、非零假设和隐式参数。用 `#check`、`#print` 和显式 `show` 检查目标。先用可信库中的定义和版本可用的查询入口。
- 用 `exact?`、`apply?`、`rw?` 或语义检索定位引理，先核对签名再使用。按目标类型小范围尝试 `simp?`、`norm_num`、`omega`、`linarith`、`nlinarith`、`ring`、`aesop` 或 `grind`。tactic 和入口随版本变化，使用编译确认。缩小至实际需要的导入和局部搜索范围。
- 将自然语言路线变为最小 Lean 引理，用 `lake env lean Draft.lean` 或项目的 Lean LSP 读取最小失败目标。分别判断缺类型实例、重写方向、局部化简、超预算或缺数学引理。根据具体 proof state 修正自然语言证明，再编译对应义务。反过来，若自然语言论证发现陈述更强或更弱，另存命题修订并重验已有引理。
- 草稿允许在单独文件用临时占位显示目标。先把目标定义和签名冻结在受信文件。验收时用单独文件导入候选和原声明并编译精确类型检查，例如 `example : Target := Candidate.result`，或按官方指南使用 Comparator。额外核对定义展开与用户语义。交付文件使用 `set_option warningAsError true`，在干净工作区重跑 `lake env lean Candidate.lean` 或等价构建，保留退出状态。用 `#print axioms` 查每个核心结论的传递依赖，披露采用的公理和额外信任边界。出现 `sorryAx`、未授权自定义公理、信任绕过选项或未闭合依赖，就保留为草稿。
- 对可疑来源或高风险结果使用 Lean 官方验收指南中的隔离与重查方法，并审核导入及受信环境。有意改写类型或篡改工具链时，编译输出本身缺乏独立性。核验原命题对应关系和重现后再提升状态。

## 示例

如果「自然数平方严格增长」的初始编码允许 `a ≤ b`，先令 `a = b` 检查边界。保留反例后，分别讨论 `a < b` 时严格增长、`a ≤ b` 时非减。两条新命题分别形式化。用 `#check` 检查单调性引理假设，并给失败的非线性步骤拆出顺序与乘积子目标。
