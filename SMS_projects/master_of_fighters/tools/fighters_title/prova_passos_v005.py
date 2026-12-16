"""Two-controller Palma regression using the input port, MFD1 and the live VDP."""
import json

import prova_v005 as r
from prova_trilhas_v005 import record_pads
from prova_v005 import em, args, out, report, ram, state, snap, save, ctl


def mark(tag):
    report.setdefault('marks',{})[tag]=sum(
        n for _,_,n in report['inputs'][report['start_index']:])


def sample(tag):
    s=r.duel()
    mark(tag)
    info=snap(tag)
    combat=ram(0xc880,38)
    report.setdefault('movement',{})[tag]=dict(
        x=[s[k]['pivot'][0] for k in ('p1','p2')], tick=s['logic_tick'],
        rush=list(combat[24:26]), evade=list(combat[28:30]),
        dust=list(combat[30:32]), owner=combat[36], strain=combat[37],
        missed=ram(0xc7de,1)[0], spill=info['spill'])
    save()
    print(tag,report['movement'][tag],flush=True)
    return report['movement'][tag]['x']


def inspect():
    r.play(15)
    a,b=sample('base')
    mark("start")
    ctl((4,0,4),(0,0,5),(4,0,4))
    sample('esquiva')
    r.play(30)
    c,d=sample('recuo')
    ctl((0,8,4),(0,0,5),(0,8,4),(0,0,30))
    e,f=sample('recuo2')
    ctl((8,0,4),(0,0,5),(8,0,6))
    sample('impulso')
    r.play(4)
    sample('poeira')
    r.play(7)
    sample('rastro')
    r.play(24)
    g,h=sample('avanco')
    mark("walk")
    ctl((8,0,76))
    i,j=sample('contato')
    ctl((8,0,40))
    k,l=sample('pressao')
    r.play(24)
    m,n=sample('soltou')
    ctl((8,0,122))
    z,w=sample("borda")
    r.play(25)
    ctl((0,4,100))
    u,v=sample('retorno')
    r.play(25)
    assert 30<=a-c<=36 and b==d and e==c and 30<=f-d<=36
    assert 40<=g-e<=46 and h==f
    assert j-i==l-k==v-u==24 and j<l and u<z and (m,n)==(k,l)
    assert (z,w)==(187,211) and report["movement"]["borda"]["owner"]==0
    assert report["movement"]["contato"]["owner"]==1
    assert report['movement']['pressao']['owner']==1
    assert report['movement']['retorno']['owner']==2
    assert report['movement']['soltou']['owner']==0


def combo(p):
    """Use a long button 1, then a tap on recovery, at the actual arena boundary."""
    attacker,defender=('p2','p1') if p else ('p1','p2')
    name=attacker+'_'
    def pad(k):
        return (0,k) if p else (k,0)
    def hud():
        raw=bytes(em.request(r.s,'read-vram',0x3800+3*64,64)['vram'])
        return [int.from_bytes(raw[i:i+2],'little') for i in range(0,64,2)]
    def wait(k,condition,limit=84):
        for _ in range(limit):
            ctl((*pad(k),1))
            raw=ram(0xc770,r.RECORD_BYTES)
            if raw[4]&1:
                continue
            d=r.decode(raw)
            if condition(d):
                return d
        raise AssertionError((name,k,d,hud(),state()))
    def check(n,frame):
        s=state()
        col=26 if p else 2
        want=[368]*4 if n==1 else [368,420+n,265,266]
        value=hud()
        info=dict(expected=want,actual=value[col:col+4],column=col,combo=s['chapter'][16:18],
                  pivots=[frame[k]['pivot'][0] for k in ('p1','p2')],
                  life=frame[defender]['life'],tick=frame['logic_tick'])
        tag=name+str(n)+'hit'
        report.setdefault('hits',{})[tag]=info
        mark(tag)
        snap(tag)
        print(tag,info,flush=True)
        assert info['actual']==want and info['combo'][p]==n,info
        assert value[28 if not p else 4]!=265
        if n==1:assert not set(value)&{265,266}
    mark(name+'walk')
    ctl((*pad(4 if p else 8),505 if p else 154),(0,0,18))
    mark(name+'strike')
    initial=r.duel()
    assert initial[defender]['pivot'][0]==(44 if p else 211),initial
    hp=initial[defender]['life']
    wait(16,lambda d:d[attacker]['state']==1)
    first=wait(0,lambda d:d[defender]['life']<hp)
    first=wait(0,lambda d:ram(r.addr('chapter')+16+p,1)[0]==1)
    check(1,first)
    wait(0,lambda d:d[attacker]['state']==1 and d[attacker]['action_tick']==16)
    ctl((*pad(16),2))
    second=wait(0,lambda d:d[defender]['life']<first[defender]['life'])
    assert second[defender]['free_since']==first[defender]['free_since']
    second=wait(0,lambda d:266 in hud())
    r.play(3)
    check(2,second)
    ctl((*pad(8 if p else 4),22),(0,0,70))
    assert not set(hud())&{265,266}
    mark(name+'limpo')
    snap(name+'limpo')
    save()



