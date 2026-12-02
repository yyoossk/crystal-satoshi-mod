"""Phase 132 part: Kanto trainers' Pokémon use Red's moves.
The Kanto trainers (phases 10-..., Red's parties) are stored as Crystal "level + species" parties, so Crystal filled
their moves from Crystal's learnsets (Misty's Starmie had Recover, etc.).  Red's trainers know the last 4 moves of the
Gen I learnset up to their level (pokered WriteMonMoves: level-1 moves, then the learnset), plus:
  gym leaders (in the gym, wGymLeaderNo): LoneMoves into the 3rd move slot of one Pokémon (Brock's Onix Bide, Misty's
  Starmie BubbleBeam, Surge's Raichu Thunderbolt, Erika's Vileplume Mega Drain, Koga's Weezing Toxic, Sabrina's
  Alakazam Psywave, Blaine's Arcanine Fire Blast, Giovanni's (gym) Rhydon Fissure);
  Elite Four: TeamMoves into the 5th Pokémon's 3rd slot (Blizzard, Fissure, Toxic, Barrier);
  champion Shigeru: Pidgeot Sky Attack, starter Fire Blast / Mega Drain / Blizzard.
Parties are matched to Red's (pokered data/trainers/parties.asm) by their exact level/species list; Pikachu-version
ones (Jessie & James) use the Pikachu version's (pokeyellow) learnsets; Johto / Crystal parties are untouched.
The parties keep their format: after ReadTrainerParty (7E:57EE "jp ComputeTrainerReward"), a hook looks the trainer
(class, id) up in a table (new bank) and overwrites wOTPartyMon<n>Moves and their PP.
"""
import re, os
from lib import *

W_OT_COUNT, W_OT_MONS, MON_LEN, MOVES_OFS, PP_OFS = 0xD2B1, 0xD2B9, 0x30, 2, 0x17
W_CLASS, W_ID = 0xD260, 0xD262
MOVES_PP = (0x10, 0x5C6E)                  # Moves + MOVE_PP, 7 bytes per move
ADDNTIMES, GETFARBYTE = 0x30CA, 0x3019
HOOK = (0x7E, 0x57EE)                     # jp ComputeTrainerReward (5939)
REWARD = 0x5939
TR_BANK, TG_REF = 0x7E, 0x2A590           # ld hl, TrainerGroups in RandomPhoneMon
NCLS = 79
ESZ = {0: 2, 1: 6, 2: 3, 3: 7}
PY = SC + '/ref/pokeyellow'


def consts(path):
    d = {}; i = 0
    for l in open(path):
        m = re.match(r'\s*const_def\s*(\S*)', l)
        if m: i = int(m.group(1).replace('$', '0x'), 0) if m.group(1) else 0; continue
        m = re.match(r'\s*const_skip\s*(\d*)', l)
        if m: i += int(m.group(1) or 1); continue
        m = re.match(r'\s*const_next\s+(\S+)', l)
        if m: i = int(m.group(1).replace('$', '0x'), 0); continue
        m = re.match(r'\s*const\s+(\w+)', l)
        if m: d[m.group(1)] = i; i += 1
    return d


class Gen1:
    def __init__(s, root):
        s.mon = consts(root + '/constants/pokemon_constants.asm')
        s.mv = consts(root + '/constants/move_constants.asm')
        txt = open(root + '/data/pokemon/evos_moves.asm').read()
        body = re.search(r'EvosMovesPointerTable:\n(.*?)\n\n', txt, re.S).group(1)
        labels = re.findall(r'dw (\w+)', body)
        s.learn = {}
        for i, lab in enumerate(labels):
            seg = re.search(r'(?m)^' + lab + r':\n(.*?)\n(?=\w)', txt + '\nX', re.S).group(1)
            parts = seg.split('; Learnset')
            s.learn[i + 1] = [(int(a), s.mv[b]) for a, b in re.findall(r'db (\d+), (\w+)', parts[1])] if len(parts) > 1 else []
        s.lv1 = {}
        bd = root + '/data/pokemon/base_stats'
        for f in os.listdir(bd):
            t = open(bd + '/' + f).read()
            d = re.search(r'db DEX_(\w+)', t).group(1)
            m = re.search(r'db (\w+), (\w+), (\w+), (\w+) ; level 1 learnset', t)
            s.lv1[d] = [s.mv[x] for x in m.groups()]

    def moves(s, name, lv):
        mv = list(s.lv1[name])
        for L, m in s.learn[s.mon[name]]:
            if L > lv: break
            if m in mv: continue
            if 0 in mv: mv[mv.index(0)] = m
            else: mv = mv[1:] + [m]
        return mv


