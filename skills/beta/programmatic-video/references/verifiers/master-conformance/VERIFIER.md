# 母版与时间轴相符

## Verification target

核对当前本地 MP4 的实测交付参数与本次项目快照，拒绝解码失败、漏帧、时间漂移和意外音轨。通过只表示技术证据一致，不表示观看、内容正确、获授权或满意度。

## Inputs and evidence

受信入口 studio.py gate 重新采集。subject 含 master、project 两个 SHA-256 和 expected（宽高、帧数、有理帧率、视频编码和有无音轨）；context.observed 为本次全解码计量，含同一双摘要、decoded、实测字段、timing_ok 和 alerts。evidence 分别以 master、project 为 ref，带 content_hash。缺一不可。摘要不证明渲染因果关系；另核日志、工程和逐镜内容。

## Execution

只读 stdin；对照双摘要、字段、解码和时间检查，并上报待复核区段。脚本不读媒体、不取网、不信任旧结果；仅在正常入口的现场探测边界内使用，不能把手填请求当成验收。运行身份、契约哈希、超时和事件由 BSK 负责。

## Output and verdicts

stdout JSON。实测无差异、无告警才 pass；摘要错绑、字段冲突或时间异常 fail，findings 指出字段。告警未解 uncertain；输入缺失或非法 error。facts 保留双摘要，evidence_refs 引用对应来源。未执行 unchecked、skipped、timed_out 或任一非通过结果都不能标为技术合格。

## Failure and boundaries

探测器损坏、资源不足、解码失败或工具缺失可能在进入组件前终止，不产生通过。隔离问题再以新 attempt 重跑。设计性静止等可附人工解释交为带保留意见的样片，不能改写检测值。不得提交素材原文、私密路径、凭据或完整创作提示。
