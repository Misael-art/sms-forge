/* Unit checks for the same input, motion and PNT paths as the Palma ROM. */
#include <assert.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>
#include "../inc/alis_magic.h"
#include "../inc/duel_combat.h"
#include "../src/fighter_alis.inc"

MofDuel duel;
MofMagic mof_magic;
MofChapter chapter;
MofChapterPnt mof_chapter_pnt;
static unsigned short screen[32],labels[32];
static uint8_t tiles[8][32];

static void SMS_loadTiles(const void *source,unsigned index,unsigned n)
{
    if(index==361 || index==363 || index==371) {
        assert(n==(index==363 ? 96 : 32));
        return;
    }
    assert(n==32 && ((index>=265 && index<=266) || (index>=498 && index<=503)));
    memcpy(tiles[index>=498 ? index-496 : index-265],source,n);
}

void chapter_cell(uint8_t x,uint8_t y,uint16_t value)
{
    assert(x<32 && (y==2 || y==17 || y==3) && mof_chapter_pnt.count<2*MAGIC_TILES+15);
    ++mof_chapter_pnt.count;
    if(y==3) labels[x]=value;
    else screen[x]=value;
}

#include "../src/alis_score.inc"
#include "../src/alis_rush.inc"
#include "../src/palma_dust.inc"

static void reset(uint8_t face)
{
    memset(&duel,0,sizeof duel);
    memset(&mof_combat,0,sizeof mof_combat);
    duel.left_wall=24;
    duel.right_wall=231;
    duel.minimum_gap=24;
    duel.fighters[0].def=&mof_fighter_alis;
    duel.fighters[0].fighter=MOF_DUEL_ALIS;
    duel.fighters[0].x=120;
    duel.fighters[1].def=&mof_fighter_alis;
    duel.tested_hurt_facing[1]=duel.fighters[1].face_right=!face;
    duel.tested_hurt_facing[0]=face;
    duel.fighters[1].x=face ? 205 : 35;
    duel.body[0].motion.previous_face=duel.fighters[0].face_right=face;
}

static void dash(uint8_t face)
{
    int dir=face ? 1 : -1;
    uint8_t f=face ? MOF_DUEL_RIGHT : MOF_DUEL_LEFT;
    reset(face);
    for(int i=0;i<15;++i) assert(alis_rush(0,f)==f);
    assert(duel.fighters[0].x==120);
    alis_rush(0,0);
    alis_rush(0,f);
    for(int i=0;i<9;++i) alis_rush(0,0);
    int travel=0;
    chapter.phase=MOF_PLAY;
    palma_dust_init();
    for(int i=0;i<18;++i) {
        alis_rush(0,i ? 0 : f);
        if(i<12) travel+=i<6 ? 4 : (i<10 ? 3 : 2);
        assert(duel.fighters[0].x==120+travel*dir);
        mof_chapter_pnt.count=0;
        palma_dust_step(0);
        assert(mof_chapter_pnt.count<=6);
        if(i==4) assert((screen[mof_combat.print_x[0]+1]&511)==364);
    }
    assert(travel==40 && !mof_combat.rush[0] && !mof_combat.trail[0]);
    palma_dust_step(0);
    assert(!mof_combat.print_x[0]);
    for(int i=0;i<32;i++) assert(!screen[i] || screen[i]==263);
    mof_chapter_pnt.count=0;
    reset(face);
    alis_rush(0,12^f);alis_rush(0,0);
    for(int i=0;i<8;i++) {
        alis_rush(0,i ? 0 : 12^f);
        assert(!mof_combat.trail[0] && mof_combat.evade[0]);
    }
    assert(!mof_combat.rush[0] && duel.fighters[0].x==120-30*dir);
    reset(face);
    int wall=face ? duel.left_wall : duel.right_wall;
    duel.fighters[0].x=wall+2*dir;
    alis_rush(0,12^f);alis_rush(0,0);alis_rush(0,12^f);
    assert(duel.fighters[0].x==wall && !mof_combat.rush[0]);
    reset(face);
    duel.fighters[1].x=120+dir*26;
    alis_rush(0,f);alis_rush(0,0);alis_rush(0,f);
    assert(duel.fighters[0].x==120+dir*2 && !mof_combat.rush[0]);
    reset(face);
    alis_rush(0,f);alis_rush(0,0);
    mof_magic.locked[0]=1;
    alis_rush(0,f);
    mof_magic.locked[0]=0;
    assert(duel.fighters[0].x==120 && !mof_combat.rush[0]);
    alis_rush(0,0);
    alis_rush(0,f);alis_rush(0,0);
    duel.fighters[0].face_right=!face;
    alis_rush(0,12^f);
    assert(!mof_combat.rush[0]);
}

