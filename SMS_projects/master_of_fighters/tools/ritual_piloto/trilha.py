"""A Boca do Sol. Trilha original em ticks NTSC e locução sintética pt-BR."""
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy import signal

PROJECT=Path(__file__).resolve().parents[2]
OUT=PROJECT/'out/diagnostics/ritual_piloto_r6'
BANK=16384
TOTAL=408
SPEECH=124
BREAK=214
N=131


def voz():
    path = OUT/'invocacao.wav'
    assert hashlib.sha256(path.read_bytes()).hexdigest() == 'f3c47407d4a91ca06163281c82b931963cdb02dc6595588994284c1fccf4e9a3'
    sr, x = wavfile.read(path)
    assert sr == 22050
    # Preservar sibilantes e a consoante final, retirar só o silêncio nas
    # pontas e uma parte da pausa interna. Não somar ecos ao canal de voz.
    z = np.concatenate([x[2756:19000], x[20760:36824]]).astype(float)/32768
    def filt(w, kind, freq, order=3):
        return signal.sosfiltfilt(signal.butter(order, freq, btype=kind,
                                               fs=sr, output='sos'), w)
    z = filt(z, 'highpass', 85)
    z += .48*filt(z, 'highpass', 1450)
    env = np.sqrt(np.maximum(filt(z*z, 'lowpass', 14, 2), .002))
    z = filt(z / env**.58, 'lowpass', 3320, 6)
    total = 89*N+92
    z = signal.resample(z, total)
    z = np.tanh(z*1.6/np.percentile(abs(z), 99.9))
    wavfile.write(OUT/'entrada-dac.wav', 7850, (z*30000).astype('int16'))
    # A soma dos três canais permite níveis intermediários à escala log.
    v = np.r_[10.**(-np.arange(15)/10.), 0.]
    from itertools import combinations_with_replacement
    triples = np.array(list(combinations_with_replacement(range(16),3)))
    gains = v[triples].sum(axis=1)
    # Otimizar a trajetória das três atenuações na própria fala. Durante
    # uma transição, primeiro um e depois dois canais já têm valor novo.
    # Minimizar o erro nesses dois instantes evita estalos nas consoantes.
    targets = 1.29 + 1.23*z
    targets[np.abs(z)<.012] = 1.29
    fade = np.linspace(0, 1, 60)**2
    targets[:60] *= fade
    targets[-60:] *= fade[::-1]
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
    visual = (OUT/'voz-vdp.bin').read_bytes()
    assert len(visual) == 89*28 and len(codes) <= 0x3000
    buf = (codes.ljust(0x3000,b'\xff')+visual).ljust(0x3d00,b'\xff')+lookup
    assert len(buf)==BANK
    return buf, dict(text='Sol negro, desperta!', model='pt_BR-faber-medium',
                     source=hashlib.sha256(path.read_bytes()).hexdigest(),
                     samples=len(codes), levels=len(set(gains[idx])))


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
    for t,key,d in [(0,76,11),(14,71,5),(21,72,6),(32,76,9),(45,79,5),(52,81,6),
                    (60,83,14),(77,81,5),(83,79,4),(88,76,9),(100,77,5),(106,71,7),(116,76,7),
                    (214,76,11),(230,83,6),(238,84,7),(246,88,14),(264,86,6),(272,84,5),
                    (278,83,12),(294,79,6),(302,81,6),(310,83,13),(326,88,6),(334,89,7),
                    (342,95,13),(358,89,5),(364,88,7),(374,88,24)]:
        note(0,t,d,key,4 if t<214 else 3,-.5)
        if t+5<124 or t>=214: note(1,t+4,min(10,d),key-12,7)
    for t in [0,32,60,88,116,214,246,278,310,342,374]:
        hit(t,8 if t<214 else 16,5 if t<214 else 3)
        note(2,t,6,46,2,16)
        if t!=116: note(2,t+6,9,47 if t in (32,88,246,310) else 52,5)
    for t in [15,23,46,73,80,102,109,230,238,262,270,294,302,326,334,358,366]:
        note(2,t,6,52 if t%4 else 47,6)
        hit(t,3,9,4)
    for t in [26,54,82,110,239,272,303,336]:
        for j in range(6):events[t+j][3]=(5,13-j)
    for t in (214,278,310,342):
        note(1,t,15,53,4,22)
    note(2,374,26,52,4)
    note(1,374,23,71,5)
    buf=bytearray()
    prev=[None]*4
    for t,state in enumerate(events):
        if SPEECH < t < BREAK:
            continue  # O DAC é dono dos 89 campos seguintes
        for ch in range(4):
            if t==SPEECH:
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
    pcm,takes=voz()
    song=score()
    (OUT/'sol.psg').write_bytes(song)
    assert len(song)<BANK
    (OUT/'ritual_audio.bin').write_bytes(song.ljust(BANK,b'\xff')+pcm)
    report=dict(title='A Boca do Sol',music='original',voice=takes,rate=22050,field_samples=N,
                voice_range=[SPEECH,BREAK],dac='PSG 0 + 1 + 2',ticks=TOTAL,
                sha256={f:hashlib.sha256((OUT/f).read_bytes()).hexdigest() for f in ('sol.psg','ritual_audio.bin')})
    (OUT/'audio.json').write_text(json.dumps(report,indent=2))
    print(report['sha256'])


if __name__=='__main__':write()
