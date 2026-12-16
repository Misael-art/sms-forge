"""Bind the new decks to actual ROM bytes and the isolated VDP trace."""
import json
import re
import struct
import sys
from hashlib import sha256
from pathlib import Path

P=Path(__file__).resolve().parents[2]
D=P/'out/diagnostics/official_v005_audio'
rom=(Path(sys.argv[1])/'rom/master_of_fighters.sms').read_bytes()
q=Path(sys.argv[2])
s=json.loads((q/'session.json').read_text())
assert s['closed']=='closed' and s['cleanup']['ok']
assert s['rom_sha256']==sha256(rom).hexdigest()


def pointer(page,key):
    text=(D/('fighters_ui.h' if page==26 else 'journey.h')).read_text()
    blob=bytes(map(int,re.findall(r'\d+',text.split(key+'[]={',1)[1].split('};',1)[0])))
    bank=rom[page*16384:(page+1)*16384]
    assert bank.count(blob)==1,(page,key)
    return 0x8000+bank.index(blob)


ui=pointer(26,'ui_music')
grid=pointer(26,'pick_theme')
chosen=pointer(26,'pick_fanfare')
dialogue=pointer(60,'call_music')
calls=pointer(60,'call_cues')
cue_offsets=list(map(int,re.findall(r'\d+',(D/'journey.h').read_text().split('call_offsets[]={')[1].split('};')[0])))
if 'jornada' not in s:
    marks=s['states']
    assert marks['titulo']['song']==ui+(0 if 'jj' in marks else 156)
    assert marks['selecao']['song']==grid
    if 'confirmacao' in marks:
        assert marks['confirmacao']['sfx']==chosen
        assert marks['fala1']['song']==dialogue
        for k,tag in enumerate(('round','tres','dois','um','luta')):
            assert marks[tag]['song']==calls+cue_offsets[k]
            assert not marks[tag]['backend']
    print('Decks OK',s['session'])
    sys.exit()

movie=s['jornada']
size=0xc7f8-movie['probe']
rows=list(struct.iter_unpack(f'>Q{size}s',(q/'jornada.commits').read_bytes()))
rate=movie['video']['playback_hz']
checks={}
notes=[]
for phase,name in [(5,'titulo'),(8,'grade'),(13,'falas'),(14,'contagem')]:
    fields=[(i,b) for i,(_,b) in enumerate(rows) if b[-11]==phase]
    assert fields
    start=fields[0][0]
    songs={int.from_bytes(b[1:3],'little') for _,b in fields if b[0]}
    if phase==5:
        assert songs=={ui+156} and fields[0][1][0]
    if phase==8:
        assert songs=={grid}
        assert any(int.from_bytes(b[38:40],'little')==chosen for _,b in fields)
    if phase==13:
        assert songs=={dialogue}
    if phase==14:
        assert songs=={calls+i for i in cue_offsets}
        previous=None
        for i,b in fields:
            now=int.from_bytes(b[1:3],'little') if b[0] else None
            if now and now!=previous:notes.append(i-start)
            previous=now
        assert len(notes)==5 and all(abs(t-v)<=1 for t,v in zip(notes,[4,52,76,100,124])),notes
    checks[name]=dict(first=start,fields=len(fields),playing=sum(bool(b[0]) for _,b in fields),
        pointers=sorted(songs),seconds=round(start/rate,3))
checks['efeitos']=notes
print(checks)
(q/'decks.json').write_text(json.dumps(checks,indent=2)+'\n')
