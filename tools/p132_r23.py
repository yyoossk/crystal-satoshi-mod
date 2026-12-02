"""Phase 132 part: Route 23 (Red's long road, phase 24).  Its two bottom block rows are the top of the gate building, drawn
with palette 6 = the roof palette.  Crystal sets the roof palette per map group (RoofPals 02:7526, 8 bytes per group:
day 2 colours, night 2 colours); group 16 (Route 23) has a grey one, so the gate's roof looked like a grey floor (seen for
a moment when the Blue Badge guard talks right after entering, before the place-name sign hides it otherwise).
As in the Pikachu full-color hack, the roof is purple (day 107C / 640A, the same colours; night a darker purple)."""
from lib import *

ROOF_PALS = 0x7526
GROUP = 16
OLD = bytes.fromhex('b556ad35' '6b4de730')
NEW = bytes.fromhex('107c' '0a64' '0c54' '0640')


def apply(rom, log):
    o = fo(2, ROOF_PALS) + 8 * GROUP
    assert rom[o:o + 8] == OLD, rom[o:o + 8].hex()
    rom[o:o + 8] = NEW
    log.append('Route 23 (group %d) roof palette: purple as in the Pikachu full-color hack (02:%04X)' % (GROUP, 0x4000 + o % 0x4000))
