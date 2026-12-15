"""Pack the confirmed attack and a separately callable defender clip."""
from pathlib import Path
import struct, sys, json, math
import numpy as np
from PIL import Image, ImageFont, ImageDraw
from arte import P, OUT, SRC, encode, sha256
from score import track
sys.path.insert(0,str(P.parents[1]/'tools/sms_wrapper'))
from audit_sprite_line_sim import simulate

BANK=16384
from arte import CAST, plates, as_tiles, preview
END=930
HIT_AT=820
STARTS=[0,110,220,330,430,540,630,730,HIT_AT]
ART=[0,3,4,5,6,7,8,9]
COVER=P/'out/diagnostics/guardioes_algol_proposta_20261215/guardioes.png'
CUT=P/'out/diagnostics/alis_guardioes_a/camadas/corte.png'
FONT=P/'data/source_art/type/barlow/Barlow-SemiBold.ttf'
MODEL=P/'data/source_art/concept_art/alis_landale/alis_concept_sheet_v4.png'
CAPTIONS=('MEUS AMIGOS...','POR ALGOL!')
CHARS=sorted(set(''.join(CAPTIONS+CAST))-{' '})
assert len(CHARS)<=23
def glyphs():
    font=ImageFont.truetype(str(FONT),11)
    letters=[]
    for c in CHARS:
        im=Image.new('L',(8,8))
        ImageDraw.Draw(im).text((4,8),c,font=font,fill=255,anchor='ms')
        letters.append(np.uint8(np.array(im)>86)*15)
    return encode(np.stack(letters))

def caption(label):
    words=[0 if c==' ' else 0x800+33+CHARS.index(c) for c in label.center(32)]
    return struct.pack('<32H',*words)

