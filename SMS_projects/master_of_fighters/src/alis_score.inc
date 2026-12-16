/* Font 4x6 for the Palma scoreboard. Pixels are packed at round load.
   The two HITS tiles reuse unused stage patterns. SUPER lives in rows
   25..27 of the PNT, beyond the one-row guard for the 2px landing scroll. */
static const uint8_t lettering[][6]={
    {0xae,0xa4,0xe4,0xa4,0xa4,0xae}, /* HI */
    {0xe7,0x44,0x47,0x41,0x41,0x47}, /* TS */
    {0xe5,0x85,0xe5,0x25,0x25,0xe7}, /* SU */
    {0xe7,0xa4,0xa6,0xe4,0x84,0x87}, /* PE */
    {0x70,0x48,0x48,0x70,0x50,0x48}  /* R */
};
static uint8_t combo_tail[2],shown[2],super_phase[2];
void alis_score_init(void)
{
    uint8_t tile[32],i,y;
    for(i=0;i<8;++i) {
        uint8_t ink=i<5 ? 11 : 6;
        for(y=0;y<8;++y) {
            uint8_t line=y && y<7 ? lettering[i<5 ? i : i-3][y-1] : 0;
            tile[4*y]=(ink&1) ? 255 : ~line;
            tile[4*y+1]=line;
            tile[4*y+2]=(ink&4) ? line : 0;
            tile[4*y+3]=(ink&8) ? line : 0;
        }
        SMS_loadTiles(tile,i<2 ? 265+i : 496+i,32);
    }
    shown[0]=shown[1]=super_phase[0]=super_phase[1]=combo_tail[0]=combo_tail[1]=0;
}

/* Row 3 stays in screen space. Ownership is by controller, not facing.
   A solitary blow never opens the counter. After recovery leave the last
   multi-hit total readable, then restore the solid sky under each gauge. */
void alis_score(void)
{
    uint8_t i;
    if (!shown[0] && !shown[1] && chapter.combo[0]<2 && chapter.combo[1]<2 &&
        !super_phase[0] && !super_phase[1] && chapter.meter[0]<8 && chapter.meter[1]<8) return;
    for(i=0;i<2;++i) {
        uint8_t hits=chapter.combo[i],x=i ? 26 : 2;
        uint8_t phase=chapter.meter[i]==8 ? 1+((chapter.subsecond>=15 && chapter.subsecond<30) || chapter.subsecond>=45) : 0;
        if(hits>=2) combo_tail[i]=36;
        else if(!hits && combo_tail[i]) {
            --combo_tail[i];
            hits=shown[i];
        } else hits=combo_tail[i]=0;
        if(hits!=shown[i] && mof_chapter_pnt.count<=2*MAGIC_TILES+11) {
            chapter_cell(x,3,hits>=10 ? 420+hits/10 : 368);
            chapter_cell(x+1,3,hits ? 420+hits%10 : 368);
            if(!hits || !shown[i]) {
                chapter_cell(x+2,3,hits ? 265 : 368);
                chapter_cell(x+3,3,hits ? 266 : 368);
            }
            shown[i]=hits;
        }
        if(phase!=super_phase[i] && mof_chapter_pnt.count<=2*MAGIC_TILES+12) {
            uint8_t j;
            for(j=0;j<3;++j) chapter_cell((i ? 23 : 6)+j,2,phase ? 495+3*phase+j : 430);
            super_phase[i]=phase;
        }
    }
}
