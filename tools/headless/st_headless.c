// Headless test runner for chapter tests (docs/testing.md "Story chapters, headless"): runs a ROM in
// libmgba (the WSL fork's build) with no window and no debugger, driven by a command script, so tests
// are deterministic and run faster than real time. Build and run inside WSL:
//   gcc -O2 -o /root/st_headless tools/headless/st_headless.c -I/root/mgba-build/include \
//       -I/mnt/f/MeltyCreations/tools/downloads/mgba/include -L/root/mgba-build -lmgba -Wl,-rpath,/root/mgba-build
//   /root/st_headless ROM SCRIPT [STATE]
// Script lines (numbers in C syntax; ADDR may be NAME or NAME+OFFSET for a variable set by find):
//   frames N               run N frames
//   key MASK N             hold player 1's keys MASK for N frames, then release for 4 frames
//   rec PATH | rec off     from now on write every frame's picture (PATH.rgb: 240x160 rgb24) and sound (PATH.pcm: s16le
//                          stereo 48000 Hz) until `rec off`; tools/headless/st_film.py muxes them into a video
//                          (A=1 B=2 Select=4 Start=8 Right=0x10 Left=0x20 Up=0x40 Down=0x80 R=0x100 L=0x200)
//   p2 MASK | p2 off       player 2's pad: writes 0x8000 | MASK to g_p2_remote (0x0203FF00) every frame
//   shot FILE              screenshot as PPM (convert with tools/headless/st_shots.py)
//   peek ADDR [N]          print N words;  peek8 / peek16 ADDR [N]
//   poke8 / poke16 / poke32 ADDR VALUE
//   find NAME VALUE        NAME = address of the first EWRAM word equal to VALUE (0 if none)
//   deref NAME ADDR        NAME = the word at ADDR
//   keys MASK              player 1's held keys from now on (until the next keys / key)
//   mashmap ZONE AREA MAX  press A once a second until that map is loaded
//   stepnz ADDR MAX        A on player 1's pad every 100 frames until the byte at ADDR is nonzero
//   waitnz ADDR MAX        run until the word at ADDR is nonzero (e.g. coop2.a16 0x0203FD34)
//   stepz ADDR MAX         press A on both pads every 100 frames until the byte at ADDR is 0 (a pending win)
//   mash N [F]             press A N times, F frames apart (50);  mashent NAME VTABLE MAX  ... until such an entity exists
//   ents                   list the scene entities;  findent NAME VTABLE  NAME = first entity with that vtable
//   pose SPRITE GROUP FACING FRAME [N]   hold every entity showing sprite id SPRITE in that group, facing and frame
//                          for N frames (3), re-poked each frame (+0x4C a group built in coop2.boss_rec, +0x10, +0x12 the timer)
//   entmove SPRITE DX DY   every entity showing sprite id SPRITE stands DX, DY pixels from player 1 (negative: -48)
//   drawn SPRITE           "drawn SPRITE: on the list N, drawn M": the entities showing that sprite id, and how many of them
//                          an OBJ of the frame's OAM shadow draws (at the entity's tile)
//   asidewatch on|off      after every frame, print the bodies on the aside pile when they change ("aside fN: id@x,y[v]",
//                          v = in the view: a body seen to vanish while a text box is open)
//   vramcheck              OBJ VRAM's blocks tile it end to end, every body on the list holds its own used block of its size,
//                          every OBJ in the frame's OAM shadow draws from a used block ("vramcheck ok|FAIL: N bodies, M objs")
//   bodies [TAG]           one line: the sprite id and x,y of every entity on the list and on its aside pile
//                          (+0x40C: what a text box's eviction set aside until the box closes); '-' = no sprite record
//   entrec RECORD          count the entities on that sprite record (+0x48; an actor's sprite id -> record:
//                          the table at *0x0800959C, entry id - 7)
//   map                    print the current map (zone, area, variation) and player 1's position
//   waitmap ZONE AREA MAX  run until that map is loaded (at most MAX frames)
//   flags +N -N ...        story flags now (the bank at FLAGS)
//   ssave NAME             a savestate without the cartridge save (a drop-in for mGBA's F1-F9 slots)
//   cart PATH              a battery save (.sav) into the cartridge (read-only copy), then reset
//   cartout PATH           write the cartridge's battery save to PATH (fails on this libmgba: the savedataClone slot
//                          of struct mCore differs from the headers, it prints a garbage size and FAILED: use cartrw)
//   cartrw PATH            PATH (created if missing) becomes the cartridge's writable battery file, then reset: the
//                          game's saves go into it (the release tests' .sav fixtures)
//   reset                  power-cycle the ROM; the cartridge save stays (a savestate of another build
//                          followed by reset boots this ROM with that build's EEPROM: old-save tests)
// Predefined variables: PARTY = 0x0203F000 (the party block), FLAGS = its story-flag bank, which moves with
// PARTY_SLOTS (0x0203F00C + slots * 0x1C: 0x0203F108 with 9 slots), SLOTS = the ROM's party slot count.
//   preset +N -N ...       the StoryTest preset (coop.h, 0x0203FDC0) Party_Init applies at the next Map Test
//   maptest ENTRY [VAR]    with the debug menu open: point Map Test at map entry ENTRY and press A
//   save FILE / load FILE  savestates
//   reset                  power-cycle the GBA (the save data stays: test a Continue from the title)
//   echo TEXT
//   regs                   print the CPU registers (r0-r15, cpsr): where a hang sits
//   watch ADDR MAX         step instructions until the word at ADDR changes; print pc, lr, registers, stack
//   breakpc PC MAX [HITS]  step until PC runs (HITS times); print the registers and the 8 words at r4 + 0x20
//   trace N FILE           step N instructions; write "pc count" for every pc run
//   ptrace N FILE          step N instructions; write "pc count cycles" (cycles = emulated cycles spent at that pc,
//                          ROM wait states included): tools/headless/perf_probe.py hot rolls it up by function
// The performance probe (docs/testing.md "Frame time and OAM probe"), from the emulated machine's own clock:
//   perf N [LABEL]         run N frames and print one "perf" line: game-loop ticks and lagged frames, the busiest
//                          frame in CPU cycles (VBlank to the main loop's next wait, budget 280896), its average,
//                          OBJs in OAM (max, avg), the OAM shadow's fullest frame, the worst scanline's OBJ cost
//                          against the hardware's limit and how many OBJs that limit cut, the entity list's largest
//                          count and its largest fall in one frame (a text box's eviction takes many at once)
//   perfstart / perfstop [LABEL]   the same line over whatever commands run in between (a scene with A mashed)
//   perflog FILE | perflog off   one line per frame during `perf` ("frame busy vcount objs linecost cut ents")
//   oam                    the OBJs the last frame showed: index, x, y, size, tile
//   vram [all]             OBJ VRAM's largest free block and how many bytes are free (the 64-byte-block allocator);
//                          with `all` every block in address order and the entity holding it
#include <mgba/core/core.h>
#include <mgba/core/log.h>
#include <mgba/internal/arm/arm.h>
#include <mgba/core/serialize.h>
#include <mgba/core/timing.h>
#include <mgba-util/vfs.h>
#include <mgba/core/blip_buf.h>
#include <ctype.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>

