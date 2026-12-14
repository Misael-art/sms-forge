/* Instantiate with constant offsets for the two MFD1 records. */
{
    const MofDuelFighter *actor = &duel.fighters[player];
    volatile uint8_t *out=mof_duel_trace+8+33*player;
    const MirrorView *want=&mirror_wanted[player];
    uint8_t flags = MOF_DUEL_PROBE_HAS_HURT | MOF_DUEL_PROBE_PRESENTED_FACE;
    if (actor->face_right) flags |= MOF_DUEL_PROBE_FACES_RIGHT;
    if (mirror_display[player].frame & 1u) flags |= MOF_DUEL_PROBE_PRESENTED_RIGHT;
    if (actor->state == MOF_DUEL_READY) flags |= MOF_DUEL_PROBE_CAN_ACT;
    if (duel.tested_active[player]) {
        flags |= MOF_DUEL_PROBE_HAS_ATTACK;
        memcpy((void *)(out + 14u), &duel.tested_attack[player], sizeof(MofDuelBox));
    }
    out[0] = actor->fighter;
    out[1] = actor->keys;
    out[2] = actor->state;
    out[3] = (uint8_t)(duel.tick - actor->state_since);
    out[4] = want->frame >> 1;
    out[5] = (((uint8_t *)0xcb00)[256u*player+want->frame]&0xfcu)==4u ? want->frame>>1 : MIRROR_EMPTY;
    out[6] = mirror_display[player].frame >> 1;
    out[7] = actor->contact;
    out[8] = actor->life;
    out[9] = flags;
    out[10] = want->x;
    out[11] = 0u;
    out[12] = 144u + want->y;
    out[13] = 0u;
    memcpy((void *)(out + 22u), &duel.tested_hurt[player], sizeof(MofDuelBox));
    mof_duel_probe_word(out + 30u, actor->free_since);
    out[32] = duel.tested_pose[player];
    mof_mirror_reaction[player] = actor->reaction;
    mof_mirror_action[player] = actor->standing_normal;
}
