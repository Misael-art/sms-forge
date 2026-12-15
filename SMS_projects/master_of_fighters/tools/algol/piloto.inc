/* Candidate entrance after a confirmed hit. The arena owns damage and landing. */
#include <stdint.h>
#include "../../inc/roster_encounter.h"
#include "algol.h"
SMS_EMBED_SEGA_ROM_HEADER(0,0);
volatile unsigned char __at(0xc7dc) ag_max;
volatile unsigned char __at(0xc7df) ag_miss;
volatile unsigned char __at(0xc7e0) ag_magic[4];
volatile unsigned char __at(0xc7e4) ag_schema;
volatile unsigned char __at(0xc7ea) ag_line;
volatile unsigned int __at(0xc7eb) ag_over;
volatile unsigned char __at(0xc7ed) ag_phase;
volatile unsigned int __at(0xc7f0) ag_count;
volatile unsigned int __at(0xc7f2) ag_tick;
volatile unsigned char __at(0xc7f4) ag_loop;
volatile unsigned char __at(0xc7f5) ag_alt;
volatile unsigned char __at(0xc7f6) ag_status;
volatile unsigned char __at(0xc7f7) ag_cel;
volatile unsigned char __at(0xc7f8) ag_target;
volatile unsigned char __at(0xc7f9) ag_request;
static volatile uint8_t ag_irq,ag_bank,ag_variant;
static const uint8_t * volatile ag_source;
static const uint8_t * volatile ag_label;
static void ag_vsync(void) { ++ag_irq; }
__sfr __at(0x7f) ag_psg;

/* Fourteen addressed patterns. Entry k always owns tile 56+k.
   Pattern and name entry (including ink selection) change in one VBlank. */
static void ag_copy(void) __naked {
    __asm
        ld a,(_ag_bank)
        or a
        ret z
        ld (#0xffff),a
        ld hl,(_ag_source)
        ld c,#0xbf
        .rept 14
        outi
        outi
        dec c
        .rept 32
        outi
        .endm
        inc c
        outi
        outi
        dec c
        outi
        outi
        inc c
        .endm
        ret
    __endasm;
}

static void ag_show(const uint8_t *data) __naked __z88dk_fastcall {
    data;
    __asm
        ld a,(hl)
        inc hl
        out (#0xbf),a
        ld a,#0x88
        out (#0xbf),a
        xor a
        out (#0xbf),a
        ld a,#0xc0
        out (#0xbf),a
        ld c,#0xbe
        .rept 32
        outi
        .endm
        ld a,#0x40
        out (#0xbf),a
        ld a,#0x7d
        out (#0xbf),a
        ld de,(_ag_label)
        ld a,d
        or e
        jr z,00991$
        ex de,hl
        ld a,e
        add a,#64
        ld e,a
        jr nc,00992$
        inc d
00992$:
00991$:
        .rept 64
        outi
        .endm
        ld a,d
        or e
        jr z,00993$
        ex de,hl
00993$:
        ld c,#0x7f
        .rept 11
        outi
        .endm
        ld a,(_ag_variant)
        or a
        jr z,00994$
        ld de,#76
        add hl,de
00994$:
        ld c,#0xbe
        xor a
        out (#0xbf),a
        ld a,#0x7f
        out (#0xbf),a
        .rept 26
        outi
        .endm
        ld a,#0x80
        out (#0xbf),a
        ld a,#0x7f
        out (#0xbf),a
        .rept 50
        outi
        .endm
        jp _ag_copy
    __endasm;
}

/* Encounter IDs are taken from the side opposite the confirmed attacker.
   live_preview allows changing that slot in this standalone cartridge only. */
static void ag_play(uint8_t *players,uint8_t attacker,uint8_t live_preview){
    uint16_t frame;
    uint8_t i,epoch,last,keys,label=0;
    uint8_t other=attacker^1;
    if(attacker>1 || players[other]>=MOF_ENCOUNTER_COUNT)return;
    ag_request=ag_target=players[other];
    SMS_displayOff();
    SMS_VRAMmemset(0x3800,0,0x700);
    SMS_mapROMBank(2);
    SMS_VRAMmemcpy(0,(const void *)0x8000,56*32);
    ag_bank=3;
    for(i=0;i<28;i++){
        ag_source=(const uint8_t *)(0x8000u+i*532u);
        ag_copy();
    }
    i=0;
    ag_max=ag_over=ag_miss=ag_tick=0;
    ag_status=1;
    last=ag_irq;
    for(frame=0;frame<ALGOL_LENGTH;++frame){
        uint16_t t=frame;
        uint8_t bank=ALGOL_FX;
        const uint8_t *fx;
        if(i<8 && frame==algol_start[i+1])++i;
        if(frame<ALGOL_HIT){
            while(t>=88){t-=88;++bank;}
            fx=(const uint8_t *)(0x8000u+186u*t);
            ag_variant=0;
        }else{
            if(frame==ALGOL_HIT)ag_target=players[other];
            bank=reactions[ag_target];
            t-=ALGOL_HIT;
            if(t>=55){++bank;t-=55;}
            fx=(const uint8_t *)(0x8000u+262u*t);
            ag_variant=ag_alt;
        }
        SMS_mapROMBank(bank);
        ag_bank=fx[0];
        ag_source=(const uint8_t *)(0x8000u+532u*fx[1]);
        ag_label=0;
        if(label){
            ag_label=labels+64u*ag_request;
            --label;
        }
        SMS_waitForVBlank();
        epoch=ag_irq;
        ag_show(fx+2);
        if(!frame)SMS_displayOn();
        ag_line=SMS_getVCount();
        if(ag_line>ag_max)ag_max=ag_line;
        if(ag_line<192 || epoch!=ag_irq)++ag_over;
        if(frame && (uint8_t)(epoch-last)!=1)++ag_miss;
        last=epoch;
        ag_tick=frame+1;
        ag_cel=i;
        ++ag_count;
        if(live_preview){
            keys=(uint8_t)SMS_getKeysPressed();
            if(keys&PORT_A_KEY_2)ag_alt=1;
            if(keys&PORT_A_KEY_1)ag_alt=0;
            if(keys&(PORT_A_KEY_LEFT|PORT_A_KEY_RIGHT)){
                uint8_t next=players[other];
                if(keys&PORT_A_KEY_LEFT)next=next?next-1:MOF_ENCOUNTER_COUNT-1;
                else next=next+1==MOF_ENCOUNTER_COUNT?0:next+1;
                ag_request=players[other]=next;
                label=52;
            }
        }
    }
    ag_status=2;
    ag_psg=0x9f;ag_psg=0xbf;ag_psg=0xdf;ag_psg=0xff;
}
void main(void){
    uint8_t k;
    uint8_t players[2]={MOF_ENCOUNTER_ALIS,MOF_ENCOUNTER_HAYATO};
    ag_magic[0]='S';ag_magic[1]='M';ag_magic[2]='R';ag_magic[3]='T';
    ag_schema=1;ag_phase=3;ag_count=ag_alt=ag_loop=0;
    SMS_setSpriteMode(SPRITEMODE_NORMAL);
    SMS_useFirstHalfTilesforSprites(1);
    SMS_VDPturnOnFeature(VDPFEATURE_LEFTCOLBLANK);
    SMS_setBGScrollY(0);
    SMS_setFrameInterruptHandler(ag_vsync);
    for(;;){
        ag_play(players,0,1);
        for(k=0;k<26;k++)SMS_waitForVBlank();
        ++ag_loop;
    }
}