static struct mCore *core;
static color_t *video;
static unsigned vw, vh;
static int p2_on;
static unsigned p2_word;
static unsigned long frame_no;

#define MAX_VARS 24
static char var_name[MAX_VARS][32];
static unsigned var_val[MAX_VARS];
static int nvars;

static unsigned num(const char *s) {
    char name[32];
    const char *plus = strchr(s, '+');
    if (isalpha((unsigned char)s[0])) {
        size_t n = plus ? (size_t)(plus - s) : strlen(s);
        if (n >= sizeof name) n = sizeof name - 1;
        memcpy(name, s, n);
        name[n] = 0;
        for (int i = 0; i < nvars; i++)
            if (!strcmp(var_name[i], name)) return var_val[i] + (plus ? (unsigned)strtoul(plus + 1, 0, 0) : 0);
        fprintf(stderr, "unknown variable %s\n", name);
        exit(2);
    }
    return (unsigned)strtoul(s, 0, 0);
}

static void set_var(const char *name, unsigned v) {
    for (int i = 0; i < nvars; i++)
        if (!strcmp(var_name[i], name)) { var_val[i] = v; return; }
    if (nvars < MAX_VARS) { snprintf(var_name[nvars], 32, "%s", name); var_val[nvars++] = v; }
}

static void perf_frame_end(void);
static unsigned r8(unsigned a) { return core->busRead8(core, a); }
static unsigned r16(unsigned a) { return core->busRead16(core, a); }
static unsigned r32(unsigned a) { return core->busRead32(core, a); }
static void w8(unsigned a, unsigned v) { core->busWrite8(core, a, v); }
static void w16(unsigned a, unsigned v) { core->busWrite16(core, a, v); }
static void w32(unsigned a, unsigned v) { core->busWrite32(core, a, v); }

// `asidewatch on`: after every frame, the bodies (entities on a sprite record) on the entity list's aside pile (+0x40C: what a
// text box's eviction set aside), printed when they change: "aside fN: id@x,y[v] ..." (v = in the camera's view: a body seen
// to vanish) and "aside fN: none" when the pile is empty of bodies again
static int aside_watch;
static unsigned aside_sig;
static void aside_frame(void) {
    unsigned tbl = r32(0x0800959C), pile = 0x03001120 + 0x40C, cnt = r32(pile), sig = 0, cam = r32(0x081DA974);
    char buf[512];
    int len = 0;
    buf[0] = 0;
    for (unsigned i = 0; i < cnt && i < 128; i++) {
        unsigned e = r32(pile + 4 + 4 * i), rec = e ? r32(e + 0x48) : 0;
        int sid = -1;
        for (int k = 0; k < 300 && rec; k++) if (r32(tbl + 4 * k) == rec) { sid = k + 7; break; }
        if (sid < 0) continue;
        int x = (int)r32(e + 0x158) >> 8, y = (int)r32(e + 0x15C) >> 8;
        int v = x >= (int)r32(cam + 12) && x < (int)r32(cam + 20) && y >= (int)r32(cam + 16) && y < (int)r32(cam + 24) + 32;
        sig = sig * 31 + (unsigned)sid * 7 + (unsigned)v + e;
        if (len < 480) len += snprintf(buf + len, sizeof buf - len, " %d@%d,%d%s", sid, x, y, v ? "v" : "");
    }
    if (sig != aside_sig) printf("aside f%lu:%s\n", frame_no, len ? buf : " none");
    aside_sig = sig;
}

// A body on a pose its record lacks (a null descriptor for its facing: the draw overwrites the heap, src/coop/wrap.c), once per
// body, pose and facing in a row: "NULLPOSE". Always on: it is a bug whether or not this run crashes.
static void null_pose_frame(void) {
    static unsigned last;
    unsigned cnt = r32(0x03001124);
    for (unsigned i = 0; i < cnt && i < 64; i++) {
        unsigned e = r32(0x03001128 + 4 * i), rec, dirs, face;
        if (e < 0x02000000 || e >= 0x02040000) continue;
        rec = r32(e + 0x48); dirs = r32(e + 0x4C); face = r32(e + 0x10) & 0xFF;
        if (rec < 0x08000000 || rec >= 0x0A000000 || dirs < rec + 0x4C || dirs >= rec + 0x4C + 16 * 32 || face > 3) continue;
        if (r32(dirs + 4 * face) >= 0x08000000) continue;
        unsigned sig = e ^ dirs * 7 ^ face;
        if (sig == last) continue;
        last = sig;
        printf("NULLPOSE frame %lu ent %u %08x rec %08x groups %u group %u facing %u%s\n", frame_no, i, e, rec, r32(rec) >> 16 & 0xFF,
               (dirs - rec - 0x4C) / 16, face, e == r32(0x0203FF08) ? " (player 2)" : "");
    }
}

static FILE *rec_v, *rec_a;
static void rec_frame(void) {
    static unsigned char row[240 * 3];
    for (unsigned y = 0; y < vh; y++) {
        for (unsigned x = 0; x < vw && x < 240; x++) {
            uint32_t c = video[y * vw + x];
            row[3 * x] = c & 0xFF; row[3 * x + 1] = (c >> 8) & 0xFF; row[3 * x + 2] = (c >> 16) & 0xFF;
        }
        fwrite(row, 1, 3 * (vw < 240 ? vw : 240), rec_v);
    }
    struct blip_t *l = core->getAudioChannel(core, 0), *r = core->getAudioChannel(core, 1);
    static short buf[4096 * 2];
    int n;
    while ((n = blip_samples_avail(l)) > 0) {
        if (n > 4096) n = 4096;
        blip_read_samples(l, buf, n, 1);
        blip_read_samples(r, buf + 1, n, 1);
        fwrite(buf, 4, n, rec_a);
    }
}
static void rec_start(const char *path) {
    char p[600];
    if (rec_v) { fclose(rec_v); fclose(rec_a); rec_v = rec_a = NULL; }
    if (!strcmp(path, "off")) { printf("rec off (frame %lu)\n", frame_no); return; }
    snprintf(p, sizeof p, "%s.rgb", path); rec_v = fopen(p, "wb");
    snprintf(p, sizeof p, "%s.pcm", path); rec_a = fopen(p, "wb");
    if (!rec_v || !rec_a) { perror(path); exit(1); }
    core->setAudioBufferSize(core, 8192);
    double rate = core->frequency(core);
    blip_set_rates(core->getAudioChannel(core, 0), rate, 48000);
    blip_set_rates(core->getAudioChannel(core, 1), rate, 48000);
    blip_clear(core->getAudioChannel(core, 0));
    blip_clear(core->getAudioChannel(core, 1));
    printf("rec %s (frame %lu)\n", path, frame_no);
}

