/* Palma. Called after the gesture parser, before either body is solved.
   A tap is a clean horizontal edge. Holding or changing sides cannot repeat it. */
uint8_t alis_rush(uint8_t p,uint8_t keys)
{
    MofDuelFighter *f=&duel.fighters[p];
    MofDuelMotion *m=&duel.body[p].motion;
    const MofDuelMotionProfile *profile=&f->def->motion;
    uint8_t forward=f->face_right ? MOF_DUEL_RIGHT : MOF_DUEL_LEFT;
    uint8_t horizontal=keys==MOF_DUEL_LEFT || keys==MOF_DUEL_RIGHT;
    uint8_t edge=horizontal && !m->previous_horizontal;
    uint8_t left=mof_combat.rush[p],back,positive,step;
    int16_t limit,next;
    m->previous_horizontal=keys&12;
    if (!left && horizontal && !edge && !m->tap_left && m->previous_face==f->face_right) return keys;
    if (m->previous_face!=f->face_right || f->state!=MOF_DUEL_READY ||
        m->mode!=MOF_MOTION_IDLE || duel.body[p].jump_pending ||
        mof_combat.slide[p] || mof_magic.locked[p] ||
        duel.fighters[p^1].state==MOF_DUEL_KO) {
        mof_combat.rush[p]=m->tap_left=0;
        m->previous_face=f->face_right;
        return keys;
    }
    if (!left) {
        if (!edge || !m->tap_left || m->tap_key!=keys) {
            if (edge) {
                m->tap_key=keys;
                m->tap_left=profile->tap_window;
            } else if (keys && !horizontal) m->tap_left=0;
            else if (m->tap_left) --m->tap_left;
            return keys;
        }
        m->tap_left=0;
        back=keys!=forward;
        left=back ? profile->backstep_ticks : profile->dash_ticks;
        if (!left) return keys;
        mof_combat.evade[p]=back;
        mof_combat.trail[p]=0;
    }
    back=mof_combat.evade[p];
    positive=f->face_right^back;
    step=(back ? profile->backstep_speed : profile->dash_speed)>>4;
    if (left<=(back ? 4 : 6)) step=left<=2 ? 2 : 3;
    limit=positive ? duel.right_wall : duel.left_wall;
    if (!back) {
        int16_t rival=duel.fighters[p^1].x;
        if (positive) {
            rival-=duel.minimum_gap;
            if (rival<limit) limit=rival;
        } else {
            rival+=duel.minimum_gap;
            if (rival>limit) limit=rival;
        }
    }
    if (positive ? f->x>=limit : f->x<=limit) {
        mof_combat.rush[p]=0;
        return keys&48;
    }
    if (!back && (left==profile->dash_ticks || left==6)) {
        /* Two footprints. The particles stay at the kick-off point. */
        mof_combat.trail[p]=12;
        mof_combat.origin[p]=(uint8_t)(f->x>>3);
    }
    next=positive ? f->x+step : f->x-step;
    if (positive ? next>=limit : next<=limit) {
        next=limit;
        left=1;
    }
    f->x=next;
    mof_combat.rush[p]=--left;
    return left<2 ? keys&48 : 0;
}
