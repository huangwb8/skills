# BenszAPI App

[中文](README.md) · [English](README_EN.md) · [执行规范](SKILL.md) · [更新记录](CHANGELOG.md)

在 Codex 等本地助手中请站内 Chat 润色、请 Agent 给第二意见，或提交一张图片并下载。网站仍按原方式使用。调用走你的 API Key，可能产生费用。

## 快速开始

需要 Python 3.11+，只用标准库。把整个 `benszapi-app` 目录放进宿主的 Skills 目录，例如 `~/.codex/skills/benszapi-app`，重新打开会话。聊天和 Agent 需要站点部署新版 App 接口。

> $benszapi-app 请用站内 Chat 把「建议尽快修复」改成一句措辞明确的评审意见。

> $benszapi-app 请站内 Agent 联网查证某个公开库的弃用公告，列出实际读到的来源。然后在本地检查项目中哪些调用会受影响，不上传仓库。

已配置 BenszAPI 的 Codex 通常无需再填密钥。也可以从仓库根目录直接运行以下命令，预检只读模型目录，下一条会发起一次站内请求。

```bash
python3 skills/alpha/benszapi-app/scripts/app.py check
printf '%s' '请给出两个替代表述' | python3 skills/alpha/benszapi-app/scripts/app.py chat
```

## 连接与权限

- 显式设置时，`BENSZAPI_BASE_URL` 与 `BENSZAPI_API_KEY` 必须成对提供。自建站使用 HTTPS 根地址或带 `/v1` 的地址。只有本机回环 IP 可以使用 HTTP。
- 否则读取 `CODEX_HOME` 或 `~/.codex` 下 `config.toml` 当前 provider，仅接受 HTTPS 的 `benszresearch.com` 子域名。依次使用 `experimental_bearer_token`、`env_key` 指向的变量或 `auth.json` 的 `OPENAI_API_KEY`。已指定的变量缺失时停止。不要向对话或命令行粘贴密钥。
- Codex 会话按实际宿主报告，并传递可用的 `originator`。Claude Code 按自身策略检查，其余宿主按 other 处理。没有管理员权限，也不会读取或写入网页会话、个人记忆或云盘。

## 命令与结果

| 命令 | 输入与结果 |
| --- | --- |
| `check` | 读取 `/v1/models`，返回目录状态、模型数与客户端。 |
| `chat` / `agent` | 从标准输入读取 UTF-8 文本，调用 `/v1/apps/chat/completions`。返回正文、模型、来源、状态和用量。 |
| `--messages` | 文本命令改读 JSON 数组，如 `[{"role":"user","content":"你好"}]`。自行带上需要的 user 和 assistant 消息，最后一条为 user。 |
| `--web` | 仅对文本命令开放按需查证，可能有多次模型调用。默认关闭。只有 `access_status=read` 表示读到网页。 |
| `image` | 从标准输入读提示词，向 `/v1/images/jobs/generations` 提交一张图，立即返回任务编号。 |
| `status JOB_ID` / `result JOB_ID out.png` | 用同一 Key 查询，成功后下载到当前项目内的新文件。不会覆盖已有文件。 |

## WHICHMODEL

文本默认使用站内 App 的默认模型。需要指定时使用 `--model`，联网查证要选择支持工具调用的模型。图片默认 `gpt-image-2.5-flare`，只接收 PNG。复杂参考图编辑请用 auto-draw-plot。以上基于站点的模型设置和[本地默认值](config.yaml)，未做跨模型性能排名。

## 常见问题（FAQ）

- **预检通过却不能聊天？** 模型目录不保证 App 已部署或可计费。404 且含 `MODEL_NOT_IN_CATALOG` 表示模型不在当前 Key 的目录，其他 404 请检查服务端版本或任务编号，403 请检查当前宿主、Key 和分组授权。脚本不会改用普通推理。
- **请求中断？** 先核对用量，避免重复付费。已有图片编号就继续查询。返回部分答案、无来源或执行状态不明时，请保留这些限制。