class Gen2:
    def __init__(s):
        s.mv = consts(PC + '/constants/move_constants.asm')
        s.mon = load_consts(PC + '/constants/pokemon_constants.asm')
        txt = open(PC + '/data/pokemon/evos_attacks.asm').read()
        s.learn = {}
        for m in re.finditer(r'(?m)^(\w+)EvosAttacks:\n(.*?)(?=\n\w|\Z)', txt, re.S):
            seg = m.group(2).split('no more evolutions')[1]
            s.learn[m.group(1).upper()] = [(int(a), s.mv[b]) for a, b in re.findall(r'db (\d+), (\w+)', seg)]

    def moves(s, sid, lv):
        name = [k for k, v in s.mon.items() if v == sid][0].replace('_', '')
        mv = [0, 0, 0, 0]
        for L, m in s.learn[name]:
            if L > lv: break
            if m in mv: continue
            if 0 in mv: mv[mv.index(0)] = m
            else: mv = mv[1:] + [m]
        return mv


def red_parties(root):
    txt = open(root + '/data/trainers/parties.asm').read()
    out = {}
    for m in re.finditer(r'(?m)^(\w+Data):\n(.*?)(?=\n\w+Data:|\Z)', txt, re.S):
        ps = []
        for l in m.group(2).splitlines():
            mm = re.match(r'db\s+(.*)', l.split(';')[0].strip())
            if not mm: continue
            v = [x.strip() for x in mm.group(1).split(',')]
            if v[0] in ('$FF', '$ff'):
                v = v[1:-1]; ps.append([(int(v[i]), v[i + 1]) for i in range(0, len(v), 2)])
            else:
                ps.append([(int(v[0]), x) for x in v[1:-1]])
        out[m.group(1)] = ps
    return out


def read_parties(rom):
    tg = rom[TG_REF + 1] | rom[TG_REF + 2] << 8
    T = TR_BANK * 0x4000 + tg - 0x4000
    ptr = [TR_BANK * 0x4000 + (rom[T + 2 * g] | rom[T + 2 * g + 1] << 8) - 0x4000 for g in range(NCLS)]
    srt = sorted(set(ptr) | {T})
    out = {}
    for c in range(1, NCLS + 1):
        o = ptr[c - 1]
        if ptr.index(o) != c - 1: continue
        i = srt.index(o); end = srt[i + 1] if i + 1 < len(srt) else None
        ps = []
        while (end is not None and o < end) or (end is None and len(ps) < 40):
            if rom[o] == 0xFF: o += 1; continue
            e = rom.index(0x50, o); o = e + 1
            t = rom[o]; q = o + 1
            if t > 3: break
            mons = []
            while rom[q] != 0xFF:
                mons.append(bytes(rom[q:q + ESZ[t]])); q += ESZ[t]
            ps.append((t, mons)); o = q + 1
        out[c] = ps
    return out, [c for c in range(1, NCLS + 1) if ptr.index(ptr[c - 1]) != c - 1]


LONE = {'BrockData': (1, 1, 'BIDE'), 'MistyData': (1, 1, 'BUBBLEBEAM'), 'LtSurgeData': (1, 2, 'THUNDERBOLT'),
        'ErikaData': (1, 2, 'MEGA_DRAIN'), 'KogaData': (1, 3, 'TOXIC'), 'SabrinaData': (1, 3, 'PSYWAVE'),
        'BlaineData': (1, 3, 'FIRE_BLAST'), 'GiovanniData': (3, 4, 'FISSURE')}
TEAM = {'LoreleiData': 'BLIZZARD', 'BrunoData': 'FISSURE', 'AgathaData': 'TOXIC', 'LanceData': 'BARRIER'}
JJ_CLASS = 72


def snake(name):
    import re
    return re.sub(r'(?<=[a-z0-9])(?=[A-Z])', '_', name).upper()


def yellow_special(py):
    # Yellow's SpecialTrainerMoves: db class, id / {db mon, slot, move} / db 0
    out = {}; cur = None
    for ln in open(py + '/data/trainers/special_moves.asm'):
        ln = ln.split(';')[0].strip()
        if not ln.startswith('db '): continue
        f = [x.strip() for x in ln[3:].split(',')]
        if cur is None:
            if len(f) < 2: continue
            cur = (f[0], int(f[1])); out[cur] = []
        elif f == ['0']:
            cur = None
        else:
            out[cur].append((int(f[0]), int(f[1]), f[2]))
    return out


def crystal_parties(MON):
    # the original Crystal parties (Johto trainers keep Crystal moves even when a party happens to equal a Red one)
    groups = []; cur = party = None
    for ln in open(PC + '/data/trainers/parties.asm'):
        ln = ln.split(';')[0].strip()
        if ln.endswith('Group:'): cur = []; groups.append(cur); party = None
        elif ln.startswith('db "') and cur is not None: party = []; cur.append(party)
        elif ln.startswith('db') and party is not None:
            f = [x.strip() for x in ln[2:].split(',')]
            if f == ['-1']: party = None; continue
            if len(f) >= 2 and f[0].isdigit() and f[1] in MON: party.append((int(f[0]), MON[f[1]]))
    return {(g + 1, i + 1): tuple(pp) for g, gl in enumerate(groups) for i, pp in enumerate(gl)}


