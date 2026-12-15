"""Amostragem com tintas fixas e dicionário por exposição, sem dithering."""
from pathlib import Path
import numpy as np
from PIL import Image
from hashlib import sha256
import json

P = Path(__file__).resolve().parents[2]
SRC = P/'out/diagnostics/guardioes_animatic_v1'
OUT = P/'out/diagnostics/algol_sms01'
OUT.mkdir(exist_ok=True, parents=True)
def rgb(code):
    return tuple(85*((code>>s)&3) for s in (0,2,4))

# A tabela de tons de origem escolhe a tinta por material. Manter olhos e pele
# estáveis mesmo quando o plano seguinte usar luz de outra temperatura.
ALIS = '000000:00 050947:10 480d14:01 a33409:06 f98613:07 f5c03c:0b fdfb76:1f cd5561:16 faa296:2b ffc6b4:2b ffffff:3f 242293:21 5289dd:39 37efff:3c ed45af:27 a790c2:2a'
ODIN = '000000:00 040b47:10 4e2434:11 a84948:16 f68b64:1b ffb79d:2b ffe5b4:2f ffc034:0b 3b345a:15 70658a:25 ab9bc5:2a c9d7ff:3e ffffff:3f 84235d:12 fe168d:23 f878dd:3b'
NOAH = '000000:00 080945:10 24248d:21 5134d8:31 6578ef:35 a696db:3a bacbff:3e ffffff:3f 74444a:15 fba48d:2b ffdfbb:2f 9e5300:06 f7bf26:0b fbf872:1f f91996:23 fb89f3:3b'
MYAU = '000000:00 080945:10 23177b:20 594ab3:25 a09afa:3a d6dbff:3e ffffff:3f 643012:01 ab5b1e:06 fd9f2c:0b fdda68:1f ffe2bf:2f f4868d:1b 288fea:38 40f5ff:3c 1832d9:34'
HIT = '000000:00 040435:10 291558:11 50198e:21 7f3ebd:25 b865eb:36 d399fd:3a f1befa:3b ffffff:3f'
def index(img, palette):
    sw=[(bytes.fromhex(s[:6]),int(s[7:],16)) for s in palette.split()]
    pal=Image.new('P',(1,1))
    pal.putpalette(b''.join(x for x,_ in sw))
    codes=bytes(v for _,v in sw).ljust(16,b'\0')
    pix=img.convert('RGB').resize((224,112),Image.Resampling.LANCZOS)
    ids=np.array(pix.quantize(palette=pal,dither=Image.Dither.NONE))
    # Mesclar rampas de pele que caem na mesma tinta e tirar ruído no céu.
    ids=np.uint8([codes.index(c) for c in codes])[ids]
    a=np.array(pix)
    ids[(a[:,:,0]<27)&(a[:,:,1]<32)&(a[:,:,2]<118)]=0
    assert ids.max()<len(sw)
    return ids,codes

def film(path,nrow=6,cols=2):
    im=Image.open(path)
    for row in range(nrow):
        for col in range(cols):
            yield im.crop((im.width*col//cols+4,round(im.height*row/nrow)+4,
                           im.width*(col+1)//cols-4,round(im.height*(row+1)/nrow)-4))

def variant(tiles,v):
    if v&1:tiles=tiles[:,:,::-1]
    if v&2:tiles=tiles[:,::-1]
    return tiles

def dictionary(ids,codes,limit):
    """Select actual tiles. Include H/V reflections when minimizing color error."""
    cells=ids.reshape(14,8,28,8).transpose(0,2,1,3).reshape(-1,8,8)
    sw=np.array([rgb(c) for c in codes],np.float32)/255
    pix=sw[cells].reshape(len(cells),-1)
    norm=(pix*pix).sum(axis=1)
    cost=np.full((len(cells),len(cells)),1e8,np.float32)
    flip=np.zeros(cost.shape,np.int32)
    for v in range(4):
        test=sw[variant(cells,v)].reshape(len(cells),-1)
        err=norm[:,None]+norm[None,:]-2*(pix@test.T)
        flip[err<cost]=v<<9
        np.minimum(err,cost,out=cost)
    # Farthest-first gives high contrast sparse features a slot before
    # uniform areas. Keep denser contour cells and tiny highlights.
    weight=1+np.minimum(pix.std(axis=1)*2,.75)
    best=np.full(len(cells),1e8)
    # Uma região lisa precisa de uma célula lisa, sem detalhe estampado.
    chosen=[]
    for k in range(16):
        match=np.where((cells==k).reshape(len(cells),-1).all(axis=1))[0]
        if len(match):
            chosen.append(int(match[0]))
            np.minimum(best,cost[:,match[0]],out=best)
    for _ in range(limit-len(chosen)):
        k=int(np.argmax(best*weight))
        if best[k]<.01:break
        chosen.append(k)
        np.minimum(best,cost[:,k],out=best)
    ix=np.argmin(cost[:,chosen],axis=1)
    flags=flip[np.arange(len(cells)),np.array(chosen)[ix]]
    tiles=cells[chosen]
    actual=tiles[ix].copy()
    for v in range(1,4):
        take=flags==v<<9
        actual[take]=variant(actual[take],v)
    result=actual.reshape(14,28,8,8).transpose(0,2,1,3).reshape(112,224)
    return tiles,ix,flags,result

def encode(tiles):
    return np.packbits(tiles[:,:,None,:] >> np.arange(4)[None,None,:,None]&1,axis=-1).tobytes()

def build_cel(im,inks,limit):
    ids,codes=index(im,inks)
    tiles,ix,flags,res=dictionary(ids,codes,limit)
    out=Image.fromarray(np.uint8([rgb(i) for i in codes])[res])
    return encode(tiles),ix,flags,codes,out,round(float(np.mean(ids!=res)),4)

def attacks():
    return [(im,inks) for sheet,pal in [('chamado',[ALIS,ODIN,NOAH]),('asas',[MYAU,MYAU,ALIS]),('arco',[ALIS,ALIS])]
            for im,inks in zip(film(SRC/(sheet+'.png')),[ink for ink in pal for k in range(4)])]

if __name__=='__main__':
    deck=attacks()
    for i in [2,7,11,14,18,21,25,29,31]:
        raw,_,_,_,preview,err=build_cel(*deck[i],184)
        print(i,len(raw)//32,err)
        preview.save(OUT/f'pilot{i}.png')
