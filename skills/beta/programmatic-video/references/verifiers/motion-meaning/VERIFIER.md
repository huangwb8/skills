# Motion meaning

## Verification target

判断主要动作、速度变化和转场是否让观众看见状态变化、因果关系和结果，判断运动是否承担叙事职责。通过表示动作的启动、发展、接触、转折和收势足以支持当前简报。该 Verifier 不规定某种动画风格、帧率或特效菜单，也不把平滑度等同于表达力。

## Inputs and evidence

要求当前 `brief`、`master_video` 和 `observation_protocol`。`brief` 至少说明主要动作、状态变化、关键因果和有意的停顿或破格。`observation_protocol` 说明正常速度、慢放、静音或带声观看方式、连续观看范围和观察者能力。可选 `shot_list`、`timeline`、`keyframes`、`audio_events` 和交接令牌用于定位动作与切点。

观察者在正常速度下完整观看关键段，再对启动、极值、接触、切点、收势和结尾补看连续帧。记录观众能否预测或解释下一步、动作是否有明确对象和结果、转场是否保留空间/时间/因果关系，以及声音是否帮助或遮蔽动作。每条判断绑定镜号、绝对帧或时间码。

## Execution

由具备连续视频观察能力的 Agent 或人工观察者执行。先不读作者解释地观看，再对照 `brief`。观察者把问题归因到相位、速度、遮挡、重心、切点、动作缺口、过度运动或音画错位，并提出最小修订。对于故意的停顿、跳跃或破格，只有在 brief 或观察证据说明其承担表达作用时才保留为预期体验。

Verifier 只汇总受绑定的观察结果。它不读取网络、不改工程、不执行外部代码，也不把单帧差异、自动光流或模型自评当作动作意义。无法连续观看时必须返回 `unchecked` 或 `uncertain`。

## Output and verdicts

返回 `summary`、`findings`、`evidence_refs`、`confidence` 和 `uncertainties`。每条 finding 至少包含 `principle`、`expected_motion`、`observed_motion`、`location` 和 `smallest_fix`。

- `pass`：主要动作的因果和结果可被看见，关键转场支持理解，节奏和停顿没有遮蔽核心变化。
- `fail`：动作无法解释、因果断裂、切点造成稳定误读，或装饰性运动持续干扰核心动作。
- `uncertain`：连续观看范围不足、音画观察条件缺失，或观察者对动作意义存在无法解释的分歧。
- `unchecked`：没有绑定成片、brief 或有效观察结果。
- `error`、`timed_out`、`skipped`：按宿主执行状态返回，不得降级为 `pass`。

## Failure and boundaries

抽帧不能证明动作连续性，单看波形不能证明音画同步，单看时间戳不能证明因果可见。没有 brief 时只能记录观察到的运动，不能判断是否服务于目标。发现编码、帧数或音频解码问题时交给 `master-conformance` 和工程流程。结果必须绑定当前 `run_id`、`attempt_id`、契约哈希和 evidence refs，重剪或改变全局时间参数后重新执行。
