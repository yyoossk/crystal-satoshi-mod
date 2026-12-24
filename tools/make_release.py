"""Make the release IPS files and check them.
   usage: python3 make_release.py PHASE        (e.g. 144: uses ../build/p144.gbc and ../build/p144_mbc5.gbc)
   The IPS files are made against the original ROM (../crystal/Pocket Monsters - Crystal Version (Japan).gbc),
   written to ../run/release/ポケットモンスター クリスタル カントー＆ジョウト/, applied again and compared; CRC32 and SHA-1 are printed.
   Then make the zip with: cd ../run/release && python3 jpzip.py OUT.zip . "ポケットモンスター クリスタル カントー＆ジョウト" """
import sys, os, zlib, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import ips

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(HERE, '..', 'crystal', 'Pocket Monsters - Crystal Version (Japan).gbc')
NAME = 'ポケットモンスター クリスタル カントー＆ジョウト'
OUT = os.path.join(HERE, '..', 'run', 'release', NAME, NAME)


def apply(base, d):
    r = bytearray(base); i = 5
    while d[i:i + 3] != b'EOF':
        off = int.from_bytes(d[i:i + 3], 'big'); n = int.from_bytes(d[i + 3:i + 5], 'big'); i += 5
        if n == 0:
            n = int.from_bytes(d[i:i + 2], 'big'); b = bytes([d[i + 2]]) * n; i += 3
        else:
            b = d[i:i + n]; i += n
        if off + n > len(r): r.extend(b'\0' * (off + n - len(r)))
        r[off:off + n] = b
    return bytes(r)


def main(phase):
    o = open(ORIG, 'rb').read()
    for g, suffix in [('p%s' % phase, ''), ('p%s_mbc5' % phase, '（時計機能なし版）')]:
        new = open(os.path.join(HERE, '..', 'build', g + '.gbc'), 'rb').read()
        d = bytes(ips(o + b'\0' * (len(new) - len(o)), new))
        if len(apply(o, d)) < len(new):          # the trailing zero bytes: one record for the last byte keeps the size
            e = len(new) - 1
            d = d[:-3] + e.to_bytes(3, 'big') + b'\0\1' + new[-1:] + b'EOF'
        assert apply(o, d) == new
        open(OUT + suffix + '.ips', 'wb').write(d)
        print(g, '%08X' % zlib.crc32(new), hashlib.sha1(new).hexdigest())


if __name__ == '__main__':
    main(sys.argv[1])
