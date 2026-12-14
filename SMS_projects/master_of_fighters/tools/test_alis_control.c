/* Unit checks for the same input, motion and PNT paths as the Palma ROM. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "../inc/alis_magic.h"
#include "../inc/duel_combat.h"
#include "../src/fighter_alis.inc"

MofDuel duel;
MofMagic mof_magic;
MofChapter chapter;
MofChapterPnt mof_chapter_pnt;
static unsigned short screen[32];
static uint8_t tiles[8][32];

static void SMS_loadTiles(const void *source,unsigned index,unsigned n)
{
    assert(n==32 && ((index>=265 && index<=266) || (index>=498 && index<=503)));
    memcpy(tiles[index>=498 ? index-496 : index-265],source,n);
}

void chapter_cell(uint8_t x,uint8_t y,uint16_t value)
{
    assert(x<32 && y==2 && mof_chapter_pnt.count<2*MAGIC_TILES+15);
    ++mof_chapter_pnt.count;
    screen[x]=value;
}

#include "../src/alis_score.inc"
#include "../src/alis_rush.inc"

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
    for(int i=0;i<8;++i) {
        alis_rush(0,i ? 0 : f);
        assert(duel.fighters[0].x==120+(i+1)*3*dir);
    }
    assert(mof_combat.brake[0] && !mof_combat.rush[0]);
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
    dash(0);dash(1);
    jump(0);jump(1);jump(2);
    alis_score_init();
    chapter.combo[0]=1;
    alis_score();
    assert(!mof_chapter_pnt.count);
    chapter.combo[0]=2;
    chapter.meter[0]=8;
    mof_chapter_pnt.count=2*MAGIC_TILES+15;
    alis_score();
    assert(!shown[0] && !super_phase[0]);
    mof_chapter_pnt.count=0;
    alis_score();
    assert(screen[10]==422 && screen[11]==265 && screen[12]==266 && screen[6]==498);
    chapter.subsecond=15;
    chapter.combo[0]=0;
    for(int i=0;i<24;++i) alis_score();
    assert(screen[10]==422 && screen[6]==501);
    chapter.meter[0]=0;
    alis_score();
    assert(screen[6]==430 && screen[10]==430 && screen[11]==430);
    puts("Alis control OK");
    return 0;
}
