#!/usr/bin/env python3
"""BenszAPI App client. Only explicit stdin is sent. No redirects or paid retries."""

import argparse
import base64
import http.client
import json
import os
from pathlib import Path
import re
import sys
import tomllib
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DEFAULTS = json.loads((ROOT / "config.yaml").read_text(encoding="utf-8"))["defaults"]
JOB_ID = re.compile(r"[A-Za-z0-9_-]{1,128}")


FAILED_JOBS = ("failed", "canceled", "orphaned", "retryable_failed")


class Failure(Exception):
    """Only fixed, safe diagnostics may be passed to the user."""


def endpoint(url, *, codex=False):
    if not isinstance(url, str) or re.search(r"[\s\\?#@]", url):
        raise Failure("invalid_site")
    u = urlsplit(url)
    host = u.hostname or ""
    if not host or u.path.rstrip("/") not in ("", "/v1"):
        raise Failure("invalid_site")
    if codex and (not host.endswith(".benszresearch.com") or u.port not in (None, 443)):
        raise Failure("not_bensz_provider")
    if u.scheme != "https" and not (
        not codex and host in ("127.0.0.1", "::1") and u.scheme == "http"
    ):
        raise Failure("https_required")
    return u


def connection_settings():
    # A site and key must always come from the same configuration.
    base, key = os.getenv("BENSZAPI_BASE_URL"), os.getenv("BENSZAPI_API_KEY")
    if base is not None or key is not None:
        if not base or not key:
            raise Failure("incomplete_site_pair")
        return endpoint(base), key
    home = (
        Path(os.environ["CODEX_HOME"])
        if os.getenv("CODEX_HOME")
        else Path.home() / ".codex"
    )
    if not home.is_absolute() or not (home / "config.toml").is_file():
        raise Failure("no_codex_config")
    with (home / "config.toml").open("rb") as f:
        config = tomllib.load(f)
    provider = config.get("model_providers", {}).get(config.get("model_provider"))
    if not isinstance(provider, dict):
        raise Failure("no_active_provider")
    site = endpoint(provider.get("base_url"), codex=True)
    key = provider.get("experimental_bearer_token")
    if not key and provider.get("env_key"):
        key = os.getenv(provider["env_key"])
        if not key:
            raise Failure("missing_provider_env_key")
    if not key and (home / "auth.json").is_file():
        key = json.loads((home / "auth.json").read_text(encoding="utf-8")).get(
            "OPENAI_API_KEY"
        )
    return site, key


class Client:
    def __init__(self):
        self.site, self.key = connection_settings()
        if not isinstance(self.key, str) or not re.fullmatch(r"[!-~]+", self.key):
            raise Failure("invalid_api_key")
        host = "other"
        if os.getenv("CODEX_THREAD_ID"):
            host = "codex"
        elif os.getenv("CLAUDECODE") == "1":
            host = "claude-code"
        self.ua = "benszapi-app/" + host

    def request(self, route, body=None):
        conn_class = (
            http.client.HTTPSConnection
            if self.site.scheme == "https"
            else http.client.HTTPConnection
        )
        conn = conn_class(
            self.site.hostname, self.site.port, timeout=DEFAULTS["timeout_seconds"]
        )
        headers = {
            "Authorization": "Bearer " + self.key,
            "User-Agent": self.ua,
            "Accept": "application/json",
        }
        # Preserve the actual Codex host on gateways predating the Skill.
        origin = os.getenv("CODEX_INTERNAL_ORIGINATOR_OVERRIDE", "")
        if self.ua == "benszapi-app/codex" and re.fullmatch(
            r"codex[_-][a-z0-9_]{1,32}", origin
        ):
            headers["originator"] = origin
        data = None
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode()
            headers["Content-Type"] = "application/json"
        try:
            conn.request(
                "POST" if body is not None else "GET", "/v1/" + route, data, headers
            )
            res = conn.getresponse()
            if 300 <= res.status < 400:
                raise Failure("redirect_refused")
            if (
                res.getheader("Content-Type", "").split(";")[0].strip().lower()
                != "application/json"
            ):
                raise Failure(f"http_{res.status}_non_json")
            limit = DEFAULTS["max_response_bytes"]
            raw = res.read(limit + 1)
            if len(raw) > limit:
                raise Failure("response_too_large")
            obj = json.loads(raw)
            if not isinstance(obj, dict):
                raise Failure("invalid_response")
            if (
                not 200 <= res.status < 300
                or obj.get("error")
                and obj.get("object") != "image.job"
            ):
                err = obj.get("error")
                code = err.get("code") if isinstance(err, dict) else None
                if code not in {
                    "INVALID_MODEL",
                    "MODEL_NOT_IN_CATALOG",
                    "API_KEY_MODEL_NOT_ALLOWED",
                    "APP_SEARCH_UNAVAILABLE",
                    "APP_EXECUTION_FAILED",
                    "harness_not_allowed",
                    "INVALID_REQUEST",
                    "APP_UNAVAILABLE",
                }:
                    code = (
                        "endpoint_or_job_not_found"
                        if res.status == 404
                        else "request_rejected"
                    )
                raise Failure(f"http_{res.status}_{code}")
            return obj
        finally:
            conn.close()


