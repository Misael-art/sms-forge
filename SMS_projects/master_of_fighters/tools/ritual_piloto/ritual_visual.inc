/* Chamado pelo header gerado. Manter o runtime no banco fixo.
   Cada pacote cabe inteiro no slot 2. O descritor fica no banco fixo. */
typedef struct {
    uint16_t destination;
    uint16_t length;
    uint8_t r2;
    uint8_t colors[16];
    uint8_t y[55];
    uint8_t x_tile[108];
    uint8_t payload[1];
} RitualPacket;

static void ritual_init(void) {
    SMS_saveROMBank();
    SMS_setSpriteMode(SPRITEMODE_TALL);
    SMS_useFirstHalfTilesforSprites(1);
    SMS_setBGScrollX(0);
    SMS_setBGScrollY(0);
    SMS_zeroBGPalette();
    SMS_loadSpritePalette(ritual_ink);
    SMS_initSprites();
    SMS_copySpritestoSAT();
    SMS_mapROMBank(RITUAL_INIT_BANK);
    SMS_VRAMmemcpy(0x0000, (const uint8_t *)0x8000, RITUAL_INIT_SIZE);
    SMS_VRAMmemcpy(0x3800, (const uint8_t *)(0x8000 + RITUAL_INIT_SIZE), 1536);
    SMS_restoreROMBank();
}

static void ritual_frame(uint16_t frame) {
    SMS_saveROMBank();
    const RitualPacket *p;
    SMS_mapROMBank(ritual_banks[frame]);
    p = (const RitualPacket *)ritual_offsets[frame];
    SMS_VDPControlPort = p->r2;
    SMS_VDPControlPort = 0x82;
    SMS_loadBGPalette(p->colors);
    UNSAFE_SMS_VRAMmemcpy(0x3f00, p->y, 55);
    UNSAFE_SMS_VRAMmemcpy(0x3f80, p->x_tile, 108);
    if (p->length) UNSAFE_SMS_VRAMmemcpy(p->destination, p->payload, p->length);
    SMS_restoreROMBank();
}
