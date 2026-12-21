"""Produce POCK, an offline instrument + its 30-second spot. Requires Playwright Chromium and FFmpeg."""

import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import wave
import sys

from playwright.sync_api import sync_playwright

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from studio import plan, record_render  # noqa: E402


APP = """<!doctype html><meta charset=utf-8><title>POCK / eight-step sequencer</title>
<style>body{margin:0;background:#f6ecd5}canvas{width:min(100vw,768px);cursor:pointer}</style>
<canvas id="face" width="768" height="432" aria-label="Tap pads to edit; press PLAY to listen"></canvas>
<script>
const c=face.getContext('2d'), ink='#181b25', ivory='#f6ecd5', red='#fa502a', blue='#7fbde9', lime='#d5e849'
const colors=[red,blue,lime], grid=[17,0,0], turn=Math.PI*2
let running=false, audio, origin, next=0
function tick(i){
  const k=i%8, a=new Float32Array(12000)
  let seed=12345
  for(let j=0;j<a.length;j++){
    const t=j/48000, f=[196,220,293.66,392,220,246.94,329.63,293.66][k]
    seed=(1664525*seed+1013904223)>>>0
    const drum=Math.sin(turn*(52*t+3*(1-Math.exp(-50*t))))*Math.exp(-18*t)
    const clap=(seed/2147483648-1)*Math.exp(-35*t)
    const note=(Math.sin(turn*t*f)+.25*Math.sin(turn*t*f*2))*Math.exp(-13*t)
    const mix=[drum*.52,clap*.22,note*.24].reduce((s,v,r)=>s+(grid[r]>>k&1)*v,0)
    a[j]=mix*Math.min(1,j/40,(12000-j)/240)
  }
  return a
}
function schedule(){
  while(running && origin+next/4<audio.currentTime+.06){
    const src=audio.createBufferSource()
    src.buffer=audio.createBuffer(1,12000,48000);src.buffer.copyToChannel(tick(next),0)
    src.connect(audio.destination);src.start(origin+next++/4)
  }
}
face.onclick=e=>{
  const x=e.offsetX*768/face.clientWidth,y=e.offsetY*432/face.clientHeight
  const k=Math.round((x-156)/76),r=Math.round((y-134)/76)
  if(k>=0&&k<8&&r>=0&&r<3&&Math.hypot(x-156-76*k,y-134-76*r)<34)grid[r]^=1<<k
  if(x>=620&&x<=732&&y>=25&&y<=75){
    running=!running
    if(running){audio=new AudioContext();origin=audio.currentTime+.03;next=0}
    else audio.close()
  }
  if(!window.capture) machine(0,running)
}
function box(x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h)}
function dot(x,y,r,color){c.fillStyle=color;c.beginPath();c.arc(x,y,r,0,turn);c.fill()}
function text(s,x,y,size,color,font='900 Arial',align='left'){
  c.font=font.replace(' ', ' '+size+'px ');c.textAlign=align;c.fillStyle=color;c.fillText(s,x,y)
}
function pad(x,y,R,r,on,hit){
  c.save();c.translate(x,y);c.scale(R/32,R/32)
  dot(0,0,32,on?colors[r]:'#373a43')
  if(on){
    c.rotate(hit*.6)
    if(!r){dot(0,0,15,ink);dot(0,0,6,ivory)}
    if(r===1)for(let i=0;i<8;i++){c.rotate(turn/8);box(-2,7,4,13,ink)}
    if(r===2)for(let i=-1;i<=1;i++)box(i*9-2,i===0?-18:-10,5,i===0?36:20,ink)
  }else dot(0,0,3,'#777982')
  c.restore()
}
function machine(b,live,caption="Tap a pad to change the loop.",labels=1){
  const i=Math.floor(b)%8,h=live?Math.pow(1-b%1,3):0
  box(0,0,768,432,ink);c.globalAlpha=labels
  text('POCK',36,69,53,ivory);text('EIGHT STEP  /  120 BPM',246,57,17,ivory,'bold monospace')
  box(620,25,112,50,red);text(live?'STOP':'PLAY',676,58,21,ink,'900 Arial','center')
  c.globalAlpha=1
  for(let k=0;k<8;k++){
    const x=156+76*k
    if(i===k&&live)box(x-33,94,66,232,'#555656')
    for(let r=0;r<3;r++){
      if(window.capture&&b<20&&k===0&&r===0)continue
      const on=grid[r]>>k&1,power=i===k&&on?h:0
      pad(x,134+r*76,30+6*power,r,on,power)
    }
  }
  for(let r=0;r<3;r++)text(['PULSE','SNAP','TONE'][r],35,140+r*76,17,colors[r],'bold monospace')
  c.globalAlpha=labels;box(0,348,768,84,ivory)
  text(caption,37,401,29,ink,'italic Georgia')
  for(let j=0;j<8;j++)dot(510+30*j,390,j===i?10:5,j===i?red:ink)
  c.globalAlpha=1
}
function update(){
  if(window.capture)return
  if(running){schedule();machine(Math.max(0,audio.currentTime-origin)*4,true)}
  requestAnimationFrame(update)
}
machine(0,false);update()
</script>"""