static void run_frames(int n) {
    for (int i = 0; i < n; i++) {
        if (p2_on) w16(0x0203FF00, 0x8000 | (p2_word & 0x3FF));
        core->runFrame(core);
        frame_no++;
        perf_frame_end();
        null_pose_frame();
        if (aside_watch) aside_frame();
        if (rec_v) rec_frame();
    }
}

// super: player 1's (and player 2's) party slot on its transformed display row, when it has one, with energy to last: the next
// map load brings him in like that, as a player who transformed before a scene is (v1.0.2 crashed at Gingertown so).
static void go_super(void) {
    unsigned rows = r32(0x08001954), slot[2] = { r8(0x0203F000), r32(0x0203FF08) ? r8(0x0203FF84) : 0xFF };
    for (int i = 0; i < 2; i++) {
        if (slot[i] > 8) continue;
        unsigned c = 0x0203F00C + slot[i] * 0x1C, row = r8(c + 8), up = r8(rows + row * 0x14 + 4);
        if ((r8(rows + row * 0x14) & 1) || !(r8(rows + up * 0x14) & 1)) continue;
        w8(c + 8, up); w16(c + 4, 900); w16(c + 6, 900);
        printf("super: player %d slot %u row %u -> %u\n", i + 1, slot[i], row, up);
    }
}

static void shot(const char *path) {
    FILE *f = fopen(path, "wb");
    if (!f) { perror(path); return; }
    fprintf(f, "P6\n%u %u\n255\n", vw, vh);
    for (unsigned y = 0; y < vh; y++) {
        for (unsigned x = 0; x < vw; x++) {
            uint32_t c = video[y * vw + x];
            unsigned char px[3] = { c & 0xFF, (c >> 8) & 0xFF, (c >> 16) & 0xFF };
            fwrite(px, 1, 3, f);
        }
    }
    fclose(f);
    printf("shot %s (frame %lu)\n", path, frame_no);
}

static unsigned map_state(void) { return r32(0x083B5C78 + 0x10); }

static void print_map(void) {
    unsigned m = map_state();
    unsigned pl = r32(0x03001FA8);
    printf("map zone %u area %u var %u player %d,%d (frame %lu)\n", r8(m), r8(m + 1), r8(m + 2),
           pl ? (int)r32(pl + 0x158) >> 8 : -1, pl ? (int)r32(pl + 0x15C) >> 8 : -1, frame_no);
}

static void flag_ops(char **tok, int n, unsigned set_base, int preset) {
    int si = 0, ci = 0;
    if (preset) {
        w32(0x0203FDC0, 0x53545259);
        for (int i = 0; i < 16; i++) w16(0x0203FDC4 + 2 * i, 0xFFFF);
        for (int i = 0; i < 8; i++) w16(0x0203FDE4 + 2 * i, 0xFFFF);
    }
    for (int i = 0; i < n; i++) {
        unsigned f = (unsigned)strtoul(tok[i] + 1, 0, 0);
        if (preset) {
            if (tok[i][0] == '+' && si < 16) w16(0x0203FDC4 + 2 * si++, f);
            else if (tok[i][0] == '-' && ci < 8) w16(0x0203FDE4 + 2 * ci++, f);
        } else {
            unsigned a = set_base + f / 8, b = 1u << (f % 8);
            w8(a, tok[i][0] == '+' ? (r8(a) | b) : (r8(a) & ~b));
        }
    }
    printf("%s:", preset ? "preset" : "flags");
    for (int i = 0; i < n; i++) printf(" %s", tok[i]);
    printf("\n");
}

static void press(unsigned mask, int n) {
    core->setKeys(core, mask);
    run_frames(n);
    core->setKeys(core, 0);
    run_frames(4);
}


// ---- the performance probe -------------------------------------------------------------------------------------
// The frame time comes from the emulated clock, so it is what any mGBA runs the game at (the host only decides
// whether emulated frames reach the 60 fps cap). runFrame returns at the start of VBlank; the main loop's next
// wait for VBlank (GameLoop_Tick's FUN_08020D40: a Halt loop, its swi at GAMELOOP_WAIT_SWI, docs/engine.md) ends its
// work: the distance is the frame's CPU time, VBlank handler included. Reaching the next VBlank with no wait entered
// is a lagged frame.
#define GAMELOOP_WAIT_SWI 0x08020D6E
#define FRAME_CYCLES 280896
#define OAM_SHADOW_PTR 0x030022BC              // the stock's pointer to its 128-OBJ shadow (literal 0x081DA8FC)
static struct {
    int on, waiting;
    int ticks, frames, lag;
    int t_wake;
    long long busy_sum;
    int busy_max, busy_n, vc_at_max;
    long long obj_sum;
    int obj_max, shadow_max, line_max, cut_max, cut_frames;
    int last_busy, last_vc, have_tick;
    int ents, ents_max, drop_max;
    FILE *log;
} pf;
static void (*orig_swi16)(struct ARMCore *, int);

static void perf_wait_entered(struct ARMCore *cpu) {
    if ((cpu->cpsr.packed & 0x1F) == 0x12) return;      // inside the IRQ handler: not the main loop
    int now = mTimingCurrentTime(core->timing);
    if (!pf.waiting) {
        int busy = now - pf.t_wake;
        pf.last_busy = busy; pf.last_vc = r16(0x04000006); pf.have_tick = 1;
        if (pf.on) {
            pf.ticks++;
            pf.busy_sum += busy; pf.busy_n++;
            if (busy > pf.busy_max) { pf.busy_max = busy; pf.vc_at_max = pf.last_vc; }
            unsigned sh = r32(OAM_SHADOW_PTR); int n = 0;
            for (int i = 0; i < 128; i++) if ((r16(sh + 8 * i) & 0x300) != 0x200) n++;
            if (n > pf.shadow_max) pf.shadow_max = n;
        }
    }
    pf.waiting = 1;
}
static void perf_swi16(struct ARMCore *cpu, int imm) {
    if (imm == 2 && cpu->gprs[15] - 4 == GAMELOOP_WAIT_SWI) perf_wait_entered(cpu);
    orig_swi16(cpu, imm);
}

