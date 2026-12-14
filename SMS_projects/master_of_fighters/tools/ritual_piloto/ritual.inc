/* NTSC candidate only. No control or audio state is borrowed from gameplay. */
#include <stdint.h>
#include "PSGlib.h"
#include "ritual_visual.h"
SMS_EMBED_SEGA_ROM_HEADER(0,0);

volatile uint8_t __at(0xc7dc) rt_last_line;
volatile uint8_t __at(0xc7dd) rt_voice_fields;
volatile uint8_t __at(0xc7de) rt_voice_late;
volatile uint8_t __at(0xc7df) rt_missed;
volatile uint8_t __at(0xc7e0) rt_magic[4];
volatile uint8_t __at(0xc7e4) rt_schema;
volatile uint8_t __at(0xc7ea) rt_line;
volatile uint16_t __at(0xc7eb) rt_overrun;
volatile uint8_t __at(0xc7ed) rt_phase;
volatile uint16_t __at(0xc7f0) rt_presented;
volatile uint16_t __at(0xc7f2) rt_tick;
volatile uint8_t __at(0xc7f4) rt_repeat;
volatile uint8_t __at(0xc7f5) rt_skip;
volatile uint8_t __at(0xc7f6) rt_status;
static volatile uint8_t rt_irq;
static void ritual_irq(void) { ++rt_irq; }
__sfr __at(0x7f) ritual_sound;

/* 158 pairs of latched attenuation writes per field. 312 T per pair
   except the final branch. The lookup pages occupy BE00 and BF00.
   No DI. The next frame must still poll input and commit the pending map. */
static void ritual_pcm(const uint8_t *p) __z88dk_fastcall __naked {
    p;
    __asm
        ld b,#158
        ld d,#0xbe
91001$:
        ld e,(hl)
        inc hl
        ld a,(de)
        out (#0x7f),a
        inc d
        ld a,(de)
        out (#0x7f),a
        dec d
        ld c,#15
91002$:
        dec c
        jr nz,91002$
        djnz 91001$
        ret
    __endasm;
}

static void ritual_run(void) {
    uint16_t frame;
    const uint8_t *sample=(const uint8_t *)0x8000;
    uint8_t epoch, prev, line;
    SMS_displayOff();
    ritual_init();
    SMS_mapROMBank(2);
    PSGPlayNoRepeat((void *)0x8000);
    rt_tick=0;
    rt_last_line=rt_voice_fields=rt_voice_late=rt_missed=0;
    rt_overrun=0;
    rt_status=1;
    prev=(uint8_t)SMS_getKeysStatus();
    SMS_setFrameInterruptHandler(ritual_irq);
    for (frame=0;frame<RITUAL_TOTAL;frame++) {
        uint8_t keys;
        SMS_waitForVBlank();
        epoch=rt_irq;
        keys=(uint8_t)SMS_getKeysStatus();
        if ((keys & ~prev) & (PORT_A_KEY_1|PORT_A_KEY_2)) {
            ++rt_skip;
            break;
        }
        prev=keys;
        ritual_frame(frame);
        SMS_mapROMBank(2);
        PSGFrame();
        if (!frame) SMS_displayOn();
        line=SMS_getVCount();
        rt_line=line;
        if(line>rt_last_line) rt_last_line=line;
        if(line<192 || epoch!=rt_irq) ++rt_overrun;
        /* Publish at the same point after VDP, input and PSG on every
           field. The DAC completion and deadline probes are independent. */
        rt_tick=frame+1;
        ++rt_presented;
        if(frame>=RITUAL_VOICE_START && frame<RITUAL_VOICE_START+90) {
            SMS_mapROMBank(3);
            if (frame==RITUAL_VOICE_START) {
                ritual_sound=0x81; ritual_sound=0x00;
                ritual_sound=0xa1; ritual_sound=0x00;
            }
            line=SMS_getVCount();
            if (line>=192 && line<224) {
                while (SMS_getVCount()<224) {}
                ritual_pcm(sample);
                ++rt_voice_fields;
            } else ++rt_voice_late;
            sample+=158;
        }
        if (epoch!=rt_irq) ++rt_missed;
    }
    SMS_setFrameInterruptHandler(0);
    PSGStop();
    SMS_displayOff();
    ritual_sound=0x9f; ritual_sound=0xbf; ritual_sound=0xdf; ritual_sound=0xff;
    rt_status=2;
}
void main(void) {
    rt_magic[0]='S'; rt_magic[1]='M'; rt_magic[2]='R'; rt_magic[3]='T';
    rt_schema=1;
    rt_phase=3;
    rt_presented=0;
    rt_repeat=rt_skip=0;
    for (;;) {
        uint8_t hold=22;
        ritual_run();
        do {
            SMS_waitForVBlank();
            if (SMS_getKeysPressed() & PORT_A_KEY_1) break;
        } while (--hold);
        ++rt_repeat;
    }
}
