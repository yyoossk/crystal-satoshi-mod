#!/usr/bin/env python3
"""Phase 142 (Tyo's report on Ver.1.4.11):
 parts (p142_*.py):
  gate : Route 22 gate: the Boulder Badge check stops you beside the guard (row 2), not one step before
  silph: Silph Co. stairs / elevators warp when stepped on (not by bumping the north wall); 9F nap heals with the flash and music;
         7F Gary walks away; 5F report fits the Lv37 trade evolutions; 6F scientist named タクヤ (not タケシ)
  misc : Dojo master's words give both Pokémon; Celadon old man teaches Softboiled on the spot (no Crystal TM41); Safari Zone dark at night
  dex  : Pokédex evolution page hides Johto evolutions before Johto; the trainer card's Kanto page shows Koga's / Sabrina's badges right
  icons: following sprites: white dots off non-eye spots, Geodude line eyes, Porygon / Lapras fronts and Porygon's colours;
         Fly map / flight icons get a white underlay (asm/flyunder.asm)
  dteam: Double Team splits the overlapped 6th tile row line by line too (asm/dteam.asm)
usage: build_phase142.py IN.gbc OUT.gbc OUT.ips
"""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['p142_gate', 'p142_silph', 'p142_misc', 'p142_dex', 'p142_icons', 'p142_dteam']


def main():
    src, outrom, outips = sys.argv[1:4]
    only = os.environ.get('P142_ONLY')
    orig = open(JP_BASE, 'rb').read()
    rom = bytearray(open(src, 'rb').read()); log = []
    for p in PARTS:
        if only and p not in only: continue
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), p + '.py')):
            importlib.import_module(p).apply(rom, log)
        else:
            log.append('(missing part %s)' % p)
    fix_checksum(rom)
    open(outrom, 'wb').write(rom)
    o2 = orig + bytes(len(rom) - len(orig))
    p = ips(o2, bytes(rom))
    p = p[:-3] + (len(rom) - 1).to_bytes(3, 'big') + (1).to_bytes(2, 'big') + rom[-1:] + b'EOF'
    open(outips, 'wb').write(p)
    sys.stdout.write('\n'.join(log) + '\n')


if __name__ == '__main__':
    main()
