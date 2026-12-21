# 工程协议与命令

工具是可选的本地生产路径，不能替代创作。用 Python 3.11+ 与 PyYAML，核对 FFmpeg、ffprobe 和所选编码器。以下 S 代表本 Skill 的绝对安装目录，python 代表已确认的解释器；命令参数分开传，勿拼接用户字符串。工作目录仅用来定位用户显式给的项目参数。用受信、无并发写者的新目录，不在不明来源的仓库执行脚本。先复制所需媒体到干净工程，勿复用外来缓存或执行外来代码。

## 源工程

project.json 是 UTF-8 对象，最小示例为 4 秒静音片：
```json
{
  "width": 960, "height": 540, "fps": "24", "audio": false,
  "shots": [
    {"id":"thread","start":0,"end":48,"purpose":"让观众追随线头","engine":"SVG","out":"knot"},
    {"id":"map","start":48,"end":96,"purpose":"揭示线头属于路网","engine":"SVG","in":"knot"}
  ]
}
```

- 画幅正整数，fps 为正整数或有理数字符串（如 30000/1001，工具上限 240），codec 默认 h264，用 ffprobe 的视频编码名。audio 是是否应有一条声音轨。镜头 ID 唯一，只用英数字、连字符和下划线。全局帧从 0 起，按序无缝半开区间 [start,end)，时长为末尾 end/fps。转场重叠只在一个区间内合成一次。适配器用 n−start 获取局部帧，统一从 n/fps 得秒。可变帧率素材先做带时码映射的恒定帧率代理。
- 单镜扩展：subject、layout、camera、action、transition、why、sound、accept 用于描述主体与构图、动作、转场、选型、音频事件和验收条件（语义交给导演，不由脚本强制）。前镜写 out 时下一镜必须有相同 in。safe_boxes 为需完整显示的实际像素框数组，每项 [x,y,w,h]；由渲染器在极值、关键帧和字体加载后导出。未提供的框、遮挡和漏字不在检测范围内。
- 可选顶层 assets 示例：`{"mark":{"path":"art/mark.svg","source":"授权品牌包/图版二","rights":"仅本次展示；署名见片尾"}}`。记录创作者、许可原文定位、署名、有效期、生成来源与改动；字体同样登记，文件缺失即停。字体条目可附 glyphs 字符串，以可选 fonttools 读取本地 TTF/OTF 的 cmap，缺字即停；不能替代实际排版和字体回退复核。镜头 assets 是引用 ID 列表。路径相对 project.json，用正斜杠、普通文件；不接受 URL、盘符和越界。脚本不确认许可真实性。
- 全局字段可加入 seed、色彩空间、模型与工具版本、视觉规则、源代码摘要；共享源变更令所有键失效。将局部依赖写入使用它的镜头（含预滚、模拟初态、邻镜重叠和版本），不要依赖未声明的环境变量。保留锁文件、字体清单、生成命令、授权与批准的输入；不能再分发的素材提供获取条件与摘要，勿复制原件。

## 操作

```text
python S/scripts/studio.py doctor work
python S/scripts/studio.py plan work/project.json
python S/scripts/studio.py inspect work/project.json master.mp4 --sheet overview.png
python S/scripts/studio.py inspect work/project.json master.mp4 --sheet cut.png --frames 45 46 47 48 49 50
python S/scripts/studio.py gate work/project.json master.mp4 --events take-01.jsonl
```

doctor 仅查指定目录的包清单、Python 模块与 PATH，存在不表示能启动；用 1 秒实渲确认字体、浏览器、GPU、编解码器。plan 计算工程摘要、镜头键与素材摘要。inspect 面向本地 MOV/MP4，仅一视频、零或一音频；探测并全解码，返回实测 JSON；默认均匀抽样，也可指定最多 48 个帧号。sheet、events 与媒体路径都相对工程，输出必须未占用。inspect 退出 0 只代表取得事实。

**把回执写进生产步骤**。RGB 适配器与两份样例已接入。其他引擎在经审阅的 Python 驱动中，从 S/scripts 导入 studio；先 `before = studio.plan(spec)`（spec 为 Path），成功渲到新文件后立即 `studio.record_render(spec,"master.mp4",before)`。它确认输入不变，独占写 master.mp4.render.json 的工程与成片 SHA-256。不可为旧文件补开回执。外来影片没有回执只能 inspect 和人工审片。回执防误用而非签名，无法证明内容、渲染因果或抵抗故意伪造。

gate 前由获授权的宿主按 install-bensz-skills 的 scripts/install.py --force-runtime-update 确认托管环境，在用户目录的 .bensz-skills/bin/bsk（Windows 为 bsk.cmd）执行 --version 与 diagnostics；更新须授权，失败或拒绝则只交预检版。不用 PATH 的旧 BSK。gate 现场重测、核回执，写新事件文件及旁路锁；请给每次尝试新文件名。Windows 启动器拒绝含命令元字符的路径。0 为技术 accepted，1 为拒绝或待核，2 为输入、依赖、执行或绑定失败。出现异常先读 observed 和事件，错误时可单独执行 inspect 排查，绝不编辑账本。只保留当前输入的回执，变更后用新文件名重渲。

## 可选 RGB 适配器

见 [interference.py](../assets/interference.py) 和 [render.py](../scripts/render.py)。受信驱动调用 render(spec,输出名,painter,sources=源文件路径列表,versions=版本列表,audio=可选整片 WAV 素材 ID)。painter(shot) 每帧 yield 宽×高×3 字节 RGB24；输出偶数尺寸 H.264。仅把已完成的 FFV1 片段和摘要发布到工程内专属 shot-cache，重启时输入键和内容摘要均匹配才复用。改镜头字段重算该镜，换全局参数重算全片；声音独立重混。返回 rebuilt、clips 与摘要。需要足够磁盘和同卷硬链接；不支持时用引擎直接导出。不要并发写相同工程。命令超时不覆盖用户绘制函数或阻塞管道，宿主另设进程预算。崩溃后不信任临时片或半成品，用新目标重试。
