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

/* Um código por linha NTSC. Cada chamada de 91010$ aguarda a
   próxima linha, deixando a janela entre amostras para operações curtas.
   0..218, depois 213..255. A voz completa 51 campos e 184 linhas.
   O último trecho devolve a IRQ de quadro antes da linha 192. */
static volatile uint8_t rt_keys;
static void ritual_pcm(void) __naked {
    __asm
        exx
        ld hl,#0xb800
        ld c,#0xbe
        exx
        ld hl,#0x8000
        ld b,#RITUAL_LENGTH
        ld c,#0
91000$:
        call 91010$
        ld a,c
        cp #184
        jr nz,91000$
        ld a,(_rt_voice_fields)
        inc a
        ld (_rt_voice_fields),a
        dec b
        ret z
91001$:
        call 91010$
        ld a,c
        cp #192
        jr nz,91001$
        call 91010$
        in a,(#0xdc)
        cpl
        and #0x30
        ld e,a
        ld a,(_rt_keys)
        cpl
        and e
        jr z,91002$
        ld a,#1
        ld (_rt_skip),a
        ret
91002$:
        ld a,e
        ld (_rt_keys),a
        call 91010$
        exx
        ld a,(hl)
        inc hl
        out (#0xbf),a
        ld a,#0x82
        out (#0xbf),a
        exx
        call 91010$
        xor a
        out (#0xbf),a
        ld a,#0xc0
        out (#0xbf),a
91003$:
        call 91010$
        exx
        outi
        outi
        exx
        ld a,c
        cp #203
        jr nz,91003$
        call 91010$
        xor a
        out (#0xbf),a
        ld a,#0x7f
        out (#0xbf),a
91004$:
        call 91010$
        exx
        outi
        outi
        exx
        ld a,c
        cp #207
        jr nz,91004$
        in a,(#0x7e)
        ld (_rt_line),a
        cp #208
        jr c,91006$
        ld a,(_rt_voice_late)
        inc a
        ld (_rt_voice_late),a
91006$:
        call 91010$
        ld de,(_rt_tick)
        inc de
        ld (_rt_tick),de
        call 91010$
        ld de,(_rt_presented)
        inc de
        ld (_rt_presented),de
91007$:
        call 91010$
        ld a,c
        cp #219
        jr nz,91007$
        ld c,#213
91008$:
        call 91010$
        ld a,c
        or a
        jr nz,91008$
        jp 91000$
91010$:
        in a,(#0x7e)
        cp c
        jr nz,91010$
        ld e,(hl)
        inc hl
        ld d,#0xbd
        ld a,(de)
        out (#0x7f),a
        inc d
        ld a,(de)
        out (#0x7f),a
        inc d
        ld a,(de)
        out (#0x7f),a
        inc c
        ret
    __endasm;
}

static void ritual_run(void) {
    uint16_t frame;
    uint8_t epoch, prev, line;
    SMS_displayOff();
    ritual_init();
    SMS_mapROMBank(2);
    PSGPlayNoRepeat((void *)0x8000);
    rt_tick=0;
    rt_last_line=rt_voice_fields=rt_voice_late=rt_missed=0;
    rt_overrun=0;
    rt_skip=0;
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
        if(frame==RITUAL_CALL || frame==RITUAL_CRY) {
            SMS_mapROMBank(frame==RITUAL_CALL ? 3 : 4);
            rt_keys=prev;
            SMS_VDPturnOffFeature(VDPFEATURE_FRAMEIRQ);
            ritual_sound=0xff;
            ritual_sound=0x80; ritual_sound=0x00;
            ritual_sound=0xa0; ritual_sound=0x00;
            ritual_sound=0xc0; ritual_sound=0x00;
            ritual_pcm();
            ritual_sound=0x9f; ritual_sound=0xbf; ritual_sound=0xdf;
            line=SMS_VDPControlPort;
            SMS_VDPturnOnFeature(VDPFEATURE_FRAMEIRQ);
            if(rt_skip) break;
            prev=rt_keys;
            frame+=RITUAL_LENGTH-1;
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
