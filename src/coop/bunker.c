// Android 13's robots in Gero's bunker (zone 8 area 63; data/story/ch9_gero.lscript `ch9_bunker`, docs/story.md 4g).
// Ryan, 2026-12-22: "we could make his fight more dynamic though by having a couple of the flying robots come in ... it look
// like 13 spawns them in with an animation and a flash and 4 of those robots appear? 3 rounds of 4 robots total. take
// account the players may ignore those entirely and just go for him."
//
// CoopCall 39, 0 (the fight's start, after the record spawns): the rounds begin. A while into the fight 13 calls the first
// four: yellow rings at his feet, the power hum, a white flash, rings at four spots by the walls and the door, then the
// robots stand there in dust. When the four are down the next round comes, three in all. Nothing waits on them: when 13
// falls no more come, and CoopCall 39, 1 (his defeat scene, in its white cut) takes the ones still standing off quietly.
// The robots are stat BUNKER_ROBOT_STAT (the lab's own robot, stat 66, sprite 78) with a no-twin rule: four with two
// players too. Leaving the room (a game over, a warp) ends the rounds.
#include "coop.h"
#include "cine.h"
#include "bosses.h"
#include "revive.h"   // scene_running

#define BK_ZONE    8
#define BK_AREA    63
#define BK_ROUNDS  3
#define BK_BOTS    4
#define BK_FIRST   240      // frames into the fight before the first call
#define BK_NEXT    120      // frames after a round is cleared before the next
#define BK_CALL    24       // frames from 13's call (the rings at his feet) to the robots
#define BK_GRACE   20       // frames after a spawn before the round is counted
#define BK_MAGIC   0xB0C13013u
#define ROBOT_SPRITE 78
#define WANDER     0x083EE430u   // the stock wild-wolf wander (waves.c): the chase AI takes over near a player
#define SFX_POWER  55
#define SFX_BURST  23

enum { BK_OFF, BK_WAIT, BK_CALLING, BK_FIGHT, BK_DONE };

typedef struct BkState {
    u32 magic;
    u8 state, round, timer, spawned;   // round: rounds called so far
    Entity *bots[BK_BOTS];
} BkState;
_Static_assert(sizeof(BkState) == 8 + 4 * BK_BOTS, "BkState layout (docs/ids.md)");
BkState bunker __attribute__((section(".cine.bk"), used));

Entity *enemy_spawn_hook(const EnemyRecord *rec);   // enemies.c: twins, co-op scaling, the boss rules
Entity *enemy_of_stat(int stat);                    // enemies.c
void enemies_of_stat_remove(int stat);              // enemies.c
void boss_bars_remove(void);                        // enemies.c

// Four spots per round, on the bunker's floor (z8a63 walk map: the two bays and the fan, the door at the bottom)
static const s16 spots[BK_ROUNDS][BK_BOTS][2] = {
    { { 84, 180 }, { 262, 186 }, { 70, 296 }, { 296, 296 } },
    { { 104, 164 }, { 244, 170 }, { 208, 326 }, { 64, 250 } },
    { { 76, 212 }, { 290, 228 }, { 176, 318 }, { 240, 318 } },
};
static const u32 no_action[2] = { ENEMY_ACTION_NONE, 0 };

static int in_bunker(void) {
    const u8 *m = (const u8 *)g_MapState;
    return m && m[0] == BK_ZONE && m[1] == BK_AREA;
}
static int in_list(const void *e) {
    EntityList *l = g_EntityList;
    for (int i = 0; i < l->count; i++) if (l->items[i] == e) return 1;
    return 0;
}
static void state_check(void) {
    if (bunker.magic == BK_MAGIC) return;
    memset(&bunker, 0, sizeof bunker);
    bunker.magic = BK_MAGIC;
}
// A robot slot still holds its robot: in the list and a co-op enemy (a freed robot's address may come back as another
// object, an item drop or an EXP popup, before its slot is looked at)
static int is_bot(const Entity *e) { return e && in_list(e) && e->vtable == coop2.enemy_vtable; }
static int bots_standing(void) {
    int n = 0;
    for (int i = 0; i < BK_BOTS; i++) {
        Entity *e = bunker.bots[i];
        if (is_bot(e) && e->hp > 0) n++;
        else bunker.bots[i] = 0;
    }
    return n;
}

