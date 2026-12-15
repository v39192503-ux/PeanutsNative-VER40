# PEANUTS: Samurai Warriors 5 (0100B28014132000): the rewriter's patches of this game's own builds. dm/tools/patch_nso.py loads every profile's patches.py and applies those of a module's
# NSO build ID; FRAME_STEP as described there ("Frame step in whole vsyncs"). Patches of Nintendo SDK module builds are in dm/tools/sdk_patches.py
from nso_asm import ADRP, B
# The game's KIDS frame task (main+0x5b0a58, once per update, the same task as Age of Calamity's main+0x166d980) waits until 1 / fps has passed since the last update (fps at time
# +0x30, csinc at main+0x5b0ca4, then a spin on GetSystemTick that runs scheduler jobs or sleeps) and steps the game clock (system +0x3398) by the update's step (time +0x18).
# The fps comes from a frame-rate object (vtable +0x40 of the task's owner, main+0x5b0bb0: its fps at +0, saved in task +0xe0 and put back when no object is set); the step is that
# object's float at +0x34 (main+0x5b0dd4), else 1 / fps (task +0xe4 bit 0) or the time that passed. Menus run with fps 60; battles set an object with fps 30 and step 1/30 s, so a
# battle ran at 30 fps with the GPU idle half the frame. The stubs run the updates at the cap: at main+0x5b0bdc (where both fps paths join, before the update's tasks and the
# wait) the wait's fps becomes the cap, the update's vsyncs (60 / cap) are marked (state +0x28) and the object's fps is kept (state +0x2c: x0 there is the pointer to it, or null);
# at main+0x5b0dd4 the object's step is scaled by its fps × vsyncs / 60 (1/30 s → 1/60 s at a 60 cap, unchanged at 30) and the vsyncs are counted (state +0x30, the host's game
# speed check). Off (target 0) both stubs run the original instructions. x16, x17, s16–s18 and the flags are dead at both sites; the function (main+0x5b0a58..0x5b127c) uses none
# of them. Stub bodies assembled with clang (NDK, --target=aarch64-linux-android)
def frame_step(ctx):
    here, emit, fs_site, fs_put, FS_STATE_OFF = ctx.here, ctx.emit, ctx.site, ctx.put, ctx.state
    fs_site(0x5b0bdc, 'e8924339'); fs_site(0x5b0dd4, '083540b9c81a00b9'); fs_site(0x1240df8, 'a96100d0')
    start = here(); emit(ADRP(16, here(), FS_STATE_OFF))
    for w in (0xbd400210,   # ldr s16,[x16]          target fps (0 = off)
              0x1e202208,   # fcmp s16,#0.0
              0x5400016d,   # b.le off (+11)
              0x1e380211,   # fcvtzs w17,s16         the cap
              0xb90032d1,   # str w17,[x22,#0x30]    the wait's fps
              0x52800788,   # mov w8,#60
              0x1ad10908,   # udiv w8,w8,w17         vsyncs per update
              0xb9002a08,   # str w8,[x16,#0x28]     this update's vsyncs (on)
              0x2a1f03e8,   # mov w8,wzr
              0xb4000040,   # cbz x0,nofps (+2)
              0xb9400008,   # ldr w8,[x0]            the frame-rate object's fps
              0xb9002e08,   # nofps: str w8,[x16,#0x2c]
              0x14000002,   # b orig (+2)
              0xb9002a1f,   # off: str wzr,[x16,#0x28]
              0x394392e8):  # orig: ldrb w8,[x23,#0xe4]
        emit(w)
    emit(B(here(), 0x5b0be0))
    fs_put(0x5b0bdc, [B(0x5b0bdc, start)], 'KIDS frame task: the wait\'s fps = the cap, vsyncs per update marked, the frame-rate object\'s fps kept (state page target fps; 0 = the game\'s own)')
    start = here(); emit(0xbd403510)   # ldr s16,[x8,#0x34]    the frame-rate object's step
    emit(ADRP(16, here(), FS_STATE_OFF))
    for w in (0xb9402a11,   # ldr w17,[x16,#0x28]    vsyncs per update (0 = off)
              0x34000191,   # cbz w17,out (+12)
              0xf9401a08,   # ldr x8,[x16,#0x30]
              0x8b314108,   # add x8,x8,w17,uxtw
              0xf9001a08,   # str x8,[x16,#0x30]     vsyncs stepped
              0xb9402e08,   # ldr w8,[x16,#0x2c]     the object's fps
              0x340000e8,   # cbz w8,out (+7)
              0x1b087e31,   # mul w17,w17,w8
              0x1e230231,   # ucvtf s17,w17
              0x52800788,   # mov w8,#60
              0x1e230112,   # ucvtf s18,w8
              0x1e321a31,   # fdiv s17,s17,s18       its fps × vsyncs / 60
              0x1e310a10,   # fmul s16,s16,s17
              0x1e260208,   # out: fmov w8,s16
              0xb9001ac8):  # str w8,[x22,#0x18]     the update's step
        emit(w)
    emit(B(here(), 0x5b0ddc))
    fs_put(0x5b0dd4, [B(0x5b0dd4, start), 0xd503201f], 'KIDS frame task: the frame-rate object\'s step × its fps × vsyncs per update / 60 (state page target fps; 0 = as the game sets it)')
    # The battle steps by a frame-rate block of its own at main+0x1e761e0 {interval, float fps, interval, fps, float fps} = {1, 60.0, 1, 60, 60.0} in menus: about 140 readers
    # (the battle's 1.0 / float fps, and the interval as a multiplier). Its writer, once per frame (main+0x1240df8, in main+0x1240a94), takes the interval from a mode
    # ([[main+0x24e6c20]+4]: 2 in battles, so 30 fps and a 1/30 s step; 3 gives 20) and sets the block to 60 / interval, then the frame's step 1 / fps. With only the two stubs
    # above, battles ran at 60 fps and twice their speed. Here the interval becomes 60 / cap (1 at a 60 cap, 2 at 30) while a target is set. x16, x17, s16 are unused in
    # the function, x9 is written by the replaced adrp, and the flags are set again (fcmp at main+0x1240e7c) before any use
    start = here(); emit(ADRP(16, here(), FS_STATE_OFF))
    for w in (0xbd400210,   # ldr s16,[x16]          target fps (0 = off)
              0x1e202208,   # fcmp s16,#0.0
              0x540000cd,   # b.le orig (+6)
              0x1e380211,   # fcvtzs w17,s16         the cap
              0x52800789,   # mov w9,#60
              0x1ad10928,   # udiv w8,w9,w17         interval = 60 / cap
              0x35000048,   # cbnz w8,orig (+2)
              0x52800028):  # mov w8,#1              (a cap above 60)
        emit(w)
    emit(ADRP(9, here(), 0x1e76000))   # orig: adrp x9, the block's page
    emit(B(here(), 0x1240dfc))
    fs_put(0x1240df8, [B(0x1240df8, start)], 'battle frame-rate block writer: interval 60 / cap instead of the mode\'s (state page target fps; 0 = the game\'s)')

FRAME_STEP = {'810cba3d7db83ec0c83c04a950f8190a': frame_step}

# How general each patch is and could be (dm/tools/docs_patches.py "Binding", listed in docs/agents/game-patches.md)
BINDING = [
    {'what': '60 fps frame step: the KIDS frame task', 'now': 'build', 'goal': 'game', 'purpose': 'frame rate',
     'why': "the game's own frame code; Age of Calamity has the same task at other offsets with other field layouts",
     'blocked': 'frame-step stubs have no function-matched form yet'},
]
