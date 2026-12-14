"""Index the supplied study and approved portraits into two resident SMS pages."""
import json
from struct import pack as word
from PIL import Image,ImageDraw
import numpy as np
from pack import P, BANK, planar, digest, carray
from final import prepare
from alis_lettering import lettering
from letreiro import face,GLYPH
ROOT=P/'data/source_art'
REF=ROOT/'scenes/alis_prologue/selecao_arcade_estudo'
STUDY=REF/'selecao-arcade-estudo-v4-hayato.png'
POSE=ROOT/'scenes/mundos_choque_native/mundo-vermelho-retrato-hayato.png'
IDLES=[ROOT/'sprite_studies'/name for name in ['alis/alis_idle_guard_12f_sms_80px_v2.png','hayato/hayato_idle_12f_sms_80px_v2_cleanup.png']]
OUT=P/'out/diagnostics/fighters_select_r2'
OUT.mkdir(exist_ok=True,parents=True)
SRC=Image.open(STUDY).convert('RGB')
assert digest(STUDY.read_bytes())=='ececaabb3ad6b0043467c3070e0bfbac330804d46f58c68813aa8cf039d72bad'
# P0 reserves a ramp for each portrait, P1 carries neutral cards and the HUD.
ALIS=[0,16,63,3,15,1,6,7,11,27,43,38,37,58,39,48]
HAYATO=[0,16,63,3,15,1,17,2,7,27,43,42,21,32,23,16]
HUD=[0,16,63,3,15,21,42,60,1,7,27,43,38,58,48,12]
GLYPH.update({'2':(10,'0,2 2,0 8,0 10,2 10,5 4,7.5 10,7.5 10,10 0,10 0,6 7,3.5 7,2.5 3,2.5 3,3.5 0,3.5'),
              'L':(9,'0,0 3,0 3,7 9,7 8,10 0,10'),
              'Y':(10,'0,0 3,0 5,4 7,0 10,0 6.5,6.5 6.5,10 3.5,10 3.5,6.5')})

def rgb(code):return tuple(85*((code>>n)&3) for n in (0,2,4))
def quant(pic,pal):
    pixels=np.asarray(pic.convert('RGB'),dtype=np.int32)
    colors=np.array(list(map(rgb,pal)),dtype=np.int32)
    distances=((pixels[:,:,None,:]-colors)**2).sum(axis=3)
    return distances.argmin(axis=2).astype('uint8')

def portrait(pic,hayato,small=False):
    # Keep outlines and the distinction between hair, skin and fabric.
    r,g,b=np.asarray(pic.convert('RGB'),dtype='int16').transpose(2,0,1)
    idx=quant(pic,HAYATO if hayato else ALIS)
    idx[(r>g+32)&(g>b+12)&(r>166)&(b>65)]=9
    idx[(r>212)&(g>142)&(g>b+6)&(b>117)]=10
    if not hayato:
        gold=(r>175)&(g>143)&(b<85)
        hair=(r>g*1.28)&(g>b+15)&(b<78)&(r>86)
        idx[hair]=6
        idx[hair&(r>=193)]=7
        idx[hair&(r>=237)]=8
        idx[gold]=4
        idx[(b>r+35)&(r<80)&(b>115)]=15
        idx[(b>g+28)&(r>179)&(g<139)]=14
    else:
        idx[(r>70)&(g<60)&(b<53)&(r>g+53)]=7
        idx[(r>170)&(g<60)&(b<55)]=3
    idx[(r+g+b<145)]=0
    if not small and not hayato:
        idx[(r>116)&(r<195)&(b>g+20)&(g>80)]=13
        idx[(r>206)&(b>95)&(b<170)&(g>120)&(g<185)]=10
        idx[(r>176)&(b>g+22)&(g>48)&(g<168)]=14
    if not small and hayato:
        idx[(r>193)&(g>128)&(g<194)&(b>78)&(b<147)]=9
        idx[(r>195)&(b>163)&(g>162)]=2
        idx[(r<132)&(r>58)&(g<62)&(b<68)]=5
    idx[(r>207)&(g>205)&(b>190)]=2
    return idx

