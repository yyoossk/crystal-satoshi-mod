"""Phase 150 part: people added to outdoor maps after phase 95 whose picture is not in their map group's sprite list
 (05:44A9, 23 ids; a town / route loads only that list), so they did not show up: the Pewter City old man of the
 Silver Wing (phase 145, $2F) and Route 14's trade (phase 146, Kim: $29).  Found while checking the feature kit's
 Ver.1.8.1 report (walking people drawn as the player after a map connection: not happening here, phases 89 / 95 and
 the MOD's Fw_Prepare / Fw_MapSpritesOK / Fw_Remap already cover it; checked on all 144 connections).
 As phase 95 for the MOD's own ids: a missing id takes the place of an entry no outdoor map of the group(s) using the
 list needs (or of a repeated one)."""
from lib import fo
import build_phase17 as P17
from build_phase17 import US, attrs, parse_events


def apply(rom, log):
    u = US.get(); G = u.groups(); tab = fo(*P17.OUTDOOR_SPRITES_PTR)
    ng = len(G) - 1
    def lp_of(gi): return fo(5, rom[tab + 2 * gi] | rom[tab + 2 * gi + 1] << 8)
    def used_of(gi):
        used = set()
        for k in range((G[gi + 1] - G[gi]) // 9):
            hdr = G[gi] + 9 * k
            if rom[hdr + 2] not in (1, 2): continue
            a = attrs(rom, hdr); ev = parse_events(rom, a['scbank'], a['events'])
            used |= {o[0] for _, o in ev['objs'] if 0 < o[0] < 0xF0}
        return used
    lists = {}
    for gi in range(ng): lists.setdefault(lp_of(gi), []).append(gi)
    n = 0
    for lp, gis in sorted(lists.items()):
        used = set().union(*(used_of(gi) for gi in gis))
        lst = list(rom[lp:lp + 23])
        miss = sorted(used - set(lst))
        if not miss: continue
        new = list(lst); seen = set()
        for i, x in enumerate(lst):
            if not miss: break
            if x not in used or x in seen: new[i] = miss.pop(0)
            seen.add(x)
        assert not miss, ([g + 1 for g in gis], miss)
        rom[lp:lp + 23] = bytes(new); n += 1
        log.append('outdoor sprite list of groups %s: %s -> %s' % ([g + 1 for g in gis], bytes(lst).hex(' '),
                                                                    bytes(new).hex(' ')))
    assert n, 'nothing to do'
