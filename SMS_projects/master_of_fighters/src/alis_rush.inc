/* Read the raw directional edge only after complete gestures have priority.
   Ground travel is applied once, clamped to the opponent and arena. */
uint8_t alis_rush(uint8_t p,uint8_t keys)
{
    MofDuelFighter *f=&duel.fighters[p];
    MofDuelMotion *m=&duel.body[p].motion;
    uint8_t forward=f->face_right ? 8 : 4;
    uint8_t edge=keys==forward && !m->previous_horizontal;
    uint8_t *left=&mof_combat.rush[p];
    m->previous_horizontal=keys&12;
    if(m->previous_face!=f->face_right || f->state!=MOF_DUEL_READY ||
       m->mode!=MOF_MOTION_IDLE || duel.body[p].jump_pending ||
       mof_magic.locked[p] || duel.fighters[p^1].state==MOF_DUEL_KO) {
        *left=m->tap_left=0;
        m->previous_face=f->face_right;
        return keys;
    }
    if(!*left) {
        if(edge && m->tap_left) {
            *left=f->def->motion.dash_ticks;
            m->tap_left=0;
        } else {
            if(keys && keys!=forward) m->tap_left=0;
            else if(edge) m->tap_left=f->def->motion.tap_window;
            else if(m->tap_left) --m->tap_left;
            return keys;
        }
    }
    if(*left) {
        int16_t limit=duel.fighters[p^1].x;
        int16_t step=f->def->motion.dash_speed>>4;
        if(f->face_right) {
            limit-=duel.minimum_gap;
            if(limit>duel.right_wall) limit=duel.right_wall;
            if(limit>f->x) f->x=f->x+step<limit ? f->x+step : limit;
            if(f->x>=limit) *left=1;
        } else {
            limit+=duel.minimum_gap;
            if(limit<duel.left_wall) limit=duel.left_wall;
            if(limit<f->x) f->x=f->x-step>limit ? f->x-step : limit;
            if(f->x<=limit) *left=1;
        }
        if(!--*left) mof_combat.brake[p]=4;
        return *left<2 ? keys&48 : 0;
    }
    return keys;
}