def artwork(h):
    # Window x0..79, y16..175. The supplied bust looks into the grid.
    if h:
        path=Image.open(POSE).convert('RGBA')
        crop=path.crop((323,0,1086,1448)).resize((82,155),Image.Resampling.LANCZOS)
        data=portrait(crop,h)
        return data,np.asarray(crop.getchannel('A'))>118
    crop=Image.open(REF/'selecao-arcade-estudo-v2.png').convert('RGB').crop((0,102,466,967)).resize((82,155),Image.Resampling.LANCZOS)
    a=portrait(crop,h)
    r,g,b=np.asarray(crop,dtype='int16').transpose(2,0,1)
    keep=~((b>r+50)&(r<45)&(g<55)&(b<178))
    keep[(g>r+75)&(g>140)]=False
    keep[:,80:]=False
    # The top-right speck belongs to the heading in the full plate.
    keep[:15,67:]=False
    keep[:7,55:]=False
    keep[7:10,60:]=False
    keep[10:13,64:]=False
    keep[:23,76:]=False
    return a,keep

def card(i,h):
    x=[485,692,899][i%3]
    y=[300,507,714][i//3]
    if i in [6,8]: x=485
    im=SRC.crop((x+8,y+8,x+188,y+188)).resize((29,29),Image.Resampling.LANCZOS)
    if i in (0,7):
        a=quant(im,HUD)
        r,g,b=np.asarray(im,dtype='int16').transpose(2,0,1)
        a[(r>180)&(g>114)&(g>b+9)]=10
        a[(r>210)&(g>140)&(g>b+5)&(b>105)]=11
        if not i:
            a[(r>126)&(g>b+26)&(b<64)]=9
            a[(r>200)&(g>155)&(b<64)]=4
            a[a==3]=8
        return a
    gray=np.asarray(im.convert('L'))
    return np.take(np.array([0,5,6,2],dtype='uint8'),np.digitize(gray,[55,133,205]))

def text(pic,label,x,y,width,height,col=4,edge=3):
    mask=face(label,width,height)
    for dx,dy in [(-1,1),(0,2),(1,1),(1,0),(0,-1)]:
        pic.paste(edge,(x+dx,y+dy,x+dx+width,y+dy+height),mask)
    pic.paste(col,(x,y,x+width,y+height),mask)

def compose(h):
    im=Image.new('L',(256,192),1)
    d=ImageDraw.Draw(im)
    for x in [24,200]:
        d.polygon(((x-24,0),(x+8,0),(x+72,64),(x+40,64)),7)
    for x in [80,152,232]:
        d.polygon(((x,192),(x+32,192),(x-8,152),(x-40,152)),7)
    data,mask=artwork(h)
    d.rectangle((0,16,87,175),1)
    d.rectangle((72,0,87,15),1)

    im.paste(Image.fromarray(data),(0,16),Image.fromarray(mask))
    d.rectangle((88,0,191,55),1)
    text(im,'PLAYER',89,9,101,13)
    text(im,'SELECT',82,25,102,13)
    for i in range(9):
        x,y=88+32*(i%3),56+32*(i//3)
        active=i==7*h
        d.rectangle((x,y,x+31,y+31),0)
        d.rounded_rectangle((x,y,x+30,y+30),radius=3,fill=2)
        im.paste(Image.fromarray(card(i,h)),(x+1,y+1))
        if active:
            d.rounded_rectangle((x,y,x+30,y+30),radius=3,outline=3,width=2)
    d.polygon(((200,48),(249,48),(249,161),(241,169),(193,169),(193,55)),fill=1,outline=4,width=2)
    text(im,'2P',207,97,29,13)
    d.polygon(((1,186),(12,165),(85,165),(74,186)),outline=4,fill=1,width=2)
    text(im,'HAYATO' if h else 'ALIS',15,169,58,12)
    return im

def minis(h):
    source=Image.open(IDLES[h]).convert('RGBA')
    for pose in (0,5):
        x,y=pose%4*80,pose//4*80
        img=source.crop((x,y,x+80,y+80))
        l,t,r,b=img.getbbox()
        img=img.crop((l,t,r,b)).resize((28,36),Image.Resampling.LANCZOS)
        a=quant(img,HUD)
        a[a==0]=8
        solid=np.asarray(img.getchannel('A'))>=112
        # Preserve the silhouette on either bust, including the white gi.
        cel=np.pad(np.where(solid,a,0),2)
        edge=cel!=0
        for ink in (2,1):
            rim=np.logical_or.reduce([np.roll(edge,step,axis)
                                      for axis in (0,1) for step in (-1,1)])
            cel[rim & ~edge]=ink
            edge |= rim
        yield cel

def alternate(x,y):
    if x<11 and 2<=y<22:return False
    return True
def make(h):
    im=compose(h)
    pic=Image.new('RGB',im.size)
    slots=[]
    atlas=[]
    for cel in minis(h):
        for y in range(0,40,8):
            for x in range(0,32,8):
                data=planar(cel[y:y+8,x:x+8].tobytes())
                if data not in slots:slots.append(data)
                atlas.append(slots.index(data))
    marker=Image.new('L',(16,8),3)
    lettering(marker,'1P',2,0,2)
    for x in (0,8):
        atlas.append(len(slots))
        slots.append(planar(marker.crop((x,0,x+8,8)).tobytes()))
    cache={}
    def tile(pixels):
        key=pixels.tobytes()
        if key not in cache:
            idx=len(slots)
            slots.append(planar(key))
            for n in range(4):
                variant=pixels[::(-1 if n&2 else 1),::(-1 if n&1 else 1)]
                cache.setdefault(variant.tobytes(),idx|(n<<9))
        return cache[key]
    pnt=bytearray()
    for y in range(24):
        for x in range(32):
            other=alternate(x,y)
            frame=im.crop((x*8,y*8,x*8+8,y*8+8))
            pal=HUD if other else HAYATO if h else ALIS
            pic.paste(Image.fromarray(np.take(np.array(list(map(rgb,pal)),dtype='uint8'),np.asarray(frame),axis=0)),(x*8,y*8))
            pnt+=word('<H',tile(np.asarray(frame))|(2048 if other else 0))
    pic.resize((768,576),Image.Resampling.NEAREST).save(OUT/f'check-{h}.png')
    print(h,len(slots),len(set(atlas)))
    return slots,pnt,atlas
def compile_pages():
    pages=bytearray()
    layout=[]
    counts=[]
    for h in range(2):
        slots,pnt,atlas=make(h)
        assert len(slots)<=448 and len(pnt)==1536 and len(atlas)==42 and max(atlas)<256
        counts.append(len(slots))
        layout.extend(atlas)
        data=b''.join(slots)
        page=word('<H',len(data))+bytes(HAYATO if h else ALIS)+data+pnt
        assert len(page)<=BANK
        pages+=page.ljust(BANK,b'\xff')
    prepare(OUT,bytes(pages))
    with (OUT/'fighters_ui.h').open('a') as f:
        f.write(carray('ui_cast',layout)+carray('ui_hud',HUD))
    src=[STUDY,REF/'selecao-arcade-estudo-v2.png',POSE,*IDLES,
         ROOT/'concept_art/alis_landale/alis_concept_sheet_v4.png',
         ROOT/'concept_art/hayato/hayato_concept_sheet_v2_harmony_proposal.png']
    receipt=dict(source={str(x.relative_to(P)):digest(x.read_bytes()) for x in src},
                 selection='3x3 supplied study, existing portrait and two approved idle frames',
                 selectable={'0':'Alis','7':'Hayato'},patterns=counts,palettes=[ALIS,HAYATO,HUD],
                 banks=[147,148],sha256=digest(pages))
    (OUT/'origem.json').write_text(json.dumps(receipt,indent=2)+'\n')
    for h in range(2):
        atlas=layout[h*42:(h+1)*42]
        for pose in range(2):
            sprites=[dict(x=85+32*h+8*i,y=51+64*h,tile=atlas[40+i]) for i in range(2)]
            sprites += [dict(x=55+(i%4)*8,y=125+(i//4)*8,tile=atlas[20*pose+i]) for i in range(20)]
            name=f'sat-{h}-{pose}.json'
            (OUT/name).write_text(json.dumps(dict(schema='sprite_scene_manifest_v1',
                        screen_h=192,sprite_size='8x8',sprites=sprites),indent=2)+'\n')

if __name__=='__main__':
    compile_pages()
