#include "../inc/alis_chapter.h"
#ifdef MOF_FIGHTERS_TITLE
#pragma codeseg SMSBANK_TITLE
#pragma constseg SMSBANK_TITLE
#include "SMSlib.h"
#include "PSGlib.h"
#include "fighters_ui.h"
#ifdef MOF_ALGOL_OFFICIAL
#include "title_rows.h"
extern volatile uint16_t mof_mundos_tick;
void mof_game_vblank(void);
/* Preserve the last 55 fields of the J.J. cue. The theme enters on the
   first visible row after twelve silent fields. Only the lower map moves. */
#define CODA_END 55u
#define RISE_START (CODA_END+12u)
static void rise(const uint8_t *map)
{
    UNSAFE_SMS_VRAMmemcpy128(0x3b80,map);
    UNSAFE_SMS_VRAMmemcpy128(0x3c00,map+128);
    UNSAFE_SMS_VRAMmemcpy128(0x3c80,map+256);
    UNSAFE_SMS_VRAMmemcpy128(0x3d00,map+384);
    UNSAFE_SMS_VRAMmemcpy128(0x3d80,map+512);
}
#endif

enum { TITLE, MODES, SETTINGS };
enum { ARCADE, STORY, VERSUS, TRAINING, OPTIONS };
extern volatile uint8_t mof_smrt_magic[4], mof_smrt_schema, vblank_epoch;
extern volatile uint8_t mof_min_vline, mof_vline, mof_vblank_end_high, mof_runtime_phase;
extern volatile uint16_t mof_vblank_overrun, mof_presented_frame;
static uint8_t last_mode;
volatile uint8_t mof_ui_row, mof_ui_missed;
#ifdef UI_CLIMAX
/* Continue the R17 flash into the same mark that stays interactive. */
static const uint8_t ice[]={21,37,41,57,62,63,63,37,53,57,62,63,48,52,57,62};
static const uint8_t arc[]={0,16,33,52,57,62,63,48,52,57,62,63,32,36,48,60};
static const uint8_t settle[]={196,199,202,205,208,211,213,215,217,219,220,221,222,223,0,1,1,1,0};
#else
static const uint8_t settle[]={206,210,213,216,218,220,221,222,223,0,1,1,0};
#endif
static const uint8_t pulse[]={63,63,63,63,62,62,57,57,53,53,57,57,62,62,63,63};
static const uint8_t current[]={32,48,52,57,60,62,60,57,52,48,32,32};
static const uint8_t move_sfx[]={0xc4,0x4b,0xd6,0x39,0xc6,0x47,0xd9,0x39,0xdf,0x38,0};
static const uint8_t go_sfx[]={0xcc,0x4a,0xd4,0x39,0xc7,0x48,0xd5,0x39,0xc5,0x45,0xd6,0x39,0xda,0x39,0xdf,0x38,0};

static void music(uint8_t intro)
{
    PSGSFXStop();
    PSGStop();
    if (chapter.music) PSGPlay((void *)(ui_music+(intro ? 0 : UI_LOOP)));
}

static void row(uint8_t view,uint8_t index,uint8_t hot)
{
    uint8_t settings=view==SETTINGS;
    uint16_t address=0x3a00u+index*(settings ? 320u : 192u);
    const uint8_t *map=(settings ? ui_rows2 : ui_rows1)+((uint16_t)index<<8);
    if (hot) map+=128;
    UNSAFE_SMS_VRAMmemcpy128(address,map);
}

static void values(void)
{
    UNSAFE_SMS_VRAMmemcpy64(0x3ac0u,ui_values+64u*chapter.music);
    UNSAFE_SMS_VRAMmemcpy64(0x3c00u,ui_values+64u*(1u+chapter.target));
}

static void help(uint8_t index)
{
    UNSAFE_SMS_VRAMmemcpy128(0x3d80u,ui_help+(index==TRAINING ? 128u : 0u));
}

