"""Pulso de Dois Mundos. Original PSG score, 16 bars in E minor at 6 fields per 16th."""
from audit_psg_quality import decode, analyze

# Melody notes in MIDI semitones, lengths in sixteenths. 0 is a written rest.
A = [
 [(71,3),(0,1),(71,2),(74,2),(76,5),(74,1),(71,2)],
 [(72,3),(71,1),(67,4),(64,3),(0,1),(67,2),(69,2)],
 [(71,3),(0,1),(74,2),(79,2),(78,3),(76,1),(74,4)],
 [(69,2),(71,2),(74,3),(69,1),(71,4),(0,2),(66,2)],
 [(71,3),(0,1),(71,2),(74,2),(76,4),(79,2),(83,2)],
 [(81,4),(79,2),(76,2),(74,2),(72,4),(71,2)],
 [(69,3),(72,1),(76,3),(72,1),(74,3),(71,1),(69,2),(66,2)],
 [(66,2),(69,2),(75,4),(78,3),(0,1),(75,2),(71,2)]
]
B = [
 [(79,6),(76,2),(72,3),(74,1),(76,4)],
 [(78,6),(74,2),(69,3),(71,1),(74,4)],
 [(76,3),(79,1),(83,4),(81,2),(79,2),(78,2),(74,2)],
 [(71,6),(0,2),(67,2),(71,2),(74,2),(76,2)],
 [(79,4),(76,2),(79,2),(84,4),(83,2),(79,2)],
 [(81,3),(78,1),(74,4),(78,3),(79,1),(81,4)],
 [(83,3),(0,1),(79,2),(76,2),(78,2),(75,2),(71,2),(75,2)],
 [(76,7),(0,1),(64,2),(67,2),(69,2),(70,2)]
]
# Roots stay inside the PSG divider range. Upper voice plays an offbeat answer.
CHORDS = [(40,55,59,64),(36,55,60,64),(43,55,59,62),(38,54,57,62),
          (40,55,59,64),(36,55,60,64),(45,57,60,64),(47,54,59,63),
          (36,55,60,64),(38,54,57,62),(40,55,59,64),(43,55,59,62),
          (36,55,60,64),(38,54,57,62),(47,54,59,63),(40,55,59,64)]
CUT=1346

def period(note):
    n=round(3579545/(32*440*2**((note-69)/12)))
    assert 1<=n<=1023
    return n

def command(kind,ch,value):
    if kind=='f':return [0x80+32*ch+(value&15),64+(value>>4)]
    if kind=='nctl':return [0xe0+value]
    return [0x90+32*ch+value]

def encode(frames):
    data=bytearray()
    wait=0
    for frame in frames+[None]:
        if wait and (frame or wait==8 or frame is None):
            data.append(0x37+wait)
            wait=0
        if frame is not None:
            data.extend(frame)
            wait+=1
    return bytes(data)

def score(opening,cut=CUT):
    # Restore the last chord of the approved opening after the page load.
    events,duration=decode(opening)
    pre=[[] for _ in range(duration-cut+1)]
    state={}
    for t,kind,ch,value in events:
        if t<cut: state[kind,ch]=value
        else:pre[t-cut]+=command(kind,ch,value)
    pre[0]=sum([command(k,c,v) for (k,c),v in state.items()],[])+pre[0]
    frames=[[None]*4 for _ in range(16*96)]
    def note(ch,t,n,midi,level,accent=False):
        if not midi:return
        freq=period(midi)
        for i in range(n-1):
            # Bass bite and pitch lift, restrained delayed vibrato on held leads.
            offset=0
            if ch==0 and n>=18 and i>=10:offset=(0,1,2,1,0,-1,-2,-1)[(i-10)%8]
            if ch==0 and accent and i==0:offset=freq//16
            vol=level+(0 if i<2 else 1 if i<6 else 2 if i<13 else 3)
            if ch==1:vol+=i//4
            if i>=n-3:vol+=2
            frames[t+i][ch]=(freq+offset,min(14,vol))
    for bar,(line,chord) in enumerate(zip(A+B,CHORDS,strict=True)):
        base=bar*96
        root,third,fifth,top=chord
        if root<45:root+=12
        cursor=0
        for midi,length in line:
            note(0,base+cursor*6,length*6,midi,3 if not cursor else 4,not cursor)
            cursor+=length
        assert cursor==16
        for pos,key,dur in [(0,root,3),(3,root+12,1),(4,root,2),(6,root+7,2),
                            (8,root,3),(11,root+12,1),(12,root+7,2),(14,root+12,2)]:
            note(2,base+6*pos,dur*6,key,3 if pos in (0,8) else 5)
        answer=[(0,third,2),(2,fifth,2),(5,top,2),(7,fifth,2),(10,third,2),(12,fifth,2),(14,top,2)]
        if bar>=8:answer=[(0,top,4),(4,fifth,2),(6,third,2),(8,fifth,3),(11,top,2),(13,third+12,3)]
        for pos,key,dur in answer:
            note(1,base+6*pos,dur*6,key,7 if pos else 6)
        for pos in range(16):
            if pos in (4,12) or (bar%4==3 and pos in (13,14,15)):
                drum=[(5,2),(5,3),(6,5),(6,7),(6,9),(6,12)]
            elif pos in (0,8,11):
                drum=[(6,3),(6,5),(6,8),(6,11)]
            elif pos%2==0:drum=[(4,8),(4,11),(4,13)]
            else:continue
            for i,noise in enumerate(drum):frames[base+6*pos+i][3]=noise
    prev=[(-1,-1)]*4
    writes=[]
    for frame in frames:
        row=[]
        for ch,sound in enumerate(frame):
            p,v=sound or (prev[ch][0],15)
            if p!=prev[ch][0]:row+=command('nctl' if ch==3 else 'f',ch,p)
            if v!=prev[ch][1]:row+=command('v',ch,v)
            prev[ch]=(p,v)
        writes.append(row)
    intro=encode(pre)
    theme=encode(writes)+b'\0'
    assert decode(theme)[1]==1536
    return intro+b'\x01'+theme,len(intro)+1
