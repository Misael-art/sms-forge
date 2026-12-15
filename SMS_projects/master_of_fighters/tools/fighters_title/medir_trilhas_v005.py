"""Measure the unamplified private monitor. Keep cue effects separate from music."""
import hashlib
import json
import sys
import wave
from pathlib import Path

P=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(P.parents[1]/'tools/sms_wrapper'))
from audit_audio import audit

out=Path(sys.argv[1])
song=Path(sys.argv[2])
s=json.loads((out/'session.json').read_text())
l=json.loads((song/'session.json').read_text())
assert s['closed']==l['closed']=='closed' and s['cleanup']['ok'] and l['cleanup']['ok']
assert s['rom_sha256']==l['rom_sha256']
movie=s['jornada']
hz=movie['video']['playback_hz']
starts={phase:i for i,phase in movie['cuts'] if 9<=phase<=14}
assert starts[12]-starts[9]==258 and starts[14]-starts[13]==144
media=json.loads((out/'media.json').read_text())['jornada']
measurements={}


def check(name,path):
    problems,(n,peak,activity)=audit(str(path),str(P))
    measurements[name]=dict(samples=n,peak=peak,active_pct=activity,errors=problems,
                             sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    print(name,peak,activity,problems)


for tag in ('tema-titulo','selecao-tema','palma-title'):
    path=song/(tag+'.wav')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==l[tag]['sha256']
    check(tag,path)

with wave.open(str(out/'jornada.wav')) as pcm:
    rate=pcm.getframerate()
    assert pcm.getsampwidth()==2 and pcm.getnchannels()==1
    for tag,phase,count in [('versus',9,258),('porto',12,192),('falas',13,144)]:
        pcm.setpos(media['start']+round(rate*starts[phase]/hz))
        samples=pcm.readframes(round(rate*count/hz))
        path=out/(tag+'.wav')
        with wave.open(str(path),'wb') as target:
            target.setparams(pcm.getparams())
            target.writeframes(samples)
        check(tag,path)
(out/'mix.json').write_text(json.dumps(measurements,indent=2)+'\n')
assert all(not result['errors'] for result in measurements.values())
