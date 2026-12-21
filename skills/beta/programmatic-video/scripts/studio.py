"""Local-only project planning, screening and technical acceptance."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import re
import shutil
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path, PureWindowsPath

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
CFG = CONFIG["production"]
CHECK = CONFIG["runtime"]["verifiers"][0]
BSK = (
    Path.home()
    / ".bensz-skills/bin"
    / ("bsk.cmd" if sys.platform == "win32" else "bsk")
)


class StudioError(ValueError):
    pass


def require(ok, reason):
    if not ok:
        raise StudioError(reason)


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def local(base, name, *, new=False):
    require(
        isinstance(name, str)
        and name
        and not PureWindowsPath(name).anchor
        and "\\" not in name
        and ":" not in name
        and ".." not in Path(name).parts
        and not re.search(r'[<>|?*"\x00-\x1f]', name)
        and all(
            not part.endswith((" ", "."))
            and not re.fullmatch(
                r"(?i)(con|aux|prn|nul|com[1-9]|lpt[1-9])(?:\..*)?", part
            )
            for part in Path(name).parts
        ),
        "unsafe project path",
    )
    target = base / name
    require(
        not target.is_symlink() and target.resolve().is_relative_to(base), "path escape"
    )
    if new:
        require(
            not target.exists() and target.parent.is_dir(),
            "output exists or parent missing",
        )
    else:
        require(target.is_file(), "missing project file")
    return target.resolve()


def positive(x):
    return type(x) is int and x > 0


def plan(spec):
    require(not spec.is_symlink() and spec.is_file(), "expected a regular spec")
    base = spec.resolve().parent
    p = json.loads(spec.read_text(encoding="utf-8"))
    require(
        all(positive(p[k]) for k in ("width", "height")) and type(p["audio"]) is bool,
        "invalid format",
    )
    require(
        re.fullmatch(r"[1-9]\d*(/[1-9]\d*)?", p["fps"]),
        "fps must be a positive rational string",
    )
    rate = Fraction(p["fps"])
    require(rate <= 240, "unsupported fps")
    require(isinstance(p["shots"], list) and p["shots"], "empty timeline")
    hashes = {}
    for key, item in p.get("assets", {}).items():
        require(
            key and item["source"].strip() and item["rights"].strip(),
            "asset provenance missing",
        )
        source = local(base, item["path"])
        hashes[key] = sha(source)
        if "glyphs" in item:
            require(
                isinstance(item["glyphs"], str) and item["glyphs"].strip(),
                "empty glyph probe",
            )
            try:
                from fontTools.ttLib import TTFont, TTLibError
            except ImportError:
                raise StudioError("glyph probe requires fonttools") from None
            try:
                with TTFont(source, lazy=True) as font:
                    cmap = font.getBestCmap() or {}
                    require(
                        all(
                            ord(ch) in cmap for ch in item["glyphs"] if not ch.isspace()
                        ),
                        "font missing glyphs",
                    )
            except TTLibError:
                raise StudioError("cannot parse font") from None
    expected = dict(
        width=p["width"],
        height=p["height"],
        fps=str(rate),
        audio=p["audio"],
        codec=p.get("codec", "h264"),
    )
    require(re.fullmatch("[a-z0-9_]+", expected["codec"]), "invalid codec")
    keys = {}
    cursor = 0
    previous = None
    shared = {k: v for k, v in p.items() if k not in {"shots", "assets"}}
    for s in p["shots"]:
        uid = s["id"]
        require(
            re.fullmatch("[a-zA-Z0-9_-]+", uid) and uid not in keys,
            "duplicate or invalid shot id",
        )
        require(
            type(s["start"]) is int
            and cursor == s["start"]
            and positive(s["end"])
            and cursor < s["end"],
            f"{uid}: gap, overlap or empty shot",
        )
        require(
            s["purpose"].strip() and s["engine"].strip(),
            f"{uid}: missing purpose or engine",
        )
        if previous is not None and "out" in previous:
            require(previous["out"] == s.get("in"), f"{uid}: continuity mismatch")
        refs = s.get("assets", [])
        require(
            isinstance(refs, list) and all(k in hashes for k in refs),
            f"{uid}: missing asset",
        )
        for x, y, w, h in s.get("safe_boxes", []):
            require(
                all(type(n) in (int, float) and math.isfinite(n) for n in (x, y, w, h))
                and x >= 0
                and y >= 0
                and w > 0
                and h > 0
                and x + w <= p["width"]
                and y + h <= p["height"],
                f"{uid}: cropped safe box",
            )
        keys[uid] = digest([shared, s, {k: hashes[k] for k in refs}])
        previous, cursor = s, s["end"]
    return {
        "project": digest([p, hashes]),
        "expected": dict(expected, frames=cursor),
        "keys": keys,
        "assets": hashes,
        "seconds": str(cursor / rate),
    }


def command(args, data=None):
    result = subprocess.run(
        args, input=data, capture_output=True, timeout=CFG["timeout_seconds"]
    )
    require(
        result.returncode == 0, f"{Path(args[0]).name} failed ({result.returncode})"
    )
    return result


def capabilities(base):
    tools = {}
    for tool in ("ffmpeg", "ffprobe", "blender", "node", "manim", "espeak-ng"):
        tools[tool] = bool(shutil.which(tool))
    for tool in ("ffmpeg", "ffprobe"):
        if tools[tool]:
            tools[tool] = (
                command([tool, "-version"])
                .stdout.decode(errors="replace")
                .splitlines()[0]
                .split(" Copyright")[0]
            )
    tools["managed_bsk"] = BSK.is_file()
    tools["python"] = {
        k: importlib.util.find_spec(k) is not None
        for k in ("PIL", "numpy", "manim", "playwright")
    }
    tools["npm_local"] = {}
    for k in (
        "hyperframes",
        "remotion",
        "three",
        "gsap",
        "@motion-canvas/core",
        "playwright",
    ):
        manifest = base / "node_modules" / k / "package.json"
        tools["npm_local"][k] = (
            json.loads(manifest.read_text(encoding="utf-8")).get("version")
            if manifest.is_file() and manifest.resolve().is_relative_to(base)
            else None
        )
    return tools


def media_input(movie):
    return [
        "-protocol_whitelist",
        "file",
        "-f",
        "mov",
        "-enable_drefs",
        "0",
        "-i",
        str(movie),
    ]


def inspect(movie, snapshot, sheet=None, picks=None):
    require(not picks or sheet, "--frames requires --sheet")
    identity = {"master": sha(movie), "project": snapshot["project"]}
    source = media_input(movie)
    probe = command(["ffprobe", "-v", "error", *source, "-show_streams", "-of", "json"])
    require(not probe.stderr, "stream probe errors")
    streams = json.loads(probe.stdout)["streams"]
    videos = [s for s in streams if s["codec_type"] == "video"]
    audio = [s for s in streams if s["codec_type"] == "audio"]
    require(
        len(videos) == 1 and len(audio) <= 1,
        "expected one video and at most one audio stream",
    )
    v = videos[0]
    fps = Fraction(v["avg_frame_rate"])
    require(fps > 0, "unknown frame rate")
    # Decode timestamps, not just container metadata. Allow one muxer tick of rounding.
    frames = command(
        [
            "ffprobe",
            "-v",
            "error",
            *source,
            "-select_streams",
            "v:0",
            "-show_entries",
            "frame=best_effort_timestamp",
            "-of",
            "csv=p=0",
        ]
    )
    require(not frames.stderr, "frame decode errors")
    stamps = [
        int(line.split(b",")[0]) for line in frames.stdout.splitlines() if line.strip()
    ]
    tick = Fraction(v["time_base"])
    duration = len(stamps) / fps
    require(stamps, "no decoded frames")
    ok = all(b > a for a, b in zip(stamps, stamps[1:])) and all(
        abs(t * tick - i / fps) <= tick for i, t in enumerate(stamps)
    )
    ok &= abs(Fraction(v["duration"]) - duration) <= max(tick, Fraction(1, 1000000))
    filters = f"blackdetect=d={CFG['black_seconds']},freezedetect=n=-55dB:d={CFG['freeze_seconds']}"
    args = [
        "ffmpeg",
        "-nostdin",
        "-hide_banner",
        "-nostats",
        "-xerror",
        *source,
        "-map",
        "0:v:0",
        "-vf",
        filters,
    ]
    if audio:
        a = audio[0]
        packets = command(
            [
                "ffprobe",
                "-v",
                "error",
                *source,
                "-select_streams",
                "a:0",
                "-show_entries",
                "frame=best_effort_timestamp,nb_samples",
                "-of",
                "csv=p=0",
            ]
        )
        require(not packets.stderr and packets.stdout.strip(), "audio decode errors")
        hz = int(a["sample_rate"])
        step = Fraction(a["time_base"])
        samples = 0
        for line in packets.stdout.splitlines():
            if not line.strip():
                continue
            stamp, size = map(int, line.split(b",")[:2])
            if size <= 0 or abs(stamp * step - Fraction(samples, hz)) > step:
                ok = False
            samples += size
        # AAC's final decoded block may include explicit tail padding.
        ok &= abs(Fraction(samples, hz) - duration) <= max(1 / fps, Fraction(1024, hz))
        ok &= (
            abs(Fraction(a["start_time"])) <= 1 / fps
            and abs(Fraction(a["duration"]) - duration) <= 1 / fps
        )
        args += ["-map", "0:a:0", "-af", "volumedetect"]
    log = command([*args, "-f", "null", "-"]).stderr.decode(errors="replace")
    alerts = re.findall(r"(?:black_start|freeze_start): *[0-9.]+", log)
    if any(item.get("rotation", 0) % 360 for item in v.get("side_data_list", [])):
        alerts.append("display_rotation")
    if v.get("sample_aspect_ratio") not in (None, "1:1", "N/A"):
        alerts.append("non_square_pixels")
    volume = {}
    if audio:
        for k in ("max_volume", "mean_volume"):
            found = re.search(k + r": ([-.0-9]+) dB", log)
            require(found, "audio level unavailable")
            volume[k] = float(found[1])
        if volume["max_volume"] >= 0:
            alerts.append("peak_at_full_scale")
        if volume["mean_volume"] < CFG["quiet_db"]:
            alerts.append("quiet_audio")
    actual = dict(
        **identity,
        decoded=True,
        timing_ok=bool(ok),
        frames=len(stamps),
        fps=str(fps),
        width=v["width"],
        height=v["height"],
        codec=v["codec_name"],
        audio=bool(audio),
        levels=volume,
        alerts=alerts,
    )
    if sheet:
        require(sheet.suffix.lower() == ".png", "sheet requires PNG")
        count = min(len(stamps), CFG["contact_frames"])
        indices = [
            round(i * (len(stamps) - 1) / max(1, count - 1)) for i in range(count)
        ]
        if picks:
            indices = sorted(set(picks))
            count = len(indices)
            require(
                count <= 48 and 0 <= indices[0] and indices[-1] < len(stamps),
                "invalid sheet range",
            )
        select = "+".join(f"eq(n\\,{i})" for i in indices)
        vf = f"select='{select}',scale=320:-2,tile=4x{math.ceil(count / 4)}:nb_frames={count}"
        command(
            [
                "ffmpeg",
                "-nostdin",
                "-n",
                "-v",
                "error",
                *source,
                "-vf",
                vf,
                "-frames:v",
                "1",
                "-update",
                "1",
                str(sheet),
            ]
        )
        require(sheet.is_file(), "sheet not produced")
        actual["sheet_frames"] = indices
    require(sha(movie) == identity["master"], "master changed while inspecting")
    return actual


def record_render(spec, name, before):
    """Call in the trusted producer immediately after a successful render."""
    require(before == plan(spec), "inputs changed during render")
    base = spec.resolve().parent
    receipt = {"master": sha(local(base, name)), "project": before["project"]}
    with local(base, name + ".render.json", new=True).open("x", encoding="utf-8") as f:
        json.dump(receipt, f)
    return receipt


def gate(snapshot, observed, events):
    require(CHECK["required"] is True and BSK.is_file(), "managed BSK required")
    require(not events.is_symlink() and not events.exists(), "use fresh event log")
    local(events.parent, events.name + ".lock", new=True)
    if sys.platform == "win32":
        require(
            all(
                not re.search(r'[&|<>^%!"\r\n()]', str(path))
                for path in (ROOT, BSK, events)
            ),
            "unsafe Windows launcher path",
        )
    run = uuid.uuid4().hex
    attempt = uuid.uuid4().hex
    ids = dict(master=observed["master"], project=snapshot["project"])
    request = {
        "request_id": run,
        "run_id": run,
        "attempt_id": attempt,
        "subject": dict(**ids, expected=snapshot["expected"]),
        "context": {"observed": observed},
        "evidence": [
            dict(
                ref=k,
                source_type="local",
                content_hash=h,
                content=h,
                collected_at=datetime.now(timezone.utc).isoformat(),
            )
            for k, h in ids.items()
        ],
    }
    result = command(
        [
            str(BSK),
            "verifier",
            "run",
            CHECK["id"],
            "--skill-root",
            str(ROOT),
            "--version",
            str(CHECK["version"]),
            "--request-file",
            "-",
            "--events",
            str(events),
            "--run-id",
            run,
            "--attempt-id",
            attempt,
        ],
        json.dumps(request).encode(),
    )
    reply = json.loads(result.stdout)
    (entry,) = reply["results"]
    require(
        reply["runtime"]["recorded"]
        and reply["request_id"] == run
        and entry["request_id"] == run
        and entry["verifier_id"] == CHECK["id"]
        and reply["requirement"]["required"] is True,
        "invalid verification binding",
    )
    (component,) = entry["component_results"]
    require(
        entry["run_id"] == run
        and entry["attempt_id"] == attempt
        and entry["verifier_version"] == str(CHECK["version"])
        and component["run_id"] == run
        and component["attempt_id"] == attempt
        and component["pack_id"] == CHECK["id"]
        and component["pack_version"] == entry["verifier_version"]
        and component["contract_hash"]
        and component["contract_hash"] == entry["contract_hash"]
        and component["plan_hash"]
        and component["plan_hash"] == entry["plan_hash"],
        "wrong attempt or contract",
    )
    decision = reply["gate"]["decision"]
    # The caller passed a new log. Bind the persisted decision to this result, not an old attempt.
    result_event, gate_event = [
        json.loads(line) for line in events.read_text(encoding="utf-8").splitlines()
    ]
    require(
        all(
            e["run_id"] == run and e["attempt_id"] == attempt
            for e in (result_event, gate_event)
        )
        and result_event["payload"]["verdict"] == entry["verdict"]
        and gate_event["payload"]["decision"] == decision
        and gate_event["payload"]["result_event_id"] == result_event["event_id"],
        "missing or mismatched audit trail",
    )
    if decision == "allow":
        require(
            component["execution_status"] == "completed"
            and component["verdict"] == "pass"
            and component["facts"] == ids
            and entry["execution_status"] == "completed",
            "unbound pass",
        )
    return dict(
        run=run,
        attempt=attempt,
        decision=decision,
        verdict=entry["verdict"],
        accepted=decision == "allow" and entry["verdict"] == "pass",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("doctor").add_argument("directory", type=Path)
    for name in ("plan", "inspect", "gate"):
        p = sub.add_parser(name)
        p.add_argument("spec", type=Path)
        if name != "plan":
            p.add_argument("movie")
            p.add_argument("--sheet")
            p.add_argument("--frames", type=int, nargs="+")
        if name == "gate":
            p.add_argument("--events", required=True)
    args = parser.parse_args()
    if args.action == "doctor":
        print(json.dumps(capabilities(args.directory.resolve(strict=True)), indent=2))
        return 0
    base = args.spec.resolve().parent
    snapshot = plan(args.spec)
    report = dict(snapshot)
    if args.action != "plan":
        movie = local(base, args.movie)
        sheet = local(base, args.sheet, new=True) if args.sheet else None
        actual = inspect(movie, snapshot, sheet, args.frames)
        report["observed"] = actual
        if args.action == "gate":
            receipt = json.loads(
                local(base, args.movie + ".render.json").read_text(encoding="utf-8")
            )
            require(
                receipt == {k: actual[k] for k in ("master", "project")},
                "missing or stale render binding",
            )
            events = local(base, args.events, new=True)
            report["technical"] = gate(snapshot, actual, events)
            require(
                snapshot == plan(args.spec) and sha(movie) == actual["master"],
                "inputs changed; discard result",
            )
    print(json.dumps(report, indent=2))
    return 0 if report.get("technical", {}).get("accepted", True) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (
        ValueError,
        TypeError,
        RuntimeError,
        AttributeError,
        KeyError,
        ArithmeticError,
        OSError,
        subprocess.TimeoutExpired,
    ) as error:
        print(
            str(error) if isinstance(error, StudioError) else type(error).__name__,
            file=sys.stderr,
        )
        sys.exit(2)
