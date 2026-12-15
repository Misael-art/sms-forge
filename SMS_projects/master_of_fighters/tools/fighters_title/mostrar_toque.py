"""Add physical input and sampled move labels outside the Emulicious viewport."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys


def group(values):
    start=0
    for i in range(1,len(values)+1):
        if i==len(values) or values[i]!=values[start]:
            yield start,i-1,values[start]
            start=i


def action(probe):
    if probe[10]==1:
        return ('Escudo leve','Espada forte','Chute leve','Chute forte')[probe[90]%4] if probe[90]<12 else 'Técnica'
    if probe[14] in (94,95):return 'Laconian Slash'
    if probe[14] in (83,84,85):return 'Magia de Palma'
    return ''


def annotate(path):
    meta=json.loads((path/'session.json').read_bytes())
    report=json.loads((path/'toques.json').read_bytes())
    assert meta['closed']['ok'] and meta['state']=='closed' and meta['session']==report['session']
    pad=(path/'front.inputs').read_bytes()
    assert hashlib.sha256(pad).hexdigest()==report['inputs']
    with Path(meta['movie']['source']).open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==meta['movie']['rgb_sha256']
    rows=[b for _,b in struct.iter_unpack('>Q136s',(path/'fight.commits').read_bytes())]
    assert len(rows)*2==len(pad)
    hz=(len(rows)-1)/meta['movie']['elapsed']
    filters=['scale=1024:768:flags=neighbor','pad=1024:872:0:0:color=0x101629']
    def label(x,y,text,color='ffffff',size=26,first=0,last=len(rows)-1):
        filters.append(f"drawtext=fontfile=/usr/share/fonts/TTF/DejaVuSans-Bold.ttf:text='{text}':fontcolor=0x{color}:fontsize={size}:x={x}:y={y}:enable='between(n,{first},{last})'")
    label(25,784,'CONTROLE', '93aacc',18)
    label(355,784,'ÚLTIMA PRESSÃO', '93aacc',18)
    label(721,784,'ÚLTIMA AÇÃO NA ROM', '93aacc',18)
    for i,(mask,text) in enumerate([(4,'←'),(2,'↓'),(8,'→'),(16,'1'),(32,'2')]):
        for a,b,on in group([bool(v&mask) for v in pad[::2]]):
            label(25+55*i,817,text,'75ffcb' if on else '687992',32,a,b)
    history=['']*len(rows)
    for j,event in enumerate(report['events']):
        a=event['start']
        name=('→ + ' if event['keys']&8 else '↓ + ' if event['keys']&2 else '')+('1' if event['keys']&16 else '2')
        stop=report['events'][j+1]['start'] if j+1<len(report['events']) else len(rows)
        for i in range(a,stop):
            duration=min(i-a+1,event['held_vdp'])
            history[i]=f'{name}  /  {duration} ' + ('quadro' if duration==1 else 'quadros')
    for a,b,name in group(history):
        if name:label(355,820,name,'ffd291',26,a,b)
    previous=''
    actions=[]
    for row in rows:
        if row[:4]==b'MFD1' and not row[4]&1:previous=action(row) or previous
        actions.append(previous)
    for a,b,name in group(actions):
        if name:label(721,820,name,'75ffcb',26,a,b)
    graph=path/'controle.ffgraph'
    graph.write_text(','.join(filters))
    subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-threads','1','-f','rawvideo',
                    '-pix_fmt','rgb24','-s','256x192','-framerate',str(hz),'-i',meta['movie']['source'],
                    '-i',str(path/'Pulso-de-Dois-Mundos.wav'),'-filter_threads','1','-/filter:v',str(graph),
                    '-t',str(len(rows)/hz),'-c:v','libx264','-threads','1','-preset','veryfast',
                    '-crf','13','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',
                    str(path/'Alis-controle.mp4')],check=True)


if __name__=='__main__':
    if '--self-check' in sys.argv:
        assert list(group([0,0,1,0]))==[(0,1,0),(2,2,1),(3,3,0)]
        b=bytearray(136)
        b[10]=1
        b[90]=3
        assert action(b)=='Chute forte'
        print('OK')
    else:
        annotate(Path(sys.argv[1]))
