/* Compare the last sample processed by gameplay with the SMSlib pair.
   Only recover an intervening press when both ends were button-free.
   Never splice a released button into another chord or another direction. */
static uint8_t alis_between_samples(uint8_t previous,uint8_t now,uint8_t intervening)
{
    uint8_t buttons=intervening&48u;
    if (!((previous|now)&48u) &&
        (buttons==MOF_DUEL_ONE || buttons==MOF_DUEL_TWO))
        return intervening&63u;
    return now;
}
