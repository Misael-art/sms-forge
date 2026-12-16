/* Differential snapshots for the banked Alis step. Exercise the same
   controls on both the flight path and the unabridged solver. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "../../inc/duel_combat.h"
#include "../../inc/alis_magic.h"
MofMagic mof_magic;
#include "../../src/duel_roster.inc"

MofDuel duel;
static const MofDuelGeometry geometry[2]={
    {{-10,-52,10,-2},{{0,-45,24,-15},{0,-45,24,-15}}},
    {{-10,-52,10,-2},{{0,-45,24,-15},{0,-45,24,-15}}}
};
static unsigned used[9];

static void step(uint8_t a,uint8_t b)
{
    mof_duel_step_normal(&duel,a,b,255,255);
}

static void compare(uint8_t a,uint8_t b)
{
    MofDuel start=duel,expect;
    MofCombat initial=mof_combat,side;
    step(a,b);
    expect=duel;
    side=mof_combat;
    duel=start;
    mof_combat=initial;
    if (mof_combat_ground_step(a,b)) {
        assert(!memcmp(&expect,&duel,sizeof(duel)));
        assert(!memcmp(&side,&mof_combat,sizeof(side)));
        ++used[start.fighters[0].state];
    } else {
        assert(!memcmp(&start,&duel,sizeof(duel)));
        assert(!memcmp(&initial,&mof_combat,sizeof(initial)));
    }
    duel=start;
    mof_combat=initial;
}

int main(void)
{
    for (unsigned mode=0;mode<7;mode++) for (int facing=0;facing<2;facing++) {
        memset(&mof_combat,0,sizeof(mof_combat));
        assert(mof_duel_init_pair(&duel,geometry,6,MOF_DUEL_ALIS,MOF_DUEL_ALIS,
            facing?65:191,facing?191:65,16,239,24));
        assert(mof_duel_set_roster(&duel,mof_roster));
        for (int i=0;i<4;i++) step(0,0);
        MofDuelBody *b=&duel.body[0];
        b->motion.mode=MOF_MOTION_AIR;
        b->motion.vx=facing ? 24 : -24;
        b->motion.y=-32*16;
        b->motion.vy=-28;
        b->y_offset=-32;
        if (mode==6) {
            b->motion.y=-7; b->motion.vy=46; b->y_offset=0;
            duel.fighters[0].state=MOF_DUEL_FALL;
            mof_combat.fall[0]=MOF_COMBAT_HARD;
        } else if (mode<3) {
            duel.fighters[0].state=MOF_DUEL_FALL;
            mof_combat.fall[0]=mode;
        } else if (mode<5) {
            mof_duel_step_normal(&duel,0,0,8+mode-3,255);
        }
        for (unsigned t=0;t<70;t++) {
            for (unsigned k=0;k<64;k++) compare(k,(k*5u)&62u);
            step(0,0);
        }
    }
    printf("ready %u attack %u fall %u down %u rise %u\n",used[0],used[1],used[5],used[6],used[7]);
    assert(used[0] && used[1] && used[5] && used[6] && used[7]);
}
