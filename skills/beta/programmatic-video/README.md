<div align="center">
<h1>programmatic-video</h1>
<p><strong>先决定观众应该看见什么变化，再用代码设计、渲染和复核它。</strong></p>
<p>Beta · Agent Skills · Python 3.11+ · <a href="README.md">中文</a> · <a href="README_EN.md">English</a></p>
</div>

从一句话或已有素材开始，和编程 Agent 一起制作可修改、可局部重渲的程序化视频工程。它不是输入脚本就自动套版的生成器，也不需要视频生成模型。适合品牌短片、软件演示、科学讲解、数据叙事和混合媒体。仅做格式转换、幻灯片、静态图或摘要时不必调用。

## 快速开始

在本仓库根目录显式安装候选技能；以下 python 均指符合要求的解释器：

```sh
python skills/alpha/install-bensz-skills/scripts/install.py --source skills/beta --skill programmatic-video --codex
```

Claude Code 改用 --claude。重新加载技能后试着说：

> 用 programmatic-video 做一支 8 秒的静音短片：最后一扇窗的灯飞出楼群，变成日出。先让我看最难的一次交接，交付横版 MP4 和可改源码。

说明受众、画幅、时长、真实素材和授权范围即可。无特殊偏好时让 Agent 自选风格和最低成本路线。若重视精确性，可这样委托：

> 用 programmatic-video 修改现有讲解片。用我提供的实验数据替换中间两镜，保留误差范围、开头结尾和原旁白。不要上传文件。只重算受影响部分，复核前后切点，并列出不能确认的事项。

## 工作方式和交付

Agent 先给出创意依据、视觉规则和分镜，再试拍、看样、局部修订并复检编码文件。交付通常包括视频、源码、素材与许可清单、环境与重建命令、审片记录。只需要分镜、试片或审片时请直接说明。远程服务、付费操作、下载与发布不是默认行为。

需要创意质量复核时，可要求独立运行 `intent-clarity`、`visual-hierarchy` 或 `motion-meaning`。它们分别观察核心意图、注意层级和动作意义，要求当前成片、简报、观看条件及时间码证据。三个检查默认提供 advisory 建议，不把模型自评或静帧印象当作通过，也不替代技术 Gate。

## 本地实渲示例

安装不会下载渲染器。检查已有 Python、PyYAML、FFmpeg 和 ffprobe；需要 libx264 与 AAC。科学片另需 Pillow ≥10.1（含 FreeType）和 NumPy；产品片另需 Playwright 及匹配的 Chromium。示例目录必须是尚不存在的新路径。以下从源码根运行，也可换成已安装目录的绝对路径：

```sh
python skills/beta/programmatic-video/scripts/studio.py doctor .
python skills/beta/programmatic-video/assets/interference.py wave-demo
python skills/beta/programmatic-video/assets/product.py beat-demo
python skills/beta/programmatic-video/scripts/studio.py inspect wave-demo/project.json master.mp4 --sheet crossing.png --frames 110 112 120 129
```

打开对应目录的 master.mp4。前者用两列脉冲展示瞬间相消，后者在浏览器实际点击自制节拍器，输出另含可离线打开的 pock.html。点击前请将播放音量调低。示例是两种独立创作，不限制新项目。

## 审核与常见问题（FAQ）

- **如何验收？** [工程协议](references/project.md)说明 plan、inspect、gate、依赖和回执。技术验收需获准确认最新托管 BSK；无此条件仍可预览。查看[配置](config.yaml)和[审片单](references/review.md)。技术通过不等于已通看、试听或可发布。
- **能用别的引擎吗？** 可以。[路线选择](references/engines.md)区分可直接运行的样例和需自行编写的引擎驱动。自带检查针对本地单视频、至多一音轨的 MP4/MOV；多个声道总线先另存母带再混出审片版。
- **为什么拿到待审版？** 冻结告警可能来自有意停顿。请查看标注时段，不要调宽阈值追求通过。缺少素材权限、环境、成片回执或实际观看能力也会限制验收。

## WHICHMODEL

2026-12-15。依据 [Willison 的实作复盘](https://simonwillison.net/2026/Dec/13/astra-is-a-beast/)、[Zero Likes](https://github.com/simonw/zero-likes) 和 [Agent Demos](https://github.com/RezAIT00/agent-demos) 的社区样本，不是厂商排名或同题模型评测。

| 任务 | 优先能力 | 验证办法 |
|---|---|---|
| 创意与跨镜实现 | 能维护长程状态、编写可运行代码并调用工具的 Agent | 试改一镜，核对相邻镜和锁定部分 |
| 构图与动态调试 | 能读实际画面、定位相邻帧差异的视觉模型 | 让它指出具体帧和可重现的问题 |
| 混音与终审 | 有声音和连续视频输入的审阅者，或人工 | 无听音工具就交待听清单，不能代听 |

可从 GPT-6.3 Astra 或同类宿主开始；模型名不能替代工具权限。先试最难的短段，再决定是否扩大预算。没有可信的跨厂商成本和胜率数据。
