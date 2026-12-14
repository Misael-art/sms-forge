"""Compare all visible J.J. fields, including shutters, with the R17 VDP replay."""
from pathlib import Path
from PIL import Image
import json,sys
P=Path(__file__).resolve().parents[2]
ref=P/'out/qa/jj_piloto_atuacao_r17'
film=Path(sys.argv[1])
info=json.loads((film/'session.json').read_text())
assert info['state']=='closed' and info['movie']['route']['verified']
raw=Path(info['movie']['source'])
base=ref/'jj_piloto_atuacao_stepped.rgb'
frame=256*192*3
guard=Image.open(ref/'010-corpo-inteiro.png').convert('RGB').tobytes()
def locate(path,expected):
    with path.open('rb') as f:
        for i in range(expected+5,expected+16):
            f.seek(i*frame)
            if f.read(frame)==guard:return i-10
    raise RuntimeError('J.J. missing in '+str(path))
a,b=locate(base,783),locate(raw,783-515)
print('R17',a,'cartridge',b)
different=[]
with base.open('rb') as x,raw.open('rb') as y:
    x.seek(a*frame)
    y.seek(b*frame)
    for i in range(522):
        first=x.read(frame)
        second=y.read(frame)
        if first!=second:different.append(i)
        if i in [100,275,340,450,461,477,478,504,521]:
            Image.frombytes('RGB',(256,192),second).save(film/f'jj-{i}.png')
proof=dict(rom_sha256=info['rom_sha256'],session=info['session'],r17_first=a,first=b,
           fields=522,different=different,source_sha256=info['movie']['rgb_sha256'])
print('Different',len(different),different[:15])
(film/'r17.json').write_text(json.dumps(proof,indent=2)+'\n')
assert not different

# The private monitor can begin later than the framebuffer. Match audible
# attacks against actual R17 PSG writes, without retiming the performance.
sys.path.insert(0,str(P/'tools'))
from audit_psg_quality import decode
from jj_piloto_atuacao_video import soundtrack_alignment
from scipy.io.wavfile import read
art=P/'out/diagnostics/jj_piloto_atuacao_r17'
notes=[(f-515,3579545/(32*n)) for f,k,c,n in decode((art/'jj_piloto_atuacao_psg.psg').read_bytes())[0]
       if k=='f' and c==0 and 515<=f<1300]
rate,pcm=read(film/'captura.wav')
scale,offset,attacks,matched=soundtrack_alignment(pcm,rate,info['movie']['hz'],notes)
print('PSG',matched,len(notes),scale,offset)
(film/'alinhamento.json').write_text(json.dumps(dict(scale=scale,offset=offset,landmarks=attacks,matched=matched),indent=2)+'\n')
