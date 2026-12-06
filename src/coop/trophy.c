// The Time Chamber's trophy hall (docs/time-chamber.md 14; Ryan 2026-12-05: "only the trophies you found", every playable
// character a statue). Zone 15 area 34 (data/maps/trophy_hall.json): eight pedestals, decorations 0-7 the statues (the four
// stock trophies' stone figures from Capsule Corp's sheet, the stock Super Saiyan for Goku, tools/statueart.py's Krillin,
// Hercule and Android 16), all hidden at load; the on-load (CoopCall 38, 0) shows each whose trophy flag is set.
//
// A facing a standing statue (its trigger: CoopCall 38, 1, n, seq:th_won): the character's line, then the statue is gone and
// the character stands in front of the pedestal as a fighter (his kit from tny_kits[], his stat TH_STAT on the opponents'
// curve at the statue's rating, a boss bar). Down: his last line, he blinks out, the statue is back, and the first win
// against each pays a +3 capsule (th_won). Leaving the hall ends a fight (the map takes the body). The lines are Claude's
// drafts (DRAFT).
#include "tourney.h"
#include "trophy.h"
#include "revive.h"
#include "tny_talk.h"

#define STEP_FLAG_SHOW  0x08009741u   // step 29: decoration N shows
#define STEP_FLAG_HIDE  0x0800975Fu   // step 30: ... hides
#define FALL_FRAMES     48            // a fallen fighter lies this long before his last line (the Chamber's rooms)
#define BLINK_FRAMES    24            // ... and blinks this long before he goes
#define SIDE_STEP       36            // px beside the pedestal's front where the fighter stands
#define HALL_X1         16            // the hall's floor, x (240 px wide, a tile of wall each side)
#define HALL_X2         224

Entity *enemy_spawn_hook(const EnemyRecord *rec);
BossBar *bossbar_create_hook(void *mem, Entity *e, int lo, int hi);
int flag_test_hook(PartyState *p, u32 id);
void flag_set_hook(PartyState *p, u32 id);
Entity *tny_moves_statue_spawn(int fighter, s32 x, s32 y, int stat);   // tny_moves.c
int tny_rating_stat(int rating, EnemyStat *out);                       // tny_engine.c
ROM_FN(void, VM_SetActiveCharacterNoReset, (s32 *stack), 0x0800A681);   // step: player 1 plays a slot (a16player.c)

#define ITEM_STR3 3
#define ITEM_PWR3 6
#define ITEM_END3 9

typedef struct Statue {
    u8 fighter;                 // TF_*
    u16 flag;                   // the trophy: the statue stands once it is set
    u16 first;                  // the first win paid
    s16 x, y;                   // where the fighter stands (in front of the pedestal)
    s16 rating;                 // on the opponents' curve (tny_engine.c opp_curve; the Chamber's rooms are 330-390 + 25 a light)
    u8 prize;                   // the first win's +3 capsule
    const char *open, *won;     // his lines (DRAFT)
} Statue;

// Pedestals at (8 | 56 | 152 | 200, 24 | 96) px, 32 x 32 (the hall is one screen, 240 x 160); the fighter stands 48 px below the pedestal's top, centred
static const Statue statues[TH_STATUES] = {
    { TF_GOHAN, 302, 525, 24, 72, 360, ITEM_STR3,
      "GOHAN: Mr. Piccolo always told me never to hold back.\x0b" "So I won't!",
      "GOHAN: Wow... you're really strong!" },
    { TF_PICCOLO, 303, 526, 72, 72, 370, ITEM_PWR3,
      "PICCOLO: A statue of me. Hmph.\x0b" "Let's see if you earned it.",
      "PICCOLO: Not bad. Keep training." },
    { TF_VEGETA, 306, 527, 168, 72, 380, ITEM_END3,
      "VEGETA: You dare challenge the Prince of all Saiyans?\x0b" "Fine. I'll make it quick.",
      "VEGETA: Tch... A lucky win. Nothing more." },
    { TF_TRUNKS, 305, 528, 216, 72, 370, ITEM_STR3,
      "TRUNKS: I've been waiting for a real fight.\x0b" "Here I come!",
      "TRUNKS: You're the real deal. Thanks for the match." },
    { TF_GOKU, 195, 529, 24, 144, 400, ITEM_PWR3,
      "GOKU: Hey! You wanna fight? Alright!\x0b" "I'm all fired up!",
      "GOKU: Ha ha! That was great! Let's do it again sometime!" },
    { TF_KRILLIN, KR_FLAG_TROPHY, 387, 72, 144, 360, ITEM_END3,
      "KRILLIN: Me? Heh... okay.\x0b" "But don't expect me to go easy on you!",
      "KRILLIN: Ow ow ow... Okay, you win!" },
    { TF_P_HERCULE, TH_FLAG_HERCULE, 388, 168, 144, 330, ITEM_STR3,
      "HERCULE: Ha ha ha! You want a piece of the World Champ?!\x0b" "Step right up!",
      "HERCULE: That was... a warm-up! A warm-up, I tell you!" },
    { TF_P_A16, TH_FLAG_A16, 389, 216, 144, 390, ITEM_PWR3,
      "ANDROID 16: A challenger.\x0b" "Combat mode engaged.",
      "ANDROID 16: ...Well fought." },
};

