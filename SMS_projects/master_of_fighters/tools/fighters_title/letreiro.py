"""Original display face. Outline coordinates are in tenths of cap height."""
from pathlib import Path
import sys
import unicodedata
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from alis_lettering import lettering

# Width, closed contour, optional counters. Negative bearings on the initial F.
GLYPH={
'B':(10,'0,0 8,0 10,2 10,4 8,5 10,6 10,8 8,10 0,10/3,2 6.5,2 6.5,4 3,4/3,6 6.5,6 6.5,8 3,8'),
'W':(14,'0,0 3,0 4,6 6,0 8,0 10,6 11,0 14,0 12,10 9,10 7,5 5,10 2,10'),
'A':(10,'0,10 2,2 4,0 9,0 10,10 7,10 7,8 4,8 3,10/4,6 5,2 6,2 7,6'),
'C':(9,'0,2 2,0 9,0 8,3 3,3 3,7 9,7 7,10 2,10 0,8'),
'D':(9,'0,0 7,0 9,2 9,8 7,10 0,10/3,2 6,3 6,7 3,8'),
'E':(9,'0,0 9,0 8,2.5 3,2.5 3,4 8,4 7,6 3,6 3,7.5 9,7.5 7,10 0,10'),
'F':(9,'0,0 9,0 8,2.5 3,2.5 3,4.2 8,4.2 7,6.6 3,6.6 3,10 0,10'),
'G':(10,'0,2 2,0 10,0 9,2.5 3,2.5 3,7.5 7,7.5 7,6 5,6 5,4 10,4 10,8 8,10 2,10 0,8'),
'H':(10,'0,0 3.3,0 3.3,3.7 6.7,3.7 6.7,0 10,0 10,10 6.7,10 6.7,6.3 3.3,6.3 3.3,10 0,10'),
'I':(3.5,'0,0 3.5,0 3.5,10 0,10'),
'M':(12,'0,10 0,0 3.5,0 6,4 8.5,0 12,0 12,10 9,10 9,4.5 6,9 3,4.5 3,10'),
'N':(10,'0,10 0,0 3,0 7,5.1 7,0 10,0 10,10 7,10 3,5 3,10'),
'O':(10,'0,2 2,0 8,0 10,2 10,8 8,10 2,10 0,8/3,2.5 7,2.5 7,7.5 3,7.5'),
'P':(9,'0,10 0,0 7,0 9,2 9,5 7,7 3,7 3,10/3,2 6,2 6,4.5 3,4.5'),
'R':(10,'0,0 8,0 10,2 10,5 7,6.5 10,10 6,10 3,6 3,10 0,10/3,2.2 6.7,2.2 6.7,4.4 3,4.4'),
'S':(10,'0,2 2,0 10,0 9,2.5 3,2.5 3,3.8 8,3.8 10,5.8 10,8 8,10 0,10 1,7.5 7,7.5 7,6.2 2,6.2 0,4.2'),
'T':(10,'0,0 10,0 9,2.7 6.5,2.7 6.5,10 3.3,10 3.3,2.7 0,2.7'),
'U':(10,'0,0 3,0 3,7.4 7,7.4 7,0 10,0 10,8 8,10 2,10 0,8'),
'V':(10,'0,0 3.2,0 5,7 7,0 10,0 7,10 3,10'),
' ':(4,'')
}

def face(text,width,height,emblem=False):
    word=''.join(c for c in unicodedata.normalize('NFD',text) if not unicodedata.combining(c))
    scale=8
    im=Image.new('L',(width*scale,height*scale))
    pen=0
    spacing=.95 if emblem else 1.75
    slant=min(11,height*(.45 if emblem else .27))
    length=sum(GLYPH[c][0]+spacing for c in word)-spacing
    draw=ImageDraw.Draw(im)
    for i,c in enumerate(word):
        size,shape=GLYPH[c]
        if emblem and i==0 and c=='F':
            shape='-6,0 9,0 8,2.5 3,2.5 3,4 8,4 7,6.6 3,6.6 3,10 -1,11 0,2.5 -3,2.5'
        if shape:
            for counter,path in enumerate(shape.split('/')):
                pts=[]
                for pair in path.split():
                    x,y=map(float,pair.split(','))
                    u=(x+pen)/length
                    # A shallow crown, with enlarged outer strokes on the wordmark.
                    if emblem:
                        y=(y-5)*(.88+.23*abs(2*u-1))+5
                    pts.append(((u*(width-slant)+(10-y)*slant/10)*scale,y*height*scale/10))
                draw.polygon(pts,0 if counter else 255)
        pen+=size+spacing
    return im.resize((width,height),Image.Resampling.BOX).point(lambda x:255 if x>=123 else 0)

