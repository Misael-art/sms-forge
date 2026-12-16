/* Included twice with constant player indices for SDCC. */
static uint8_t SETTLED(uint8_t keys)
{
    const MofDuelBody *b=&duel.body[p];
    /* The full solver skips body_step for a downed fighter. When a fall
       reaches pixel zero with a negative subpixel Y, the motion mode can
       still be AIR. Keep the frozen box instead of relaunching the body. */
    if (duel.fighters[p].state>=MOF_DUEL_DOWNED && b->motion.mode==MOF_MOTION_AIR)
        return !b->y_offset && !mof_combat.slide[p] &&
            duel.tested_hurt_x[p]==duel.fighters[p].x &&
            duel.tested_hurt_facing[p]==duel.fighters[p].face_right &&
            !duel.fighters[p].guarding;
    if (b->motion.mode==MOF_MOTION_AIR) return free_flight(p,keys);
    if (duel.fighters[p].state>=MOF_DUEL_DOWNED)
        return !b->y_offset && duel.tested_hurt_x[p]!=INT16_MIN &&
               duel.tested_hurt_facing[p]==duel.fighters[p].face_right;
    return !b->jump_buffer && !b->jump_pending && b->transition!=1u &&
        !(keys&MOF_DUEL_UP) && !b->y_offset &&
        b->motion.mode!=MOF_MOTION_AIR &&
        (duel.fighters[p].state!=MOF_DUEL_READY ||
         ((keys&MOF_DUEL_DOWN) ? b->motion.mode==MOF_MOTION_CROUCH : b->motion.mode==MOF_MOTION_IDLE)) &&
        duel.tested_hurt_x[p]!=INT16_MIN && duel.tested_hurt_facing[p]==duel.fighters[p].face_right;
}

static int16_t PLAYER(uint8_t keys,uint8_t phase)
{
    MofDuelFighter *f=&duel.fighters[p];
    uint8_t dir=keys&(MOF_DUEL_LEFT|MOF_DUEL_RIGHT);
    uint8_t back=f->face_right ? MOF_DUEL_LEFT : MOF_DUEL_RIGHT;
    int16_t x=f->x,delta;
    int8_t slide=mof_combat.slide[p];
    if (keys&~f->keys&back) mof_combat.guard_window[p]=2u;
    else if (mof_combat.guard_window[p]) --mof_combat.guard_window[p];
    if (mof_combat.guard_load[p] && f->state==MOF_DUEL_READY &&
        (uint16_t)(duel.tick-f->state_since)>90u) mof_combat.guard_load[p]=0;
    if (mof_combat.landing[p]) --mof_combat.landing[p];
    if (f->state<MOF_DUEL_DOWNED)
    {
        if (keys&MOF_DUEL_DOWN) mof_combat.jump_charge[p]=7u;
        else if ((duel.body[p].motion.mode!=MOF_MOTION_IDLE || duel.body[p].transition) &&
                 mof_combat.jump_charge[p]) --mof_combat.jump_charge[p];
    }
    if (slide) {
        x+=slide;
        if (x<duel.left_wall) x=duel.left_wall;
        if (x>duel.right_wall) x=duel.right_wall;
        f->x=x;
        mof_combat.slide[p]=slide+(slide>0 ? -1 : 1);
    }
    delta=x-duel.tested_hurt_x[p];
    duel.body[p].air_step=0;
    if (f->state<MOF_DUEL_DOWNED && duel.body[p].transition) --duel.body[p].transition;
    f->keys=keys;
    f->contact=MOF_DUEL_NO_CONTACT;
    if (!(keys&MOF_DUEL_ONE)) f->latched=f->held=0;
    if (f->state!=MOF_DUEL_READY) f->held=0;
    f->guarding=f->state==MOF_DUEL_READY && dir==back ? ((keys&MOF_DUEL_DOWN) ? MOF_GUARD_CROUCHING : MOF_GUARD_STANDING) : MOF_GUARD_OPEN;
    duel.tested_active[p]=0;duel.tested_pose[p]=phase;
    if (duel.body[p].motion.mode==MOF_MOTION_AIR) {
        if (f->state<MOF_DUEL_DOWNED) flight_tick(p,dir);
        return f->x;
    }
    if (delta) {
        duel.tested_hurt[p].left+=delta;
        duel.tested_hurt[p].right+=delta;
        duel.tested_hurt_x[p]=x;
    }
    if (f->state==MOF_DUEL_READY && !(keys&(MOF_DUEL_DOWN|MOF_DUEL_ONE))
        && duel.fighters[p^1u].state!=MOF_DUEL_KO
       ) {
        if (dir==MOF_DUEL_LEFT && x>duel.left_wall) --x;
        if (dir==MOF_DUEL_RIGHT && x<duel.right_wall) ++x;
    }
    return x;
}