enum { T_IDLE, T_TALK, T_FIGHT, T_FALL, T_WON_TALK, T_CLEAR };
typedef struct TrophyState {
    const void *won;            // th_won (the trigger's argument)
    Entity *boss;
    u8 state, timer, statue, wait;
} TrophyState;
_Static_assert(sizeof(TrophyState) <= 0xC, "docs/ids.md: .combo.th at most 0xC bytes");
static TrophyState th __attribute__((section(".combo.th")));

static int flag(u32 n) { return flag_test_hook(g_Party, n); }
static int here(void) { const u8 *m = (const u8 *)g_MapState; return m && m[0] == TH_ZONE && m[1] == TH_AREA; }
static int in_list(const Entity *e) {
    EntityList *l = g_EntityList;
    for (int i = 0; i < l->count; i++) if (l->items[i] == e) return 1;
    return 0;
}
static void step1(u32 fn, s32 a) {
    s32 st[3] = { 1, a, 0 };
    ((void (*)(s32 *))fn)(st);
}
static void statue_shown(int i, int on) { step1(on ? STEP_FLAG_SHOW : STEP_FLAG_HIDE, i); }

int trophy_stat(EnemyStat *out) {
    int i = th.statue < TH_STATUES ? th.statue : 0;
    return tny_rating_stat(statues[i].rating, out);
}

static void say(int i, const char *line) {
    const u8 face = (u8)tny_fighters[statues[i].fighter].portrait;
    tny_talk_scene(0, &face, &line, 1, 0);
}

static void fight_begin(void) {
    const Statue *s = &statues[th.statue];
    statue_shown(th.statue, 0);
    // he steps down beside the pedestal, on the side away from player 1 (who stands in front of it)
    Entity *p1 = g_PlayerObject;
    s32 x = s->x + (p1 && (p1->x >> 8) < s->x ? SIDE_STEP : -SIDE_STEP);
    if (x < HALL_X1) x = s->x + SIDE_STEP;          // the hall's walls: the other side
    if (x > HALL_X2) x = s->x - SIDE_STEP;
    th.boss = tny_moves_statue_spawn(s->fighter, x, s->y, TH_STAT);
    if (!th.boss) {                                 // no body or no heap: the statue stays
        statue_shown(th.statue, 1);
        th.state = T_IDLE;
        return;
    }
    th.boss->facing = x > s->x ? 2 : 3;             // towards the pedestal's front (2 left, 3 right)
    BossBar *bar = bossbar_create_hook(0, th.boss, 0, 100);
    if (bar) EntityList_Add(g_SceneTable[1], (Entity *)bar);
    th.state = T_FIGHT;
}

static void bars_out(void) {
    EntityList *l = g_EntityList;
    for (int i = 0; i < l->count; i++) {
        BossBar *b = (BossBar *)l->items[i];
        if (b && (b->vtable == (u32 *)BOSSBAR_VTABLE || b->vtable == coop2.bar_vtable)) b->step = -1;
    }
}

static const u8 clear_remap[256];
static void blink(Entity *e, int off) {             // through the transparent remap the Rumble's use (chamber.c blink)
    const u8 *want = off ? clear_remap : 0, *now = *(const u8 **)((u8 *)e + 0x24);
    if (now == want || (now && now != clear_remap)) return;
    *(const u8 **)((u8 *)e + 0x24) = want;
    *(u32 *)((u8 *)e + 0x20) = 0;
}

static void body_gone(void) {
    Entity *e = th.boss;
    th.boss = 0;
    if (!e || !in_list(e)) return;
    EntityList_Broadcast(g_SceneTable[1], 0xF, e);
    EntityList_Remove(g_SceneTable[1], e, 0);
}

