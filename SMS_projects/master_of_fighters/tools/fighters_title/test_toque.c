/* Host fixtures for the Alis profile. The VDP replay covers the actual
   controller port and the pipelines that combine these readers. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "../../inc/duel_commands.h"
#include "../../inc/duel_combat.h"
#include "../../inc/alis_magic.h"
#include "../../src/duel_roster.inc"
#include "../../src/alis_press.inc"

MofDuel duel;
MofMagic mof_magic;
MofChapter chapter;

static void normals(void)
{
    const MofDuelCommandProfile profile={{MOF_ALIS_PRESS,MOF_ALIS_PRESS},0};
    for (int k=0;k<2;k++) for (int posture=0;posture<3;posture++)
        for (int ticks=1;ticks<=24;ticks++) {
            MofDuelCommands in;
            uint8_t button=k ? MOF_DUEL_TWO : MOF_DUEL_ONE;
            uint8_t base=posture==1 ? MOF_DUEL_DOWN : 0;
            mof_duel_commands_reset(&in,0);
            for (int i=1;i<=ticks+2;i++) {
                uint16_t got=mof_duel_commands_read(&in,&profile,base|(i<=ticks ? button : 0),posture,1);
                int issue=ticks<4 ? ticks+1 : 4;
                assert(got==(i==issue ? MOF_INPUT_NORMAL(posture,2*k+(ticks>=4)) : 0));
            }
            assert(!mof_duel_commands_read(&in,&profile,base|button,posture,1));
            assert(mof_duel_commands_read(&in,&profile,base,posture,1)==MOF_INPUT_NORMAL(posture,2*k));
        }
}

static void setup(int side)
{
    memset(&duel,0,sizeof(duel));
    memset(&mof_magic,0,sizeof(mof_magic));
    memset(&chapter,0,sizeof(chapter));
    for (int i=0;i<2;i++) {
        MofDuelFighter *f=&duel.fighters[i];
        f->fighter=MOF_DUEL_ALIS;
        f->def=mof_roster[MOF_DUEL_ALIS];
        f->life=100;
        f->face_right=side^i;
        chapter.meter[i]=6;
    }
}

static void shortcuts(int side)
{
    setup(side);
    MofDuelFighter *a=&duel.fighters[0];
    int f=side ? 8 : 4,b=f^12;
    assert(mof_duel_command(a,f|16,0,0,0)==1);
    assert(mof_duel_command(a,f|32,0,0,0)==3);
    assert(mof_duel_command(a,f|48,0,0,0)==MOF_DUEL_THROW);
    assert(mof_duel_command(a,f|16,0,1,0)==MOF_DUEL_SPECIAL);
    assert(mof_duel_command(a,f|16,0,1,1)==MOF_DUEL_SUPER);
    assert(mof_duel_command(a,b|16,0,1,0)==MOF_DUEL_RIPOSTE);
    assert(mof_duel_command(a,b|16,0,0,0)==MOF_DUEL_NO_NORMAL);
    assert(mof_duel_command(a,f|16,16,0,0)==MOF_DUEL_NO_NORMAL);
    assert(mof_duel_command(a,f|32,32,0,0)==MOF_DUEL_NO_NORMAL);
    assert(mof_duel_command(a,f|2|32,0,0,0)==MOF_DUEL_NO_NORMAL);
    assert(a->def->moves[3].first_active==7 && a->def->moves[3].pose_ends[0]==7);
    assert(a->def->moves[3].duration==24 && a->def->moves[3].pose_ends[2]==24);
}

static void cast(int p,int keys)
{
    mof_magic_input(&duel,p ? 0 : keys,p ? keys : 0);
}

static void specials(int side,int p)
{
    int f=side^p ? 8 : 4,b=f^12;
    setup(side);
    cast(p,2);cast(p,2|f);cast(p,f|16);
    assert(mof_magic.locked[p] && mof_magic.caster[p].move==SLASH);
    setup(side);
    cast(p,2);cast(p,2|b);cast(p,b|32);
    assert(mof_magic.locked[p] && mof_magic.caster[p].move==MYAU);
    for (int saber=0;saber<2;saber++) for (int ticks=1;ticks<=4;ticks++) {
        setup(side);
        int key=16|(saber ? f|2 : 2);
        cast(p,saber ? f : 2);
        cast(p,saber ? 2 : 0);
        for (int j=1;j<=ticks;j++) {
            cast(p,key);
            assert(mof_magic.locked[p] && !mof_magic.pad[p]);
            if (j<4) assert(!mof_magic.caster[p].move);
        }
        if (ticks<4) cast(p,0);
        assert(mof_magic.caster[p].move==(saber ? SABER : ticks==4 ? FIRE_HOLD : FIRE_TAP));
        if (saber) assert(!!mof_magic.caster[p].strain_window==(ticks==4));
    }
}

int main(void)
{
    normals();
    for (int face=0;face<2;face++) {
        shortcuts(face);
        for (int p=0;p<2;p++) specials(face,p);
    }
    for (int button=16;button<=32;button+=16) {
        assert(alis_between_samples(0,0,button|8)==(button|8));
        assert(alis_between_samples(button,0,button)==0);
        assert(alis_between_samples(0,button,48^button)==button);
        assert(alis_between_samples(0,0,48)==0);
    }
    puts("OK 144 holds and re-presses, both facings, P1/P2 spells, priority, missed taps");
}
