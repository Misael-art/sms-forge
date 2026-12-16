/* Hand-authored FX for Palma. Row 17 is solid palette index 9 (tile 263).
   These five patterns are absent from the stage map, the scanner, the lights,
   the birds, the HUD and both sprite caches. No SAT slots or per-step pattern DMA. */
#define GRIT(base,shade,light) (uint8_t)~(shade), ((base)|(light)), (base), (uint8_t)~(base)
static const uint8_t palma_dust[][32]={
    /* First scrape, rolling lip, raised core, broken rim and suspended grains.
       Masks select reflected sky, grey shadow and white light respectively. */
    {GRIT(0,0,0),GRIT(0,0,0),GRIT(0,0,0),GRIT(0,0,0),
     GRIT(0,0,0x20),GRIT(0,0,0x03),GRIT(0x04,0,0x0b),GRIT(0x12,0x0d,0x60)},
    {GRIT(0,0,0),GRIT(0,0,0),GRIT(0,0,0x40),GRIT(0,0,0x0c),
     GRIT(0x08,0,0x16),GRIT(0x0c,0x02,0x31),GRIT(0x38,0x07,0x40),GRIT(0x40,0x3e,0x01)},
    {GRIT(0,0,0),GRIT(0,0,0x30),GRIT(0x10,0,0x68),GRIT(0x38,0x04,0x42),
     GRIT(0x70,0x0c,0x83),GRIT(0x66,0x98,0x01),GRIT(0x0e,0x71,0x80),GRIT(0x10,0x07,0x60)},
    {GRIT(0,0,0x04),GRIT(0,0,0x20),GRIT(0x20,0,0x50),GRIT(0x10,0x20,0x02),
     GRIT(0x06,0,0x08),GRIT(0x08,0x04,0x40),GRIT(0,0x31,0x04),GRIT(0,0x06,0)},
    {GRIT(0,0,0x10),GRIT(0,0,0),GRIT(0,0,0x01),GRIT(0x20,0,0),
     GRIT(0,0,0),GRIT(0,0x04,0),GRIT(0,0,0),GRIT(0,0,0)}
};
#undef GRIT

void palma_dust_init(void)
{
    SMS_loadTiles(palma_dust[0],361,32);
    SMS_loadTiles(palma_dust[1],363,96);
    SMS_loadTiles(palma_dust[4],371,32);
    mof_combat.trail[0]=mof_combat.trail[1]=0;
    mof_combat.print_x[0]=mof_combat.print_x[1]=0;
}

/* Never carry the plume with the actor. Retire the previous footprint before
   a second kick or when a spell takes ownership of the floor. */
void palma_dust_step(uint8_t p)
{
    static const uint16_t cels[][3]={
        {263,263,361},{263,361,363},{361,364,363},
        {363,365,361},{365,371,263},{371,263,263}
    };
    uint8_t life=mof_combat.trail[p],old=mof_combat.print_x[p];
    uint8_t right=duel.fighters[p].face_right;
    uint8_t col=mof_combat.origin[p]+(right ? -3 : 0);
    /* Reserve the full HUD/environment allowance even on a spell transition. */
    if (mof_chapter_pnt.count>2*MAGIC_TILES-6) return;
    if (chapter.phase!=MOF_PLAY || mof_magic.busy || mof_magic.old_count ||
        mof_combat.landing[p] ||
        duel.fighters[p].state!=MOF_DUEL_READY) life=0;
    if (!life || col!=old) {
        if (old) {
            chapter_cell(old,17,263);
            chapter_cell(old+1,17,263);
            chapter_cell(old+2,17,263);
        }
        mof_combat.print_x[p]=0;
    }
    if (!life) { mof_combat.trail[p]=0; return; }
    if (!old || col!=old || !(life&1)) {
        const uint16_t *tiles=cels[(12-life)>>1];
        if (right) {
            chapter_cell(col,17,tiles[0]);
            chapter_cell(col+1,17,tiles[1]);
            chapter_cell(col+2,17,tiles[2]);
        } else {
            chapter_cell(col,17,tiles[2]|512);
            chapter_cell(col+1,17,tiles[1]|512);
            chapter_cell(col+2,17,tiles[0]|512);
        }
        mof_combat.print_x[p]=col;
    }
    mof_combat.trail[p]=life-1;
}
