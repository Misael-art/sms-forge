"""Extrai uma apresentação do registro em tempo real, sem substituir o áudio."""
import json
import subprocess
import sys
from pathlib import Path
from hashlib import sha256
import numpy as np
from scipy.io.wavfile import read,write
from PIL import Image

q=Path(sys.argv[1])
video=json.loads((q/'video.json').read_text())
assert video['sha256']==sha256((q/'emulicious.mp4').read_bytes()).hexdigest()
session=json.loads((q/'sessao.json').read_text())
assert session['session']==video['session_id'] and video['rom_sha256']==session['rom_sha256']
sr,x=read(q/'emulicious.wav')
assert session['audio']['sha256']==sha256(x.tobytes()).hexdigest()
hz=video['playback_hz']
# Estimar a origem pelo primeiro ataque do registro e corrigir pelo
# conjunto dos dez acentos internos. O primeiro campo do replay já foi publicado.
base=np.flatnonzero(np.abs(x)>600)[0]/sr-1/hz
edges=[]
for tick in (32,60,88,116,214,246,278,310,342,374):
    i=round(sr*(base+tick/hz))
    bins=x[i-1200:i+1200].astype(float).reshape(-1,100)
    m=np.std(bins,axis=1)
    peak=np.argmax(m[1:]-m[:-1])+1
    t=(i-1200+peak*100)/sr
    edges.append([tick,t,t-tick/hz])
offsets=np.array(edges)[:,2]
start=round(sr*np.median(offsets))
assert max(abs(offsets-start/sr))<1/hz
end=start+round(sr*408/hz)
assert start>=0 and end<=len(x)
audio=q/'A-Boca-do-Sol.wav'
write(audio,sr,x[start:end])
record=dict(landmarks=edges,start=start,end=end,hz=hz,fields=408,
            rom_sha256=video['rom_sha256'],session=video['session_id'],
            pcm_sha256=sha256(audio.read_bytes()).hexdigest())
review=q/'A-Boca-do-Sol.mp4'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-n',
    '-threads','1','-i',str(q/'emulicious.mp4'),'-i',str(audio),
    '-filter_threads','1','-vf','trim=end_frame=408,scale=1024:768:flags=neighbor,setsar=1',
    '-c:v','libx264','-pix_fmt','yuv420p','-crf','12','-preset','veryfast','-threads','1',
    '-c:a','aac','-b:a','192k','-movflags','+faststart',str(review)],check=True)
record['review_sha256']=sha256(review.read_bytes()).hexdigest()
(q/'sincronia.json').write_text(json.dumps(record,indent=2))
proof=Image.new('RGB',(3*256,2*192))
for i,n in enumerate([47,103,162,228,293,355]):
    with Image.open(q/f'campo-{n:03d}.png') as frame:
        proof.paste(frame,(i%3*256,i//3*192))
proof.save(q/'capturas.png')

# Entregar o mesmo som do emulador, sem filtro, para escuta da invocação.
write(q/'fala-emulicious.wav',sr,x[start+round(124*sr/hz):start+round(214*sr/hz)])
pixels=Path(video['raw_rgb24'])
assert sha256(pixels.read_bytes()).hexdigest()==video['raw_sha256']
frames=np.memmap(pixels,dtype=np.uint8,mode='r').reshape(-1,192,256,3)
gestos=Image.new('RGB',(4*256,3*192))
for i,f in enumerate((23,47,59,71,81,91,99,108,141,217,231,243)):
    gestos.paste(Image.fromarray(frames[f]),(i%4*256,i//4*192))
gestos.save(q/'gestos.png')