def compute(rom, log):
    MON = load_consts(PC + '/constants/pokemon_constants.asm')
    ALIAS = {'MR_MIME': 'MR__MIME', 'FARFETCHD': 'FARFETCH_D'}
    def cid(n): return MON[ALIAS.get(n, n)]
    red, yel = Gen1(PR), Gen1(PY)
    rinv = {v: k for k, v in red.mon.items()}
    cname = {}
    for k, v in red.mon.items(): cname.setdefault(cid(k) if k in MON or k in ALIAS else None, k)
    def r_name(sid): return cname[sid]
    g2 = Gen2()
    key = lambda ps: tuple((lv, cid(n)) for lv, n in ps)
    rk, yk = {}, {}
    for lab, pl in red_parties(PR).items():
        for i, p in enumerate(pl): rk.setdefault(key(p), (lab, i + 1))
    for lab, pl in red_parties(PY).items():
        for i, p in enumerate(pl): yk.setdefault(key(p), (lab, i + 1))
    ysp = yellow_special(PY); cry = crystal_parties(MON); nj = 0
    parties, aliases = read_parties(rom)
    table = []; nr = ny = nj = 0; samples = {}
    for c, ps in parties.items():
        for i, (t, mons) in enumerate(ps):
            if t != 0: continue
            k = tuple((m[0], m[1]) for m in mons)
            if cry.get((c, i + 1)) == k: nj += 1; continue
            if k in rk:
                lab, idx = rk[k]
                mv = [red.moves(r_name(s), lv) for lv, s in k]
                if lab in LONE and LONE[lab][0] == idx:
                    mv[LONE[lab][1]][2] = red.mv[LONE[lab][2]]
                if lab in TEAM and len(mv) >= 5:
                    mv[4][2] = red.mv[TEAM[lab]]
                if lab == 'Rival3Data':
                    mv[0][2] = red.mv['SKY_ATTACK']
                    last = k[-1][1]
                    mv[5][2] = red.mv[{cid('CHARIZARD'): 'FIRE_BLAST', cid('VENUSAUR'): 'MEGA_DRAIN'}.get(last, 'BLIZZARD')]
                nr += 1; src = lab
            elif k in yk or c == JJ_CLASS:
                mv = [yel.moves(r_name(s), lv) if s <= 151 else g2.moves(s, lv) for lv, s in k]
                if k in yk:
                    lab, idx = yk[k]
                    for loc, slot, m in ysp.get((snake(lab[:-4]), idx), ()):
                        if loc <= len(mv): mv[loc - 1][slot - 1] = yel.mv[m]
                ny += 1; src = 'yellow'
            else:
                continue
            table.append((c, i + 1, mv)); samples[(c, i + 1)] = (src, k, mv)
    log.append('Kanto trainer moves (Red): %d parties from Red, %d from the Pikachu version (%d Johto parties left as Crystal)' % (nr, ny, nj))
    return table, samples


