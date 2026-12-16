"""Original PSG cues for the V005 journey. All durations are NTSC fields."""
import re
from tema import command, encode, period

BANK = 16384


class Score:
    def __init__(self, fields, sustained=False):
        self.sustained=sustained
        self.events = [[None]*4 for _ in range(fields)]

    def note(self, voice, at, length, key, level=2, release=2, lift=0):
        if not key:
            return
        divider = period(key+12 if key<45 else key)
        for i in range(length-1):
            decay = (0 if i < 2 else 2 if i < length//2 else 3)
            if i >= length-release-1:
                decay += 3
            if self.sustained:
                # Connect pitched notes without flattening the attack of the FX.
                decay = (0 if i<2 else 1 if i<length//2 else 2)
                if i>=length-release-1:
                    decay+=1
            bend = (lift if not i else (0,1,0,-1)[(i//3)%4] if i>11 else 0)
            self.events[at+i][voice] = divider+bend, min(14,level+decay)

    def hit(self, at, envelope=(3,5,8,11), mode=5):
        for i, level in enumerate(envelope):
            self.events[at+i][3] = mode,level

    def frames(self):
        previous = [(None,None)]*4
        result = []
        for field in self.events:
            row = []
            for ch, note in enumerate(field):
                last, level = previous[ch]
                pitch, vol = note or (last,15)
                if pitch != last:
                    row += command('nctl' if ch==3 else 'f',ch,pitch)
                if vol != level:
                    row += command('v',ch,vol)
                previous[ch] = pitch,vol
            result.append(row)
        return result

    def stream(self):
        return bytes(encode(self.frames()))+bytes([0])


def selection():
    # 150 BPM. Lead answers the B-D-E call from Pulso de Dois Mundos.
    # Bass stays off the cursor's channel during the cadential pickup.
    tune = Score(640,sustained=True)
    melody = (
        (71,74,76,0,79,78,76,74), (72,0,67,71,72,76,74,71),
        (67,71,74,79,0,78,79,83), (81,78,74,0,69,71,74,78),
        (83,0,79,76,78,79,76,71), (72,76,79,0,81,79,76,74),
        (69,72,76,81,79,76,72,69), (71,75,78,83,81,78,75,74))
    for bar,(bass,third,fifth) in enumerate(((40,55,59),(36,52,55),(43,59,62),(38,54,57),
                                             (40,55,59),(36,52,55),(45,60,64),(47,63,66))):
        at=80*bar
        for j,key in enumerate(melody[bar]):
            hold=j<7 and not melody[bar][j+1]
            tune.note(0,at+j*10,19 if hold else 10,key,0 if j in (0,4) else 1)
        for j,offset in enumerate((0,15,30,40,55,70)):
            tune.note(2,at+offset,10 if j%3==2 else 15,(bass,bass+12,bass+7,bass,bass+12,bass+7)[j],1)
        for j,offset in enumerate((5,25,45,65)):
            tune.note(1,at+offset,15,(third,fifth,third+12,fifth)[j],3)
        for j in range(8):
            if j%4==2:
                tune.hit(at+10*j,(3,4,6,8,11),5)
            elif j%4==0:
                tune.hit(at+10*j,(4,7,11),6)
            else:
                tune.hit(at+10*j,(8,12),4)
    return tune.stream()


def confirm():
    # A rising, two-octave arpeggio on tone 2 with a white-noise impact.
    cue=Score(34)
    for at,key in enumerate((52,59,64,71,76,79)):
        cue.note(2,at*3,3,key,1,0)
    cue.note(2,18,15,83,0,5,4)
    cue.hit(0,(1,3,6,9,12),6)
    cue.hit(18,(3,6,9,12),4)
    # Keep the two other tone channels free for the melody and its answer.
    rows=cue.frames()
    rows[0]=[v for v in rows[0] if v not in (0x9f,0xbf)]
    return bytes(encode(rows))+bytes([0])


def versus():
    # Two 60-field statements, then a unison accent on the diagonal reveal.
    cue=Score(258,sustained=True)
    for at,voice in ((0,(64,71,74,76,79)),(60,(60,67,71,72,76))):
        for j,key in enumerate(voice):
            cue.note(0,at+10*j,18 if j==4 else 10,key,1,2,5)
            cue.note(1,at+10*j+2,8,key-5,5)
            cue.note(2,at+10*j,11,voice[0]-24+(7 if j==3 else 0),1)
        cue.hit(at,(1,2,3,5,7,9,11),6)
        cue.hit(at+10,(2,4,6,9,11),4)
        cue.hit(at+30,(3,4,7,9,11))
        cue.hit(at+50,(6,9,12),4)
    for j,key in enumerate((71,74,76,78,79,83,81,79,78,75,71,75,76)):
        at=120+j*10
        cue.note(0,at,17 if j==12 else 10,key,1,2,4)
        cue.note(1,at+1,9,key-12 if j%2 else key-7,4)
        cue.note(2,at,11, (40,40,40,40,36,36,38,38,47,47,47,47,40)[j],1)
        cue.hit(at,(2,4,6,9,12) if j%2==0 else (6,9,11),5 if j%2==0 else 4)
    for at in (131,142,205,240):
        cue.hit(at,(0,2,3,5,7,9,10,11),6)
    return cue.frames()


def harbour():
    # Four slowly changing chords under the shutter, then two answering voices.
    cue=Score(192,sustained=True)
    for j,(root,third,fifth,lead) in enumerate(((40,55,59,71),(36,55,60,72),
                                                (43,59,62,74),(38,54,57,69))):
        at=j*48
        cue.note(2,at,48,root,3,7)
        cue.note(0,at,34,lead,2,7)
        cue.note(0,at+34,14,(67,71,78,74)[j],4,4)
        for i,key in enumerate((third,fifth,third+12,fifth)):
            cue.note(1,at+12*i,12,key,5,4)
    speech=Score(144,sustained=True)
    for at,root,keys in ((0,36,(67,71,72,76)),(72,40,(74,71,67,64))):
        speech.note(2,at,71,root,3,10)
        for j,key in enumerate(keys):
            speech.note(0,at+j*18,18,key,2,5)
            speech.note(1,at+j*18+5,13,key-7,6,4)
    return cue.frames(),speech.stream()


def calls():
    # Initial clock strike, three increasingly high pings, then the release.
    data=bytearray()
    for k,note in enumerate((52,64,67,71,76)):
        bell=Score(25 if k in (0,4) else 14)
        bell.note(0,0,len(bell.events)-1,note,0,5,6)
        bell.note(1,1,9,note+7,3,3)
        bell.note(2,0,8,40 if k==4 else 47,2,2)
        bell.hit(0,(1,4,7,9,11),6 if k in (0,4) else 4)
        if k==4:
            bell.note(1,9,13,83,1,5)
            bell.hit(8,(3,4,6,8,10,12),5)
        data += bell.stream()
    return bytes(data)


def packets(data, bank, start, count):
    offset=(bank-162)*BANK+start
    for _ in range(count):
        if offset%BANK==0 or not data[offset]:
            offset=((offset+BANK-1)//BANK)*BANK+1024
        pos=offset
        _,_,flags,n=data[pos:pos+4]
        pos+=4+n
        end=pos+(32 if flags&1 else 0)
        runs=data[end]
        end+=1
        for _ in range(runs):
            end+=4+int.from_bytes(data[end+2:end+4],'little')
        assert (end-1)//BANK==offset//BANK
        yield data[offset:offset+3],data[pos:end]
        offset=end


def arrange(folder, destination, carray):
    old=(folder/'timeline.bin').read_bytes()
    source=(folder/'journey.h').read_text()
    port,dialogue=harbour()
    vs=versus()
    shots=[]
    header=''
    pages=[bytearray(1024)]
    for name,score in (('ALIS',vs),('HAYATO',vs),('PORT',port)):
        bank,start=[int(re.search(r'#define J_'+name+'_'+key+r' (\d+)u',source)[1]) for key in ('BANK','START')]
        old_rows=list(packets(old,bank,start,len(score)))
        initial=None
        for (tag,payload),audio in zip(old_rows,score):
            assert len(audio)<=12 and tag[0] in (9,10,11,12)
            row=tag+bytes([len(audio)])+bytes(audio)+payload
            if len(pages[-1])+len(row)>BANK:
                pages.append(bytearray(1024))
            if initial is None:initial=(161+len(pages),len(pages[-1]))
            pages[-1]+=row
        shots.append((initial,old_rows))
        header+=f'#define J_{name}_BANK {initial[0]}u\n#define J_{name}_START {initial[1]}u\n'
    assert len(pages)<=8
    timeline=b''.join(p.ljust(BANK,b'\0') for p in pages).ljust(8*BANK,b'\0')
    for (bank,start),old_rows in shots:
        assert old_rows==list(packets(timeline,bank,start,len(old_rows)))
    bell=calls()
    offsets=[0]+[i+1 for i,x in enumerate(bell[:-1]) if not x]
    assert len(offsets)==5 and max(offsets)<256
    header+='#define JOURNEY_CUES 1\n'+carray('call_offsets',offsets)
    header+=carray('call_music',dialogue)+carray('call_cues',bell)
    header+=source[source.index('};')+2:]
    (destination/'journey.h').write_text(header)
    (destination/'timeline.bin').write_bytes(timeline)
    tracks=dict(selection=selection(),chosen=confirm(),versus=bytes(encode(vs))+b'\0',
                port=bytes(encode(port))+b'\0',dialogue=dialogue,rounds=bell)
    print('PSG bytes', {k:len(v) for k,v in tracks.items()})
    assert len(tracks['selection'])+len(tracks['chosen'])<2600
    assert len(dialogue)+len(bell)<1300
    return timeline,tracks