static void particles(uint8_t view,uint8_t index,uint8_t t)
{
    uint8_t y,dx=(t>>2)&7u;
    if (dx>3) dx=7u-dx;
    SMS_initSprites();
    if (view) {
        y=68u+index*(view==SETTINGS ? 40u : 24u);
        SMS_addSprite(51u+dx,y,4);
        SMS_addSprite(198u-dx,y,5);
        SMS_addSprite(59u+(t&127u),7,dx);
        SMS_addSprite(184u-(t&127u),42,3u-dx);
    } else {
        if (!index) {
            SMS_addSprite(6u+dx,115,4);
            SMS_addSprite(242u-dx,115,5);
        }
        SMS_addSprite(24u+((t+37u)&127u),11,dx);
        SMS_addSprite(218u-(t&127u),89,3u-dx);
        SMS_addSprite((uint8_t)(t<<1),50,dx);
        SMS_addSprite(247u-(uint8_t)(t<<1),55,3u-dx);
    }
}

static void shine(uint8_t view,uint8_t t)
{
    uint8_t p=(t>>2)&7u;
    SMS_setBGPaletteColor(13,current[p]);
    SMS_setBGPaletteColor(14,current[p+2u]);
    SMS_setBGPaletteColor(15,current[p+4u]);
    if (view) {
        SMS_setSpritePaletteColor(2,(t&16u) ? 3 : 7);
        SMS_setSpritePaletteColor(6,(t&8u) ? 15 : 31);
    } else {
        SMS_setSpritePaletteColor(6,pulse[(t>>2)&15u]);
        /* Glint travels across the gold and chrome bands. */
        p=t&63u;
        if (p<5) SMS_setBGPaletteColor(10u-p/2u,63);
        if (p>=2 && p<8) SMS_setBGPaletteColor(11u-p/2u,ui_cold[11u-p/2u]);
        if (p==8) SMS_setBGPaletteColor(4,63);
        if (p==11) SMS_setBGPaletteColor(4,57);
    }
}

#if defined(UI_MOTION)
/* Slot 2 holds the menu. Expose only one prepared VDP packet in slot 0
   and restore the fixed library page before calling any audio or input API. */