void trophy_tick(void) {
    if (!here()) return;
    switch (th.state) {
    case T_TALK:                                    // his line, then he comes alive
        if (scene_running()) { th.wait = 1; break; }
        if (!th.wait && ++th.timer < 120) break;    // not on screen yet (a failsafe of 2 s)
        fight_begin();
        break;
    case T_FIGHT:
        if (th.boss && in_list(th.boss) && th.boss->hp > 0) break;
        th.state = T_FALL;
        th.timer = 0;
        bars_out();
        break;
    case T_FALL:
        if (scene_running() || ++th.timer < FALL_FRAMES) break;
        th.state = T_WON_TALK;
        th.timer = 0;
        th.wait = 0;
        say(th.statue, statues[th.statue].won);
        break;
    case T_WON_TALK:
        if (scene_running()) { th.wait = 1; break; }
        if (!th.wait && ++th.timer < 120) break;
        th.state = T_CLEAR;
        th.timer = 0;
        break;
    case T_CLEAR:
        th.timer++;
        if (th.boss && in_list(th.boss)) blink(th.boss, (th.timer >> 2) & 1);
        if (th.timer < BLINK_FRAMES) break;
        body_gone();
        statue_shown(th.statue, 1);
        th.state = T_IDLE;
        if (th.won) {                               // the prize, or nothing (th_won asks CoopCall 38, 2)
            u32 *action = Arena_Alloc(8);
            if (action) coop_run_sequence(action, th.won);
        }
        break;
    default:
        break;
    }
}

enum { TH_LOAD, TH_PRESS, TH_ROUTE, TH_PRIZE };
int trophy_call(s32 op, s32 a, s32 b, s32 *push) {
    switch (op) {
    case TH_LOAD:                                   // the hall's on-load: the statues of the trophies found
        memset(&th, 0, sizeof th);
        for (int i = 0; i < TH_STATUES; i++) statue_shown(i, flag(statues[i].flag));
        return 0;
    case TH_PRESS:                                  // A at statue a (b = th_won): his line, then the fight
        if (!here() || th.state != T_IDLE || a < 0 || a >= TH_STATUES || !flag(statues[a].flag)) return 0;
        th.statue = (u8)a;
        th.won = (const void *)b;
        th.state = T_TALK;
        th.timer = 0;
        th.wait = 0;
        say(a, statues[a].open);
        return 0;
    case TH_ROUTE:                                  // th_won's entry 0: 1 / 3 / 5 the first win's capsule, 7 nothing
        if (flag(statues[th.statue].first)) { *push = 7; return 1; }
        *push = statues[th.statue].prize == ITEM_STR3 ? 1 : statues[th.statue].prize == ITEM_PWR3 ? 3 : 5;
        return 1;
    case TH_PRIZE:                                  // the capsule (Step PickUpItem takes it); the first win paid
        flag_set_hook(g_Party, statues[th.statue].first);
        *push = statues[th.statue].prize;
        return 1;
    default:
        return 0;
    }
}

// Test command 51: arg 0 `cmd_arg` := state | statue << 8 | the fighter's HP << 16 (0 none); 1 the fighter's HP := arg2;
// 2 `cmd_arg` := the statues standing (bit n: statue n's trophy found); 3 party slot arg2 & 0xFF levels up to arg2 >> 8
// (one Party_AddExp: one level-up box, the stats grow as in play), `cmd_arg` := the level before; 4 player 1 plays party slot arg2
void trophy_test(u32 arg, u32 arg2) {
    switch (arg) {
    case 0: {
        s32 hp = th.boss && in_list(th.boss) ? th.boss->hp : 0;
        coop2.cmd_arg = th.state | th.statue << 8 | (u32)(hp & 0xFFFF) << 16;
        break;
    }
    case 1:
        if (th.boss && in_list(th.boss)) th.boss->hp = (s32)arg2;
        break;
    case 2: {
        u32 m = 0;
        for (int i = 0; i < TH_STATUES; i++) if (flag(statues[i].flag)) m |= 1u << i;
        coop2.cmd_arg = m;
        break;
    }
    case 3: {                                       // party slot arg2 & 0xFF up to level arg2 >> 8 (the game's own level-ups)
        int slot = (int)(arg2 & 0xFF), want = (int)(arg2 >> 8);
        if (slot >= PARTY_SLOTS) break;
        CharacterEntry *c = &g_Party->chars[slot];
        coop2.cmd_arg = Character_GetLevel(c);      // before: the level-up's box runs inside Party_AddExp
        if (want > 50) want = 50;                   // the EXP table's last level (0x08004214)
        if (want > Character_GetLevel(c)) Party_AddExp(g_Party, slot, Character_LevelExp(want) - (int)c->exp);   // one level-up
        break;
    }
    case 4: {                                       // player 1 plays party slot arg2 (the drop-in: Krillin)
        s32 st[2] = { 1, (s32)arg2 };
        VM_SetActiveCharacterNoReset(st);
        break;
    }
    default:
        break;
    }
}
