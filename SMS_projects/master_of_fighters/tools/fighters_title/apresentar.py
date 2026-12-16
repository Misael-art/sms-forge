"""Publish the observed video at capture speed, without external music or drawn overlays."""
from pathlib import Path
import hashlib,json,struct,subprocess,sys
import numpy as np
from scipy.io.wavfile import read,write
from audit_audio import read_wav_stats

out=Path(sys.argv[1])
info=json.loads((out/'session.json').read_text())
movie=info['movie']
source=Path(movie['source'])
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert digest(source)==movie['rgb_sha256']
assert digest(out/'captura.wav')==movie['wav_sha256']
rows=list(struct.iter_unpack('>Q38s',(out/'front.commits').read_bytes()))
fps=(len(rows)-1)/movie['elapsed']
hz,samples=read(out/'captura.wav')
start=movie['lead_samples']
# The dedicated audio route emits silence while paused. Align at its first onset.
onset=np.flatnonzero(abs(samples.astype(int))>300)[0]
print('Audio lead',start/hz,'first note',onset/hz,'observed fps',fps)
if (out/'alinhamento.json').is_file():
    sync=json.loads((out/'alinhamento.json').read_text())
    assert sync['matched']>=len(sync['landmarks'])//2 and abs(sync['scale']-1)<.005
    start=round(sync['offset']*hz)
elif abs(onset-start)<hz*.2:start=int(onset)
count=movie['count']
audio=samples[start:start+round(count*hz/fps)]
assert len(audio)>=round(count*hz/fps)-hz//10
write(out/'Pulso-de-Dois-Mundos.wav',hz,audio)
stats=read_wav_stats(out/'Pulso-de-Dois-Mundos.wav')
print(stats)
target=out/'Fighters-of-Masters.mp4'
subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-f','rawvideo','-pix_fmt','rgb24','-s','256x192',
                '-framerate',str(fps),'-i',str(source),'-i',str(out/'Pulso-de-Dois-Mundos.wav'),
                '-vf','scale=1024:768:flags=neighbor','-filter_threads','1','-c:v','libx264','-threads','1',
                '-pix_fmt','yuv420p','-crf','12','-preset','veryfast','-c:a','aac','-b:a','192k',
                '-movflags','+faststart',str(target)],check=True)
changes=[]
for i,(stamp,probe) in enumerate(rows):
    if not changes or changes[-1]['scene']!=probe[27]:
        changes.append(dict(field=i,scene=probe[27]))
print(changes)
(out/'review.json').write_text(json.dumps(dict(session=info['session'],rom_sha256=info['rom_sha256'],
    capture_fps=fps,frames=count,native_sha256=movie['rgb_sha256'],pcm_start=start,
    video_sha256=digest(target),scenes=changes),indent=2)+'\n')
