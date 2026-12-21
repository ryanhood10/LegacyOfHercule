// Two engine traps that corrupted memory, closed at the engine (players' crash reports on v1.0.2, 2026-12-21).
//
// 1. A script command for a body that is not on the map. The stock queue (0x0800E04C) walks entity + 0x150 from address 0:
//    BIOS, whose reads differ by emulator, and then writes the command wherever that led. mGBA happened to shrug it off,
//    other emulators need not: Goku's arrival posed Krillin's actor (76), which no longer stands there (Ryan, 2026-11-05: a
//    party member nobody plays is not in the scene). Such a command is now freed and dropped, the script goes on.
// 2. A pose group the body's record lacks (docs/art-audit.md 1). The draw read its frame from address 0 and copied a garbage
//    number of bytes over the heap: beating Imperfect Cell as Super Namek Piccolo (sprite 104) crashed in the scene after
//    it. Before a body is drawn, a missing pose becomes the idle one.
#include "coop.h"

typedef struct GuardLog { u16 commands, poses; u16 group, sprite_groups; const void *record; } GuardLog;
GuardLog guard_log __attribute__((section(".cine"), used));      // counts for the tests (guard_log in coop.sym)

ROM_FN(void *, Modal_Create, (void *mem), 0x0800DE21);          // mem 0: on the heap
ROM_FN(u32, Modal_Run, (void *modal), 0x0801F2F5);

typedef struct QCmd { u32 *vtable; struct QCmd *next; } QCmd;

// Cmd_Queue(batch, command, entity), 0x0800E04C, re-implemented: an entry jump
void cmd_queue_hook(u32 *batch, QCmd *cmd, Entity *e) {
    if (!cmd) return;
    if (!e) {
        ((void (*)(QCmd *, int))vslot(cmd, 0))(cmd, 1);           // its destroy, as 0x0800E078 does when one is done
        guard_log.commands++;
        return;
    }
    QCmd **p = (QCmd **)((u8 *)e + 0x150);
    while (*p) p = &(*p)->next;
    *p = cmd;
    if (!*batch) Modal_Run(Modal_Create(0));
}

static int in_memory(u32 a) { return (a >= 0x08000000 && a < 0x0A000000) || (a >= 0x02000000 && a < 0x02040000); }

static void __attribute__((used)) pose_guard(Entity *e) {
    const u8 *rec = e->sprite_record;
    const u32 *dirs = *(const u32 **)((u8 *)e + 0x4C);
    if (!in_memory((u32)rec) || (in_memory((u32)dirs) && e->facing < 4 && in_memory(dirs[e->facing]))) return;
    guard_log.poses++;
    guard_log.group = (u16)(((u32)dirs - (u32)rec - 0x4C) >> 4);
    guard_log.sprite_groups = rec[2];
    guard_log.record = rec;
    if (e->facing > 3) e->facing = 0;
    *(const u32 **)((u8 *)e + 0x4C) = (const u32 *)(rec + 0x4C);  // group 0: every body has it
    *(u16 *)((u8 *)e + 0x14) = 0;                                 // its first frame
}

// 0x08007A84 (every body class's "is it on screen", called before its draw): the guard, then the stock function from its
// fifth instruction (r3 is free there)
__attribute__((naked)) void body_visible_hook(void) {
    __asm__(".syntax unified\n"
            "push {r0-r2, lr}\n"
            "bl pose_guard\n"
            "pop {r0-r2}\n"
            "pop {r3}\n"
            "mov lr, r3\n"
            "push {r4-r7}\n"
            "ldrb r2, [r0, #16]\n"
            "ldr r1, [r0, #76]\n"
            "sub sp, #8\n"
            "ldr r3, =0x08007A8D\n"
            "bx r3\n"
            ".ltorg\n");
}
