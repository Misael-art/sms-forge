#include "../inc/fighters_journey.h"
#ifdef MOF_JOURNEY
#pragma codeseg SMSBANK_JOURNEY
#pragma constseg SMSBANK_JOURNEY
#include "SMSlib.h"
#include "PSGlib.h"
#include "../inc/alis_chapter.h"
#include "journey.h"

/* The code stays in slot 2. The lower 1K, interrupt vector and epoch
   trampoline remain fixed while slot 0 exposes the timeline. */
extern volatile uint8_t mof_min_vline,mof_vline,mof_vblank_end_high,mof_runtime_phase;
extern volatile uint16_t mof_presented_frame,mof_vblank_overrun,mof_mundos_tick;
extern volatile uint8_t vblank_epoch,mof_ui_missed;
void mof_game_vblank(void);
__sfr __at(0x7f) journey_psg;

static void silence(void)
{
    journey_psg=0x9f; journey_psg=0xbf;
    journey_psg=0xdf; journey_psg=0xff;
}

static void checkpoint(uint8_t last,uint8_t hidden)
{
    uint8_t line=SMS_getVCount();
    mof_vline=line;
    if ((uint8_t)(vblank_epoch-last)!=1) ++mof_ui_missed;
    if (!hidden) {
        if (line<mof_min_vline) mof_min_vline=line;
        if (line>mof_vblank_end_high) mof_vblank_end_high=line;
        if (line<192) ++mof_vblank_overrun;
    }
    ++mof_presented_frame;
    ++mof_mundos_tick;
}

/* HL points to the run count. Each (destination, size, bytes) block
   is consumed in place. OTIR sends the low byte first, then full pages.
   Visible fields use short rows. Large transfers only run display-off. */
static const uint8_t *commit_rows(const uint8_t *packet) __z88dk_fastcall __naked
{
    (void)packet;
    __asm
        ld d,(hl)
        inc hl
        ld a,d
        or a
        ret z
        ld c,#0xbe
    journey_next_row:
        ld a,(hl)
        inc hl
        out (#0xbf),a
        ld a,(hl)
        inc hl
        or #0x40
        out (#0xbf),a
        ld b,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld a,b
        or a
        jr z,journey_full_pages
        otir
    journey_full_pages:
        ld a,e
        or a
        jr z,journey_done_row
        otir
        dec e
        jr journey_full_pages
    journey_done_row:
        dec d
        jr nz,journey_next_row
        ret
    __endasm;
}

static void play_track(uint8_t bank,const uint8_t *cursor,uint16_t fields)
{
    uint8_t hidden=0,last=vblank_epoch;
    ROM_bank_to_be_mapped_on_slot0=bank;
    do {
        uint8_t flags,n,scroll,scene;
        if ((uint16_t)cursor==0x4000u || !*cursor) {
            ROM_bank_to_be_mapped_on_slot0=++bank;
            cursor=(const uint8_t *)0x0400;
        }
        scene=*cursor++;
        scroll=*cursor++;
        flags=*cursor++;
        n=*cursor++;

        SMS_waitForVBlank();
        if ((flags&2u) && !hidden) SMS_displayOff();
        if (chapter.music) {
            while (n--) journey_psg=*cursor++;
        } else cursor+=n;
        if (flags&1u) {
            SMS_loadBGPalette(cursor);
            SMS_loadSpritePalette(cursor+16);
            cursor+=32;
        }
        SMS_setBGScrollX(scroll);
        cursor=commit_rows(cursor);
        if (hidden && !(flags&2u)) SMS_displayOn();
        hidden=flags&2u;
        mof_runtime_phase=scene;
        checkpoint(last,hidden);
        last=vblank_epoch;
    } while (--fields);
    ROM_bank_to_be_mapped_on_slot0=0;
}

void mof_faceoff(void)
{
    SMS_disableLineInterrupt();
    SMS_setFrameInterruptHandler(mof_game_vblank);
    SMS_setBGScrollY(0);
    SMS_setBackdropColor(0);
    SMS_setSpritePaletteColor(0,0);
    SMS_VDPturnOnFeature(VDPFEATURE_LEFTCOLBLANK);
    mof_mundos_tick=0;
    mof_min_vline=255;
    mof_vblank_end_high=0;
    if (chapter.fighter==MOF_DUEL_ALIS)
        play_track(J_ALIS_BANK,(const uint8_t *)J_ALIS_START,258);
    else play_track(J_HAYATO_BANK,(const uint8_t *)J_HAYATO_START,258);
    play_track(J_PORT_BANK,(const uint8_t *)J_PORT_START,192);
    SMS_waitForVBlank();
    SMS_displayOff();
    SMS_setBGScrollX(0);
    SMS_VDPturnOffFeature(VDPFEATURE_LEFTCOLBLANK);
    silence();
    mof_runtime_phase=0;
}


/* The arena is already live. Keep both fighters and the clock at their
   real starting state. Only the sixteen round-banner tiles are borrowed. */
static void call(uint8_t id,uint8_t x,uint8_t hold)
{
    uint8_t t,i,last=vblank_epoch;
    const uint8_t *tiles=call_tiles+((uint16_t)id<<9);
    for (t=0;t<hold;++t) {
        SMS_waitForVBlank();
        if (t<2 && chapter.fighter==MOF_DUEL_HAYATO && (id==1 || id==5 || id==6)) {
            if (!t) UNSAFE_SMS_VRAMmemcpy96(333u*32u,hayato_alis);
            else UNSAFE_SMS_VRAMmemcpy96(336u*32u,hayato_alis+96);
        }
        if (t<4) {
            UNSAFE_SMS_VRAMmemcpy128(0x3600u+((uint16_t)t<<7),tiles);
            tiles+=128;
        }
        if (t==4) {
            for (i=0;i<16;++i) {
                if (!(i&7u)) SMS_setNextTileatXY(x,4+(i>>3));
                SMS_setTile(432u+i);
            }
        }
        if (t==hold-1u) {
            SMS_loadTileMap(x,4,sky_row+x*2u,16);
            SMS_loadTileMap(x,5,sky_row+64u+x*2u,16);
        }
#ifdef JOURNEY_CUES
        if (id<4) {
            if (chapter.music) PSGFrame();
        } else {
            /* The music deck is stopped. Each banner owns a one-shot,
               including when the user disabled background music. */
            if (t==4) PSGPlayNoRepeat((void *)(call_cues+call_offsets[id<=6 ? 0 : id-6]));
            if (t>=4) PSGFrame();
        }
#else
        if (chapter.music) PSGFrame();
        if (t==4 && id>=4) {
            journey_psg=0xe5;
            journey_psg=id==10 ? 0xf1 : 0xf5;
        }
        if (t==9) journey_psg=0xff;
#endif
        checkpoint(last,0);
        last=vblank_epoch;
    }
}

void mof_round_call(void)
{
    if (chapter.round==1u) {
        if (chapter.music) PSGPlayNoRepeat((void *)call_music);
        mof_runtime_phase=13;
        call(chapter.fighter==MOF_DUEL_ALIS ? 0 : 1,5,72);
        call(chapter.fighter==MOF_DUEL_ALIS ? 2 : 3,16,72);
    }
#ifdef JOURNEY_CUES
    PSGStop();
    silence();
#endif
    mof_runtime_phase=14;
    call(3u+chapter.round,12,48);
    call(7,12,24);
    call(8,12,24);
    call(9,12,24);
    call(10,12,36);
    PSGStop();
    silence();
    chapter.phase=MOF_PLAY;
    mof_runtime_phase=0;
}
#endif
