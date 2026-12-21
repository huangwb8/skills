# Intent clarity

## Verification target

判断陌生观众在没有作者解释的情况下，能否从成片中复述简报指定的核心变化、变化对象和结果。通过表示视觉叙事与当前简报的中心意图一致，且理解不依赖旁白、片名或审阅者的推测。该 Verifier 不判定个人品味、风格优劣或商业效果，也不替代事实与权利核查。

## Inputs and evidence

要求当前 `brief`、`master_video` 和 `observation_protocol`。`brief` 至少说明受众、片头状态、片尾状态、关键因果和有意保留的歧义。`master_video` 必须指向本轮成片或受信观看入口。`observation_protocol` 说明是否先盲看、观看速度、是否静音、观察者能力和证据采集方式。可选 `storyboard`、`shot_list`、`transcript` 和 `keyframes` 用于定位误读来源。

观察者先在没有 `brief` 的情况下观看，再写一句对“发生了什么变化”的复述和一条因果解释。随后对照 `brief`，把复述中的对象、动作、结果和意义逐项绑定到镜号或时间码。只引用当前 attempt 的证据。作者说明、旧审片记录和没有时间码的印象不能作为成片理解证据。

## Execution

由受信宿主交给具备连续视频观察能力的 Agent 或人工观察者执行。观察者先盲看成片，再读取 `brief`，记录首个理解、稳定理解、误读点和依赖旁白的位置。对有声片分别记录静音理解与带声理解。观察者应指出最小可行修订，例如改变动作顺序、补足视觉因果或删除遮蔽信息，不把“再加旁白”作为默认修复。

Verifier 只汇总受绑定的观察结果。它不读取网络、不改写工程、不生成成片、不把模型对自身输出的信心当作观众证据。宿主可以进行多次独立观察，保留每次观察的 executor、时间码和证据引用。

## Output and verdicts

返回 `summary`、`findings`、`evidence_refs`、`confidence` 和 `uncertainties`。每条 finding 至少包含 `principle`、`observation`、`location` 和 `smallest_fix`。

- `pass`：独立复述准确指向 brief 的核心变化，因果链有画面证据，旁白或片名没有承担不可替代的理解工作。
- `fail`：核心变化被稳定误读、缺少关键因果、结尾没有兑现 brief，或只能依赖作者解释才能成立。
- `uncertain`：观察者之间存在无法解释的分歧，或观看条件不足以判断核心理解。
- `unchecked`：没有绑定成片、brief 或有效观察结果。
- `error`、`timed_out`、`skipped`：按宿主执行状态返回，不得降级为 `pass`。

## Failure and boundaries

缺少任一必需证据、未实际观看成片、只看静帧却判断完整叙事、把审阅者熟悉背景当作观众知识，均不能产生 `pass`。发现真实事实错误、授权问题或编码问题时引用相应证据并交给对应流程，不把它们伪装成意图问题。无法观察声音时只能判断静音理解，并把听觉结论标为 `unchecked`。结果必须绑定当前 `run_id`、`attempt_id`、契约哈希和 evidence refs，成片变更后重新执行。
