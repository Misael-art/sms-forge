"""A Boca do Sol. Trilha original em ticks NTSC e locução sintética pt-BR."""
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy import signal

PROJECT=Path(__file__).resolve().parents[2]
OUT=PROJECT/'out/diagnostics/ritual_piloto_r9'
BANK=16384
from tempo import CALL, CRY, LENGTH, TOTAL, VOICES, BEATS, IMPACT, CLEAR, speaking
N = 262


def perform(source, shout):
    """Atribuir intenção às sílabas antes de reduzir para o PSG."""
    import parselmouth
    from parselmouth.praat import call
    sr, x = wavfile.read(source)
    assert sr == 22050
    m = call(parselmouth.Sound(x.astype(float)/32768, sr), 'To Manipulation', .005, 70, 360)
    pitch = call(m, 'Extract pitch tier')
    call(pitch, 'Remove points between', 0, 2)
    # Ataque baixo, sustentar o É acima da chamada, fechar com TA seco.
    curve = ([(.25,120),(.31,137),(.395,151),(.43,142),
              (.545,201),(.585,231),(.637,223),(.705,207),(.755,165),
              (.82,189),(.865,186),(.91,154),(.96,114),(.99,99)] if shout else
             [(.18,107),(.31,117),(.37,124),(.425,110),(.5,98),
              (.53,107),(.57,122),(.64,109),(.70,96),(.75,103),(.87,92),(.97,82)])
    for sec,hz in curve:
        call(pitch,'Add point',sec,hz)
    call([pitch,m],'Replace pitch tier')
    acted = call(m, 'Get resynthesis (overlap-add)').values[0]
    start, end = (.263, .997) if shout else (.184, .985)
    z = acted[round(start*sr):round(end*sr)]
    time = np.arange(len(z))/sr+start
    def filt(w, kind, freq, order=3):
        return signal.sosfiltfilt(signal.butter(order, freq, btype=kind,
                                               fs=sr, output='sos'), w)
    z = filt(z,'highpass',72)
    z += (.85 if shout else .53)*filt(z,'bandpass',[1200,3350])
    env = np.sqrt(np.maximum(filt(z*z,'lowpass',18,2),.0016))
    shape = ([(.25,.68),(.40,.70),(.455,.46),(.53,1.08),(.72,1.03),
              (.78,.82),(.82,1.21),(.94,1.12),(1.01,0)] if shout else
             [(.18,.32),(.30,.84),(.47,.81),(.56,.96),(.69,.91),(.76,.88),(.93,.62),(.98,0)])
    z = z / env**.70 * np.interp(time,*zip(*shape))
    z = np.tanh(z*(2.42 if shout else 1.43)/np.percentile(abs(z),99.8))
    z = filt(z,'lowpass',4350,6)
    z = signal.resample(z,(LENGTH-1)*N+184)
    return z*(.99 if shout else .80)


def voz(start):
    path = OUT/f'tomada-{start}.wav'
    z = perform(path, start == CRY)
    wavfile.write(OUT/f'entrada-{start}.wav', 15700, (z*28500).astype('int16'))
    # A soma dos três canais permite níveis intermediários à escala log.
    v = np.r_[10.**(-np.arange(15)/10.), 0.]
    from itertools import combinations_with_replacement
    triples = np.array(list(combinations_with_replacement(range(16),3)))
    gains = v[triples].sum(axis=1)
    # Otimizar a trajetória das três atenuações na própria fala. Durante
    # uma transição, primeiro um e depois dois canais já têm valor novo.
    # Minimizar o erro nesses dois instantes evita estalos nas consoantes.
    targets = 1.37 + 1.32*z
    targets[np.abs(z)<.012] = 1.37
    fade = .5-.5*np.cos(np.linspace(0,np.pi,185))
    targets[:len(fade)] *= fade
    targets[-len(fade):] *= fade[::-1]
    volt = v[triples]
    partial = np.cumsum(volt,axis=1)[:,:2]

    def solve(allowed):
        order = allowed[np.argsort(gains[allowed])]
        center = np.searchsorted(gains[order], targets)
        near = order[np.clip(center[:,None]+np.arange(-9,9), 0, len(order)-1)]
        loss = (targets[:,None]-gains[near])**2
        previous = np.zeros(18)
        back = np.empty_like(near)
        values = partial[near]
        for i in range(1, len(near)):
            diff = values[i,:,None]-values[i-1,None,:]
            diff -= (targets[i]-targets[i-1])*np.array([.33,.67])
            cost = previous[None,:]+.052*np.sum(diff**2,axis=-1)
            back[i] = cost.argmin(axis=1)
            previous = cost.min(axis=1)+loss[i]
        j = previous.argmin()
        answer = np.empty(len(near),int)
        for i in reversed(range(len(near))):
            answer[i] = near[i,j]
            if i:
                j = back[i,j]
        return answer

    counts = np.bincount(solve(np.arange(len(gains))), minlength=len(gains))
    idx = np.argsort(-counts)[:256]
    lookup = (triples[idx]+[0x90,0xb0,0xd0]).T.astype('uint8').tobytes()
    inverse = np.zeros(len(gains), 'uint8')
    inverse[idx] = np.arange(256)
    codes = inverse[solve(idx)].tobytes()
    visual = (OUT/f'voz-{start}.bin').read_bytes()
    assert len(visual) == (LENGTH-1)*23 and len(codes) <= 0x3800
    buf = (codes.ljust(0x3800,b'\xff')+visual).ljust(0x3d00,b'\xff')+lookup
    assert len(buf)==BANK
    return buf, dict(text='Desperta!' if start == CRY else 'Sol negro!', model='pt_BR-faber-medium',
                     source=hashlib.sha256(path.read_bytes()).hexdigest(),
                     samples=len(codes), levels=len(set(gains[idx])))


