"""A pena de Myau. Partitura por campo do SN76489 NTSC."""
from math import log10, sin

# Nota, duração e altura em semitons da guia original, com nova métrica.
LEAD = [(0,9,74),(10,14,81),(25,4,77),(30,9,76),(40,14,74),(55,4,72),(60,9,74),
        (70,9,76),(80,6,79),(87,3,81),(90,9,82),(100,9,81),(110,4,77),(115,12,74),
        (130,9,74),(140,9,81),(150,4,84),(155,4,82),(160,9,81),(170,14,77),(185,9,76),
        (200,9,76),(210,4,77),(215,4,79),(220,9,81),(230,5,85),(242,17,86),
        (260,9,81),(270,5,78),(275,5,79),(280,17,81)]
HARMONY = [(0,50,[62,69,74,77]),(40,46,[58,65,70,74]),(70,48,[60,67,72,76]),
           (100,50,[62,69,74,77]),(130,46,[58,65,70,74]),(150,48,[60,67,72,76]),
           (200,45,[57,64,69,73]),(220,49,[61,69,76,81]),(240,50,[62,69,74,78]),
           (260,54,[66,69,74,78]),(280,50,[62,69,74,78])]
# A batida encontra a pose publicada, inclusive no último corte.
CUES=[(0,0),(40,70),(70,110),(100,130),(113,150),(130,170),(170,230),
      (200,270),(235,345),(240,350),(286,408),(300,420)]

def track(n):
    def tick(t):
        for (a,b),(x,y) in zip(CUES,CUES[1:]):
            if a<=t<x:return b+round((t-a)*(y-b)/(x-a))
        return n
    tones=[[(69,15)]*3 for _ in range(n)]
    noise=[(4,15)]*n
    def note(ch,t,length,pitch,level,drop=6,slide=0):
        for j in range(min(length,n-t)):
            u=j/length
            tones[t+j][ch]=(pitch+slide*u+(.24*sin(j*.89) if j>7 else 0),
                            min(15,level+int(u*drop)+(j>0)))
    def air(t,length,vol,rate=5,rise=False):
        for j in range(min(length,n-t)):
            noise[t+j]=(rate,min(15,vol+int(12*((length-j-1 if rise else j)/length))))
    for t,length,pitch in LEAD:
        note(0,tick(t),tick(t+length)-tick(t),pitch,2 if 170<=t<200 else 1,8 if length>14 else 4)
    for (t,key,arp),end in zip(HARMONY,[40,70,100,130,150,170,220,240,260,280,300]):
        for i,j in enumerate(range(tick(t),tick(end),4)):
            note(1,j,min(4,tick(end)-j),arp[i%4],7,4)
        for i,j in enumerate(range(tick(t),tick(end),14)):
            note(2,j,min(13,tick(end)-j),key+[0,7,12,7][i%4],2,5)
    for t in range(0,235,5):
        if 165<=t<200:continue
        air(tick(t),5 if t%20 else 8,7 if t%10 else 4,4 if t%10 else 6)
        if t%20==0:note(2,tick(t),4,63,1,6,-21)
    for t,pitch in ((0,81),(100,93),(114,86),(170,86),(177,93),(185,89),(280,86)):
        note(1,tick(t),11,pitch,4,11)
    for t in [58,98,159,181,197,215,259,330]:
        air(t,10,5,5,True)
    note(1,70,15,94,1,8,-44)
    air(70,15,2)
    for t in (110,115,119,124):
        air(t,5,2,6)
        note(1,t,5,74,3,9,-26)
    air(150,3,2,4)
    air(170,14,2,6)
    air(336,9,2,4,True)
    for t in range(345,350):
        tones[t]=[(69,15)]*3
        noise[t]=(4,15)
    air(350,31,0,6)
    note(2,350,9,72,0,3,-29)
    note(1,350,7,98,1,6,-33)
    air(378,14,6)
    note(2,408,12,55,2,7,-12)
    air(408,10,4,6)
    result=[]
    for i,row in enumerate(tones):
        b=bytearray()
        fade=max(0,i-(n-16))
        for k,(m,v) in enumerate(row):
            value=max(1,min(1023,round(3579545/(32*440*2**((m-69)/12)))))
            b.extend([128+32*k+(value&15),value>>4,144+32*k+min(15,v+fade)])
        mode,v=noise[i]
        # Não reiniciar o LFSR se apenas a atenuação mudou.
        b.extend([224+mode if not i or noise[i-1][0]!=mode else 240+min(15,v+fade),
                  240+min(15,v+fade)])
        result.append(bytes(b))
    return result