def sprites():
    raw=bytearray(32)
    def add(indices):
        result=[]
        h,w=indices.shape
        for y in range(0,h,8):
            for x in range(0,w,8):
                tile=indices[y:y+8,x:x+8]
                if tile.any():
                    result.append((x,y,len(raw)//32))
                    raw.extend(encode(np.where(tile,tile+11,0)[None,:,:]))
        return result
    # Existing transparent slash, independent of the target and of the actor.
    src=np.asarray(Image.open(CUT).convert('RGBA').resize((64,64),Image.Resampling.NEAREST))
    slash=add(np.where(src[:,:,3]<128,0,1+(src[:,:,1]>85).astype(int)+(src[:,:,1]>205)))
    base=Image.open(COVER).convert('RGB')
    def light(box,size):
        im=np.asarray(base.crop(box).resize(size,Image.Resampling.LANCZOS))
        return add(np.where(im[:,:,1]<82,0,np.where(im[:,:,0]>177,3,4)))
    feather=light((674,724,795,818),(24,16))
    star=light((744,343,756,355),(8,8))
    assert len(star)==1 and 1<len(feather)<=6 and len(raw)<=33*32,(len(raw),slash,star,feather)
    return raw,slash,feather,star[0][2]

# One transaction can replace 14 exact patterns plus their name table entries.
# Keep geometry fixed. Overlay motion is in the SAT, performance in small patches.
def command(changes,tiles,side):
    data=bytearray()
    for k in changes:
        x,y=k%28,k//28
        data+=struct.pack('<H',0x4000+32*(56+k))+tiles[k]
        data+=struct.pack('<HH',0x7800+2*((y+5)*32+x+2),56+k+side*2048)
    # Unused writes address blank tile 0 and its off-window name cell.
    return bytes(data)+struct.pack('<H32sHH',0x4000,b'',0x7800,0)*(14-len(changes))

def sweep(shot):
    def rank(k):
        x,y=k%28,k//28
        # Wipes follow gaze. Wings open from the centre, opponent on contact.
        if shot in (4,8):return (abs(2*x-(27 if shot==4 else 24))+abs(2*y-13)*.42,y)
        if shot in (2,5):return (27-x+y*.48,y)
        if shot in (3,6):return (abs(2*y-13)+x*.04,x)
        return (x+y*(.84 if shot==7 else .32),y)
    return sorted(range(392),key=rank)

def local_motion(shot,base,pal,deck,opponent):
    # Small in-place changes, in the coordinate system of the original drawing.
    events={}
    if shot==0:
        # Only eyelids change. Use the original closed, half and open cels.
        for when,drawing in [(39,1),(49,2)]:
            base=base.copy()
            for x,y,w,h in [(22,37,79,50),(112,40,49,45)]:
                base[y:y+h,x:x+w]=deck[drawing][0][y:y+h,x:x+w]
            events[when]=base
    # Wind at free ends only. The original attachment line is immutable.
    regions=[
      [(4,78,42,108,1)],[(54,10,70,30,1)],[(0,27,55,62,3)],
      [(190,67,223,92,2)],[(0,3,64,62,6),(163,8,224,64,6)],
      [(155,25,224,62,3)],[(37,34,72,54,2)],[(22,44,55,62,2)]]
    if shot==8:
        ends=[(185,25),(194,36),(155,12),(185,21),(193,20),(189,32),
              (191,19),(143,14),(186,24)]
        x,y=ends[opponent]
        boxes=[(x,y,min(x+31,224),y+21,2)]
    else:boxes=regions[shot]
    for j,offset in enumerate((1,0,-1,0,1,0,-1,0)):
        time=([65,75,85,95] if shot==0 else [33,42,51,60,69,78,87,96])
        if j>=len(time) or time[j]>=((STARTS+[END])[shot+1]-STARTS[shot]-4):break
        buf=base.copy()
        for x,y,r,b,amp in boxes:
            for i in range(x,r):
                u=(i-x)/max(1,r-x-1)
                if x<75:u=1-u
                for line in range(y,b):
                    v=min(1,(line-y)/5,(b-line-1)/5)
                    dy=round(amp*offset*u*v)
                    buf[line,i]=base[line-dy,i]
        events[time[j]]=buf
    return events

def path(shot,deck,who=None):
    n=ART[shot] if shot<8 else 10+who
    a,pal=deck[n]
    tiles=as_tiles(a,pal)
    seq=sweep(shot)
    parts=[command(seq[j:j+14],tiles,shot%2) for j in range(0,392,14)]
    updates={}
    for at,img in local_motion(shot,a,pal,deck,who).items():
        new=as_tiles(img,pal)
        delta=[k for k in range(392) if new[k]!=tiles[k]]
        for j in range(0,len(delta),14):
            moment=at+j//14
            assert moment not in updates and moment>=28
            updates[moment]=command(delta[j:j+14],new,shot%2)
        tiles=new
    return parts,updates

def effects(f,i,u,alt=False):
    objects=[]
    def put(x,y,k):
        if 9<=x<=239 and 39<=y<=145:objects.append((round(x),round(y),k))
    def spark(x,y):put(x,y,dot)
    def plume(x,y):
        for a,b,k in wing:put(x+a,y+b,k)
    def rays(x,y,age,speed=2):
        for j in range(0,12,2 if age<5 else 1):
            theta=(j+.2)*math.pi/6
            radius=(age+2)*(speed+.7*(j%3))
            spark(x+radius*math.cos(theta),y+radius*.65*math.sin(theta))
    if i==8:
        if 14<=u<39 and not alt:
            for x,y,k in slash:put(60+(u-14)*3+x,98-(u-14)*2+y,k)
        elif u<65:rays(129,96,u if u<14 else u-14,3 if alt else 2)
        if 56<=u<93:plume(57+11*math.sin(u*.15),44+(u-56)*2)
    elif i==5 and 21<=u<83:
        t=u-21
        plume(56+11*math.sin(t*.13)-t*.20,40+1.62*t)
        spark(64+11*math.sin(t*.13)-t*.20,39+1.62*t)
    elif i==0 and 47<=u<69:spark(71+(u-47)*.45,93)
    elif i==1 and u>=39:
        if u<67:
            for j in range(6):
                a=j*math.pi/3+u*.17
                spark(222+(67-u)*math.cos(a)*1.6,86+(67-u)*math.sin(a))
        else:rays(217,86,u-67)
    elif i==2 and u>32:
        rays(202,70,(u-33)%23,1.6)
    elif i==3 and u>=53:rays(115,111,(u-53)%32,1.3)
    elif i==4:
        for j in range(9):
            x=20+(j*47-u*5)%208
            if x<82 or x>167:spark(x,41+(u*2+j*13)%103)
    elif i==6 and u>=33:
        for j in range(6):
            angle=j*math.pi/3+.08*u
            spark(64+math.cos(angle)*(99-u)*1.6,120+math.sin(angle)*(99-u))
    elif i==7 and u>=24:
        t=(u-24)%25
        spark(124+t*4,113-3*t)
        rays(199,58,abs(u-67),1.3)
    if i<8 and i!=4:
        for j in range(7):
            x=18+(j*43-f)%212
            if x<61 or x>186:spark(x,44+(j*23)%93)
    # Last pattern before the illustration is the bright phase of the glint.
    if i==0 and 51<=u<65:put(151,53,55)
    if i==1 and 49<=u<77:put(222,82,55)
    if i==2 and 49<=u<98:put(199,64,55)
    if i==3 and 48<=u<71:put(113,109,55)
    if i==6 and 48<=u<85:put(53+int((u-48)*1.55),126-round((u-48)*.9),55)
    if i==7 and 30<=u<82:put(125+(u-30)*2,100-round((u-30)*1.09),55)
    report=simulate(dict(sprite_size='8x8',screen_h=192,sat_terminated=True,
                         sprites=[dict(x=x,y=y,tile=k) for x,y,k in objects]))
    assert len(objects)<=25 and not report['violations'],(f,report)
    peaks.append((report['peak_per_line'],len(objects),f))
    return (bytes(y-1 for x,y,k in objects).ljust(26,b'\xd0')+
            bytes(v for x,y,k in objects for v in (x,k)).ljust(50,b'\0'))

def tint(c,n):
    return sum(max(0,min(3,((c>>i)&3)+n))<<i for i in (0,2,4))

def lights(deck,i,u,who):
    colors=[[0]*16,[0]*16]
    def inks(j):return deck[ART[j] if j<8 else 10+who][1].copy()
    curr=inks(i)
    if i and u<28:
        old=inks(i-1)
        if i==8:old=[0 if not c else 63 if u<3 else 16 if u>8 else 42 for c in old]
        if i==8 and u>=14:old[12:]=[35,59,63,63]
        colors[1-i%2]=old
    if i==0 and u<12:curr=[tint(c,-(11-u)//4) for c in curr]
    if i==1 and 66<=u<73:curr=[tint(c,2 if u==67 else 1) if c not in (0,16) else c for c in curr]
    if i==2:
        for k,c in enumerate(curr):
            if c in (23,59):curr[k]=[17,35,59,63,59,35][u//4%6]
        if u in (57,58,73,74):curr=[tint(c,1) if c else c for c in curr]
    if i==3 and u>83:curr=[tint(c,(u-83)//7) if c else c for c in curr]
    if i in (6,7):
        for k,c in enumerate(curr):
            if c in (60,57):curr[k]=[52,56,60,63,60,56][u//4%6]
    if i==8:
        if u<6:curr=[63 if c not in (0,16) else 0 for c in curr]
        elif u<18:curr=[(0 if c in (0,16) else 17 if c in (1,2,4) else 35 if c<40 else 59) for c in curr]
        elif u<27:curr=[tint(c,1) if c not in (0,16) else c for c in curr]
        elif u>=94:curr=[tint(c,-((u-93)//4)) for c in curr]
    colors[i%2]=curr
    if i%2==0 and (not i or u>=28):colors[1][12:]=[35,59,63,63]
    return bytes(colors[0]+colors[1])

def scroll(i,u):
    if i==8:
        return (0 if u<8 else [4,-3,3,-2,2,-1,1,0][u-8] if u<16 else round(10*(1-math.exp(-(u-16)/18))))&255
    if i==1 and 67<=u<75:return (4,-3,3,-2,1,-1,1,0)[u-67]&255
    if i==4:return min(11,max(0,(u-25)//7))
    return 0

def table(t,name,values):
    return 'static const '+t+' '+name+'[]={'+','.join(map(str,values))+'};\n'

def pack():
    global slash,wing,dot,peaks
    peaks=[]
    sources=json.loads(Path(__file__).with_name('fontes.json').read_text())['files']
    for key,h in sources.items():assert sha256((P/key).read_bytes()).hexdigest()==h,key
    deck=plates()
    for n,(a,pal) in enumerate(deck):preview(a).save(OUT/f'cel{n}.png')
    data=bytearray()
    def bank(payload):
        assert len(payload)<=BANK
        data.extend(payload.ljust(BANK,b'\xff'))
        return len(data)//BANK+1
    raw,slash,wing,dot=sprites()
    flare=Image.open(CUT.with_name("brilho.png")).convert('RGB').crop((25,25,161,161))
    bright=np.asarray(flare.resize((8,8),Image.Resampling.LANCZOS))[:,:,1]
    glint=encode(np.where(bright>=70,15,0)[None,:,:])
    assert len(CHARS)+33==55
    assert bank(raw.ljust(33*32,b'\0')+glyphs()+glint)==2
    header=f'#define ALGOL_LENGTH {END}\n#define ALGOL_HIT {HIT_AT}\n'
    header+=table('uint16_t','algol_start',STARTS)
    header+=table('uint8_t','labels',b''.join(caption(name) for name in CAST))
    idx={}
    # A bank holds thirty packets. Identical local phases share ROM.
    packets=[]
    def add(chunk):
        assert len(chunk)==532
        if chunk not in idx:
            n=len(packets)
            idx[chunk]=bytes([3+n//30,n%30])
            packets.append(chunk)
        return idx[chunk]
    actions={}
    for j in range(8+len(CAST)):
        i=min(j,8)
        base,patch=path(i,deck,None if j<8 else j-8)
        if j==0:
            for k,b in enumerate(base):assert add(b)==bytes((3,k))
        else:
            for k,b in enumerate(base):actions[j,k]=add(b)
        for k,b in patch.items():actions[j,k]=add(b)
    for n in range(0,len(packets),30):bank(b''.join(packets[n:n+30]))
    sound=track(END)
    def record(f,who=None):
        i=max(j for j in range(9) if STARTS[j]<=f)
        u=f-STARTS[i]
        message=CAPTIONS[0] if i==0 else CAPTIONS[1] if 6<=i<=7 else ''
        text=message[:max(0,(u-3)//3)] if i in (0,6) else message
        item=actions.get((i if i<8 else 8+who,u),bytes(2))
        item+=bytes([scroll(i,u)])+lights(deck,i,u,who)+caption(text)+sound[f]+effects(f,i,u)
        if i==8:item+=effects(f,i,u,True)
        assert len(item)==(186 if i<8 else 262)
        return item
    header+=f'#define ALGOL_FX {len(data)//BANK+2}\n'
    for start in range(0,HIT_AT,88):
        bank(b''.join(record(f) for f in range(start,min(start+88,HIT_AT))))
    defenders=[]
    for who in range(len(CAST)):
        defenders.append(len(data)//BANK+2)
        for start in range(HIT_AT,END,55):
            bank(b''.join(record(f,who) for f in range(start,start+55)))
    assert len(data)//BANK<=62,len(data)//BANK
    header+=table('uint8_t','reactions',defenders)
    (OUT/'cine.bin').write_bytes(data)
    (OUT/'algol.h').write_text(header)
    cfg=json.loads((P/'.mddev/project.json').read_text())
    cfg['region_target']=['NTSC']
    cfg['toolchain'].update(defines={'MOF_ALGOL_PILOT':1},include_dirs=[str(OUT.relative_to(P))],
         makesms_extra=['-pp','-mbank',str(OUT.relative_to(P)/'cine.bin')+f':0:{len(data)//BANK}:2'])
    (OUT/'build.json').write_text(json.dumps(cfg,indent=2)+'\n')
    report=dict(sources=sources,peak_line=max(peaks),peak_sat=max(v[1] for v in peaks),
                shots=ART,times=STARTS,cast=CAST,packets=len(packets),patch_fields=len(actions)-16*28,
                pages=len(data)//BANK,bytes_vram=476,bytes_sat=76,colors=32,
                sha256=sha256(data).hexdigest())
    (OUT/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print({k:v for k,v in report.items() if k!='sources'})
if __name__=='__main__':pack()