def movie():
    """Run the full script, including both combos, at the VDP's normal rate."""
    proof=json.loads((out.parent/args[args.index('movie')+1]/'session.json').read_text())
    assert proof['rom_sha256']==r.sha and proof['closed']=='closed'
    commands=proof['inputs'][proof['start_index']:]
    assert [list(step) for step in report['inputs']]==proof['inputs'][:proof['start_index']]
    pads=b''.join(bytes([a,b])*n for a,b,n in commands)
    assert 120<=len(pads)<=3600
    rows=record_pads(pads,0xc770,commands)
    report['marks']=proof['marks']
    audit(rows,report['jornada']['video']['playback_hz'])


def audit(rows,hz):
    data=[]
    for i,(stamp,b) in enumerate(rows):
        assert b[:4]==b'MFD1' and b[5]==r.RECORD_BYTES
        stable=not b[4]&1
        data.append(dict(field=i,stamp=stamp,tick=int.from_bytes(b[6:8],'little') if stable else None,
            x=b[18] if stable else None,y=b[51] if stable else None,
            states=[b[10],b[43]] if stable else None,
            life=[b[16],b[49]] if stable else None,frame=int.from_bytes(b[-8:-6],'little'),
            spill=int.from_bytes(b[-13:-11],'little'),fault=b[0x6a],
            vline_min=b[0x62],missed=int.from_bytes(b[0x6e:0x70],'little')))
    (out/'trajeto.json').write_text(json.dumps(data,indent=1)+'\n')
    valid=[a for a in data if a['x'] is not None]
    windows={}
    marks=report['marks']
    for label,left,right in [('dash','start','avanco'),('ida','walk','borda'),
                             ('volta','p2_walk','p2_strike'),('p1','p1_strike','p1_limpo'),
                             ('p2','p2_strike','p2_limpo'),('rota','start','p2_limpo')]:
        start=marks[left]
        end=marks[right]-1
        first,last=data[start],data[end]
        n=(last['frame']-first['frame'])&65535
        seconds=(last['stamp']-first['stamp'])/1e9
        windows[label]=dict(start=start,end=end,frames=n,fields=end-start,
            fps_vdp=n*hz/(end-start),seconds=seconds,fps=n/seconds,above_floor=n>=58*seconds)
    report['motion_windows']=windows
    # MFD1 reports MirrorView.x. The defender alone shakes by ±2 on a
    # heavy contact (duel_mirror_port.inc), independently of walk collision.
    walk=[a for a in valid if a['states']==[0,0]]
    report['bounds']=dict(min_gap=min(a['y']-a['x'] for a in walk),
        min_gap_rendered=min(a['y']-a['x'] for a in valid),
        max_spill=max(a['spill'] for a in data),max_fault=max(a['fault'] for a in data),
        min_line=min(a['vline_min'] for a in data),
        start_missed=data[0]['missed'],end_missed=data[-1]['missed'],
        incomplete=len(data)-len(valid),
        hp=[sorted({a['life'][p] for a in valid},reverse=True) for p in (0,1)])
    print(windows,report['bounds'],flush=True)
    save()
    assert report['bounds']['min_gap']==24
    for a in valid:
        if a['y']-a['x']<24:
            assert a['y']-a['x']>=22 and 3 in a['states'],a
    assert not report['bounds']['max_fault']
    assert report['bounds']['hp']==[[100,90,84],[100,90,84]]
    assert state()['chapter'][5]==2


if __name__=='__main__':
    assert 'fps' not in args, 'Run the timing probe only after the deterministic sequence'
    r.s=em.start(r.rom,ttl=420,sms_fm=False)
    report['session']=r.s.name
    try:
        r.title()
        r.match()
        if 'movie' in args:
            movie()
        else:
            report['start_index']=len(report['inputs'])
            inspect()
            combo(0)
            combo(1)
            r.fps('arena_fps',3.6)
        snap('final')
        target=r.P/'out/evidence' / ('sessions' if 'movie' in args else 'movement')
        bundle=em.publish(r.s,'final.png',target)
        ok,reason=em.check_bundle(bundle)
        assert ok,reason
        report['bundle']=str(bundle.relative_to(r.P))
    finally:
        report['cleanup']=em.close_session(r.s)
        report['closed']=em.load(r.s)[1]['state']
        save()
        assert report['closed']=='closed'
