import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import Bot
import hon
rom, out, g, m, x, y, frames = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
b = Bot(state='/home/claude/w/play/ng_p136.st', rom=rom, out=out); b.fs = []
ok = hon.warp_to(b, (g, m), x, y); print('warp', ok, b.where(), flush=True)
b.wait(30)
print('music id', b.peek(0xC2C0)[0], 'playing', b.peek(0xC100)[0], flush=True)
b.g.rec(out + '/a')
seen = {}
for t in range(frames // 10):
    b.wait(10)
    if t % 3 == 0:
        st = b.peek(0xC101, 0x32 * 4)
        for c in range(4):
            s = st[0x32 * c:0x32 * c + 0x32]
            on = s[3] & 1
            a = s[6] | s[7] << 8
            seen.setdefault(c, []).append((t * 10, on, s[2], a))
b.g.stop()
wv=set()
for i in range(40):
    b.wait(7); wv.add(bytes(b.peek(0xFF30,16)).hex())
print('wave ram', sorted(wv)[:6])
b.shot('end')
for c, v in seen.items():
    on = [e for e in v if e[1]]
    if not on: print('ch', c + 1, 'off'); continue
    banks = sorted(set(e[2] for e in on)); lo = min(e[3] for e in on); hi = max(e[3] for e in on)
    print('ch', c + 1, 'banks', [hex(q) for q in banks], 'addr %04X-%04X' % (lo, hi), 'samples', len(on))
