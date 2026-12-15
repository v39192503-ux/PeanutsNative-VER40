# PEANUTS: Dying Light (01008C8012920000): the rewriter's patches of this game's own builds, keyed by the NSO build ID. dm/tools/patch_nso.py loads every profile's patches.py.
# Patches of Nintendo SDK module builds are in dm/tools/sdk_patches.py
CUTS = {
    # v327680 main. The engine's job scheduler (object at [main+…], 4 thread slots {0 main, 1, 2 workers, 15}) keeps a queue per priority level; a thread that waits for a job
    # group helps by taking jobs (main+0x260f94, from main+0x2632d8). A job it may not run (the job's exclude mask at +0x24 has its bit: main+0x2611c8) is put back at the
    # tail; the first such job's id is saved, and only when that id comes round again (main+0x261134, a full cycle) does it put the job back, wake the slots whose sleep flag is
    # set (main+0x261320: SignalLightEvent) and go on to the next level. Otherwise (main+0x261518) it puts the job back with no wake and pops again. When a worker takes the
    # saved job in between, the cycle never comes round: on the tablet the main thread spun there for minutes (24 million SVCs, then none) with the one job left excluding it
    # (exclude mask 1) while both workers slept in WaitLightEvent (main+0x260d20) with their flags set, having found the queue empty in the moment main held the job outside
    # it (it unlocks between its pop and its put-back). Found 2026-11-27 on Android, twice in two runs with the frame's threads on the fast cores, after 1.5 and 5 minutes.
    # The cut sends that put-back to the full-cycle path (put back, wake the sleeping slots, next level), which the loop otherwise reaches only on the full cycle: b.ne
    # main+0x26107c → b.ne main+0x261054. A race in the game's own code (open: why the Switch does not show it as often)
    '8c93b930348c978708ae9e6bc0c9cca9': [
        (0x261520, 'e1daff54', 'a1d9ff54', 'job scheduler: a job the helping thread may not run is put back with a wake of the sleeping workers (b.ne main+0x261054), not without one'),
    ],
}

# How general each patch is and could be (dm/tools/docs_patches.py "Binding", listed in docs/agents/game-patches.md)
BINDING = [
    {'what': "job scheduler: a job the helping thread may not run is put back with a wake of the sleeping workers", 'now': 'build', 'goal': 'game', 'purpose': 'race',
     'why': "the game's own job system loses the wake when a worker takes the job it counts its cycle by; only this build's main has been looked at",
     'blocked': 'one build of the game; a function-matched form would carry it over updates'},
]
