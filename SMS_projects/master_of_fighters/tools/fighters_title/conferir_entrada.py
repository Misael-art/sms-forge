"""Check the native framebuffer and the matching per-field ROM probes."""
import hashlib
import json
import struct
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from conferir_jornada import windows

def freeze(movie, start, end, rect):
    x,y,w,h = rect
    crop = movie[start:end,y:y+h,x:x+w]
    return int(sum(not np.array_equal(a,crop[0]) for a in crop))

def review(folder,hayato):
    info = json.loads((folder/'session.json').read_text())
    movie = info['movie']
    assert info['closed'] and info['state']=='closed' and movie['route']['verified']
    assert info['observations']['final']['hero']==int(not hayato)
    with open(movie['source'],'rb') as stream:
        assert hashlib.file_digest(stream,'sha256').hexdigest()==movie['rgb_sha256']
    frame = np.memmap(movie['source'],mode='r',dtype=np.uint8,shape=(movie['count'],192,256,3))
    rows = list(struct.iter_unpack('>Q38s',(folder/'front.commits').read_bytes()))
    assert len(rows)==600 and all(r[14:19]==b'SMRT\x01' for _,r in rows)
    ids = [i for i,(_,v) in enumerate(rows) if v[27]==8]
    begin,end = ids[0],ids[-1]
    assert ids==list(range(begin,end+1)) and begin<60 and end>430
    # First and last field can straddle a VDP register write at a scene cut.
    grid = (begin+1,end)
    result = dict(session=info['session'],rom_sha256=info['rom_sha256'],grid=grid,
        title_changes=freeze(frame,*grid,(88,0,102,45)),
        p2_changes=freeze(frame,*grid,(192,0,64,192)),
        middle_card_changes=freeze(frame,*grid,(92,94,20,18)),
        blank_fields=[i for i in range(*grid) if not frame[i].any()],
        spills=max(int.from_bytes(v[25:27],'little') for _,v in rows[:end+1]),
        missed=info['observations']['final']['missed'],
        fps=windows(rows,begin+3,180,2),
        face_changes=freeze(frame,end-47,end-1,(26,51,39,39)),
        hair_changes=freeze(frame,end-47,end-1,(0,20,24,33)),
        cloth_changes=freeze(frame,end-47,end-1,(0,123,25,30)))
    # Only the original yellow glyph may turn white. The edge remains red.
    stable = frame[190 if hayato else 103,168:187,:88]
    white = stable.copy()
    glyphs = white[1:13,15:73]
    mask = (glyphs==[255,255,0]).all(axis=2)
    assert mask.sum()>120
    glyphs[mask] = 255
    flashes = []
    state = False
    for i in range(end-46,end+1):
        crop = frame[i,168:187,:88]
        lit = np.array_equal(crop,white)
        assert lit or np.array_equal(crop,stable),i
        if lit and not state:flashes.append(i)
        state=lit
    result['name_pulses'] = flashes
    assert len(flashes)==3 and not state
    Image.fromarray(frame[flashes[0]+5]).save(folder/'nome-branco.png')
    (folder/'entrada.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
    for i,tag in [(103,'alis'),(146,'silhueta'),(155,'chegada'),(191,'hayato'),
                  (end-46,'base'),(end-36,'vento'),(end-23,'retorno')]:
        Image.fromarray(frame[i]).save(folder/(tag+'.png'))
    assert not any(result[k] for k in ('title_changes','p2_changes','middle_card_changes',
                                        'blank_fields','spills','missed','face_changes'))
    assert result['hair_changes'] and result['cloth_changes']
    rates=[w['fps'] for w in result['fps']]
    assert min(rates)>=58 and max(rates)<=61 and max(rates)-min(rates)<=2

if __name__=='__main__':
    if '--self-check' in sys.argv:
        movie=np.zeros((3,5,5,3),np.uint8)
        movie[2,2,2,1]=1
        assert freeze(movie,0,3,(2,2,2,2))==1 and not freeze(movie,0,3,(0,0,2,2))
        print('OK')
    else:
        review(Path(sys.argv[1]),'hayato' in sys.argv)
