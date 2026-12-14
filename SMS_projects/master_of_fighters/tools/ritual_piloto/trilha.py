"""A Boca do Sol. Trilha original em ticks NTSC e locução sintética pt-BR."""
import hashlib
import json
import subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy import signal

PROJECT=Path(__file__).resolve().parents[2]
OUT=PROJECT/'out/diagnostics/ritual_piloto_r2'
BANK=16384
TOTAL=408
SPEECH=124
BREAK=214
N=158


def voz():
    # Two distinct inflections, first a low call, then an accented imperative.
    sample_rate=22050
    wave=np.zeros(round(sample_rate*1.5))
    takes=[]
    for i,(words,at,pitch,rate) in enumerate([('Sol negro',.018,27,156),('Desperta!',.76,43,153)]):
        path=OUT/f'voz-{i}.wav'
        args=['espeak-ng','-v','pt-br+m3','-s',str(rate),'-p',str(pitch),'-a','150','-z']
        subprocess.run(args+['-w',str(path),words],check=True)
        sr,x=wavfile.read(path)
        assert sr==sample_rate
        x=x.astype(float)/32768
        start=round(at*sr)
        wave[start:start+len(x)]+=x
        takes.append(dict(args=args,words=words,at=at,samples=len(x),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    # Presence over the PSG, short reflections and room tail.
    filt=signal.butter(3,[95,3720],btype='bandpass',fs=sr,output='sos')
    wave=signal.sosfilt(filt,wave)
    wave+=.48*signal.sosfilt(signal.butter(2,1500,btype='highpass',fs=sr,output='sos'),wave)
    for delay,gain in [(0.024,.23),(.068,.16),(.104,.09)]:
        d=round(sr*delay)
        wave[d:]+=wave[:-d].copy()*gain
    wave=np.tanh(5.6*wave)
    # 158 samples per field. The gap around VBlank holds the last value.
    # Sample on the Z80 clock. End each burst on the same DC bias so the
    # scheduler window never holds an arbitrary loud vowel for several ms.
    offsets=(np.arange(90)[:,None]*59736+np.arange(N)*312)*sr/3579545
    out=np.interp(offsets,np.arange(len(wave)),wave,right=0)
    out[:,:3]*=[.2,.55,.82]
    out[:,-4:]*=[.88,.60,.29,0]
    out=out.ravel()
    out*=np.minimum(1,np.arange(len(out))[::-1]/260)
    # Tone 0+1 driven by two logarithmic volume latches. Choose the nearest
    # representable sum, keeping the same DAC midpoint between fields.
    v=np.r_[10**(-np.arange(15)/10.),0.]
    levels=(v[:,None]+v[None,:]).ravel()
    target=.82+.78*np.clip(out,-1,1)
    codes=np.abs(target[:,None]-levels).argmin(axis=1).astype('uint8')
    assert len(codes)==90*N
    # Monotonic ordering avoids swapping the oscillators on repeated values.
    lookup=bytes(0x90+(k>>4) for k in range(256))+bytes(0xb0+(k&15) for k in range(256))
    buf=codes.tobytes().ljust(0x3e00,b'\xff')+lookup
    assert len(buf)==BANK
    return buf,takes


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
    for t in [26,54,82,110,207,239,272,303,336]:
        for j in range(6):events[t+j][3]=(5,13-j)
    for t in [124,152,180]:
        note(2,t,24,52 if t!=152 else 53,11)
    for j in range(24):
        events[190+j][2]=(round(990-75*(j//3)),13-j//5)
    for t in (214,278,310,342):
        note(1,t,15,53,4,22)
    note(2,374,26,52,4)
    note(1,374,23,71,5)
    buf=bytearray()
    prev=[None]*4
    for t,state in enumerate(events):
        for ch in range(4):
            if SPEECH<=t<BREAK and ch<2:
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
                voice_range=[SPEECH,BREAK],dac='PSG 0 + 1',ticks=TOTAL,
                sha256={f:hashlib.sha256((OUT/f).read_bytes()).hexdigest() for f in ('sol.psg','ritual_audio.bin')})
    (OUT/'audio.json').write_text(json.dumps(report,indent=2))
    print(report['sha256'])


if __name__=='__main__':write()