def logo(im,compact):
    d=ImageDraw.Draw(im)
    top,cap,lower,depth,wide,small=(4,19,30,17,145,131) if compact else (12,34,61,32,216,202)
    mid=(top+cap+lower)//2
    # Twin bursts at the waist of the mark.
    for sign in (-1,1):
        for dy,end,color in [(-2,88,3),(1,117,4),(4,72,12)]:
            d.polygon([(128+sign*x,mid+y) for x,y in ((9,dy-1),(end,dy*2),(10,dy+1))],color)
    for word,w,y,h,ramp in [
        ('FIGHTERS',wide,top,cap,[6,11,10,10,9,9,8,8,7]),
        ('MASTERS',small,lower,depth,[6,6,5,5,4,3,4,5,6])]:
        x=128-w//2
        mask=Image.new('L',im.size)
        mask.paste(face(word,w,h,True),(x,y))
        stroke=mask.filter(ImageFilter.MaxFilter(3))
        outer=mask.filter(ImageFilter.MaxFilter(5))
        for off,col in [(4,0),(3,2),(2,7 if word[0]=='F' else 12)]:
            im.paste(col,(-1,off,255,192+off),outer)
        im.paste(0,mask=outer)
        im.paste(2,mask=stroke)
        im.paste(0,mask=mask)
        arr=np.asarray(mask)>0
        line=np.where(arr, np.array(ramp)[np.clip(((np.indices(arr.shape)[0]-y)*9//h),0,8)], np.array(im))
        line[arr&~np.roll(arr,1,axis=0)]=6
        line[arr&~np.roll(arr,-1,axis=0)]=10 if word=='FIGHTERS' else 4
        line[arr&~np.roll(arr,-1,axis=1)]=7 if word=='FIGHTERS' else 12
        im.paste(Image.fromarray(line.astype('uint8')))
    wh=10 if compact else 14
    mask=face('OF',28 if compact else 36,wh)
    x,y=128-mask.width//2,mid-wh//2
    base=Image.new('L',im.size)
    base.paste(mask,(x,y))
    im.paste(0,mask=base.filter(ImageFilter.MaxFilter(5)))
    im.paste(11,mask=base)

def speed(im,compact):
    d=ImageDraw.Draw(im)
    horizon=54 if compact else 105
    d.rectangle((0,0,255,horizon),1)
    for k in range(-192,288,48):
        for shift,w,ink in [(0,16,12),(16,4,2),(26,2,12)]:
            x=k+shift
            d.polygon([(x,0),(x+w,0),(x+w-horizon,horizon),(x-horizon,horizon)],ink)
    for i in range(4):
        y=horizon//2-6+4*i
        d.line((0,y,255,y),13+i%3)
    d.line((0,horizon,255,horizon),12)
    for x in range(8,248,8):
        d.line((x,horizon,x+3,horizon),2)
    logo(im,compact)

def caption(im,text,y,col=6):
    if y%8==0 and len(text)<=30:
        for i,c in enumerate(text):
            lettering(im,c,(32-len(text))//2*8+i*8+1,y,col)
    else:
        lettering(im,text,128-len(text)*3,y,col)

def label(im,text,y,color,width,height=12):
    mask=face(text,width,height)
    x=128-width//2
    im.paste(0,(x+1,y+1,x+1+width,y+1+height),mask)
    im.paste(color,(x,y,x+width,y+height),mask)
    if 'Ó' in text or 'Ú' in text:
        dx=round(width*(.554 if text=='HISTÓRIA' else .385)) if 'Ó' in text else round(width*.29)
        ImageDraw.Draw(im).polygon([(x+dx+1,y-1),(x+dx+3,y-3),(x+dx+7,y-3),(x+dx+4,y-1)],color)

def page(which):
    im=Image.new('L',(256,192))
    speed(im,which!=0)
    d=ImageDraw.Draw(im)
    if not which:
        label(im,'PRESS BUTTON ONE OR TWO',114,6,218,11)
        d.line((24,131,231,131),12)
        d.line((95,131,160,131),4)
        caption(im,'BETA EXPERIMENTAL V003 2026',136,10)
        caption(im,'AUTOR  MISAEL OLIVEIRA',152)
        caption(im,'ENGINE  RETRODEV STUDIO',160,5)
        caption(im,'FAN GAME - NÃO COMPRE OU VENDA',176,6)
    else:
        rows=[('ARCADE',90),('HISTÓRIA',106),('VERSUS',91),('TRAINING',104),('OPTIONS',98)]
        if which==2:rows=[('MÚSICA',89),('VITÓRIAS',106),('RETORNO',100)]
        for i,(text,w) in enumerate(rows):
            y=64+i*(24 if which==1 else 40)
            for a,b,c in [(31,194,1),(34,188,12),(42,172,2)]:
                d.polygon([(a+8,y+1),(a+b+8,y+1),(a+b,y+15),(a,y+15)],c)
            for x in (18,24,220,226):
                d.polygon([(x+8,y+2),(x+11,y+2),(x+4,y+14),(x+1,y+14)],3)
            label(im,text,y+3,6,w)
        caption(im,'1 CONFIRMA     2 VOLTA',181,5)
    return im