def tempestade(events):
    """Impacto e vento sem locução. Dois tons continuam a tocar a música."""
    # Fole de ruído branco. O primeiro transiente usa relógio fixo
    # sobre uma queda de grave. Depois o tom 2, mudo, guia o espectro.
    gusts = [(0,0), (2,0), (6,2), (11,4), (14,2), (23,4), (30,6),
             (36,3), (48,5), (54,7), (61,4), (72,6), (87,8), (94,7),
             (106,9), (117,10), (132,12), (139,13), (143,14)]
    color = [(0,180), (12,940), (16,30), (24,54), (36,18),
             (48,39), (62,15), (72,28), (86,49), (96,21),
             (110,46), (120,28), (135,62), (143,86)]
    for t in range(IMPACT, CLEAR):
        i = t-IMPACT
        level = round(float(np.interp(i,*zip(*gusts))))
        if i < 14:
            events[t][2] = (min(1023, 160+85*i),min(12,1+i//2))
            events[t][3] = (4 if i<2 else 6,level)
        else:
            step = (i//2)*2
            period = round(float(np.interp(max(step,16),*zip(*color))))
            period += (0,2,-1,0,-2,1,0)[step//2%7]
            events[t][2] = (period,15)
            events[t][3] = (7,level)
    assert all(3 not in e for e in events[CLEAR:])


def score():
    # Japanese pentatonic figure on E with a semitone neighbour. The second
    # half answers the opening fifth a register up over sustained pedal tones.
    events=[{} for _ in range(TOTAL)]
    def note(ch,t,length,key,level=3,bend=0):
        for j in range(length):
            if t+j>=TOTAL: break
            pitch=key+(bend*(1-(j//3)*3/length) if abs(bend)>1 else 0)
            period=round(3579545/(32*440*2**((pitch-69)/12)))
            assert 1<=period<=1023
            vol=min(14,level+(0 if j==0 else 1+int(j*6/length)))
            events[t+j][ch]=(period,vol)
    def hit(t,length,volume,kind=6):
        for j in range(length):
            if t+j<TOTAL:events[t+j][3]=(kind,min(14,volume+int(j*10/length)))
    # A resposta entre o gesto e a máscara permanece intacta. A tensão
    # se alonga em Mi antes da queda em uníssono com a mandíbula.
    for t,key,d in [(0,76,10),(12,71,5),(18,72,4),(24,76,9),(35,79,5),
                    (44,83,10),(57,81,4),(62,79,3),(66,76,10),(77,77,5),
                    (82,71,4),(88,88,5),(236,76,8),(245,83,4),(249,84,4),
                    (254,88,14),(272,86,6),(280,84,5),(286,83,12)]:
        note(0,t,d,key,4 if t<236 else 3)
        if t != 88:
            note(1,t+4,min(10,d),key-12,7)
    for t in (0,)+BEATS:
        if t>=IMPACT:
            continue
        hit(t,6 if t<236 else 16,5 if t<236 else 3)
        note(2,t,6,46,2,16)
        if t!=88:
            note(2,t+6,9,47 if t in (24,66,254) else 52,5)
    for t in [12,18,36,55,77,246,270,278]:
        note(2,t,6,52 if t%4 else 47,6)
        hit(t,3,9,4)
    for t in [18,38,60,82,247]:
        for j in range(6):
            events[t+j][3]=(5,13-j)
    note(2,286,14,52,7)
    # Dois compassos de resposta por cima das rajadas.
    for at,key,d in [(0,88,13),(16,83,7),(24,79,6),(32,81,13),(48,83,8),
                     (56,84,6),(64,88,14),(80,86,6),(88,84,6),(96,83,13),
                     (112,79,6),(120,81,6),(128,83,9),(138,86,5)]:
        note(0,IMPACT+at,d,key,4 if at<24 else 3)
    for bar,key in enumerate((52,48,50,47,52,48,50,47,52)):
        t=IMPACT+bar*16
        note(1,t,10,key,5,12 if not bar else 0)
        note(1,t+10,5,key+12,7)
    # A cadência anterior volta com três vozes, sem canal de ruído.
    for at,key,d in [(0,83,13),(16,88,6),(24,89,7),(32,95,13),
                     (48,89,5),(54,88,7),(64,88,24)]:
        note(0,CLEAR+at,d,key,3)
        note(1,CLEAR+at+4,min(10,d),key-12,7)
    for at,key in [(0,52),(16,47),(24,52),(32,48),(48,50),(56,47)]:
        note(2,CLEAR+at,10 if at%32==0 else 6,key,3)
    # Suspender a pulsação e retomar um grave sob a concentração.
    note(2,151,11,45,8)
    note(1,155,7,52,10)
    note(2,162,7,44,5,15)
    note(0,162,13,64,9)
    note(1,165,13,52,8)
    note(2,169,13,47,9)
    # Reservar a frente da mixagem para a invocação. Dois campos de
    # suspensão separam a ressonância do sino e o ataque da voz.
    for t, state in enumerate(events):
        if speaking(t):
            continue
        for ch,(period,vol) in state.items():
            duck = 3 if t < 94 else 2 if t < 236 else 1
            state[ch] = period,min(14,vol+duck)
    for t in (236,286,CLEAR,CLEAR+32):
        note(1,t,15,53,4,22)
    note(2,CLEAR+64,26,52,4)
    note(1,CLEAR+64,23,71,5)
    tempestade(events)
    buf=bytearray()
    prev=[None]*4
    for t,state in enumerate(events):
        if speaking(t) and t not in VOICES:
            continue  # O DAC é dono dos 51 campos seguintes
        for ch in range(4):
            if t in VOICES:
                buf.append(0x9f|(ch<<5))
                prev[ch]=None
                continue
            last=prev[ch]
            current=state.get(ch,(0,15))
            if last==current: continue
            period,vol=current
            if period and (not last or last[0]!=period):
                if ch==3:buf.append(0xe0|period)
                else:buf.extend((0x80|(ch<<5)|(period&15),0x40|(period>>4)))
            if not last or last[1]!=vol:buf.append(0x90|(ch<<5)|vol)
            prev[ch]=current
        buf.append(0x38)
    buf.append(0)
    return bytes(buf)


def write():
    OUT.mkdir(exist_ok=True,parents=True)
    blocks,takes=zip(*(voz(k) for k in VOICES))
    pcm=b"".join(blocks)
    song=score()
    (OUT/'sol.psg').write_bytes(song)
    assert len(song)<BANK
    (OUT/'ritual_audio.bin').write_bytes(song.ljust(BANK,b'\xff')+pcm)
    report=dict(title='A Boca do Sol',music='original',voice=takes,source_rate=22050, playback_rate=262*59.92274340431231,field_samples=N,
                voice_range=[[k,k+LENGTH] for k in VOICES],dac='PSG 0 + 1 + 2',ticks=TOTAL,
                storm_range=[IMPACT,CLEAR], noise_tail=False,
                sha256={f:hashlib.sha256((OUT/f).read_bytes()).hexdigest() for f in ('sol.psg','ritual_audio.bin')})
    (OUT/'audio.json').write_text(json.dumps(report,indent=2))
    print(report['sha256'])


if __name__=='__main__':write()
