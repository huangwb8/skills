# BenszAPI App

[中文](README.md) · [English](README_EN.md) · [Instructions](SKILL.md) · [Changes](CHANGELOG.md)

Ask Chat to edit text, get a second opinion from Agent, or submit and download an image from a local assistant such as Codex. The website remains available as usual. Calls use your API key and may incur charges.

## Quick start

Use Python 3.11+ with the standard library. Copy the entire `benszapi-app` folder into the host's Skills directory, such as `~/.codex/skills/benszapi-app`, then open a new session. Chat and Agent require a server with the new App endpoint.

> $benszapi-app Ask the site's Chat to turn “please fix soon” into an actionable review comment.

> $benszapi-app Ask the site's Agent to check a public library’s deprecation notice online and list the sources it read. Then check the local project for affected calls without uploading the repository.

Codex users with BenszAPI configured can usually reuse their key. Alternatively, run these commands from the repository root. The first reads the model list. The second makes an App request.

```bash
python3 skills/alpha/benszapi-app/scripts/app.py check
printf '%s' '请给出两个替代表述' | python3 skills/alpha/benszapi-app/scripts/app.py chat
```

## Connection and access

- Explicit settings require both `BENSZAPI_BASE_URL` and `BENSZAPI_API_KEY`. Use an HTTPS root or an address ending in `/v1`. Only loopback IPs can use HTTP.
- Otherwise the script reads the active provider in `config.toml` under `CODEX_HOME` or `~/.codex`. It only accepts HTTPS subdomains of `benszresearch.com`. It uses `experimental_bearer_token`, the variable named by `env_key`, or `OPENAI_API_KEY` in `auth.json`, in that order. A missing named variable stops the request. Never paste credentials into chat or command arguments.
- The script reports the Codex host and forwards its `originator` when available. Claude Code uses its own policy. Other hosts use other. The Skill has no admin privileges or access to website history, private memory or cloud storage.

## Commands and results

| Command | Input and result |
| --- | --- |
| `check` | Reads `/v1/models` and returns status, model count and client. |
| `chat` / `agent` | Read UTF-8 text from stdin and call `/v1/apps/chat/completions`. Return answer, model, sources, status and usage. |
| `--messages` | Supply a JSON array such as `[{"role":"user","content":"你好"}]` instead. Include only relevant user and assistant turns and end with user. |
| `--web` | Allow optional research for text commands only. This may involve several model calls. Off by default. Only `access_status=read` indicates page access. |
| `image` | Read a prompt from stdin, submit one image to `/v1/images/jobs/generations` and return the job ID. |
| `status JOB_ID` / `result JOB_ID out.png` | Check with the same key. After success download to a new file in the project without overwriting files. |

## WHICHMODEL

Text uses the site's default App model. Select a specific model with `--model`. Choose one with tool support for web research. Images default to `gpt-image-2.5-flare` and accept PNG only. Use auto-draw-plot for advanced reference editing. These recommendations reflect server settings and [local defaults](config.yaml). No comparative benchmark was performed.

## FAQ

- **The check passes but chat fails?** Model discovery does not guarantee App deployment or billing eligibility. A 404 with `MODEL_NOT_IN_CATALOG` means the key cannot see that model. For other 404 errors check the server version or job ID. For 403 check host, key and group permissions. The client never falls back to plain inference.
- **Interrupted request?** Check usage before resubmitting. Resume an image using its existing ID. Report partial answers, missing sources and uncertain execution explicitly.