static const unsigned char obj_size[12][2] = {
    { 8, 8 }, { 16, 16 }, { 32, 32 }, { 64, 64 }, { 16, 8 }, { 32, 8 }, { 32, 16 }, { 64, 32 }, { 8, 16 }, { 8, 32 }, { 16, 32 }, { 32, 64 },
};
// The OBJs hardware OAM holds, by the renderer's own rule (GBAVideoRendererCleanOAM, the scanline budget in
// GBAVideoSoftwareRendererPreprocessSpriteLayer): *worst = the fullest line's cost, *cut = OBJs a line's budget cut.
static int oam_scan(int *worst, int *cut, int print) {
    int n = 0, lim = (r16(0x04000000) & 0x20) ? 954 : 1210;
    short yy[128], hh[128], cc[128];
    unsigned char dropped[128];
    for (int i = 0; i < 128; i++) {
        unsigned a = r16(0x07000000 + 8 * i), b = r16(0x07000002 + 8 * i), c = r16(0x07000004 + 8 * i);
        cc[i] = 0;
        dropped[i] = 0;
        if ((a & 0x300) == 0x200 || (a >> 14) == 3) continue;
        int w = obj_size[(a >> 14) * 4 + (b >> 14)][0], h = obj_size[(a >> 14) * 4 + (b >> 14)][1], cost = w;
        if (a & 0x100) { int d = (a >> 9) & 1; w <<= d; h <<= d; cost = 10 + w * 2; }
        int y = a & 0xFF, x = b & 0x1FF;
        if (y >= 160 && y + h < 228) continue;
        if (x >= 240 && x + w < 512) continue;
        yy[i] = (short)y; hh[i] = (short)h; cc[i] = (short)cost; n++;
        if (print) printf("  obj %3d x %3d y %3d %2dx%-2d tile %4u attr %04x %04x %04x\n", i, x >= 256 ? x - 512 : x, y, w, h, c & 0x3FF, a, b, c);
    }
    int max = 0, ncut = 0;
    for (int line = 0; line < 160; line++) {
        int cost = 0, left = lim, over = 0;
        for (int i = 0; i < 128; i++) {
            if (!cc[i]) continue;
            int y = yy[i] >= 160 ? yy[i] - 256 : yy[i];
            if (line < y || line >= y + hh[i]) continue;
            cost += cc[i];
            if (over) { dropped[i] = 1; continue; }
            left -= cc[i];
            if (left <= 0) over = 1;
        }
        if (cost > max) max = cost;
    }
    for (int i = 0; i < 128; i++) ncut += dropped[i];
    *worst = max; *cut = ncut;
    return n;
}

static void perf_frame_end(void) {
    int now = mTimingCurrentTime(core->timing);
    int missed = !pf.waiting;
    if (pf.waiting) { pf.t_wake = now; pf.waiting = 0; }
    if (!pf.on) { pf.have_tick = 0; return; }
    pf.frames++;
    if (missed) pf.lag++;
    int worst, cut, objs = oam_scan(&worst, &cut, 0);
    pf.obj_sum += objs;
    if (objs > pf.obj_max) pf.obj_max = objs;
    if (worst > pf.line_max) pf.line_max = worst;
    if (cut > pf.cut_max) pf.cut_max = cut;
    if (cut) pf.cut_frames++;
    int ents = r32(0x03001124);                 // the list falling at once: the text box's eviction (0x0800700E)
    if (pf.ents - ents > pf.drop_max) pf.drop_max = pf.ents - ents;
    if (ents > pf.ents_max) pf.ents_max = ents;
    pf.ents = ents;
    if (pf.log) fprintf(pf.log, "%lu %d %d %d %d %d %d%s\n", frame_no, pf.have_tick ? pf.last_busy : -1, pf.have_tick ? pf.last_vc : -1, objs, worst, cut, ents, missed ? " LAG" : "");
    pf.have_tick = 0;
}

static void perf_start(void) {
    FILE *keep = pf.log;
    memset(&pf, 0, sizeof pf);
    pf.log = keep;
    pf.t_wake = mTimingCurrentTime(core->timing);
    pf.ents = r32(0x03001124);
    pf.on = 1;
}

static void perf_stop(const char *label) {
    pf.on = 0;
    int avg = pf.busy_n ? (int)(pf.busy_sum / pf.busy_n) : 0;
    printf("perf %-22s frames %d ticks %d lag %d busy avg %d (%d%%) max %d (%d%%) oam max %d avg %lld shadow %d line max %d cut %d in %d frames ents max %d drop %d\n",
           label, pf.frames, pf.ticks, pf.lag, avg, avg * 100 / FRAME_CYCLES, pf.busy_max, pf.busy_max * 100 / FRAME_CYCLES,
           pf.obj_max, pf.frames ? pf.obj_sum / pf.frames : 0, pf.shadow_max, pf.line_max, pf.cut_max, pf.cut_frames, pf.ents_max, pf.drop_max);
}

static int crashes;
static void quiet_log(struct mLogger *l, int category, enum mLogLevel level, const char *fmt, va_list args) {
    (void)l; (void)category;
    if ((level & (mLOG_FATAL | mLOG_ERROR)) && strstr(fmt, "invalid address") && crashes++ < 1 && core) {
        struct ARMCore *cpu = core->cpu;   // the first jump to nowhere: who jumped
        fprintf(stderr, "CRASH at frame %lu regs:", frame_no);
        for (int i = 0; i < 16; i++) fprintf(stderr, " r%d=%08x", i, cpu->gprs[i]);
        fputc(10, stderr);
    }
    if (crashes > 3) return;
    if (level & (mLOG_FATAL | mLOG_ERROR)) { vfprintf(stderr, fmt, args); fputc(10, stderr); }
}
static struct mLogger logger = { .log = quiet_log };

