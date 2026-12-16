#ifdef MOF_ALIS_COMBAT
#if defined(__SDCC)
#pragma codeseg SMSBANK_COMBAT
#pragma constseg SMSBANK_COMBAT
#endif
#include <string.h>
#include "../inc/alis_magic.h"
#ifdef MOF_ALIS_FEEDBACK
#include "../inc/alis_feedback.h"
#endif
#include "alis_magic_input.inc"
#include "../inc/fighters_journey.h"
#if defined(MOF_JOURNEY) && defined(__SDCC)
#include "SMSlib.h"
#include "../inc/duel_combat.h"
extern MofDuel duel;
#include "alis_rush.inc"
#include "palma_dust.inc"
#endif
#endif