static void call_fx(void) {                // 13's call: rings at his feet, the hum, rings where the robots will stand
    Entity *a13 = enemy_of_stat(BUNKER13_STAT);
    if (a13) cine_fx_at(3, a13->x >> 8, a13->y >> 8);
    cine_sound(SFX_POWER);
    const s16 (*s)[2] = spots[bunker.round];
    for (int i = 0; i < BK_BOTS; i++) cine_fx_at(0, s[i][0], s[i][1]);
}

static void spawn_round(void) {
    const s16 (*s)[2] = spots[bunker.round];
    cine_flash_screen(200, 16);
    cine_sound(SFX_BURST);
    for (int i = 0; i < BK_BOTS; i++) {
        // on the map's heap (chamber.c's crew): a stock-stat enemy keeps its record's address
        struct BotRec { EnemyRecord r; const void *beh[1]; } *rec = Arena_Alloc(sizeof(struct BotRec));
        bunker.bots[i] = 0;
        if (!rec) continue;
        memset(rec, 0, sizeof *rec);
        rec->r.handler = (void *)0x0800E77Fu;
        rec->r.stat_index = BUNKER_ROBOT_STAT;
        rec->r.sprite_id = ROBOT_SPRITE;
        rec->r.x = s[i][0];
        rec->r.y = s[i][1];
        rec->r.action = (void *)no_action;
        rec->r.behaviour_count = 1;
        rec->beh[0] = (const void *)WANDER;
        Entity *e = enemy_spawn_hook(&rec->r);
        if (!e) continue;
        EntityList_Add(g_SceneTable[1], e);
        bunker.bots[i] = e;
        bunker.spawned++;
        cine_fx_at(2, s[i][0], s[i][1]);
    }
    bunker.round++;
}

// CoopCall 39 (vmcall.c): 0 the rounds begin; 1 the robots still standing and the beaten 13 leave (no more rounds); 2 -> rounds called
int bunker_call(int op) {
    state_check();
    if (op == 0) {
        memset(bunker.bots, 0, sizeof bunker.bots);
        bunker.round = 0;
        bunker.state = BK_WAIT;
        bunker.timer = BK_FIRST;
    } else if (op == 1) {
        for (int i = 0; i < BK_BOTS; i++) {
            Entity *e = bunker.bots[i];
            bunker.bots[i] = 0;
            if (!is_bot(e)) continue;
            EntityList_Broadcast(g_SceneTable[1], 0xF, e);
            EntityList_Remove(g_SceneTable[1], e, 0);
        }
        enemies_of_stat_remove(BUNKER13_STAT);    // the beaten 13's body: his actor stands in its place
        boss_bars_remove();                       // and his bar
        bunker.state = BK_DONE;
    } else if (op == 2) {
        return bunker.round;
    }
    return 0;
}

// Every input poll (coop_call_tick)
void bunker_tick(void) {
    state_check();
    if (bunker.state == BK_OFF || bunker.state == BK_DONE) return;
    if (!in_bunker()) { bunker.state = BK_OFF; return; }
    if (scene_running()) return;                    // a text box or a scene: the rounds wait
    if (!enemy_of_stat(BUNKER13_STAT)) { bunker.state = BK_DONE; return; }   // 13 is down: no more robots
    if (bunker.timer) { bunker.timer--; return; }
    switch (bunker.state) {
    case BK_WAIT:
        call_fx();
        bunker.state = BK_CALLING;
        bunker.timer = BK_CALL;
        break;
    case BK_CALLING:
        spawn_round();
        bunker.state = BK_FIGHT;
        bunker.timer = BK_GRACE;
        break;
    case BK_FIGHT:
        if (bots_standing()) break;
        if (bunker.round >= BK_ROUNDS) { bunker.state = BK_DONE; break; }
        bunker.state = BK_WAIT;
        bunker.timer = BK_NEXT;
        break;
    }
}
