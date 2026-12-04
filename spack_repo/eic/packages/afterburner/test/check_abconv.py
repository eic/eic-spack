"""Read back abconv HepMC3 output with pyHepMC3 and check the beam crossing angle.

Usage: python check_abconv.py <output.hepmc> <expected number of events>
"""

import math
import sys

from pyHepMC3 import HepMC3 as hm

filename, expected_events = sys.argv[1], int(sys.argv[2])

reader = hm.ReaderAscii(filename)
events = []
while True:
    evt = hm.GenEvent()
    reader.read_event(evt)
    if reader.failed():
        break
    events.append(evt)
reader.close()
assert len(events) == expected_events, f"expected {expected_events} events, read {len(events)}"

for evt in events:
    beams = [p.momentum() for p in evt.particles() if p.status() == 4]
    assert len(beams) == 2, f"event {evt.event_number()}: {len(beams)} beam particles, expected 2"
    p1, p2 = beams
    cos = (p1.px() * p2.px() + p1.py() * p2.py() + p1.pz() * p2.pz()) / (p1.p3mod() * p2.p3mod())
    crossing_angle = math.pi - math.acos(max(-1.0, min(1.0, cos)))
    print(f"event {evt.event_number()}: crossing angle {1000 * crossing_angle:.2f} mrad")
    # nominal EIC crossing angle is 25 mrad; input beams are collinear
    assert 0.010 < crossing_angle < 0.040, f"unexpected crossing angle {crossing_angle} rad"
