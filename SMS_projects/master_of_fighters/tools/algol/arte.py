"""Amostragem com tintas fixas e blocos exatos, sem dithering."""
from pathlib import Path
import numpy as np
from PIL import Image
from hashlib import sha256
import json

P = Path(__file__).resolve().parents[2]
SRC = P/'out/diagnostics/guardioes_animatic_v1'
OUT = P/'out/diagnostics/algol_sms04'
OUT.mkdir(exist_ok=True, parents=True)
def rgb(code):
    return tuple(85*((code>>s)&3) for s in (0,2,4))

# A tabela de tons de origem escolhe a tinta por material. Manter olhos e pele
# estáveis mesmo quando o plano seguinte usar luz de outra temperatura.
ALIS = '000000:00 050947:10 480d14:01 a33409:06 f98613:07 f5c03c:0b fdfb76:1f cd5561:16 faa296:2b ffc6b4:2b ffffff:3f 242293:21 5289dd:39 37efff:3c ed45af:27 a790c2:2a'
ODIN = '000000:00 040b47:10 4e2434:11 a84948:16 f68b64:1b ffb79d:2b ffe5b4:2f ffc034:0b 3b345a:15 70658a:25 ab9bc5:2a c9d7ff:3e ffffff:3f 84235d:12 fe168d:23 f878dd:3b'
NOAH = '000000:00 080945:10 24248d:21 5134d8:31 6578ef:35 a696db:3a bacbff:3e ffffff:3f 74444a:15 fba48d:2b ffdfbb:2f 9e5300:06 f7bf26:0b fbf872:1f f91996:23 fb89f3:3b'
MYAU = '000000:00 080945:10 23177b:20 594ab3:25 a09afa:3a d6dbff:3e ffffff:3f 643012:01 ab5b1e:06 fd9f2c:0b fdda68:1f ffe2bf:2f f4868d:1b 288fea:38 40f5ff:3c 1832d9:34'
def film(path,nrow=6,cols=2):
    im=Image.open(path)
    for row in range(nrow):
        for col in range(cols):
            yield im.crop((im.width*col//cols+4,round(im.height*row/nrow)+4,
                           im.width*(col+1)//cols-4,round(im.height*(row+1)/nrow)-4))

def encode(tiles):
    return np.packbits(tiles[:,:,None,:] >> np.arange(4)[None,None,:,None]&1,axis=-1).tobytes()

# Labels match inc/roster_encounter.h, not the unrelated duel posture table.
CAST=('ALIS','HAYATO','J.J.','LANDAU','SHINOBI','GUERREIRO','DR. SOCIAL','REIKI','LUCIA')
REACTION=P/'data/source_art/scenes/impactos/elenco_recuo_03.png'
BASE='000000:00 070736:10 4a1726:01 ab4d2e:06 f69065:1b ffc5a7:2b ffffff:3f '
COAT=[
 'e8780d:07 ffcc15:0b f9f15e:1f 42286f:21 a49dca:2a cd447b:12 f87eac:27 544098:25',
 '54202d:01 9d3533:02 e90013:03 c82208:03 392335:11 d4b3ae:2a fdeadc:2f 57121b:01',
 '182495:20 3855eb:35 a5abff:3a 592234:01 99001e:02 f90842:03 cb349e:23 2a1534:11',
 '713311:01 c45a12:06 f89215:07 e8bb31:0b 24420c:04 47820f:08 83db29:0c f05535:03',
 '392939:11 4b5284:15 afaec8:2a 960320:02 ef0835:03 ffbc14:0b ffea53:1f 62556f:25',
 '693414:01 b74308:06 f7a000:0b fffd60:1f 070986:20 0624eb:30 0286ff:38 44cbff:3c',
 '330f27:11 60436b:15 9c769b:26 780028:02 c01238:03 02397c:24 0282cd:38 e2e1ed:3a',
 '211725:10 503326:01 776050:15 956d55:16 c7aa96:2a eed2b4:2f 8f1922:02 dfaa68:1b',
 '510829:01 9a103b:02 f72462:13 362154:11 193885:21 417bcd:35 865789:25 c399ec:3a']
def index(img,palette):
    # Box prefilter followed by nearest material swatch, no error diffusion.
    sw=[(bytes.fromhex(s[:6]),int(s[7:],16)) for s in palette.split()]
    pal=Image.new('P',(1,1))
    pal.putpalette(b''.join(x for x,_ in sw))
    pix=img.convert('RGB').resize((448,224),Image.Resampling.BOX).resize((224,112),Image.Resampling.BOX)
    a=np.asarray(pix)
    codes=np.array([v for _,v in sw],np.uint8)[np.asarray(pix.quantize(palette=pal,dither=Image.Dither.NONE))]
    codes[(a[:,:,0]<26)&(a[:,:,1]<29)&(a[:,:,2]<100)]=16
    # Remove single-pixel specks only where all four neighbours agree.
    u,d,l,r=[np.roll(codes,n,k) for k in [0,1] for n in (-1,1)]
    same=(u==d)&(d==l)&(l==r)
    same[[0,-1]]=False
    same[:,[0,-1]]=False
    codes[same]=u[same]
    return codes

def colors(palette):
    # Reserve white for letters and highlights even while BG uses sprite inks.
    sw=list(dict.fromkeys([0,16]+[int(s[7:],16) for s in palette.split() if int(s[7:],16)!=63]))
    assert len(sw)<=15
    return sw+[0]*(15-len(sw))+[63]

def plates():
    shots=[]
    for file,palette,which in [('chamado',[ALIS,ODIN,NOAH],[0,1,2,6,11]),
                               ('asas',[MYAU,MYAU,ALIS],[2,6,8]),
                               ('arco',[ALIS,ALIS],[2,7])]:
        for i,pic in enumerate(film(SRC/(file+'.png'))):
            if i in which:
                pal=palette[i//4]
                shots.append((index(pic,pal),colors(pal)))
    people=list(film(REACTION,3,3))
    for i,j in enumerate((6,7,8,4,5,3,2,1,0)):
        im=people[j]
        # Keep the aspect ratio of the face. Space on the left for contact.
        width=2*im.height
        canvas=Image.new('RGB',(width,im.height),(6,6,48))
        canvas.paste(im,(width-im.width,0))
        pal=BASE+COAT[i]
        shots.append((index(canvas,pal),colors(pal)))
    return shots

def preview(a):
    return Image.fromarray(np.asarray([rgb(i) for i in range(64)],np.uint8)[a])

def as_tiles(a,pal):
    lut=np.full(64,255,np.uint8)
    for i,c in reversed(list(enumerate(pal))):lut[c]=i
    pixels=lut[a]
    assert pixels.max()<16
    cells=pixels.reshape(14,8,28,8).transpose(0,2,1,3).reshape(392,8,8)
    raw=encode(cells)
    # Roundtrip all planes including dark contours. No approximate tile merges.
    planes=np.unpackbits(np.frombuffer(raw,np.uint8).reshape(-1,8,4,1),axis=-1)
    back=(planes<<np.arange(4)[None,None,:,None]).sum(axis=2)
    assert np.array_equal(back,cells)
    return [raw[x:x+32] for x in range(0,len(raw),32)]
