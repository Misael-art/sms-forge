"""Register drawn R8 details with the v4 palette. Coordinates are relative to the foot pivot."""
# Eye or temporal landmark, including head turns where the eye is occluded.
HEAD = (
    (4,99),(4,99),(5,101),(5,97),(4,99),(4,99),(3,101),(3,97),(4,99),
    (4,111),(2,119),(2,119),(2,102),(4,96),(3,100),(4,102),(1,100),(3,102),
    (3,99),(6,99),(5,99),(10,102),(14,102),(6,101),(-3,99),(-3,100),(-5,99),(-1,99),(3,101),(-2,99),
    (2,119),(1,119),(2,119),(2,119),(-1,118),(2,119),(3,118),(-3,117),(3,118),(2,119),(-5,119),(2,119),
    (0,94),(3,98),(-1,95),(-3,103),(5,98),(8,96),(1,99),(2,100),(1,100),(1,101),(0,105),(0,98),
    (-4,106),(1,104),(-7,99),(4,100),(-2,101),(1,104),(2,106),(0,100),
    (0,100),(5,111),(6,116),(2,100),(5,113),(4,107),(-11,113),(-26,138),(6,111),(-1,99),(3,103),
    (3,105),(-8,102),(-12,106),(-23,131),
    (3,100),(3,100),(2,100),(2,100),(6,103),(-3,100),(4,104),(3,105),(0,104),
    (3,101),(3,103),(1,100),(1,101),
    (4,109),(4,107),(4,104),(2,102),(9,104),(1,98),(-8,95),(6,101))
GRIP = {21:(-9,117),22:(26,108),23:(7,111),24:(-14,114),25:(-14,114),
        26:(-14,114),27:(-17,115),28:(-17,115),29:(-17,115),
        54:(-14,114),55:(-16,114),56:(-20,117),57:(-16,120),
        58:(-14,118),59:(-14,119),60:(-19,120),61:(-12,118),
        77:(-9,119),78:(-9,119),79:(-8,118),80:(-11,119),82:(-12,119),
        83:(-17,111),84:(17,111),85:(-11,118),
        86:(-11,114),87:(-10,115),88:(-10,113),89:(-10,114)}
NEAR = ((1,0),(-1,0),(0,1),(0,-1))


def finish(art,pose,idle):
    out=art.copy()
    u,v=HEAD[pose]
    profile=pose not in (62,63,64,67,68,69,74,75,76,81,96)
    grip=GRIP.get(pose)
    if pose<=8 or 18<=pose<=20:
        grip=u-3,v+16
    if pose in (9,10,11) or 30<=pose<=41:
        grip=u-4,v+11
    for (x,y),ink in art.items():
        dx,dy=x-u,y-v
        ns=[art.get((x+i,y+j)) for i,j in NEAR]
        # Keep the broken outside contour of the flying locks. Inside the
        # hair use the crown, lit band and under-lock inks of the idle cel.
        if -20<=dx<=4 and -9<=dy<=(2 if dx>=-4 else 5):
            hair=sum(n in (1,6) for n in ns)
            if hair>=3 and ink in (0,21,22,37,42) and None not in ns:
                out[x,y]=6 if ns.count(6)>1 else 1
            if ink==6 and hair>=2:
                if -6<=dy<=-5 and -3<=dx<=0 and art.get((x,y-1))==6:
                    out[x,y]=11
                elif dy>=0 and dx<-4 and ns.count(1)>=2:
                    out[x,y]=1
        if profile and -1<=dx<=1 and 1<=dy<=2 and ink in (6,11,21,22,42):
            if 27 in ns and None not in ns:
                out[x,y]=27
        # White leather and steel shadow confined to the drawn fist.
        if grip and abs(x-grip[0])<=2 and abs(y-grip[1])<=1:
            if ink in (27,22,21,42) and None not in ns:
                out[x,y]=63 if y<=grip[1] else 42
        if -7<=dx<=1 and 6<=dy<=12 and ink in (21,22,6,42) and ns.count(37)>=2:
            out[x,y]=37
    if profile:
        eye=[(i,j) for i in (0,1) for j in (-1,0)]
        if all((u+i,v+j) in art for i,j in eye) and 27 in (
                art.get((u+i,v+j)) for i in (-1,0,1,2) for j in (0,1,2)):
            for i,j in eye:
                out[u+i,v+j]=idle[4+i,99+j]
            if art.get((u-1,v)) in (27,42,21):
                out[u-1,v]=63
    assert out.keys()==art.keys()
    return out
