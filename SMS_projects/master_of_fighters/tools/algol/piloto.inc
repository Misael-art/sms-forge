/* Candidate entrance after a confirmed hit. The arena owns damage and landing. */
#include <stdint.h>
#include "../../inc/duel_rules.h"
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
static volatile uint8_t ag_irq;
static void ag_vsync(void) { ++ag_irq; }
static volatile uint8_t ag_bank;
static const uint8_t * volatile ag_source;
__sfr __at(0x7f) ag_psg;

/* This is one actor's bank pair, not a table of matchups. The first cel
   lives in the opposite PNT from the last attack. No fallback by index. */
typedef struct { uint8_t id, first, poses; } MofImpact;
#define ALGOL_HADES_STUDY 0xfeu
static const MofImpact reactions[]={
    {MOF_DUEL_ALIS,20,4}, {ALGOL_HADES_STUDY,ALGOL_HADES_BANK,4}
};
static const MofImpact *impact_for(uint8_t target) {
    uint8_t i;
    for(i=0;i<sizeof(reactions)/sizeof(reactions[0]);++i)
        if(reactions[i].id==target) return reactions+i;
    return 0;
}

/* Pre-compute the next VBlank during active display. Each packet holds
   three bounded contiguous segments. Only write to the hidden page. */
static void prepare_cel(uint8_t bank,uint8_t odd,uint8_t step) {
    ag_bank=bank;
    ag_source=(const uint8_t *)(0x8000u+(odd?6620u:0u)+step*662u);
}
static void ag_copy(void) __naked {
    __asm
        ld a,(_ag_bank)
        or a
        ret z
        ld (#0xffff),a
        ld hl,(_ag_source)
        ld c,#0xbf
        outi
        outi
        dec c
        .rept 328
        outi
        .endm
        inc c
        outi
        outi
        dec c
        .rept 240
        outi
        .endm
        inc c
        outi
        outi
        dec c
        .rept 88
        outi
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
        ld a,#0x82
        out (#0xbf),a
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
        .rept 16
        outi
        .endm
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
        ld c,#0x7f
        .rept 11
        outi
        .endm
        jp _ag_copy
    __endasm;
}
static void ag_play(uint8_t target) {
    const MofImpact *actor=impact_for(target);
    uint16_t frame;
    uint8_t i=0,epoch,keys,last;
    if(!actor) return;
    ag_target=target;
    SMS_displayOff();
    SMS_VRAMmemset(0x3000,0,0xe00);
    SMS_mapROMBank(2);
    SMS_VRAMmemcpy(0,(const void *)0x8000,1088);
    SMS_VRAMmemcpy(0x3600,(const void *)0x8440,512);
    SMS_loadSpritePalette(algol_sprite_inks);
    for(i=0;i<10;i++){prepare_cel(3,0,i);ag_copy();}
    i=0;
    ag_max=ag_over=ag_miss=ag_tick=0;
    ag_status=1;
    last=ag_irq;
    for(frame=0;frame<ALGOL_LENGTH;++frame){
        uint8_t fx=ALGOL_FX,j;
        uint16_t tick=frame;
        const uint8_t *effect;
        /* Latch once before the first hidden-page write for this hit. */
        if(frame==ALGOL_HIT-10){
            actor=impact_for(ag_request);
            if(!actor) return;
            ag_target=ag_request;
        }
        if(i+1u<34u+actor->poses && frame==algol_start[i+1]) ++i;
        j=i+1;
        ag_bank=0;
        if(j<34u+actor->poses && algol_start[j]-frame<=10u) {
            uint8_t dest=(j<34u)?(3+(j>>1)):(actor->first+((j-34u)>>1));
            prepare_cel(dest,j&1,10u-(algol_start[j]-frame));
        }
        if(ag_alt && frame>=ALGOL_HIT){fx=ALGOL_ALT;tick-=ALGOL_HIT;}
        while(tick>=150){tick-=150;++fx;}
        SMS_mapROMBank(fx);
        effect=(const uint8_t *)(0x8000u+105u*tick);
        SMS_waitForVBlank();
        epoch=ag_irq;
        ag_show(effect);
        if(!frame) SMS_displayOn();
        ag_line=SMS_getVCount();
        if(ag_line>ag_max)ag_max=ag_line;
        if(ag_line<192 || epoch!=ag_irq) ++ag_over;
        if(frame && (uint8_t)(epoch-last)!=1) ++ag_miss;
        last=epoch;
        ag_tick=frame+1;
        ag_cel=i;
        ++ag_count;
        keys=(uint8_t)SMS_getKeysPressed();
        if(keys&PORT_A_KEY_LEFT) ag_request=MOF_DUEL_ALIS;
        if(keys&PORT_A_KEY_RIGHT) ag_request=ALGOL_HADES_STUDY;
        if(keys&PORT_A_KEY_2)ag_alt=1;
        if(keys&PORT_A_KEY_1)ag_alt=0;
    }
    ag_status=2;
    ag_psg=0x9f;ag_psg=0xbf;ag_psg=0xdf;ag_psg=0xff;
}
void main(void){
    uint8_t k;
    ag_magic[0]='S';ag_magic[1]='M';ag_magic[2]='R';ag_magic[3]='T';
    ag_schema=1;ag_phase=3;ag_count=ag_alt=ag_loop=0;
    SMS_setSpriteMode(SPRITEMODE_NORMAL);
    SMS_useFirstHalfTilesforSprites(1);
    SMS_VDPturnOnFeature(VDPFEATURE_LEFTCOLBLANK);
    SMS_setBGScrollY(0);
    SMS_setFrameInterruptHandler(ag_vsync);
    ag_request=ALGOL_HADES_STUDY;
    for(;;){
        ag_play(ag_request);
        for(k=0;k<28;k++){
            SMS_waitForVBlank();
            if(SMS_getKeysPressed()&PORT_A_KEY_1){ag_alt=0;break;}
            if(SMS_getKeysPressed()&PORT_A_KEY_2){ag_alt=1;break;}
        }
        ++ag_loop;
    }
}
