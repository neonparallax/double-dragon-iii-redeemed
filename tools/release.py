"""Build the release ROMs and BPS patches for Double Dragon III - The Rosetta Stone.

    python3 release.py 1.0                         # uses jp.nes here, writes to "builds/Release 1.0/"
    python3 release.py 1.0 --rom "Double Dragon III - The Rosetta Stone (Japan).nes" --out out

The base is the No-Intro Japanese ROM, without a header (CRC32 6AE69227). Each patch turns it into a
complete, headered game (PRG expanded to 256K, MMC3). The script writes a headered copy of the base,
jp_h.nes, next to itself (the build reads it). No ROM is included with this script.

Release patches (each one complete, applied to the original Japanese ROM):
  English Translation        the translation only
  Redeemed                   translation + checkpoints, continues and the continue counter
  Redeemed + Pit Damage      the same + a fall into a pit costs 12 health instead of the fighter
"""
import os, sys, zlib, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = 'Double Dragon III - The Rosetta Stone'
BASE_CRC = 0x6AE69227
HEADER = bytes.fromhex('4e45531a081040000000000000000000')   # iNES: 128K PRG, 128K CHR, mapper 4
RELEASE = {                                                    # variant -> name (patch and ROM)
    'TL':    '{g} (English Translation {v})',
    'TL+C':  '{g} (Redeemed {v})',
    'TL+CP': '{g} (Redeemed {v} + Pit Damage 1.0)',
}

def sums(b):
    return f'{zlib.crc32(b):08X}', hashlib.sha1(b).hexdigest()

def main():
    args = sys.argv[1:]
    if not args or args[0].startswith('--'): sys.exit(__doc__)
    ver = args[0]
    opt = lambda k, d: args[args.index(k)+1] if k in args else d
    rom = Path(opt('--rom', HERE/'jp.nes'))
    out = Path(opt('--out', HERE/'builds'/f'Release {ver}'))
    base = rom.read_bytes()
    if len(base) == 0x40010 and base[:4] == b'NES\x1a': base = base[16:]     # accept a headered dump too
    if zlib.crc32(base) != BASE_CRC:
        sys.exit(f'{rom}: CRC32 {zlib.crc32(base):08X} (without header); expected {BASE_CRC:08X}, '
                 'Double Dragon III - The Rosetta Stone (Japan), No-Intro')
    os.chdir(HERE); sys.path[:0] = [str(HERE/'tl'), str(HERE)]
    if not (HERE/'jp_h.nes').exists() or (HERE/'jp_h.nes').read_bytes() != HEADER+base:
        (HERE/'jp_h.nes').write_bytes(HEADER+base)
    import build_tl, bps
    built = build_tl.variants()
    out.mkdir(parents=True, exist_ok=True)
    print('base (no header)  %s  %s  %s' % (*sums(base), rom.name))
    for tag, name in RELEASE.items():
        name = name.format(g=GAME, v=ver)
        res = built[tag]
        patch = bps.make_any(base, res)
        assert bps.apply(base, patch) == res
        try: bps.apply(HEADER+base, patch); raise SystemExit('patch accepted the wrong ROM')
        except AssertionError: pass
        (out/f'{name}.nes').write_bytes(res)
        (out/f'{name}.bps').write_bytes(patch)
        print('%-6s %s  %s  %s  (%d-byte patch)' % (tag, *sums(res), name, len(patch)))

if __name__ == '__main__':
    main()