static void grid_commit(const uint8_t *runs) __z88dk_fastcall __naked
{
    (void)runs;
    __asm
        ld c,#0xbe
    grid_next:
        ld b,(hl)
        inc hl
        ld a,b
        or a
        ret z
        ld a,(hl)
        inc hl
        out (#0xbf),a
        ld a,(hl)
        inc hl
        out (#0xbf),a
        otir
        jr grid_next
    __endasm;
}

static uint8_t grid_pick(uint8_t story)
{
    uint8_t hayato=0,prev,pad,edge,epoch,step,idle,chosen,first,bank;
    const uint8_t *record,*packet;
    for (;;) {
        mof_runtime_phase=0;
#ifdef INTRO_COMPLETE
        PSGSFXStop();
        PSGStop();
        PSGSilenceChannels();
#endif
        menu_page(UI_GRID_PAGE);
        SMS_setBGScrollY(0);
        SMS_setSpriteMode(SPRITEMODE_NORMAL);
        SMS_useFirstHalfTilesforSprites(1);
        SMS_loadSpritePalette(ui_hud);
#ifdef INTRO_COMPLETE
        if (chapter.music) PSGPlay((void *)pick_theme);
#endif
        prev=(uint8_t)SMS_getKeysStatus();
        epoch=vblank_epoch;
        first=1;
        chosen=idle=0;
        step=1;
        for (;;) {
            /* 0/1 are alternative starts, 2..45 entrance, 46/47 idle,
               48..95 confirmation. Register a button even during entry. */
            if (step>=46 && !chosen && idle) {
                --idle;
                bank=0;
                packet=0;
            } else {
                record=ui_steps+(hayato ? 288u : 0u)+3u*step;
                bank=record[0];
                packet=*(const uint8_t * const *)(record+1);
                if (step<2) step=2;
                else if (step<45 || step>=48) ++step;
                else if (step==45 || step==46) { step=47; idle=15; }
                else { step=46; idle=15; }
            }
            if (chapter.music) PSGFrame();
            PSGSFXFrame();
            SMS_waitForVBlank();
            if (!first && (uint8_t)(vblank_epoch-epoch)!=1u) ++mof_ui_missed;
            epoch=vblank_epoch;
            if (bank) {
                ROM_bank_to_be_mapped_on_slot0=bank;
                grid_commit(packet);
                ROM_bank_to_be_mapped_on_slot0=0;
            }
            if (first) {
                SMS_setBackdropColor(0);
                SMS_displayOn();
                first=0;
            }
            mof_vline=SMS_getVCount();
            if (mof_vline<mof_min_vline) mof_min_vline=mof_vline;
            if (mof_vline>mof_vblank_end_high) mof_vblank_end_high=mof_vline;
            if (mof_vline<192u || epoch!=vblank_epoch) ++mof_vblank_overrun;
            ++mof_presented_frame;
            mof_runtime_phase=8;
            mof_ui_row=hayato ? 7 : 0;
            pad=(uint8_t)SMS_getKeysStatus();
            edge=pad&~prev;
            prev=pad;
            if (!chosen) {
                if (edge&MOF_DUEL_TWO) {
#ifdef INTRO_COMPLETE
                    music(0);
#endif
                    PSGSFXPlay((void *)move_sfx,SFX_CHANNEL2);
                    return 0;
                }
                if (edge&MOF_DUEL_ONE) {
                    chosen=1;
#ifdef INTRO_COMPLETE
                    PSGSFXPlay((void *)pick_fanfare,SFX_CHANNELS2AND3);
#else
                    PSGSFXPlay((void *)go_sfx,SFX_CHANNEL2);
#endif
                } else if ((edge&15u) && (pad&3u)!=3u && (pad&12u)!=12u) {
                    hayato^=1;
                    step=step<46 ? 1 : 0;
                    PSGSFXPlay((void *)move_sfx,SFX_CHANNEL2);
                }
            }
            if (chosen && step>=46) {
                if (step<48) step=48;
                if (step<96) continue;
                PSGSFXStop();
                PSGStop();
                PSGSilenceChannels();
                mof_runtime_phase=0;
                if (!story || hayato) return hayato ? MOF_DUEL_HAYATO+1u : MOF_DUEL_ALIS+1u;
                menu_fighter(2u);
#ifndef INTRO_COMPLETE
                music(0);
#endif
                break;
            }
        }
    }
}
#elif defined(UI_SELECT)
/* The seven unavailable cards never enter the fighter-ID path. */
static void cast_sprites(uint8_t hayato,uint8_t clock)
{
    const uint8_t *tiles=ui_cast+(hayato ? 42u : 0u);
    uint8_t x=hayato ? 117u : 85u, y=hayato ? 115u : 51u;
    uint8_t i;
    SMS_initSprites();
    SMS_addSprite(x,y,tiles[40]);
    SMS_addSprite(x+8u,y,tiles[41]);
    if (clock&16u) tiles+=20;
    for (i=0;i<5;i++) {
        y=125u+8u*i;
        SMS_addSprite(55,y,*tiles++);
        SMS_addSprite(63,y,*tiles++);
        SMS_addSprite(71,y,*tiles++);
        SMS_addSprite(79,y,*tiles++);
    }
}

static uint8_t grid_pick(uint8_t story)
{
    uint8_t hayato=0,t=0,prev,pad,edge,epoch,fade,ok;
    for (;;) {
        mof_runtime_phase=0;
        SMS_setBackdropColor(1);
        menu_page(MOF_TITLE_PAGE+3u+hayato);
        SMS_setBGScrollY(0);
        SMS_setSpriteMode(SPRITEMODE_NORMAL);
        SMS_useFirstHalfTilesforSprites(1);
        SMS_loadSpritePalette(ui_hud);
        prev=(uint8_t)SMS_getKeysStatus();
        ok=fade=0;
        epoch=vblank_epoch;
        for (;;) {
            cast_sprites(hayato,t);
            SMS_waitForVBlank();
            if (fade && (uint8_t)(vblank_epoch-epoch)!=1u) ++mof_ui_missed;
            epoch=vblank_epoch;
            SMS_copySpritestoSAT();
            SMS_setSpritePaletteColor(3,ok ? 15 : (t&16u) ? 3 : 7);
            SMS_setSpritePaletteColor(7,(t&32u) ? 44 : 60);
            if (!fade) {
                SMS_setBackdropColor(0);
                SMS_displayOn();
                fade=1;
            }
            if (chapter.music) PSGFrame();
            PSGSFXFrame();
            mof_vline=SMS_getVCount();
            if (mof_vline<mof_min_vline) mof_min_vline=mof_vline;
            if (mof_vline>mof_vblank_end_high) mof_vblank_end_high=mof_vline;
            if (mof_vline<192u || epoch!=vblank_epoch) ++mof_vblank_overrun;
            ++mof_presented_frame;
            mof_runtime_phase=8;
            mof_ui_row=hayato ? 7 : 0;
            ++t;
            pad=(uint8_t)SMS_getKeysStatus();
            edge=pad&~prev;
            prev=pad;
            if (ok) {
                if (--ok) continue;
                PSGSFXStop();
                PSGStop();
                mof_runtime_phase=0;
                if (!story || hayato) return hayato ? MOF_DUEL_HAYATO+1u : MOF_DUEL_ALIS+1u;
                menu_fighter(2u);
                music(0);
                break;
            }
            if (edge&MOF_DUEL_TWO) {
                PSGSFXPlay((void *)move_sfx,SFX_CHANNEL2);
                return 0;
            }
            if (edge&MOF_DUEL_ONE) {
                PSGSFXPlay((void *)go_sfx,SFX_CHANNEL2);
                ok=10;
            } else if ((edge&15u) && (pad&3u)!=3u && (pad&12u)!=12u) {
                hayato^=1;
                PSGSFXPlay((void *)move_sfx,SFX_CHANNEL2);
                break;
            }
        }
    }
}
#endif


uint8_t mof_front(void)
{
    uint8_t view,sel,old,edges,prev,epoch,elapsed,t,dirty,update,held;
    uint8_t first=!chapter.target;
#ifdef MOF_ALGOL_OFFICIAL
    uint8_t opening,step;
    /* A button cut never replays the final chord or its delayed reveal. */
    uint8_t cut=first && mof_mundos_tick!=INTRO_COMPLETE;
    const uint8_t *scroll;
#endif
    uint16_t pad;
    if (first) {
        chapter.music=1;
        chapter.target=2;
        last_mode=0;
    }
    view=first ? TITLE : MODES;
#ifdef MOF_ALGOL_OFFICIAL
    SMS_setFrameInterruptHandler(mof_game_vblank);
#endif
    mof_smrt_magic[0]='S'; mof_smrt_magic[1]='M';
    mof_smrt_magic[2]='R'; mof_smrt_magic[3]='T'; mof_smrt_schema=1;
    mof_ui_missed=0;
    mof_presented_frame=0;
    mof_min_vline=255;
    mof_vblank_end_high=0;
    mof_vblank_overrun=0;
    PSGSFXStop();
    PSGSilenceChannels();
    SMS_setSpriteMode(SPRITEMODE_NORMAL);
    SMS_useFirstHalfTilesforSprites(1);
    SMS_setBGScrollY(0);
    for (;;) {
        sel=view==MODES ? last_mode : 0;
        mof_runtime_phase=0;
        menu_page(MOF_TITLE_PAGE+view);
        SMS_setBGScrollY(0); /* Opening the menu can interrupt the logo settling. */
        SMS_loadSpritePalette(view ? ui_hot : ui_cold);
        if (view) {
            row(view,sel,1);
            if (view==SETTINGS) values();
            else help(sel);
        } else {
            SMS_VRAMmemsetW(0x3e00,6,256);
#ifdef MOF_ALGOL_OFFICIAL
            if (!cut)
#endif
            SMS_setBGScrollY(settle[0]);
        }
#ifdef MOF_ALGOL_OFFICIAL
        opening=first && !cut;
        if (opening) SMS_VRAMmemsetW(0x3b80,0x094a,640);
#endif
#ifdef MOF_ALGOL_OFFICIAL
        if (first || !mof_presented_frame) music(opening);
#else
        if (first || !mof_presented_frame) music(first);
#endif
        first=0;
        prev=(uint8_t)SMS_getKeysStatus();
        epoch=vblank_epoch;
        dirty=update=held=t=elapsed=0;
#ifdef MOF_ALGOL_OFFICIAL
        if (cut) {
            /* Use the settled palette on the very first visible field. */
            SMS_loadBGPalette(ui_cold);
            cut=0;
            t=40;
        }
#endif
        old=sel;
        for (;;) {
#ifdef MOF_ALGOL_OFFICIAL
            step=elapsed-RISE_START;
            scroll=opening && step<=18u && !(step&1u) ? title_rows+((uint16_t)step<<5) : 0;
            particles(view,opening && elapsed<RISE_START+19u ? 1u : sel,t);
#else
            particles(view,sel,t);
#endif
            SMS_waitForVBlank();
            if (elapsed && (uint8_t)(vblank_epoch-epoch)!=1u) ++mof_ui_missed;
            epoch=vblank_epoch;
            if (!elapsed) {
                SMS_setBackdropColor(0);
                SMS_displayOn();
            }
            if (!view && elapsed<sizeof(settle) && t<sizeof(settle)) SMS_setBGScrollY(settle[elapsed]);
            if (dirty) {
                row(view,old,0);
                row(view,sel,1);
                if (view==MODES && (sel==TRAINING || old==TRAINING)) help(sel);
                dirty=0;
            }
            if (update) { values(); update=0; }
#ifdef MOF_ALGOL_OFFICIAL
            if (scroll) rise(scroll);
            else
#endif
            {
                SMS_copySpritestoSAT();
                shine(view,t);
            }
#ifdef UI_CLIMAX
            if (!view && elapsed<40u && t<40u) {
                if (!elapsed) SMS_loadBGPalette(ice);
                if (elapsed==4u || elapsed==23u || elapsed==32u) SMS_loadBGPalette(arc);
                if (elapsed==11u || elapsed==26u || elapsed==34u) SMS_loadBGPalette(ui_cold);
            }
#endif
#ifdef MOF_ALGOL_OFFICIAL
            if (!opening || elapsed<CODA_END || elapsed>=RISE_START)
#endif
            if (chapter.music) PSGFrame();
            PSGSFXFrame();
            mof_vline=SMS_getVCount();
            if (mof_vline<mof_min_vline) mof_min_vline=mof_vline;
            if (mof_vline>mof_vblank_end_high) mof_vblank_end_high=mof_vline;
            if (mof_vline<192u || epoch!=vblank_epoch) ++mof_vblank_overrun;
            ++mof_presented_frame;
            mof_runtime_phase=5u+view;
            mof_ui_row=sel;
            if (elapsed!=255) ++elapsed;
            ++t;
            pad=SMS_getKeysStatus();
            edges=(uint8_t)pad & ~prev;
            prev=(uint8_t)pad;
            if (!view && (pad&RESET_KEY)) {
                music(0);
                PSGStop();
                do { SMS_waitForVBlank(); } while (SMS_getKeysStatus()&RESET_KEY);
                chapter.target=0;
                return 0;
            }
            if (!view) {
                if (!(edges & 48u)) continue;
                view=MODES;
                PSGSFXPlay((void *)go_sfx,SFX_CHANNEL2);
                break;
            }
            if (!(pad&3u)) held=0;
            else if (++held==22u) { held=16; edges|=pad&3u; }
            if (!edges) continue;
            if (edges&MOF_DUEL_TWO) {
                view=view==MODES ? TITLE : MODES;
                PSGSFXPlay((void *)move_sfx,SFX_CHANNEL2);
                break;
            }
            if (edges&3u) {
                uint8_t end=view==MODES ? 4 : 2;
                old=sel;
                if (edges&MOF_DUEL_UP) sel=sel ? sel-1u : end;
                else sel=sel==end ? 0 : sel+1u;
                if (view==MODES) last_mode=sel;
                PSGSFXPlay((void *)move_sfx,SFX_CHANNEL2);
                dirty=1;
                continue;
            }
            if (view==SETTINGS) {
                if (!(edges&(MOF_DUEL_LEFT|MOF_DUEL_RIGHT|MOF_DUEL_ONE))) continue;
                if (!sel) { chapter.music^=1; music(0); }
                else if (sel==1) chapter.target=3u-chapter.target;
                else if (edges&MOF_DUEL_ONE) { view=MODES; break; }
                PSGSFXPlay((void *)move_sfx,SFX_CHANNEL2);
                update=1;
                continue;
            }
            if (!(edges&MOF_DUEL_ONE)) continue;
            if (sel==OPTIONS) { view=SETTINGS; break; }
#ifdef UI_SELECT
            edges=grid_pick(sel==STORY);
#else
            PSGSFXStop();
            PSGStop();
            mof_runtime_phase=0;
            edges=menu_fighter(sel==STORY);
#endif
            if (edges) {
                chapter.fighter=edges-1u;
                chapter.story=sel==VERSUS ? 0 : sel==TRAINING ? 3 : sel==STORY ? 1 : 2;
                return 1;
            }
#ifndef UI_SELECT
            music(0);
#endif
            break;
        }
    }
}
#endif
