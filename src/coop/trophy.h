// The Time Chamber's trophy hall (docs/time-chamber.md 14) and Krillin's trophy (the cave behind his level-50 barrier off
// Master Roshi's island). The hall: six statues on pedestals (Hercule and Android 16 have none: no trophy quest); a statue stands only once its
// trophy is found; A facing it and that character comes alive and fights you. trophy.c, data/story/trophy.lscript.
#pragma once
#include "coop.h"

#define TH_ZONE          15
#define TH_AREA          34      // data/maps/trophy_hall.json
#define TH_STAT          157     // a statue's fighter (bosses.c: trophy_stat, BOSS_NO_TWIN)
#define TH_STATUES       6
#define KR_FLAG_TROPHY   383     // the Krillin Trophy found (data/maps/krillin_cave.json)
#define KR_FLAG_BARRIER  384     // Krillin's barrier opened (data/maps/krillin_cliff.json)

int  trophy_stat(EnemyStat *out);                         // resolve_stat for TH_STAT (bosses.c)
int  trophy_call(s32 op, s32 a, s32 b, s32 *push);        // CoopCall 38: 1 when a value is pushed
void trophy_tick(void);                                   // every input poll (vmcall.c coop_call_tick)
void trophy_test(u32 arg, u32 arg2);                      // test command 51 (docs/ids.md)