def apply(rom, log):
    table, samples = compute(rom, log)
    # data: entries (class, id, dw ptr) terminated by 0; move lists
    nent = len(table)
    need = nent * 4 + 1 + sum(4 * len(mv) for _, _, mv in table) + 160
    for b in (0x94, 0x95, 0x97, 0x98):
        fs, n = bank_free_tail(rom, b)
        if n >= need + 16: break
    else:
        raise AssertionError('no bank')
    bank = b; base = fs + 16; a0 = 0x4000 + base % 0x4000
    code_len = 112
    tab_a = a0 + code_len
    data_a = tab_a + nent * 4 + 1
    tab = bytearray(); data = bytearray()
    for c, i, mv in table:
        tab += bytes([c, i]) + bytes([(data_a + len(data)) & 0xFF, (data_a + len(data)) >> 8])
        for m in mv: data += bytes(m)
    tab += b'\x00'
    def lo(v): return v & 0xFF
    def hi(v): return v >> 8
    # override routine
    c = bytearray()
    def emit(*bs): c.extend(bs)
    emit(0xFA, lo(W_CLASS), hi(W_CLASS), 0x47)                    # ld a,[class] / ld b,a
    emit(0xFA, lo(W_ID), hi(W_ID), 0x4F)                          # ld a,[id] / ld c,a
    emit(0x21, lo(tab_a), hi(tab_a))                              # ld hl,table
    loop = len(c)
    emit(0x2A, 0xA7, 0xC8)                                        # ld a,[hl+] / and a / ret z
    emit(0xB8, 0x20, 0x00)                                        # cp b / jr nz,.skip3  (patched)
    j1 = len(c) - 1
    emit(0x2A, 0xB9, 0x20, 0x00)                                  # ld a,[hl+] / cp c / jr nz,.skip2 (patched)
    j2 = len(c) - 1
    emit(0x2A, 0x66, 0x6F)                                        # ld a,[hl+] / ld h,[hl] / ld l,a
    emit(0x18, 0x00); j3 = len(c) - 1                             # jr .apply
    skip3 = len(c); emit(0x23)                                    # inc hl
    skip2 = len(c); emit(0x23, 0x23)                              # inc hl / inc hl
    emit(0x18, (loop - (len(c) + 2)) & 0xFF)                      # jr .loop
    c[j1] = (skip3 - (j1 + 1)) & 0xFF; c[j2] = (skip2 - (j2 + 1)) & 0xFF
    app = len(c); c[j3] = (app - (j3 + 1)) & 0xFF
    mvs = W_OT_MONS + MOVES_OFS
    emit(0x11, lo(mvs), hi(mvs))                                  # ld de, mon1 moves
    emit(0xFA, lo(W_OT_COUNT), hi(W_OT_COUNT), 0x47)              # ld a,[count] / ld b,a
    mon = len(c)
    emit(0xC5, 0xD5)                                              # push bc / push de
    emit(0x0E, 0x04)                                              # ld c,4
    mv_l = len(c)
    emit(0x2A, 0x12, 0x13, 0x0D, 0x20, (mv_l - (len(c) + 6)) & 0xFF)   # ld a,[hl+] / ld [de],a / inc de / dec c / jr nz
    emit(0xD1, 0xE5)                                              # pop de (moves) / push hl (data)
    emit(0x21, PP_OFS - MOVES_OFS, 0x00, 0x19)                    # ld hl,PP-Moves / add hl,de  -> PP ptr
    emit(0x0E, 0x04)                                              # ld c,4
    pp_l = len(c)
    emit(0x1A, 0x13, 0xA7, 0x28, 0x00); jz = len(c) - 1           # ld a,[de] / inc de / and a / jr z,.zero
    emit(0xE5, 0xC5, 0xD5, 0x3D)                                  # push hl / push bc / push de / dec a
    emit(0x21, lo(MOVES_PP[1]), hi(MOVES_PP[1]), 0x01, 0x07, 0x00, 0xCD, lo(ADDNTIMES), hi(ADDNTIMES))
    emit(0x3E, MOVES_PP[0], 0xCD, lo(GETFARBYTE), hi(GETFARBYTE))
    emit(0xD1, 0xC1, 0xE1)                                        # pop de / pop bc / pop hl
    zero = len(c); c[jz] = (zero - (jz + 1)) & 0xFF
    emit(0x22, 0x0D, 0x20, (pp_l - (len(c) + 4)) & 0xFF)          # ld [hl+],a / dec c / jr nz
    emit(0xE1)                                                    # pop hl (data)
    emit(0x7B, 0xC6, MON_LEN - 4, 0x5F, 0x30, 0x01, 0x14)         # ld a,e / add $2C / ld e,a / jr nc / inc d  (next mon's moves)
    emit(0xC1, 0x05, 0x20, (mon - (len(c) + 4)) & 0xFF)           # pop bc / dec b / jr nz,.mon
    emit(0xC9)
    assert len(c) <= code_len, len(c)
    blob = bytes(c) + bytes(code_len - len(c)) + bytes(tab) + bytes(data)
    assert base + len(blob) <= (bank + 1) * 0x4000
    rom[base:base + len(blob)] = blob
    # hook in bank 7E (free gap after the trainer data)
    hb, ha = HOOK
    ho = fo(hb, ha)
    assert rom[ho:ho + 3] == bytes([0xC3, lo(REWARD), hi(REWARD)]), rom[ho:ho + 3].hex()
    gap = fo(0x7E, 0x7D78)
    assert not any(rom[gap - 3:gap + 16]), rom[gap - 3:gap + 16].hex()
    stub = bytes([0x3E, bank, 0x21, lo(a0), hi(a0), 0xCF, 0xC3, lo(REWARD), hi(REWARD)])
    rom[gap:gap + len(stub)] = stub
    rom[ho:ho + 3] = bytes([0xC3, 0x78, 0x7D])
    log.append('Kanto trainer moves: %d parties, table %02X:%04X (%d bytes), hook 7E:57EE -> 7E:7D78'
               % (nent, bank, a0, len(blob)))
    return samples


if __name__ == '__main__':
    import sys
    r = bytearray(open(sys.argv[1], 'rb').read()); lg = []
    apply(r, lg); fix_checksum(r); open(sys.argv[2], 'wb').write(r); print('\n'.join(lg))
