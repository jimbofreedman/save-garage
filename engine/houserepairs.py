# Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The Chapter 1 house repairs at Jason's place in Key Lento (Save Garage feature module, read only).

WHERE IT LIVES (ScriptSaveBlock 24d043f2 / section bb410330, name not cracked / 45a134ec)
  17c865dc: [{ObjectiveLabel 4fadc447 ({"$data":"0x%08x"}), 212d5801 ({"$data":"0x00000000"} in every save seen),
  Completed 6b5e08c1 (bool)}], one row per repair, always these five in this order:
    61b2e512 Fix the railing, e763b972 Fix the leaky roof, 1b57da67 Fix the steps, 916b2443 Fix the wall,
    f2d17858 Paint the wall.
  The labels are the game's text (textlabels.TEXT).

WHAT THE GAME DOES (one fresh game on a PS5, a manual save after each repair, GitHub issue: house repairs)
  Each repair flips exactly one Completed false -> true, in the order the player did them (there: steps, railing,
  roof, wall, paint). Painting the wall, the last one, also adds the type-2 completion record 449725be
  (sidemissionsdata: optional, no title), so that record is the house repairs as one task. 115 distinct saves of
  three playthroughs all have the five rows, from the first save of each (none done) on.

Nothing is written: read() only reports the five rows.
"""
import json

import featurelib as fl
import textlabels

FEATURE = 'houseRepairs'
SEC = 0xbb410330
SCRIPT, INNER = '$0x24d043f2', '$0x45a134ec'
K_ROWS = '$0x17c865dc'
K_LABEL, K_DONE = '$0x4fadc447', '$0x6b5e08c1'               # ObjectiveLabel, Completed
REPAIRS = (0x61b2e512, 0xe763b972, 0x1b57da67, 0x916b2443, 0xf2d17858)
TASK = 0x449725be                                          # the completion record the last repair adds


def read(b):
    """The house repairs of this save: each repair's label and whether it is done, 'done' and 'total'. A save without
    the section (or without rows) reports present False; any other shape reports problem 'layout_changed'."""
    out = {'feature': FEATURE, 'task': fl.hexid(TASK), 'repairs': [], 'done': 0, 'total': len(REPAIRS)}
    try:
        t = fl.Save(b).text(SEC)
    except fl.money.SaveError:
        return dict(out, present=False)
    try:
        rows = json.loads(t)[SCRIPT][fl.key(SEC)][INNER][K_ROWS]
        repairs = []
        for r in rows:
            h = int(r[K_LABEL]['$data'], 16)
            if not isinstance(r[K_DONE], bool):
                raise ValueError
            repairs.append({'id': fl.hexid(h), 'name': textlabels.TEXT.get(h, fl.hexid(h)), 'done': r[K_DONE]})
    except (ValueError, KeyError, TypeError, IndexError):
        return dict(out, present=True, problem='layout_changed')
    if not repairs:
        return dict(out, present=False)
    return dict(out, present=True, repairs=repairs, done=sum(1 for r in repairs if r['done']))
