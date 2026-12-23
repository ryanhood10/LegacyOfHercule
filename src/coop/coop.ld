/* New code goes into the second 8 MiB of a padded 16 MiB ROM; globals into the top of EWRAM, which
   tools/patch_rom.py keeps out of the game's heap (Arena_Init size patch). */
ENTRY(idle_update_hook)
EXTERN(item_menu_handler walk_update diag_update input_poll_hook hud_draw_hook hud_update_hook hud_destroy_hook g_p2_remote g_p1_remote
       dash_update_hook ctrl_8277_hook ctrl_85ad_hook entity_list_update_hook camera_follow_hook
       exp_award_hook enemy_spawn_hook damage_calc_hook ai_speed8_create_hook ai_speed4_create_hook
       bossbar_create_hook camera_shake_hook vm_coop_call coop2 sprite_emit_hook player_msg_hook p1_take_damage_hook hercule_awaken
       g_party_block party_init_hook party_add_exp_hook flag_test_hook flag_set_hook flag_clear_hook flag_cond_hook
       vm_counter_get_hook vm_counter_dec_hook vm_counter_sub_hook item_use_hook vm_seen_hook
       save_game_hook load_slot_hook write_slot_hook save_menu_load_hook save_menu_any_hook save_menu_saved_hook
       save_menu_location_hook save_menu_count_hook save_menu_member_in_party_hook save_menu_member_selectable_hook
       save_menu_active_pos_hook save_menu_member_sprite_hook save_menu_set_active_hook save_menu_erase_hook save_menu_start_hook
       switch_view switch_create_hook switch_next_hook switch_prev_hook switch_select_hook switch_arrows_hook switch_update_hook
       hercule_punch_ready hercule_punch_use hercule_kick_ready hercule_kick_use hercule_megaton_ready hercule_megaton_use hercule_taunt_ready hercule_taunt_use hercule_gun_ready hercule_gun_use world_update_hook status_open_hook ssj_ready ssj_use ssj_death_enter ssj_transform_done ssj_transform_update ssj_detransform_done ssj_class_update ssj_base_update form_update_drain form_update_heal herc_ssj_icon_0 herc_ssj_icon_1 herc_gun_icon_0 herc_gun_icon_1 sprite_index display_rows display_row_count ssj_record
       ui_strings portrait_module status_module status_title_hook status_pages_hook status_draw_hook
       vm_push_active_hook vm_push_name_hook vm_push_caps_hook kiblast_spawn_hook map_variation_hook obj_make_room_hook krillin_rush_ready krillin_rush_use krillin_shock_ready
       krillin_shock_use krillin_disc_ready krillin_disc_use kr_disc_icon_0 kr_disc_icon_1 kr_state krillin_record
       a16_rocket_ready a16_rocket_use a16p_record ssj2_burst_ready ssj2_burst_use ssj2_record tny_steal_ready tny_steal_use
       trigger_scan_hook trigger_takes_a_hook agency_item_msg vm_fly_hook vm_warp_hook
       map_visit_set_hook map_visit_test_hook g_map_visits masenko_update_hook bigbang_update_hook burning_update_hook kame_update_hook sbc_update_hook spiritbomb_update_hook status_tabs_hook cmd_queue_hook body_visible_hook guard_log)

MEMORY
{
    rom   (rx)  : ORIGIN = 0x08800000, LENGTH = 0x00100000
    rom2  (r)   : ORIGIN = 0x08E00000, LENGTH = 0x00200000   /* big generated art (.rodata.art*): tools/patch_rom.py --art */
    cineram (rw) : ORIGIN = 0x0203E900, LENGTH = 0x00000100      /* the cinematic helpers' state (cine.c); the heap cap ends here */
    comboram (rw) : ORIGIN = 0x0203EA00, LENGTH = 0x00000200     /* the team combos' state (tny_combo.h) */
    tourneyram (rw) : ORIGIN = 0x0203EC00, LENGTH = 0x00000400   /* the tournament team's state (tourney.h) */
    ewram (rw)  : ORIGIN = 0x0203FF00, LENGTH = 0x00000100
    vtram (rw)  : ORIGIN = 0x0203FE00, LENGTH = 0x00000100   /* below the pinned block, above the heap */
    ewram2 (rw) : ORIGIN = 0x0203FB00, LENGTH = 0x00000300   /* co-op difficulty state (enemies.c) */
    partyram (rw) : ORIGIN = 0x0203F000, LENGTH = 0x00000B00 /* relocated party block + save-menu slot store (party.c) */
}

