/* Fourteen addressed patterns. Entry k always owns tile 56+k.
   Pattern and name entry (including ink selection) change in one VBlank. */
static void ag_copy(void) __naked {
    __asm
        ld a,(_ag_bank)
        or a
        ret z
#ifdef MOF_ALGOL_OFFICIAL
        ld (#0xfffe),a
#else
        ld (#0xffff),a
#endif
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
