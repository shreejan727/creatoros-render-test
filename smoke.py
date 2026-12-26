"""Small deterministic regression fixture. No external API calls."""
import base64
import json
import subprocess
import time
import wave

import numpy as np
from kokoro_onnx import Kokoro
from playwright.sync_api import sync_playwright

start = time.monotonic()
line = "Your router sends messages to your phone using radio waves."
model = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
voice, sr = model.create(line, voice="am_michael", speed=0.95, lang="en-us")
seconds = len(voice) / sr
assert sr == 24000 and 2 < seconds < 9 and np.isfinite(voice).all()
assert 0.002 < np.sqrt(np.mean(voice**2)) < 0.9
with wave.open("voice.wav", "wb") as wav:
    wav.setparams((1, 2, sr, 0, "NONE", "NONE"))
    wav.writeframes((np.clip(voice, -1, 1) * 32767).astype("<i2").tobytes())
with open("caption.srt", "w") as out:
    out.write(f"1\n00:00:00,000 --> 00:00:{seconds:06.3f}".replace(".", ",") + "\n" + line + "\n")

draw = """t=>{
const canvas=document.querySelector('canvas'),g=canvas.getContext('2d')
g.fillStyle='#f3f7ff';g.fillRect(0,0,1280,720)
g.fillStyle='#192b50';g.textAlign='center';g.font='bold 56px Arial'
g.fillText('How does Wi-Fi travel?',640,126)
function box(x,y,w,h,r,col){g.fillStyle=col;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()}
const blue='#2957fa'
for(let i=0;i<5;i++){
 const u=(t*.46+i/5)%1
 g.strokeStyle=blue;g.lineWidth=8;g.globalAlpha=.85-.54*u
 g.beginPath();g.arc(370,364,70+440*u,-.31,.31);g.stroke()
}
g.globalAlpha=1
for(let x of [192,328])box(x,261,10,96,5,blue)
box(155,342,220,74,19,blue)
for(let x of [180,208,236])box(x,372,12,12,6,'white')
box(912,230,148,260,27,blue);box(922,240,128,240,19,'white')
box(968,249,36,7,4,blue);box(955,341,62,42,7,blue)
g.strokeStyle='white';g.lineWidth=3;g.beginPath();g.moveTo(957,344);g.lineTo(986,365);g.lineTo(1015,344);g.stroke()
g.font='bold 29px Arial';g.fillStyle='#192b50'
g.fillText('Router',265,536);g.fillText('Phone',986,536)
box(401,588,478,78,39,blue);g.fillStyle='white';g.fillText('Radio waves',640,638)
return canvas.toDataURL('image/jpeg',.94).split(',')[1]
}"""
fps = 24
with sync_playwright() as pw:
    browser = pw.chromium.launch(args=["--disable-gpu"])
    page = browser.new_page()
    page.set_content('<canvas width="1280" height="720"></canvas>')
    page.evaluate("window.draw = " + draw + "; void 0")
    cmd = "ffmpeg -loglevel error -y -f image2pipe -framerate 24 -i - -i voice.wav -i caption.srt -c:v libx264 -preset veryfast -pix_fmt yuv420p -c:a aac -c:s mov_text -movflags +faststart smoke.mp4"
    with subprocess.Popen(cmd.split(), stdin=subprocess.PIPE) as proc:
        for frame in range(round(seconds * fps)):
            proc.stdin.write(base64.b64decode(page.evaluate("t=>draw(t)", frame / fps)))
        proc.stdin.close()
        assert proc.wait() == 0
    browser.close()
streams = json.loads(subprocess.check_output("ffprobe -v error -show_streams -of json smoke.mp4".split()))["streams"]
assert {s["codec_name"] for s in streams} == {"h264","aac","mov_text"}
assert all(abs(float(s["duration"]) - seconds) < .12 for s in streams)
print(f"Verified {seconds:.2f}s of audio, motion and captions in {time.monotonic()-start:.2f}s")
