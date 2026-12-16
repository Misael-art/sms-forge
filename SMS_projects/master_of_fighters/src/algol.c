#ifdef MOF_ALGOL_OFFICIAL
#pragma codeseg SMSBANK_ALGOL
#pragma constseg SMSBANK_ALGOL
#include "SMSlib.h"
#include "../inc/alis_magic.h"
#include "../inc/roster_encounter.h"
#include "algol.h"
#include "palma.h"

/* Bank 41 stays in slot 2. Slot 1 returns to SDK code before every call
   outside this unit, including the frame interrupt. Cine IDs start at 2. */
#define PAGE(id) ((id)+(MOF_ALGOL_DATA-2u))
extern volatile uint8_t vblank_epoch, mof_runtime_phase;
extern volatile uint8_t mof_min_vline, mof_vline, mof_vblank_end_high;
extern volatile uint16_t mof_presented_frame, mof_vblank_overrun;
static volatile uint8_t ag_bank, ag_variant;
static const uint8_t * volatile ag_source;
static const uint8_t * volatile ag_label;
__sfr __at(0x7f) ag_psg;
#include "../tools/algol/vdp.inc"

void mof_algol_play(uint8_t target)
{
    uint16_t frame;
    uint8_t i,epoch,last,phase=mof_runtime_phase;
    if (target>=MOF_ENCOUNTER_COUNT) return;
    ag_label=0;
    ag_variant=0;
    ag_bank=PAGE(3);
    for (i=0;i<28;++i) {
        ag_source=(const uint8_t *)(0x4000u+i*532u);
        __asm di __endasm;
        ag_copy();
        ROM_bank_to_be_mapped_on_slot1=1;
        __asm ei __endasm;
    }
    i=0;
    last=vblank_epoch;
    for (frame=0;frame<ALGOL_LENGTH;++frame) {
        uint16_t t=frame;
        uint8_t bank=PAGE(ALGOL_FX),delta,slot;
        const uint8_t *fx;
        if (i<8 && frame==algol_start[i+1]) ++i;
        if (frame<ALGOL_HIT) {
            while (t>=88) { t-=88; ++bank; }
            fx=(const uint8_t *)(0x4000u+186u*t);
        } else {
            bank=PAGE(reactions[target]);
            t-=ALGOL_HIT;
            if (t>=55) { ++bank; t-=55; }
            fx=(const uint8_t *)(0x4000u+262u*t);
        }
        __asm di __endasm;
        ROM_bank_to_be_mapped_on_slot1=bank;
        delta=fx[0]; slot=fx[1];
        ROM_bank_to_be_mapped_on_slot1=1;
        __asm ei __endasm;
        ag_bank=delta ? PAGE(delta) : 0;
        ag_source=(const uint8_t *)(0x4000u+532u*slot);
        SMS_waitForVBlank();
        epoch=vblank_epoch;
        __asm di __endasm;
        ROM_bank_to_be_mapped_on_slot1=bank;
        ag_show(fx+2);
        ROM_bank_to_be_mapped_on_slot1=1;
        __asm ei __endasm;
        if (!frame) SMS_displayOn();
        mof_vline=SMS_getVCount();
        if (mof_vline<mof_min_vline) mof_min_vline=mof_vline;
        if (mof_vline>mof_vblank_end_high) mof_vblank_end_high=mof_vline;
        if (mof_vline<192 || epoch!=vblank_epoch ||
            (frame && (uint8_t)(epoch-last)!=1)) ++mof_vblank_overrun;
        last=epoch;
        mof_magic.scene=i+1;
        mof_runtime_phase=17;
        ++mof_presented_frame;
    }
    SMS_waitForVBlank();
    SMS_displayOff();
    ag_psg=0x9f; ag_psg=0xbf; ag_psg=0xdf; ag_psg=0xff;
    mof_runtime_phase=phase;
}
#endif
