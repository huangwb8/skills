"""Opt-in multimedia integration: installed beta Skill, FFmpeg and managed BSK."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/beta/programmatic-video"
pytestmark = pytest.mark.skipif(
    os.environ.get("VIDEO_STUDIO_E2E") != "1",
    reason="requires ffmpeg, PyYAML and confirmed managed BSK",
)


@pytest.fixture(scope="module")
def install():
    (ROOT / "tmp").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT / "tmp", prefix="studio ") as tmp:
        work = Path(tmp)
        home = work / "home"
        home.mkdir()
        env = dict(
            os.environ,
            HOME=str(home),
            USERPROFILE=str(home),
            PYTHONDONTWRITEBYTECODE="1",
        )
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "skills/alpha/install-bensz-skills/scripts/install.py"),
                "--source",
                str(SKILL.parent),
                "--skill",
                SKILL.name,
                "--codex",
            ],
            cwd=work,
            env=env,
            check=True,
            timeout=90,
        )
        copy = home / ".codex/skills" / SKILL.name
        # The official installer intentionally omits top-level user documentation.
        for f in SKILL.rglob("*"):
            if f.parent == SKILL and f.name in {
                "README.md",
                "README_EN.md",
                "CHANGELOG.md",
            }:
                assert not (copy / f.name).exists()
                continue
            if f.is_file() and "__pycache__" not in f.parts:
                assert (copy / f.relative_to(SKILL)).read_bytes() == f.read_bytes()
        yield copy, work


def run(root, *args, code=0, **kwargs):
    result = subprocess.run(
        [sys.executable, "-B", str(root / "scripts/studio.py"), *args],
        cwd=root.parents[3],
        capture_output=True,
        timeout=90,
        **kwargs,
    )
    assert result.returncode == code, result.stderr.decode(errors="replace")
    return json.loads(result.stdout) if result.stdout else None


def project(work):
    spec = work / "project.json"
    doc = dict(
        width=160,
        height=90,
        fps="24",
        audio=False,
        shots=[
            dict(id="first", start=0, end=24, purpose="rise", engine="RGB", out="sky"),
            dict(
                id="last",
                start=24,
                end=48,
                purpose="fall",
                engine="RGB",
                **{"in": "sky"},
            ),
        ],
    )
    spec.write_text(json.dumps(doc), encoding="utf-8")
    return spec, doc


def test_plan(install, monkeypatch):
    root, work = install
    spec, doc = project(work)
    monkeypatch.setenv("PATH", "")
    assert not run(root, "doctor", work)["ffmpeg"]
    assert run(root, "plan", spec)["seconds"] == "2"
    for change in [
        dict(id="first"),
        dict(start=25),
        dict(start=23),
        dict(end=24),
        {"in": "ground"},
        dict(safe_boxes=[[20, 0, 141, 90]]),
        dict(assets=["lost"]),
    ]:
        broken = dict(doc, shots=[doc["shots"][0], dict(doc["shots"][1], **change)])
        spec.write_text(json.dumps(broken), encoding="utf-8")
        run(root, "plan", spec, code=2)
    for path in ("../x", "D:/font", "missing.wav"):
        broken = dict(
            doc, assets={"asset": dict(path=path, source="self", rights="own")}
        )
        spec.write_text(json.dumps(broken), encoding="utf-8")
        run(root, "plan", spec, code=2)
    doc.update(fps="30000/1001")
    doc["shots"][-1]["end"] = 900000
    spec.write_text(json.dumps(doc), encoding="utf-8")
    assert run(root, "plan", spec)["seconds"] == "30030"


def test_recovery(install):
    root, work = install
    spec, _ = project(work)
    # Exercise the installed public adapter in an unrelated process.
    subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            """
import json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from render import render
p=Path("project.json")
def paint(shot):
    for f in range(shot["start"],shot["end"]):
        if fail and f==32: raise InterruptedError
        yield bytes([f*4,50,shot.get("blue",60)])*160*90
def make(name):
    return render(p,name,paint,sources=[Path(sys.argv[1])/"render.py"],versions=["test"])
