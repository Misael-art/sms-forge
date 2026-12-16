"""Read back the actual SMS directory and all Alis and Echo packets."""
import json
import struct
import sys

from audit_sprite_line_sim import simulate
from cel_alis import BASE, OUT, HEADER, COSTUME, P, c_values, raster, verify_packet, frame_packet
from conferir_forma import flip, metrics, sha, sound, playback


def descriptor(cart,key):
    return struct.unpack_from('<HBBB',cart,32768+key*5)


def check(base,cart,folder):
    receipt=json.loads((OUT/'origem.json').read_bytes())
    for name,digest in receipt['sources'].items():
        assert sha((P/name).read_bytes())==digest,name
    assert sha(cart[32768:26*16384])==receipt['pack']
    plan=json.loads((OUT/'repertoire-pages.json').read_bytes())
    old=json.loads(BASE.read_bytes())
    assert plan['palette']==old['palette'] and len(set(plan['palette'][1:]))==15
    header=HEADER.read_text()
    bg=c_values(header,'mof_duel_bg_palette')
    raw=bytes(c_values(header,'mof_duel_bg_stage'))
    stage=[raw[i*32:i*32+32] for i in c_values(header,'mof_duel_bg_rows')]
    views=[]
    sat=peak=0
    for i,f in enumerate(plan['frames']):
        addr,bank,n,spill=descriptor(cart,i%196)
        bank+=12*(i//196)
        assert (addr,bank,n,spill)==(f['address'],f['bank'],f['count'],f['spill_tiles'])
        start=bank*16384+addr-32768
        size=len(frame_packet(f,bg,stage,True))
        assert start+size<=(bank+1)*16384
        verify_packet(cart[start:start+size],f,bg,stage,True)
        view=raster(f,plan['palette'])
        assert metrics(view)['components']==1,i
        if i%2: assert flip(view)==views[i-1],i
        if i>=196: assert {k:COSTUME.get(v,v) for k,v in views[i-196].items()}==view,i
        views.append(view)
        pair=[dict(x=x+c,y=y,tile=j) for c in (76,174)
              for j,(x,y,_) in enumerate(f['sprite_cells'])]
        line=simulate(dict(sprite_size='8x8',sprites=pair))
        assert not line['violations'],line
        sat=max(sat,line['sprites'])
        peak=max(peak,line['peak_per_line'])
    assert len(views)==392
    changes=[]
    for i in range(98):
        a=raster(old['frames'][2*i+1],old['palette'])
        b=views[2*i+1]
        changes.append(dict(pose=i,old=metrics(a),new=metrics(b),silhouette=len(a.keys()^b.keys())))
    assert all(v['silhouette'] for v in changes)
    report=dict(rom=sha(cart),pack=receipt['pack'],variants=len(views),scanline=peak,
                sprites=sat,scope='static same pose pairs, before effects',changes=changes)
    report.update(sound(base,cart,folder))
    (folder/'controle.json').write_text(json.dumps(report,indent=2))
    print(report['rom'],sat,peak,changes[0],changes[10])
    for k,v in report['audit'].items(): print(k,v['veredito'],v['violacoes'])


if __name__=='__main__':
    if '--self-check' in sys.argv:
        assert descriptor(bytes(32773)+bytes.fromhex('3480021b04'),1)==(0x8034,2,27,4)
        print('OK')
    else:
        base=P/'out/candidates'/sys.argv[1]
        folder=P/'out/qa'/sys.argv[1]
        folder.mkdir(exist_ok=True)
        cart=(base/'rom/master_of_fighters.sms').read_bytes()
        assert sha(cart)==json.loads((base/'build_record.json').read_text())['rom_sha256']
        if len(sys.argv)==2:
            check(base,cart,folder)
        else:
            report=json.loads((folder/'controle.json').read_bytes())
            assert report['rom']==sha(cart)
            playback(P/'out/qa/fighters_title'/sys.argv[2],report,False)