static void push(uint8_t face,uint8_t p)
{
    reset(face);
    int step=face!=p ? 1 : -1;
    int key=step>0 ? 8 : 4;
    int a=p ? 0 : key,b=p ? key : 0;
    duel.fighters[1].x=120+(face ? 24 : -24);
    for(int i=0;i<12;++i) {
        assert(mof_combat_ground_step(a,b));
        assert(mof_combat.pressure==p+1);
        assert(duel.fighters[0].x==120+step*((i+1)/3));
        assert(duel.fighters[1].x-duel.fighters[0].x==(face ? 24 : -24));
    }
    assert(mof_combat_ground_step(0,0) && !mof_combat.pressure);
    assert(mof_combat_ground_step(face ? 8 : 4,face ? 4 : 8));
    assert(!mof_combat.pressure && duel.fighters[0].x==120+step*4);
    int wall=step>0 ? duel.right_wall : duel.left_wall;
    duel.fighters[p^1].x=wall;
    duel.fighters[p].x=wall-step*24;
    for(int i=0;i<6;i++) assert(mof_combat_ground_step(a,b));
    assert(!mof_combat.pressure && duel.fighters[p^1].x==wall);
}

static void jump(int kind)
{
    int peak=0,steps=0;
    reset(1);
    if(kind==2) mof_combat.jump_charge[0]=7;
    duel.body[0].jump_pending=MOF_DUEL_UP;
    do {
        mof_combat_body(&duel,0,kind==0 ? 0 : MOF_DUEL_UP);
        ++steps;
        if(peak < -duel.body[0].y_offset) peak=-duel.body[0].y_offset;
        assert(steps<40);
    } while(duel.body[0].motion.mode==MOF_MOTION_AIR);
    printf("jump %d: %d px, %d steps\n",kind,peak,steps);
    assert(!duel.body[0].y_offset);
    if(kind==0) assert(peak>=25 && peak<=30);
    if(kind==1) assert(peak>=60 && peak<=68 && steps>=28 && steps<=32);
    if(kind==2) assert(peak>68 && peak<=80);
}

int main(void)
{
    assert(offsetof(MofCombat,rush)==24 && offsetof(MofCombat,evade)==28);
    assert(offsetof(MofCombat,trail)==30 && offsetof(MofCombat,pressure)==36);
    dash(0);dash(1);
    push(0,0);push(0,1);push(1,0);push(1,1);
    jump(0);jump(1);jump(2);
    alis_score_init();
    reset(1);
    duel.fighters[0].x=96;
    duel.fighters[1].x=120;
    chapter.combo[0]=1;
    alis_score();
    assert(!mof_chapter_pnt.count && !shown[0]);
    chapter.combo[0]=2;
    chapter.meter[0]=8;
    mof_chapter_pnt.count=2*MAGIC_TILES+15;
    alis_score();
    assert(!shown[0] && !super_phase[0]);
    mof_chapter_pnt.count=0;
    alis_score();
    assert(labels[3]==422 && labels[4]==265 && labels[5]==266 && screen[6]==498);
    chapter.combo[1]=13;
    alis_score();
    assert(labels[26]==421 && labels[27]==423 && labels[29]==266);
    duel.fighters[0].x=136;
    duel.fighters[1].x=112;
    duel.fighters[0].face_right=0;
    duel.fighters[1].face_right=1;
    alis_score();
    assert(labels[26]==421 && labels[27]==423 && labels[3]==422);
    chapter.subsecond=15;
    chapter.combo[0]=chapter.combo[1]=0;
    for(int i=0;i<36;++i) { mof_chapter_pnt.count=0; alis_score(); }
    assert(labels[3]==422 && screen[6]==501);
    chapter.meter[0]=0;
    alis_score();
    assert(screen[6]==430 && labels[27]==368 && labels[3]==368);
    puts("Alis control OK");
    return 0;
}
