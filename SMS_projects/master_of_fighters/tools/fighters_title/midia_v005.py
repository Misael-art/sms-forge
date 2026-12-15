"""Mux only native Emulicious callbacks and the matching isolated monitor."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io.wavfile import read, write

q=Path(sys.argv[1])
s=json.loads((q/"session.json").read_text())
assert s["closed"]=="closed"
media={}
for name in ("abertura","musica","guardioes","jornada"):
    if name not in s:continue
    v=s[name]["video"]
    src=Path(v["raw_rgb24"])
    assert v["rom_sha256"]==s["rom_sha256"] and v["session_id"]==s["session"]
    with src.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==v["raw_sha256"]
    hz=v["playback_hz"]
    frames=v["frames"]
    pcm=q/(name+".wav")
    rate,signal=read(pcm)
    mono=signal.astype(float)
    if mono.ndim==2:mono=mono.mean(axis=1)
    block=80
    env=np.std(mono[:len(mono)//block*block].reshape(-1,block),axis=1)
    onset=int(np.flatnonzero(env>.04*env.max())[0])*block
    offset=onset
    if name=="guardioes":
        rgb=np.memmap(src,dtype=np.uint8,mode="r").reshape(-1,192,256,3)
        white=np.all(rgb[808:836,40:152,16:240]==255,axis=3).sum((1,2))
        hit=int(np.argmax(white))+808
        near=round((onset+820*rate/hz)/block)
        contrast=[env[i:i+10].mean()-env[i-40:i].mean() for i in range(near-90,near+90)]
        contact=(near-90+int(np.argmax(contrast)))*block
        offset=contact-round(hit*rate/hz)
        assert abs(hit-820)<5 and abs(onset-offset)<.11*rate,(offset,onset,hit)
    duration=frames/hz
    end=offset+round(rate*duration)
    print(name,offset,onset,frames,duration,len(signal)-end,flush=True)
    assert 0<=offset<end<=len(signal)
    wav=q/(name+"-sync.wav")
    write(wav,rate,signal[offset:end])
    gain=min(8.,29000/np.abs(signal.astype(float)).max())
    target=q/(name+"-sms.mp4")
    subprocess.run(["ffmpeg","-nostdin","-y","-loglevel","error","-threads","1",
        "-f","rawvideo","-pix_fmt","rgb24","-s","256x192","-r",str(hz),"-i",str(src),
        "-i",str(wav),"-filter_threads","1","-vf","scale=768:576:flags=neighbor,setsar=1",
        "-c:v","libx264","-threads","1","-preset","veryfast","-crf","13","-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","192k","-af",f"volume={gain}",str(target)],check=True)
    media[name]=dict(start=offset,onset=onset,gain=gain,frames=frames,seconds=duration,
                     sha256=hashlib.sha256(target.read_bytes()).hexdigest())
(q/"media.json").write_text(json.dumps(media,indent=2)+"\n")
