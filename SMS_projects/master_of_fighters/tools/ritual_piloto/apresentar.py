"""Extrai uma apresentação do registro em tempo real, sem substituir o áudio."""
import json
import subprocess
import sys
from pathlib import Path
from hashlib import sha256
import numpy as np
from scipy.io.wavfile import read,write
from PIL import Image
from tempo import CALL,CRY,LENGTH,TOTAL,BEATS,IMPACT,CLEAR,MASK

q=Path(sys.argv[1])
video=json.loads((q/'video.json').read_text())
assert video['sha256']==sha256((q/'emulicious.mp4').read_bytes()).hexdigest()
session=json.loads((q/'sessao.json').read_text())
assert session['session']==video['session_id'] and video['rom_sha256']==session['rom_sha256']
sr,x=read(q/'emulicious.wav')
assert session['audio']['sha256']==sha256(x.tobytes()).hexdigest()
hz=video['playback_hz']
# Estimar a origem pelo primeiro ataque do registro e corrigir pelo
# conjunto dos acentos internos. O primeiro campo do replay já foi publicado.
base=np.flatnonzero(np.abs(x)>600)[0]/sr-1/hz
edges=[]
for tick in BEATS:
    i=round(sr*(base+tick/hz))
    bins=x[i-1200:i+1200].astype(float).reshape(-1,100)
    m=np.std(bins,axis=1)
    peak=np.argmax(m[1:]-m[:-1])+1
    t=(i-1200+peak*100)/sr
    edges.append([tick,t,t-tick/hz])
offsets=np.array(edges)[:,2]
start=round(sr*np.median(offsets))
assert max(abs(offsets-start/sr))<1/hz
end=start+round(sr*TOTAL/hz)
assert start>=0 and end<=len(x)
audio=q/'A-Boca-do-Sol.wav'
write(audio,sr,x[start:end])
record=dict(landmarks=edges,start=start,end=end,hz=hz,fields=TOTAL,
            rom_sha256=video['rom_sha256'],session=video['session_id'],
            pcm_sha256=sha256(audio.read_bytes()).hexdigest())
pixels=Path(video['raw_rgb24'])
assert sha256(pixels.read_bytes()).hexdigest()==video['raw_sha256']
review=q/'A-Boca-do-Sol.mp4'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-n',
    '-f','rawvideo','-pixel_format','rgb24','-video_size','256x192','-framerate',str(hz),
    '-i',video['raw_rgb24'],'-i',str(audio),
    '-filter_threads','1','-vf',f'trim=end_frame={TOTAL},scale=1024:768:flags=neighbor,setsar=1',
    '-c:v','libx264','-pix_fmt','yuv420p','-crf','12','-preset','veryfast','-threads','1',
    '-c:a','aac','-b:a','192k','-movflags','+faststart',str(review)],check=True)
record['review_sha256']=sha256(review.read_bytes()).hexdigest()
# Entregar o mesmo som do emulador, sem filtro, para escuta da invocação.
write(q/'fala-emulicious.wav',sr,x[start+round(CALL*sr/hz):start+round((CRY+LENGTH)*sr/hz)])
write(q/'mascara-emulicious.wav',sr,x[start+round(MASK*sr/hz):end])
frames=np.memmap(pixels,dtype=np.uint8,mode='r').reshape(-1,192,256,3)
gestos=Image.new('RGB',(4*256,3*192))
for i,f in enumerate((18,32,55,72,108,154,173,203,277,345,409,483)):
    gestos.paste(Image.fromarray(frames[f]),(i%4*256,i//4*192))
gestos.save(q/'gestos.png')
strip=Image.new('RGB',(3*256,2*192))
for i,f in enumerate((IMPACT-5,IMPACT+1,IMPACT+40,IMPACT+99,CLEAR-2,CLEAR)):
    strip.paste(Image.fromarray(frames[f]),(i%3*256,i//3*192))
strip.save(q/'capturas.png')
mask=q/'mascara-emulicious.mp4'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-n',
    '-f','rawvideo','-pixel_format','rgb24','-video_size','256x192','-framerate',str(hz),
    '-i',str(pixels),'-i',str(q/'mascara-emulicious.wav'),'-filter_threads','1',
    '-vf',f'trim=start_frame={MASK}:end_frame={TOTAL},setpts=PTS-STARTPTS,scale=1024:768:flags=neighbor,setsar=1',
    '-threads','1','-c:v','libx264','-pix_fmt','yuv420p','-crf','12','-preset','veryfast',
    '-c:a','aac','-b:a','192k','-movflags','+faststart',str(mask)],check=True)
record['mask_sha256']=sha256(mask.read_bytes()).hexdigest()
record['mask_start']=MASK
record['impact']=IMPACT
record['clear']=CLEAR
(q/'sincronia.json').write_text(json.dumps(record,indent=2))