int main(int argc, char **argv) {
    mLogSetDefaultLogger(&logger);
    if (argc < 3) { fprintf(stderr, "usage: st_headless ROM SCRIPT [STATE]\n"); return 1; }
    core = mCoreFind(argv[1]);
    if (!core || !core->init(core)) { fprintf(stderr, "no core for %s\n", argv[1]); return 1; }
    mCoreInitConfig(core, NULL);
    core->desiredVideoDimensions(core, &vw, &vh);
    video = calloc(vw * vh, sizeof(color_t));
    core->setVideoBuffer(core, video, vw);
    if (!mCoreLoadFile(core, argv[1])) { fprintf(stderr, "cannot load %s\n", argv[1]); return 1; }
    core->reset(core);
    {   // the party's slot count from the default-table literal (tools/romdata.py party_slots_of)
        unsigned lit = r32(0x08003EA0), slots = lit >= 0x08A00000 ? (lit + 0xA8 - 0x08A00000) / 0x1C : 6;
        set_var("PARTY", 0x0203F000);
        set_var("SLOTS", slots);
        set_var("FLAGS", 0x0203F00C + slots * 0x1C);
        printf("party slots %u, story flags at %08x\n", slots, 0x0203F00C + slots * 0x1C);
    }
    if (argc > 3) {
        struct VFile *vf = VFileOpen(argv[3], O_RDONLY);
        if (!vf || !mCoreLoadStateNamed(core, vf, SAVESTATE_SAVEDATA)) { fprintf(stderr, "cannot load state %s\n", argv[3]); return 1; }
        vf->close(vf);
    }
    {
        struct ARMCore *cpu = core->cpu;
        orig_swi16 = cpu->irqh.swi16;
        cpu->irqh.swi16 = perf_swi16;
    }
    FILE *sf = !strcmp(argv[2], "-") ? stdin : fopen(argv[2], "r");
    if (!sf) { perror(argv[2]); return 1; }
    char line[512];
    while (fgets(line, sizeof line, sf)) {
        char *hash = strchr(line, '#');
        if (hash) *hash = 0;
        char *tok[32];
        int n = 0;
        for (char *t = strtok(line, " \t\r\n"); t && n < 32; t = strtok(0, " \t\r\n")) tok[n++] = t;
        if (!n) continue;
        const char *c = tok[0];
        if (!strcmp(c, "frames")) run_frames((int)num(tok[1]));
        else if (!strcmp(c, "key")) press(num(tok[1]), n > 2 ? (int)num(tok[2]) : 6);
        else if (!strcmp(c, "p2")) { if (!strcmp(tok[1], "off")) { p2_on = 0; w16(0x0203FF00, 0); } else { p2_on = 1; p2_word = num(tok[1]); } }
        else if (!strcmp(c, "shot")) shot(tok[1]);
        else if (!strcmp(c, "rec")) rec_start(tok[1]);
        else if (!strcmp(c, "peek") || !strcmp(c, "peek8") || !strcmp(c, "peek16")) {
            unsigned a = num(tok[1]), k = n > 2 ? num(tok[2]) : 1;
            int sz = c[4] == '8' ? 1 : c[4] == '1' ? 2 : 4;
            printf("%08x:", a);
            for (unsigned i = 0; i < k; i++)
                printf(sz == 1 ? " %02x" : sz == 2 ? " %04x" : " %08x", sz == 1 ? r8(a + i) : sz == 2 ? r16(a + 2 * i) : r32(a + 4 * i));
            printf("\n");
        }
        else if (!strcmp(c, "regs")) {   // where the CPU is (a hang: run a few frames and compare)
            struct ARMCore *cpu = core->cpu;
            printf("regs:");
            for (int i = 0; i < 16; i++) printf(" r%d=%08x", i, cpu->gprs[i]);
            printf(" cpsr=%08x\n", cpu->cpsr.packed);
        }
        else if (!strcmp(c, "trace")) {   // trace N FILE: step N instructions, write "pc count" for every pc run
            static unsigned pcs[1 << 20], cnts[1 << 20];
            unsigned np = 0, k = num(tok[1]);
            struct ARMCore *cpu = core->cpu;
            for (unsigned i = 0; i < k; i++) {
                unsigned pc = cpu->gprs[15] - (cpu->cpsr.t ? 4 : 8), h = (pc * 2654435761u) >> 12, j;
                for (j = h; cnts[j] && pcs[j] != pc; j = (j + 1) & ((1 << 20) - 1)) ;
                if (!cnts[j]) { pcs[j] = pc; np++; }
                cnts[j]++;
                core->step(core);
            }
            FILE *tf = fopen(tok[2], "w");
            for (unsigned j = 0; j < (1 << 20); j++) if (cnts[j]) { fprintf(tf, "%08x %u\n", pcs[j], cnts[j]); cnts[j] = 0; }
            fclose(tf);
            printf("trace %u steps: %u pcs -> %s\n", k, np, tok[2]);
        }
        else if (!strcmp(c, "ptrace")) {   // ptrace N FILE: as trace, plus the emulated cycles spent at each pc
            static unsigned pcs[1 << 20], cnts[1 << 20];
            static unsigned long long cyc[1 << 20];
            unsigned np = 0, k = num(tok[1]);
            struct ARMCore *cpu = core->cpu;
            for (unsigned i = 0; i < k; i++) {
                unsigned pc = cpu->gprs[15] - (cpu->cpsr.t ? 4 : 8), h = (pc * 2654435761u) >> 12, j;
                for (j = h; cnts[j] && pcs[j] != pc; j = (j + 1) & ((1 << 20) - 1)) ;
                if (!cnts[j]) { pcs[j] = pc; np++; }
                cnts[j]++;
                int t0 = mTimingCurrentTime(core->timing);
                core->step(core);
                cyc[j] += (unsigned)(mTimingCurrentTime(core->timing) - t0);
            }
            FILE *tf = fopen(tok[2], "w");
            for (unsigned j = 0; j < (1 << 20); j++) if (cnts[j]) { fprintf(tf, "%08x %u %llu\n", pcs[j], cnts[j], cyc[j]); cnts[j] = 0; cyc[j] = 0; }
            fclose(tf);
            printf("ptrace %u steps: %u pcs -> %s\n", k, np, tok[2]);
        }
        else if (!strcmp(c, "perf")) { perf_start(); run_frames((int)num(tok[1])); perf_stop(n > 2 ? tok[2] : "-"); }
        else if (!strcmp(c, "perfstart")) perf_start();
        else if (!strcmp(c, "perfstop")) perf_stop(n > 1 ? tok[1] : "-");
        else if (!strcmp(c, "perflog")) {
            if (pf.log) { fclose(pf.log); pf.log = 0; }
            if (strcmp(tok[1], "off")) pf.log = fopen(tok[1], "w");
        }
        else if (!strcmp(c, "oam")) {
            int worst, cut, objs = oam_scan(&worst, &cut, 1);
            printf("oam: %d objs, worst line %d, cut %d, dispcnt %04x\n", objs, worst, cut, r16(0x04000000));
        }
        else if (!strcmp(c, "vram")) {     // the allocator's blocks (64-byte units; the list at 0x083B5348 + 8); `vram all` lists them
            unsigned list = r32(0x083B5348 + 8), id = r8(list), largest = 0, total = 0, first = id;
            for (int guard = 0; id != 0xFF && guard < 256; guard++) {
                unsigned rec = list + 0x694 + id * 10, sz = r16(rec + 4);
                total += sz;
                if (sz > largest) largest = sz;
                id = r8(rec + 8);
            }
            printf("vram: free %u bytes, largest block %u bytes\n", total * 64, largest * 64);
            if (n > 1 && first != 0xFF) {  // address order: back along +7 from any block, then forward along +6
                id = first;
                for (int guard = 0; r8(list + 0x694 + id * 10 + 7) != 0xFF && guard < 256; guard++) id = r8(list + 0x694 + id * 10 + 7);
                for (int guard = 0; id != 0xFF && guard < 256; guard++) {
                    unsigned rec = list + 0x694 + id * 10, used = r8(rec), tile = r16(rec + 2) * 2;
                    printf("  block tile %4u %6u bytes %s", tile, r16(rec + 4) * 64, used ? "used" : "free");
                    unsigned cnt = r32(0x03001124);
                    if (used) for (unsigned i = 0; i < cnt && i < 128; i++) {
                        unsigned e = r32(0x03001128 + 4 * i);
                        if (r16(e + 0xC) == tile || r16(e + 0xE) == tile) printf(" ent %u vt %08x x %d y %d", i, r32(e), (int)r32(e + 0x158) >> 8, (int)r32(e + 0x15C) >> 8);
                    }
                    printf("\n");
                    id = r8(rec + 6);
                }
            }
        }
        else if (!strcmp(c, "watch")) {   // watch ADDR MAXSTEPS: step until the word at ADDR changes; print the writer
            unsigned a = num(tok[1]), mx = num(tok[2]), v0 = r32(a), i;
            struct ARMCore *cpu = core->cpu;
            unsigned last = 0, lr = 0;
            for (i = 0; i < mx && r32(a) == v0; i++) { last = cpu->gprs[15] - (cpu->cpsr.t ? 4 : 8); lr = cpu->gprs[14]; core->step(core); }
            printf("watch %08x: %08x -> %08x after %u steps, at pc %08x lr %08x\n", a, v0, r32(a), i, last, lr);
            printf("regs:");
            for (int k = 0; k < 16; k++) printf(" r%d=%08x", k, cpu->gprs[k]);
            printf("\nstack:");
            for (int k = 0; k < 24; k++) printf(" %08x", r32(cpu->gprs[13] + 4 * k));
            printf("\n");
        }
        else if (!strcmp(c, "breakpc")) {   // breakpc PC MAXSTEPS [HITS]: print the registers each time PC runs
            unsigned bp = num(tok[1]), mx = num(tok[2]), hits = n > 3 ? num(tok[3]) : 1, h = 0, i;
            struct ARMCore *cpu = core->cpu;
            for (i = 0; i < mx && h < hits; i++) {
                if (cpu->gprs[15] - (cpu->cpsr.t ? 4 : 8) == bp) {
                    h++;
                    printf("break %08x step %u:", bp, i);
                    for (int k = 0; k < 16; k++) printf(" r%d=%08x", k, cpu->gprs[k]);
                    printf(" [r4+0x20..]:");
                    for (int k = 0; k < 8; k++) printf(" %08x", r32(cpu->gprs[4] + 0x20 + 4 * k));
                    printf("\n");
                }
                core->step(core);
            }
            printf("breakpc %08x: %u hits in %u steps\n", bp, h, i);
        }
        else if (!strcmp(c, "poke8")) w8(num(tok[1]), num(tok[2]));
        else if (!strcmp(c, "poke16")) w16(num(tok[1]), num(tok[2]));
        else if (!strcmp(c, "poke32")) w32(num(tok[1]), num(tok[2]));
        else if (!strcmp(c, "find")) {
            unsigned v = num(tok[2]), at = 0;
            for (unsigned a = 0x02000000; a < 0x02040000; a += 4) if (r32(a) == v) { at = a; break; }
            set_var(tok[1], at);
            printf("find %s = %08x\n", tok[1], at);
        }
        else if (!strcmp(c, "deref")) { set_var(tok[1], r32(num(tok[2]))); printf("deref %s = %08x\n", tok[1], r32(num(tok[2]))); }
        else if (!strcmp(c, "keys")) core->setKeys(core, num(tok[1]));
        else if (!strcmp(c, "map")) print_map();
        else if (!strcmp(c, "super")) go_super();
        else if (!strcmp(c, "ents")) {      // the entity list (0x03001120: count +4, items +8)
            unsigned cnt = r32(0x03001124);
            printf("entities %u\n", cnt);
            for (unsigned i = 0; i < cnt && i < 64; i++) {
                unsigned e = r32(0x03001128 + 4 * i);
                printf("  ent %2u %08x vt %08x x %d y %d w180 %08x hp %d\n", i, e, r32(e), (int)r32(e + 0x158) >> 8,
                       (int)r32(e + 0x15C) >> 8, r32(e + 0x180), (int)r32(e + 0x188));
            }
        }
        else if (!strcmp(c, "pose")) {      // pose SPRITE GROUP FACING FRAME [N]: every entity showing that sprite id
            // (>= 7: the record table at *0x0800959C) is held in that group, facing and frame for N frames (3): the
            // art checks' way to see a record's every frame through the game's own loader (tools/headless/art_poses.py)
            unsigned sid = num(tok[1]), g = num(tok[2]), d = num(tok[3]) & 3, f = num(tok[4]);
            unsigned hold = n > 5 ? num(tok[5]) : 3, rec = r32(r32(0x0800959C) + 4 * (sid - 7)), hit = 0;
            unsigned grp = rec + 0x4C + 0x10 * g;
            if (rec < 0x08000000 || g >= r8(rec + 2) || !r32(grp) || !r32(grp + 4) || !r32(grp + 8) || !r32(grp + 12))
                printf("pose %u g%u: no such group\n", sid, g);
            else {
                for (unsigned k = 0; k < hold; k++) {
                    unsigned cnt = r32(0x03001124);
                    hit = 0;
                    for (unsigned i = 0; i < cnt && i < 64; i++) {
                        unsigned e = r32(0x03001128 + 4 * i);
                        if (!e || r32(e + 0x48) != rec) continue;
                        // a standing body's state shows frame 0 while its timer (+0x12) is 0: a group of our own
                        // in coop2.boss_rec (0x0203FD6C, a test's scratch) whose frame 0 is the wanted frame
                        for (unsigned q = 0; q < 4; q++) w32(0x0203FD6C + 4 * q, r32(grp + 4 * q) + 12 * f);
                        w32(e + 0x4C, 0x0203FD6C); w8(e + 0x10, d); w16(e + 0x14, 0); w16(e + 0x12, 0);
                        hit++;
                    }
                    run_frames(1);
                }
                printf("pose %u g%u d%u f%u: %u bodies\n", sid, g, d, f, hit);
            }
        }
        else if (!strcmp(c, "entmove")) {   // entmove SPRITE DX DY: every entity showing that sprite id stands DX, DY
            unsigned rec = r32(r32(0x0800959C) + 4 * (num(tok[1]) - 7)), cnt = r32(0x03001124), p1 = r32(0x03001128);
            for (unsigned i = 1; i < cnt && i < 64; i++) {   // pixels from player 1 (the list's first entity)
                unsigned e = r32(0x03001128 + 4 * i);
                if (!e || r32(e + 0x48) != rec) continue;
                w32(e + 0x158, r32(p1 + 0x158) + ((int)num(tok[2]) << 8));
                w32(e + 0x15C, r32(p1 + 0x15C) + ((int)num(tok[3]) << 8));
            }
        }
        else if (!strcmp(c, "drawn")) {     // drawn SPRITE: "drawn SPRITE: on the list N, drawn M" (M: an OBJ of the frame's OAM shadow at its tile)
            unsigned sid = num(tok[1]), rec = r32(r32(0x0800959C) + 4 * (sid - 7)), cnt = r32(0x03001124), on = 0, dr = 0;
            for (unsigned i = 0; i < cnt && i < 128; i++) {
                unsigned e = r32(0x03001128 + 4 * i);
                if (!e || r32(e + 0x48) != rec) continue;
                on++;
                for (unsigned o = 0; o < 128; o++) {
                    unsigned a0 = r16(0x030022BC + 8 * o), a2 = r16(0x030022BC + 8 * o + 4);
                    if ((a0 & 0x300) != 0x200 && (a2 & 0x3FF) == (r16(e + 0xC) & 0x3FF)) { dr++; break; }
                }
            }
            printf("drawn %u: on the list %u, drawn %u\n", sid, on, dr);
        }
        else if (!strcmp(c, "asidewatch")) { aside_watch = n > 1 && !strcmp(tok[1], "on"); aside_sig = 0; }
        else if (!strcmp(c, "vramcheck")) {   // OBJ VRAM's allocator and its users agree (objroom.c's repack, docs/testing.md)
            // the blocks tile OBJ VRAM end to end; every body (the stock release 0x0800678D) on the list holds a used block
            // of its own size at its tile, no two the same; every OBJ of the frame's OAM shadow draws from a used block
            unsigned list = r32(0x083B5348 + 8), id = r8(list), bad = 0, units = 0, bodies = 0, objs = 0, g;
            unsigned tiles[128];
            if (id != 0xFF) for (g = 0; r8(list + 0x694 + id * 10 + 7) != 0xFF && g < 256; g++) id = r8(list + 0x694 + id * 10 + 7);
            else id = r8(list + 0xC00);                  // nothing free: any block, then back to the first
            if (r8(list) == 0xFF) for (g = 0; r8(list + 0x694 + id * 10 + 7) != 0xFF && g < 256; g++) id = r8(list + 0x694 + id * 10 + 7);
            unsigned first = id;
            for (g = 0; id != 0xFF && g < 256; g++, id = r8(list + 0x694 + id * 10 + 6)) {
                unsigned rec = list + 0x694 + id * 10;
                if (r16(rec + 2) != units) { printf("vramcheck: block %u at %u, expected %u\n", id, r16(rec + 2), units); bad++; }
                units = r16(rec + 2) + r16(rec + 4);
            }
            if (units != 512) { printf("vramcheck: blocks end at %u units, not 512\n", units); bad++; }
            unsigned cnt = r32(0x03001124);
            for (unsigned i = 0; i < cnt && i < 128; i++) {
                unsigned e = r32(0x03001128 + 4 * i), vt = r32(e);
                if (vt + r32(vt + 28) != 0x0800678D) continue;
                unsigned tile = r16(e + 0xC), rec = list + 0x694 + r8(list + 0xC00 + (tile >> 1)) * 10;
                if (tile == 0xFFFF || !r8(rec) || r16(rec + 2) * 2 != tile || r16(rec + 4) * 64 != r16(e + 0xE)) {
                    printf("vramcheck: ent %u tile %u size %u: no block of its own\n", i, tile, r16(e + 0xE)); bad++;
                }
                for (unsigned k = 0; k < bodies && k < 128; k++) if (tiles[k] == tile) { printf("vramcheck: ent %u shares tile %u\n", i, tile); bad++; }
                if (bodies < 128) tiles[bodies] = tile;
                bodies++;
            }
            unsigned shadow = 0x030022BC;                // the OAM the frame drew, 128 x 8 bytes (hardware OAM is a frame behind)
            for (unsigned o = 0; o < 128 && cnt; o++) {      // an empty list (a fade, a modal screen) drew no shadow
                unsigned a0 = r16(shadow + 8 * o), a2 = r16(shadow + 8 * o + 4), tile = a2 & 0x3FF;
                if ((a0 & 0x300) == 0x200) continue;       // hidden
                objs++;
                unsigned used = 0;                         // the block holding that tile: walk by address
                for (g = 0, id = first; id != 0xFF && g < 256; g++, id = r8(list + 0x694 + id * 10 + 6)) {
                    unsigned rec = list + 0x694 + id * 10;
                    if (r16(rec + 2) * 2 <= tile && tile < (r16(rec + 2) + r16(rec + 4)) * 2) { used = r8(rec) ? 1 : 2; break; }
                }
                if (used != 1) { printf("vramcheck: obj %u tile %u in %s\n", o, tile, used ? "a free block" : "no block"); bad++; }
            }
            printf("vramcheck %s: %u bodies, %u objs\n", bad ? "FAIL" : "ok", bodies, objs);
        }
        else if (!strcmp(c, "bodies")) {    // bodies [TAG]: one line, the sprite ids on the list and on its aside pile (+0x40C:
            // what a text box's eviction set aside until it closes), each as id@x,y; '-' for an entity on no sprite record
            unsigned tbl = r32(0x0800959C);
            printf("bodies %s f%lu sc%u list", n > 1 ? tok[1] : "-", frame_no, r8(0x03001FDC));
            for (int pile = 0; pile < 2; pile++) {
                unsigned base = pile ? 0x03001120 + 0x40C : 0x03001124, cnt = r32(base);
                if (pile) printf(" | aside");
                for (unsigned i = 0; i < cnt && i < 128; i++) {
                    unsigned e = r32(base + 4 + 4 * i), rec = e ? r32(e + 0x48) : 0;
                    int sid = -1;
                    for (int k = 0; k < 300 && rec; k++) if (r32(tbl + 4 * k) == rec) { sid = k + 7; break; }
                    if (sid < 0) printf(" -");
                    else printf(" %d@%d,%d", sid, (int)r32(e + 0x158) >> 8, (int)r32(e + 0x15C) >> 8);
                }
            }
            printf("\n");
        }
        else if (!strcmp(c, "entrec")) {    // entrec RECORD: how many entities use that sprite record (+0x48)
            unsigned rec = num(tok[1]), cnt = r32(0x03001124), n = 0;
            for (unsigned i = 0; i < cnt && i < 64; i++) {
                unsigned e = r32(0x03001128 + 4 * i);
                if (e && r32(e + 0x48) == rec) n++;
            }
            printf("entrec %08x: %u\n", rec, n);
        }
        else if (!strcmp(c, "mashent")) {   // mashent NAME VTABLE MAX: press A once a second until such an entity exists
            unsigned v = num(tok[2]), mx = num(tok[3]), at = 0, k;
            for (k = 0; k < mx && !at; k++) {
                press(1, 6);
                run_frames(50);
                unsigned cnt = r32(0x03001124);
                for (unsigned i = 0; i < cnt && i < 0x182; i++) { unsigned e = r32(0x03001128 + 4 * i); if (r32(e) == v) { at = e; break; } }
            }
            set_var(tok[1], at);
            printf("mashent %s = %08x after %u presses\n", tok[1], at, k);
        }
        else if (!strcmp(c, "mashmap")) {  // mashmap ZONE AREA MAX: press A once a second until that map is loaded
            unsigned z = num(tok[1]), ar = num(tok[2]), mx = num(tok[3]), k;
            for (k = 0; k < mx; k++) { unsigned m = map_state(); if (r8(m) == z && r8(m + 1) == ar) break; press(1, 6); run_frames(50); }
            printf("mashmap %u %u: %s after %u presses \n", z, ar, k < mx ? "reached" : "TIMEOUT", k);
        }
        else if (!strcmp(c, "waitnz")) {   // waitnz ADDR MAX: run until the word at ADDR is nonzero
            unsigned a = num(tok[1]), mx = num(tok[2]), i;
            for (i = 0; i < mx && !r32(a); i++) run_frames(1);
            printf("waitnz %08x: %s after %u frames\n", a, i < mx ? "set" : "TIMEOUT", i);
        }
        else if (!strcmp(c, "stepz")) {   // stepz ADDR MAX: A on both pads (player 1's only after `p2 off`) every 100 frames until the byte at ADDR is 0
            unsigned a = num(tok[1]), mx = num(tok[2]), k, was_on = p2_on, was = p2_word;
            for (k = 0; k < mx && r8(a); k++) {
                if (was_on) p2_word = was | 1;   // after `p2 off` (one-player tests) player 2's pad stays away
                press(1, 6);
                p2_on = was_on; p2_word = was;
                if (!p2_on) w16(0x0203FF00, 0);
                run_frames(94);
            }
            printf("stepz %08x: %s after %u steps (frame %lu)\n", a, k < mx ? "zero" : "TIMEOUT", k, frame_no);
        }
        else if (!strcmp(c, "stepnz")) {   // stepnz ADDR MAX: A on player 1's pad every 100 frames until the byte at ADDR is set
            unsigned a = num(tok[1]), mx = num(tok[2]), k;
            for (k = 0; k < mx && !r8(a); k++) { press(1, 6); run_frames(94); }
            printf("stepnz %08x: %s after %u steps (frame %lu)\n", a, k < mx ? "set" : "TIMEOUT", k, frame_no);
        }
        else if (!strcmp(c, "mash")) { unsigned k = num(tok[1]); for (unsigned i = 0; i < k; i++) { press(1, 6); run_frames(n > 2 ? (int)num(tok[2]) : 50); } }
        else if (!strcmp(c, "findent")) {   // findent NAME VTABLE: the first listed entity with that vtable
            unsigned cnt = r32(0x03001124), v = num(tok[2]), at = 0;
            for (unsigned i = 0; i < cnt && i < 0x182; i++) { unsigned e = r32(0x03001128 + 4 * i); if (r32(e) == v) { at = e; break; } }
            set_var(tok[1], at);
            printf("findent %s = %08x\n", tok[1], at);
        }
        else if (!strcmp(c, "waitmap")) {
            unsigned z = num(tok[1]), ar = num(tok[2]), mx = num(tok[3]), i;
            for (i = 0; i < mx; i++) { unsigned m = map_state(); if (r8(m) == z && r8(m + 1) == ar) break; run_frames(1); }
            printf("waitmap %u %u: %s after %u frames\n", z, ar, i < mx ? "reached" : "TIMEOUT", i);
        }
        else if (!strcmp(c, "flags")) flag_ops(tok + 1, n - 1, num("FLAGS"), 0);
        else if (!strcmp(c, "reset")) { core->reset(core); printf("reset (frame %lu)\n", frame_no); }
        else if (!strcmp(c, "preset")) flag_ops(tok + 1, n - 1, 0, 1);
        else if (!strcmp(c, "maptest")) {
            unsigned m = 0;
            for (unsigned a = 0x02000000; a < 0x0203F000; a += 4) if (r32(a) == 0x08023EE8) { m = a; break; }
            if (!m) { printf("maptest: debug menu not found\n"); continue; }
            w32(m + 8, 2);
            w32(m + 0x14, num(tok[1]));
            w32(m + 0x18, n > 2 ? num(tok[2]) : 0);
            press(1, 6);
            printf("maptest entry %u (menu %08x)\n", num(tok[1]), m);
        }
        else if (!strcmp(c, "save") || !strcmp(c, "load")) {
            struct VFile *vf = VFileOpen(tok[1], c[0] == 's' ? O_CREAT | O_TRUNC | O_RDWR : O_RDONLY);
            int ok = vf && (c[0] == 's' ? mCoreSaveStateNamed(core, vf, SAVESTATE_SAVEDATA) : mCoreLoadStateNamed(core, vf, SAVESTATE_SAVEDATA));
            if (vf) vf->close(vf);
            printf("%s %s: %s\n", c, tok[1], ok ? "ok" : "FAILED");
        }
        else if (!strcmp(c, "ssave")) {     // ssave NAME: a savestate without the cartridge save (mGBA's F1-F9 slots: never touches the .sav)
            struct VFile *vf = VFileOpen(tok[1], O_CREAT | O_TRUNC | O_RDWR);
            int ok = vf && mCoreSaveStateNamed(core, vf, 0);
            if (vf) vf->close(vf);
            printf("ssave %s: %s\n", tok[1], ok ? "ok" : "FAILED");
        }
        else if (!strcmp(c, "cart")) {      // cart PATH: a battery save (.sav, read-only copy) into the cartridge, then reset
            int ok = mCoreLoadSaveFile(core, tok[1], true);
            core->reset(core); p2_on = 0;
            printf("cart %s: %s (frame %lu)\n", tok[1], ok ? "ok" : "FAILED", frame_no);
        }
        else if (!strcmp(c, "cartrw")) {    // cartrw PATH: PATH (created if missing) becomes the cartridge's battery
                                            // file, then reset: the game's own saves write into it
            int ok = mCoreLoadSaveFile(core, tok[1], false);
            core->reset(core); p2_on = 0;
            printf("cartrw %s: %s (frame %lu)\n", tok[1], ok ? "ok" : "FAILED", frame_no);
        }
        else if (!strcmp(c, "cartout")) {   // cartout PATH: the cartridge's battery save as a .sav file
            void *buf = 0; size_t sz = core->savedataClone(core, &buf);
            struct VFile *vf = sz ? VFileOpen(tok[1], O_CREAT | O_TRUNC | O_RDWR) : 0;
            int ok = vf && vf->write(vf, buf, sz) == (ssize_t)sz;
            if (vf) vf->close(vf);
            free(buf);
            printf("cartout %s: %zu bytes %s\n", tok[1], sz, ok ? "ok" : "FAILED");
        }
        else if (!strcmp(c, "reset")) { core->reset(core); p2_on = 0; printf("reset (frame %lu)\n", frame_no); }
        else if (!strcmp(c, "echo")) { for (int i = 1; i < n; i++) printf("%s ", tok[i]); printf("\n"); }
        else fprintf(stderr, "unknown command %s\n", c);
        fflush(stdout);
    }
    core->deinit(core);
    return 0;
}