fail=True
try: make("lost.mp4")
except InterruptedError: pass
else: raise AssertionError
assert not Path("lost.mp4").exists()
fail=False
a=make("good.mp4")
assert a["rebuilt"]==["last"]
b=make("repeat.mp4")
assert b["master"]==a["master"] and not b["rebuilt"]
doc=json.loads(p.read_text(encoding="utf-8"))
doc["shots"][1]["blue"]=210
p.write_text(json.dumps(doc),encoding="utf-8")
c=make("edited.mp4")
assert c["rebuilt"]==["last"] and c["master"]!=a["master"]
(Path("shot-cache")/a["clips"][0]).write_bytes(b"broken")
assert make("repaired.mp4")["rebuilt"]==["first"]
""",
            str(root / "scripts"),
        ],
        cwd=work,
        check=True,
        timeout=60,
    )
    run(root, "gate", spec, "good.mp4", "--events", "stale.jsonl", code=2)
    ok = run(root, "gate", spec, "edited.mp4", "--events", "ok.jsonl")
    assert ok["technical"]["accepted"]
    events = [
        json.loads(s)
        for s in (work / "ok.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    assert len(events) == 2 and all(
        e["attempt_id"] == ok["technical"]["attempt"] for e in events
    )
    run(root, "gate", spec, "edited.mp4", "--events", "ok.jsonl", code=2)
    if os.name != "nt":
        (work / "trap.lock").symlink_to(work / "unwanted")
        run(root, "gate", spec, "edited.mp4", "--events", "trap", code=2)
        assert not (work / "unwanted").exists()
        (work / "linked.json").symlink_to(spec)
        run(root, "plan", work / "linked.json", code=2)
    shutil.copyfile(work / "good.mp4", work / "edited.mp4")
    run(root, "gate", spec, "edited.mp4", "--events", "replaced.jsonl", code=2)


@pytest.mark.parametrize(
    "case", ["black", "short", "audio", "gap", "rotated", "quiet", "peak", "broken"]
)
def test_negative_media(install, case):
    root, work = install
    spec, doc = project(work)
    doc["audio"] = case in {"audio", "gap", "quiet", "peak"}
    spec.write_text(json.dumps(doc), encoding="utf-8")
    args = ["ffmpeg", "-nostdin", "-v", "error", "-n"]
    source = "color=black" if case == "black" else "testsrc2"
    producer = args + [
        "-f",
        "lavfi",
        "-i",
        f"{source}:s=160x90:r=24" if case == "black" else source + "=s=160x90:r=24",
    ]
    if case in {"gap", "quiet", "peak"}:
        gain = {"gap": "0.2", "quiet": "0.00001", "peak": "1.5"}[case]
        producer += ["-f", "lavfi", "-i", f"aevalsrc={gain}*sin(2*PI*440*t):s=48000"]
    name = case + ".mp4"
    movie = work / name
    pre = work / (case + "-src.mp4") if case in {"gap", "rotated"} else movie
    # Synthetic requests are test fixtures, never production render receipts.
    snapshot = run(root, "plan", spec)
    subprocess.run(
        producer + ["-t", "1" if case == "short" else "2", "-c:v", "libx264", str(pre)],
        check=True,
        timeout=30,
    )
    if case == "gap":
        subprocess.run(
            args
            + [
                "-i",
                str(pre),
                "-c",
                "copy",
                "-bsf:a",
                "noise=drop='between(n,20,60)'",
                str(movie),
            ],
            check=True,
            timeout=30,
        )
    if case == "rotated":
        subprocess.run(
            args
            + ["-display_rotation", "90", "-i", str(pre), "-c", "copy", str(movie)],
            check=True,
            timeout=30,
        )
    if case == "broken":
        movie.write_bytes(b"not a movie")
        run(root, "inspect", spec, name, code=2)
        return
    import hashlib

    receipt = dict(
        master=hashlib.sha256(movie.read_bytes()).hexdigest(),
        project=snapshot["project"],
    )
    (work / (name + ".render.json")).write_text(json.dumps(receipt), encoding="utf-8")
    result = run(root, "gate", spec, name, "--events", case + ".jsonl", code=1)
    assert not result["technical"]["accepted"]
    if case in {"black", "quiet", "peak", "rotated"}:
        assert (
            result["technical"]["verdict"] == "uncertain"
            and result["observed"]["alerts"]
        )
    else:
        assert result["technical"]["verdict"] == "fail"


def test_invalid_request(install):
    root, work = install
    script = root / "references/verifiers/master-conformance/scripts/verify.py"
    for data in (b"{", b"{}", b"[]"):
        raw = subprocess.check_output(
            [sys.executable, "-B", str(script)], input=data, cwd=work, timeout=10
        )
        assert json.loads(raw)["verdict"] == "error"


def test_timeouts_and_stale_attempt(install):
    root, work = install
    # Inject failure only at the transport boundary, never manufacture a pass.
    subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            """
from pathlib import Path
import json,sys,subprocess
sys.path.insert(0,sys.argv[1])
import studio
spec=Path("tiny.json")
spec.write_text(json.dumps(dict(width=16,height=16,fps="24",audio=False,shots=[
 dict(id="s",start=0,end=2,purpose="test",engine="test")])),encoding="utf-8")
p=studio.plan(spec)
obs=dict(**p["expected"],project=p["project"],master="a"*64,decoded=True,timing_ok=True,alerts=[])
real=studio.command
def wrong(args,data):
    result=real(args,data)
    doc=json.loads(result.stdout)
    doc["results"][0]["attempt_id"]="old"
    result.stdout=json.dumps(doc).encode()
    return result
studio.command=wrong
try: studio.gate(p,obs,Path("transport.jsonl").resolve())
except studio.StudioError as e: assert "attempt" in str(e)
else: raise AssertionError
studio.CFG["timeout_seconds"]=0.1
try: real([sys.executable,"-c","import time;time.sleep(5)"])
except subprocess.TimeoutExpired: pass
else: raise AssertionError
""",
            str(root / "scripts"),
        ],
        cwd=work,
        check=True,
        timeout=30,
    )