SECTIONS
{
    /* all our EWRAM, lowest region to the end: input.c clears it before a soft reset (a power cycle's zeroed RAM) */
    __coop_ram_start = ORIGIN(cineram);
    __coop_ram_end = ORIGIN(ewram) + LENGTH(ewram);

    .art : {
        KEEP(*(.rodata.art*))
        . = ALIGN(4);
    } > rom2

    .text : {
        *(.text*)
        *(.rodata*)
        . = ALIGN(4);
    } > rom

    .coop (NOLOAD) : {
        KEEP(*(.coop.0))
        KEEP(*(.coop.0p1))
        . = ALIGN(4);
        KEEP(*(.coop.1))
    } > ewram

    .coopvt (NOLOAD) : {
        KEEP(*(.coop.vt))
    } > vtram

    .coop2 (NOLOAD) : {
        KEEP(*(.coop2))
    } > ewram2

    .party (NOLOAD) : {
        KEEP(*(.party))
        KEEP(*(.party.kr))   /* krillin.c state, after the pinned party block */
        KEEP(*(.party.wv))   /* waves.c state (Time Chamber training) */
        KEEP(*(.party.cg))   /* cellgames.c state (the Cell Games' solo fights) */
        KEEP(*(.party.s13))  /* super13.c state (Super Android 13) */
        KEEP(*(.party.rv))   /* revive.c state (a downed partner) */
        KEEP(*(.party.ui))   /* small text buffers (the Cell Games' one-player title card) */
        KEEP(*(.party.cp))   /* companion.c state (old Hercule following player 1 in the prologue) */
        KEEP(*(.party.xp))   /* exp.c: the last hit per enemy (kill EXP to that player) */
        KEEP(*(.party.bv))   /* cellgames.c: the capped beams' vtable copy (last: the sections before keep their addresses) */
        KEEP(*(.party.ssj))  /* ssj.c: Super Saiyan counters, player 2's last slot (0x10) */
        KEEP(*(.party.pp))   /* the perfecting pass's story piece: the test win's record (cellgames.c, 0x10) */
    } > partyram

    .tny (NOLOAD) : {
        KEEP(*(.tny.eng))    /* engine (<= 0x240) */
        KEEP(*(.tny.ui))     /* ui (<= 0x100) */
        KEEP(*(.tny.mv))     /* moves (<= 0x80) */
        KEEP(*(.tny.gr))     /* grounds (<= 0x40) */
        KEEP(*(.tny.hp))     /* overhead HP bars (8 bytes) */
        KEEP(*(.tny.talk))   /* the fighters' dialogue (tny_talk.c, 0x58) */
        KEEP(*(.tny.cap))    /* the Rumble announcer's calls (tny_caption.c, 0x10) */
        KEEP(*(.tny.cp))     /* test command 40's state (tny_engine.c, <= 0x20) */
        KEEP(*(.tny.eq))     /* the pop-up queue (tny_engine.c, 0x10; out of TnyEng when TBracket grew: eng's later offsets stay) */
        KEEP(*(.tny.us))     /* the bracket's seats as last drawn (tny_ui_bracket.c, 0x10; out of UiState for the same reason) */
    } > tourneyram

    .combo (NOLOAD) : {
        KEEP(*(.combo.meter))  /* the meter (<= 0x80) */
        KEEP(*(.combo.cap))    /* the caption (<= 0x30) */
        KEEP(*(.combo.run))    /* the runner (<= 0x140) */
        KEEP(*(.combo.rg))     /* regen.c: the resting and ki timers (0xC of at most 0x10 bytes; ewram is full) */
        KEEP(*(.combo.pf))     /* objroom.c: OBJ VRAM's room for the text box (0x10) */
        KEEP(*(.combo.ag))     /* agency.c: player 2's agency (<= 0x40) */
        KEEP(*(.combo.ch))     /* chamber.c: the Time Chamber's state (<= 0x30) */
        KEEP(*(.combo.po))     /* popo.c: the hidden room and Mr. Popo (<= 0x30) */
        KEEP(*(.combo.st))     /* tny_engine.c: the ring's staging counts for the tests (8; docs/tournament.md 27) */
        KEEP(*(.combo.th))     /* trophy.c: the Time Chamber's trophy hall (0xC: comboram's last bytes) */
    } > comboram

    .cineram (NOLOAD) : {
        KEEP(*(.cine))       /* cine.c: the cast, the hold state, the held charge, the tests' counters (<= 0x100) */
        KEEP(*(.cine.mv))    /* mapvisit.c: the map-visit bits (0x28, after cine.c's 0x84; partyram is full) */
        KEEP(*(.cine.bk))    /* bunker.c: Android 13's robot rounds in Gero's bunker (0x18; partyram and comboram are full) */
    } > cineram

    .bss (NOLOAD) : {
        *(.bss*)
        *(COMMON)
    } > ewram

    /DISCARD/ : { *(.ARM.exidx*) *(.ARM.attributes) *(.comment) *(.data*) }
}