def read_input():
    raw = sys.stdin.buffer.read((1 << 20) + 1)
    if len(raw) > 1 << 20 or not raw.strip():
        raise Failure("invalid_input")
    return raw.decode("utf-8").strip()


def ask(client, args):
    text = read_input()
    messages = (
        json.loads(text) if args.messages else [{"role": "user", "content": text}]
    )
    if (
        not isinstance(messages, list)
        or not messages
        or any(
            not isinstance(m, dict)
            or set(m) != {"role", "content"}
            or m["role"] not in ("user", "assistant")
            or not isinstance(m["content"], str)
            or not m["content"].strip()
            for m in messages
        )
        or messages[-1]["role"] != "user"
    ):
        raise Failure("invalid_messages")
    body = {
        "app_surface": args.action,
        "messages": messages,
        "web_search_mode": "auto" if args.web else "off",
    }
    if args.model:
        body["model"] = args.model
    obj = client.request("apps/chat/completions", body)
    if obj.get("app_surface") != args.action or obj.get("object") != "chat.completion":
        raise Failure("unexpected_app_response")
    answer = obj["choices"][0]["message"]["content"]
    if not isinstance(answer, str) or not answer.strip():
        raise Failure("missing_answer")
    research = obj["research"]
    sources = [
        {k: s.get(k) for k in ("id", "title", "url", "access_status", "content_type")}
        for s in research.get("sources") or []
    ]
    return {
        "app": args.action,
        "model": obj["model"],
        "id": obj["id"],
        "answer": answer,
        "sources": sources,
        "usage": obj["usage"],
        **{
            k: research[k]
            for k in (
                "answer_status",
                "stop_reason",
                "model_calls",
                "search_actions",
                "page_reads",
                "execution_unknown",
            )
        },
    }


def job(client, args):
    if args.action == "image":
        data = client.request(
            "images/jobs/generations",
            {
                "model": args.model,
                "prompt": read_input(),
                "n": 1,
                "output_format": "png",
                "response_format": "b64_json",
            },
        )
    else:
        if not JOB_ID.fullmatch(args.job_id):
            raise Failure("invalid_job_id")
        route = "images/jobs/" + args.job_id
        if args.action == "result":
            target = Path(args.output)
            if (
                target.is_absolute()
                or ".." in target.parts
                or not target.resolve().is_relative_to(Path.cwd().resolve())
            ):
                raise Failure("unsafe_output")
            if (
                target.suffix.lower() != ".png"
                or not target.parent.is_dir()
                or target.exists()
            ):
                raise Failure("new_png_path_required")
            result = client.request(route + "/result")
            image = base64.b64decode(result["data"][0]["b64_json"], validate=True)
            if not image.startswith(b"\x89PNG\r\n\x1a\n") or not image.endswith(
                b"IEND\xaeB`\x82"
            ):
                raise Failure("invalid_png")
            with target.open("xb") as f:
                f.write(image)
            return {"job_id": args.job_id, "output": target.as_posix()}
        data = client.request(route)
    if (
        data.get("object") != "image.job"
        or not JOB_ID.fullmatch(data.get("job_id", ""))
        or (args.action == "status" and args.job_id != data["job_id"])
    ):
        raise Failure("invalid_job_response")
    if data.get("status") not in (
        "queued",
        "running",
        "succeeded",
        *FAILED_JOBS,
    ):
        raise Failure("invalid_job_status")
    return {k: data[k] for k in ("job_id", "status")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("check", help="Check the model endpoint without inference")
    for action in ("chat", "agent"):
        p = commands.add_parser(action, help="Read UTF-8 text from stdin")
        p.add_argument(
            "--web", action="store_true", help="Allow server-side public web research"
        )
        p.add_argument("--model")
        p.add_argument(
            "--messages",
            action="store_true",
            help="Read a JSON message array from stdin",
        )
    p = commands.add_parser(
        "image", help="Submit one image job with UTF-8 prompt from stdin"
    )
    p.add_argument("--model", default=DEFAULTS["image_model"])
    commands.add_parser("status").add_argument("job_id")
    p = commands.add_parser("result")
    p.add_argument("job_id")
    p.add_argument("output", help="New .png path relative to the project")
    args = parser.parse_args()
    client = Client()
    if args.action == "check":
        catalog = client.request("models")
        if not isinstance(catalog.get("data"), list):
            raise Failure("invalid_model_catalog")
        return {
            "models_endpoint": "ok",
            "model_count": len(catalog["data"]),
            "client": client.ua,
        }
    if args.action in ("chat", "agent"):
        return ask(client, args)
    return job(client, args)


if __name__ == "__main__":
    try:
        output = main()
    except Failure as exc:
        output = {"error": str(exc)}
    except (OSError, http.client.HTTPException):
        output = {"error": "io_or_network_error"}
    except (
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
        IndexError,
        RecursionError,
    ):
        output = {"error": "invalid_config_input_or_response"}
    sys.stdout.buffer.write((json.dumps(output, ensure_ascii=False) + "\n").encode())
    sys.exit(1 if "error" in output or output.get("status") in FAILED_JOBS else 0)
