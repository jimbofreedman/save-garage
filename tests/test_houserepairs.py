# Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The house repairs reader (engine/houserepairs.py, jimbofreedman): the five repairs of section bb410330 with the
game's labels, done or not, a save without the section, and a shape the game doesn't write.

Synthetic saves only (tests/synth.py)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import json
import unittest

import synth
import houserepairs as H

LABELS = ['Fix the railing', 'Fix the leaky roof', 'Fix the steps', 'Fix the wall', 'Paint the wall']


def _section(done, rows=None):
    if rows is None:
        rows = [{H.K_LABEL: {'$data': '0x%08x' % h}, '$0x212d5801': {'$data': '0x00000000'}, H.K_DONE: d}
                for h, d in zip(H.REPAIRS, done)]
    text = {H.SCRIPT: {'$0x%08x' % H.SEC: {H.INNER: {H.K_ROWS: rows}}}}
    return json.dumps(text, separators=(',', ':')).encode()


def _save(*sections):
    return synth.container([(0x5399d3f4, synth.code_section(0x5399d3f4, {}))] + list(sections))


class HouseRepairs(unittest.TestCase):
    def test_none_done(self):
        r = H.read(_save((H.SEC, _section([False] * 5))))
        self.assertTrue(r['present'])
        self.assertEqual([x['name'] for x in r['repairs']], LABELS)
        self.assertEqual((r['done'], r['total']), (0, 5))

    def test_some_done(self):
        r = H.read(_save((H.SEC, _section([True, False, True, False, False]))))
        self.assertEqual([x['done'] for x in r['repairs']], [True, False, True, False, False])
        self.assertEqual(r['done'], 2)
        self.assertEqual(r['task'], '449725be')

    def test_no_section(self):
        r = H.read(_save())
        self.assertFalse(r['present'])
        self.assertEqual(r['repairs'], [])

    def test_no_rows(self):
        self.assertFalse(H.read(_save((H.SEC, _section([], rows=[]))))['present'])

    def test_other_shape(self):
        rows = [{H.K_LABEL: {'$data': '0x61b2e512'}, H.K_DONE: 1}]
        self.assertEqual(H.read(_save((H.SEC, _section([], rows=rows))))['problem'], 'layout_changed')


if __name__ == '__main__':
    unittest.main()
