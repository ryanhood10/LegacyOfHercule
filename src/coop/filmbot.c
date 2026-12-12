// Player 2 on autopilot for filming alone (FILM_BOT=1 builds only; Ryan, 2026-12-11: B-roll for the making-of,
// "I'll film alone"). Never in the play ROM: without the flag this file is empty.
//
// Player 2 counts as present (the twin rule, the co-op scaling, the HUD panel), follows player 1, and fights the
// enemy nearest to him within FILM_REACH of player 1: walks to its side, faces it, punches with A, steps out of
// its melee swings, and drops back to player 1 when his own HP is below a third. A real player 2 pad (p2_keys.py
// or the link) takes over while it sends buttons. Scenes, the solo fights, the revive and menus are untouched:
// input.c applies the pad only where a real pad would reach.
#include "coop.h"

#ifdef FILM_BOT
#define FILM_REACH  120   // px from player 1: enemies farther away are left for later
#define FILM_NEAR   28    // px: close enough to player 1, stand still
#define FILM_FAR    170   // px: farther than this (off the screen, walled off) -> appear beside player 1
// No state of its own: the party RAM's sections are laid out to the byte (coop.ld), and a test build should not move them.

static u16 toward(s32 dx, s32 dy, int slack) {
    u16 pad = 0;
    if (dx > slack) pad |= KEY_RIGHT;
    else if (dx < -slack) pad |= KEY_LEFT;
    if (dy > slack) pad |= KEY_DOWN;
    else if (dy < -slack) pad |= KEY_UP;
    return pad;
}

static u16 follow(Entity *p1, Entity *p2) {
    s32 dx = (p1->x - p2->x) >> 8, dy = (p1->y - p2->y) >> 8, d2 = dx * dx + dy * dy;
    if (d2 <= FILM_NEAR * FILM_NEAR) return 0;
    if (d2 > FILM_FAR * FILM_FAR) { p2->x = p1->x - (16 << 8); p2->y = p1->y; return 0; }
    return toward(dx, dy, 8);
}

// an enemy's melee swing in reach (control states 6, 7, 8, 10 play attack groups), as input.c's test autopilot
static int swing(const Entity *pl, const Entity *e) {
    void *st = e->ctrl_state;
    if (st != ENEMY_STATES[6] && st != ENEMY_STATES[7] && st != ENEMY_STATES[8] && st != ENEMY_STATES[10]) return 0;
    s32 dx = (pl->x - e->x) >> 8, dy = (pl->y - e->y) >> 8;
    return dx > -34 && dx < 34 && dy > -20 && dy < 20;
}

u16 film_bot_pad(void) {
    Entity *p1 = g_PlayerObject, *p2 = coop.p2;
    if (!p1 || !p2 || !p1_in_play()) return 0;
    const CharacterEntry *c = &g_Party->chars[coop.p2_slot];
    if (c->hp * 3 < c->max_hp) return follow(p1, p2);
    Entity *best = 0;
    s32 bd = 0x7FFFFFFF;
    EntityList *l = g_EntityList;
    for (int i = 0; i < l->count; i++) {
        Entity *e = l->items[i];
        if (!is_any_enemy(e) || e->hp <= 0) continue;
        s32 ax = (e->x - p1->x) >> 8, ay = (e->y - p1->y) >> 8;
        if (ax * ax + ay * ay > FILM_REACH * FILM_REACH) continue;
        s32 bx = (e->x - p2->x) >> 8, by = (e->y - p2->y) >> 8, d = bx * bx + by * by;
        if (d < bd) { bd = d; best = e; }
    }
    if (!best) return follow(p1, p2);
    s32 ex = best->x >> 8, ey = best->y >> 8, px = p2->x >> 8, py = p2->y >> 8;
    if (swing(p2, best)) return px < ex ? KEY_LEFT : KEY_RIGHT;     // step out, as a person would
    int side = px < ex ? -1 : 1;                                    // the side it is on
    s32 rx = ex - px, dy = ey - py;
    // in reach: level with it and up to 38 px off (bodies collide at about 32, so "beside" is not reachable exactly)
    int reach = dy >= -5 && dy <= 5 && rx >= -38 && rx <= 38;
    if (!reach) return toward(ex + side * 24 - px, dy, 3);
    u32 t = g_FrameCounter;
    if ((t % 20) == 0) return side < 0 ? KEY_RIGHT : KEY_LEFT;    // face it
    if ((t % 10) < 2) return KEY_A;
    return 0;
}
#endif
