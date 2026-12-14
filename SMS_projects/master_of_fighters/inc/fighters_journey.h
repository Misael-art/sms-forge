#ifndef MOF_JOURNEY_H
#define MOF_JOURNEY_H
/* The new matchup profile replaces the legacy static VS in cartridge page 60. */
#if defined(MOF_ALIS_MATCHUP) && MOF_ALIS_MATCHUP == 2
#define MOF_JOURNEY 60u
void mof_faceoff(void);
void mof_round_call(void);
#endif
#endif
