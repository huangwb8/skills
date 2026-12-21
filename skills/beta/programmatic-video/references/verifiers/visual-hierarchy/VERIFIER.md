# Visual hierarchy

## Verification target

判断在简报指定的目标观看条件下，观众是否先看到正确的主体或变化，是否能区分主信息、辅助信息和装饰，以及必要文字是否保持可读。通过表示注意顺序和信息层级服务于传播目标。该 Verifier 不规定统一画风、配色或字体，也不把“更醒目”当作独立目标。

## Inputs and evidence

要求当前 `brief`、`master_video`、`observation_protocol` 和 `viewing_spec`。`brief` 说明主信息、次信息、受众和不应被抢夺的注意点。`viewing_spec` 说明平台、目标视口、缩放、观看距离、是否需要静音和安全区。`observation_protocol` 说明观察尺寸、盲看顺序、观察者和取证方式。可选 `keyframes`、`contact_sheet`、字体清单、字幕清单和平台遮挡说明用于定位。

观察者至少在目标尺寸下看开场、最难构图、信息峰值、结尾和平台遮挡位置。记录第一注意点、第二注意点、可读性断点、视觉竞争源和被遮挡内容，并以帧号或时码引用。文字观察必须基于实际加载字体和编码后画面，不以源代码中的字号推断可读性。

## Execution

由具备视觉观察能力的 Agent 或人工观察者执行。先不读作者解释地观察首屏和关键段，再对照 `brief` 与 `viewing_spec`。观察者要说明注意点为何偏离目标，区分布局、对比、运动、字幕、遮挡和镜头时长造成的原因，并给出一个最小可行修订。

Verifier 只处理可观察的注意顺序和可读性证据。它不读取网络、不改工程、不执行外部代码，不将品牌偏好、个人审美或单一颜色喜好写成规则。多个观察者可以独立运行，分歧交由人工或上层 Agent 复核。

## Output and verdicts

返回 `summary`、`findings`、`evidence_refs`、`confidence` 和 `uncertainties`。每条 finding 至少包含 `principle`、`first_attention`、`expected_attention`、`location` 和 `smallest_fix`。

- `pass`：主信息在目标条件下获得首要注意，次要元素没有形成持续竞争，必要文字在实际画面中可读。
- `fail`：注意顺序稳定偏离传播目标，关键文字或主体在目标尺寸下不可读，或装饰持续遮蔽主信息。
- `uncertain`：缺少目标观看条件、观察者无法确认文字实际可见性，或不同观察结果无法解释。
- `unchecked`：没有绑定成片、brief、viewing_spec 或有效观察结果。
- `error`、`timed_out`、`skipped`：按宿主执行状态返回，不得降级为 `pass`。

## Failure and boundaries

静帧不能证明整段注意顺序，均匀抽帧不能替代关键动作和字幕出现时段的观察。没有目标尺寸、实际字体、平台遮挡或完整成片时，只能报告缺口。对比度、字号和安全区等机械事实可以引用工具测量，但工具结果不能单独证明视觉层级。结果必须绑定当前 `run_id`、`attempt_id`、契约哈希和 evidence refs，修订后重新执行。