CUT = """() => {
window.capture=true
function ease(t){t=Math.min(1,Math.max(0,t));return t*t*(3-2*t)}
window.frame=([n,x,y,press])=>{
  const t=n/24,b=n/6,p=Math.pow(1-b%1,3),q=ease((t-3.65)/1.35),u=ease(t-23)
  c.globalAlpha=1;c.save()
  // Follow the melody across the row; the last beat pulls us back to the whole pattern.
  const focus=ease((t-11.4)/.65)-ease((t-16.25)/.8), zoom=1+1.15*focus
  const pan=Math.max(298,Math.min(564,x))
  c.translate(384,216);c.scale(zoom,zoom);c.translate(-384-(pan-384)*focus,-216-16*focus)
  machine(b,true,t<7.5?'Tap a pad to change the loop.':t<10.5?'Layer in a backbeat.':
    t<17.5?'Pick out a melody.':'Keep the loop evolving.',1-ease(focus*5))
  if(t<5){
    c.beginPath();c.rect(0,0,768,432)
    c.moveTo(566-410*q+750*q*q,216-82*q);c.arc(566-410*q,216-82*q,750*q*q,0,turn);c.fillStyle=ivory;c.fill('evenodd')
    c.globalAlpha=1-ease((t-3.2)/.6)
    text('POCK    /    120 BPM',48,64,16,ink,'bold monospace')
    text('Start with',43,205,70,ink);text('a pulse.',43,282,70,ink)
    c.globalAlpha=1
    const hit=(1-t%1)**4
    pad(566-410*q,216-82*q,(147+hit*24)*(1-q)+30*q,0,1,hit)
  }
  if(x>0){
    c.translate(x,y);c.scale(press?.72:1,press?.72:1)
    c.beginPath();c.moveTo(0,0);c.lineTo(9,32);c.lineTo(14,21);c.lineTo(28,19);c.closePath()
    c.strokeStyle=ink;c.lineWidth=5;c.stroke();c.fillStyle=ivory;c.fill()
  }
  c.restore()
  if(t>=23){
    dot(460,134,575*u,red)
    if(t>=24){
      const a=ease((t-24)/.65)
      c.globalAlpha=a
      text('POCK',384,259+45*(1-a),155,ink,'900 Arial','center')
      text('Your pocket beat kit.',384,318,36,ink,'italic Georgia','center')
      for(let i=0;i<8;i++){
        const r=(grid[2]>>i&1)?2:(grid[1]>>i&1)?1:0
        const active=Math.floor(b)%8===i
        dot(174+60*i,96,active?28:20,ink)
        pad(174+60*i,96,active?25:16,r,1,active?p:0)
      }
    }
  }
  const pcm=n%6?'':btoa(String.fromCharCode(...new Uint8Array(Int16Array.from(tick(b),v=>v*30000).buffer)))
  return [face.toDataURL().split(',')[1],pcm,grid.slice()]
}
}"""


def render(folder):
    folder.mkdir()
    folder = folder.resolve()
    app = folder / "pock.html"
    app.write_text(APP, encoding="utf-8")
    cuts = [
        (0, "Introduce the kick"),
        (120, "Tap a syncopated pulse"),
        (180, "Add two snaps"),
        (252, "Build a melody"),
        (420, "Vary the loop"),
        (540, "Resolve on the mark"),
    ]
    # Real browser events, quantized on the same 48 kHz clock as the audio mix.
    actions = [
        (126, 799, 326),
        (150, 612, 134),
        (192, 308, 210),
        (216, 612, 210),
        (264, 384, 286),
        (288, 536, 286),
        (312, 688, 286),
        (372, 156, 286),
        (432, 232, 210),
        (474, 460, 286),
        (516, 800, 220),
    ]
    frames = folder / "frames.mp4"
    wav = folder / "loop.wav"
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-loglevel",
        "error",
        "-n",
        "-f",
        "image2pipe",
        "-framerate",
        "24",
        "-vcodec",
        "png",
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        str(frames),
    ]
    spec = dict(
        width=768,
        height=432,
        fps="24",
        audio=True,
        script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        assets={"app": dict(path="pock.html", source="product.py", rights="original")},
        shots=[
            dict(
                id=f"P{i}",
                start=s,
                end=e,
                purpose=goal,
                engine="Playwright Chromium",
                assets=["app"],
            )
            for i, ((s, goal), e) in enumerate(
                zip(cuts, [t for t, _ in cuts[1:]] + [720])
            )
        ],
    )
    (folder / "project.json").write_text(json.dumps(spec, indent=2), encoding="utf-8")
    before = plan(folder / "project.json")
    with sync_playwright() as pw, wave.open(str(wav), "wb") as mix:
        mix.setparams((1, 2, 48000, 0, "NONE", ""))
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 768, "height": 432}, offline=True)
        page.set_content(APP)
        page.evaluate(CUT)
        previous = [17, 0, 0]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            for n in range(720):
                x, y, click = -1, 0, False
                for (s, x0, y0), (e, x1, y1) in zip(actions, actions[1:]):
                    if s < n <= e:
                        p = max(0, 1 - (e - n) / 18)
                        p = p * p * (3 - 2 * p)
                        x, y = x0 + p * (x1 - x0), y0 + p * (y1 - y0)
                        if n == e and x < 768:
                            page.mouse.click(x, y)
                            click = True
                png, pcm, state = page.evaluate("args => frame(args)", [n, x, y, click])
                if click != (state != previous):
                    raise RuntimeError("unexpected pad state")
                previous = state
                proc.stdin.write(base64.b64decode(png))
                if pcm:
                    mix.writeframes(base64.b64decode(pcm))
        if proc.returncode:
            raise RuntimeError("frame encoding failed")
        print("Chromium", browser.version)
        browser.close()
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-n",
            "-i",
            str(frames),
            "-i",
            str(wav),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            str(folder / "master.mp4"),
        ],
        check=True,
    )
    print(json.dumps(record_render(folder / "project.json", "master.mp4", before)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    render(parser.parse_args().folder)
