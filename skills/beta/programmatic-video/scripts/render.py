"""Optional trusted Python RGB adapter. No project file is executed."""

import json
import os
import subprocess
import tempfile
from pathlib import Path

from studio import CFG, command, digest, local, plan, require, sha, record_render


def encode(target, frames, count, fmt):
    """Stream exactly one display-order rgb24 buffer per frame."""
    size = fmt["width"] * fmt["height"] * 3
    args = [
        "ffmpeg",
        "-nostdin",
        "-loglevel",
        "error",
        "-n",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-video_size",
        f"{fmt['width']}x{fmt['height']}",
        "-framerate",
        fmt["fps"],
        "-i",
        "pipe:0",
        "-c:v",
        "ffv1",
        str(target),
    ]
    with subprocess.Popen(
        args, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL
    ) as proc:
        try:
            written = 0
            for data in frames:
                require(
                    isinstance(data, bytes) and len(data) == size and written < count,
                    "wrong RGB frame",
                )
                proc.stdin.write(data)
                written += 1
            proc.stdin.close()
            require(
                written == count and proc.wait(timeout=CFG["timeout_seconds"]) == 0,
                "incomplete shot",
            )
        finally:
            if proc.poll() is None:
                proc.kill()


def render(spec, output, painter, *, sources, versions, audio=None):
    """painter(shot) yields RGB bytes. Declare all code, assets and engine versions."""
    spec = Path(spec)
    snapshot = plan(spec)
    spec = spec.resolve()
    base = spec.parent
    dest = local(base, output, new=True)
    require(dest.suffix.lower() == ".mp4", "expected mp4")
    local(base, output + ".render.json", new=True)
    fmt = snapshot["expected"]
    require(
        fmt["codec"] == "h264"
        and fmt["audio"] == (audio is not None)
        and not (fmt["width"] % 2 or fmt["height"] % 2),
        "RGB adapter requires even H.264 and matching audio",
    )
    project = json.loads(spec.read_text(encoding="utf-8"))
    mix = []
    if audio is not None:
        wav = local(base, project["assets"][audio]["path"])
        mix = [
            "-protocol_whitelist",
            "file",
            "-f",
            "wav",
            "-i",
            str(wav),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:a",
            "aac",
        ]
    cache = base / "shot-cache"
    require(not cache.is_symlink(), "unsafe cache")
    cache.mkdir(exist_ok=True)
    require(
        cache.resolve().parent == base and sources and versions,
        "declare code and versions",
    )
    tool = command(["ffmpeg", "-version"]).stdout
    environment = [
        versions,
        [sha(Path(path)) for path in [__file__, *sources]],
        digest(tool.hex()),
    ]
    rebuilt = []
    names = []
    with tempfile.TemporaryDirectory(dir=cache) as scratch:
        work = Path(scratch)
        for s in project["shots"]:
            uid = s["id"]
            key = digest([environment, snapshot["keys"][uid]])
            clip = cache / (key + ".mkv")
            marker = cache / (key + ".sha256")
            require(
                not clip.is_symlink() and not marker.is_symlink(), "unsafe cache entry"
            )
            if not (
                clip.is_file()
                and marker.is_file()
                and marker.stat().st_size == 64
                and marker.read_bytes() == sha(clip).encode()
            ):
                tmp = work / clip.name
                encode(tmp, painter(s), s["end"] - s["start"], fmt)
                check = work / marker.name
                check.write_text(sha(tmp), encoding="ascii")
                os.replace(tmp, clip)
                os.replace(check, marker)
                rebuilt.append(uid)
            names.append(clip.name)
        # Only generated hash basenames enter the concat manifest; rebuild PTS from absolute N.
        with tempfile.NamedTemporaryFile(
            mode="w", dir=cache, encoding="ascii", delete=False
        ) as f:
            f.writelines(f"file {n}\n" for n in names)
        try:
            command(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-loglevel",
                    "error",
                    "-xerror",
                    "-n",
                    "-protocol_whitelist",
                    "file",
                    "-f",
                    "concat",
                    "-safe",
                    "1",
                    "-i",
                    f.name,
                    *mix,
                    "-vf",
                    f"setpts=N/({fmt['fps']}*TB)",
                    "-r",
                    fmt["fps"],
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    "-movflags",
                    "+faststart",
                    str(work / "master.mp4"),
                ]
            )
        finally:
            Path(f.name).unlink()
        require(plan(spec) == snapshot, "project changed; invalidate render")
        # Hard link is atomic and refuses to replace existing user files.
        os.link(work / "master.mp4", dest)
    return {
        "rebuilt": rebuilt,
        "clips": names,
        **record_render(spec, output, snapshot),
    }
