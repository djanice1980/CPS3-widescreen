#!/usr/bin/env python3
"""cps3table: which halfwords of a CPS-3 program are instructions, from a dump of the game alone.

A CPS-3 security cart with its key lost ("dead", key 0) and Darksoft's Custom SH2 files work the same way: the CPU
XORs a halfword with a mask of its address when it FETCHES it as an instruction and reads data as it is stored. To
write a program for such a CPU you need a table that says, halfword by halfword, what is an instruction. This tool
makes that table, and checks an existing one. It needs no play tracing and no emulator.

    cps3table.py table <set> [--game NAME] [--rev TEXT] [--out DIR] [--images] [--ultrabios]
    cps3table.py check <Standard image> <Custom image>
    cps3table.py check --pack <Darksoft pack dir> --bank <0-7>

<set> is a MAME set that holds the SIMM contents (a NO CD set, or a merged set), as a .zip or a folder: the
program chips <name>-simm1.0 .. simm1.3 and, where the game has them, <name>-simm2.0 .. simm2.3. Names with a
revision in them, as in "sfiii3(__990608)-simm1.0", are understood; --rev picks one when a set holds several. The
game is taken from the chip names (--game overrides):

    sfiii2    2nd Impact        stored for key 0: instructions XORed, data plain. The dump holds the split
                                itself, and the tool follows it the way the cart does (a halfword is decoded
                                when it is followed as an instruction, read as stored when it is data).
    sfiii     New Generation    stored whole XORed with the game's key (instructions and data alike): the dump
    sfiii3    3rd Strike        gives the true program and nothing about the split. The program is decrypted
    jojo      JoJo's Venture    and analyzed: every reference is followed (reset vectors, branches, calls,
    jojoba    JoJo HFTF         pointers to code, switch tables), then the stretches of the code area nothing
    redearth  Red Earth/Warzard refers to are tried from their start.

"table" prints what it found and writes, into --out (default: the current folder):
    <name>-table.json   the table as runs, with the SHA-256 of the plain program it describes
    <name>-table.bin    the same as a bitmap: one bit per halfword from 06000000 on, most significant bit first,
                        so one byte of the table covers 16 bytes of program (1 = instruction)
and with --images also the program itself, 16-bit big-endian as the CPU sees it (these files hold game data: keep
them to yourself):
    <name>-standard.bin   plain, for a board with a standard SH-2
    <name>-custom.bin     instructions XORed with the key-0 mask, for a security cart with key 0

--ultrabios is for Red Earth: its official program stops at "NO CD-ROM DRIVE" on a Darksoft UltraSIMM cart, whose
BIOS is not Red Earth's. The switch makes Darksoft's own 16 halfwords of changes (the CD-drive routine returns at
once, one check always passes, the region comes from the RAM byte his BIOS menu sets) before the table is made,
so table and images are those of a program that runs there. The other games boot from the official bytes as they
are and the switch changes nothing in them.

"check" compares a Custom image with its Standard one (two raw files, or one bank of a Darksoft pack): it lists
the instructions the program's own code flow reaches that the Custom image stores plain (a security cart would
execute garbage there) and the halfwords it stores encrypted that are not instructions.

How sure is the table? Measured on 2nd Impact, the one game whose official dump holds Capcom's own split: the
analysis of the decrypted program finds exactly the instructions the cart reading finds (448,407; none wrong, none
missed). What no analysis can promise is code that is reached only through an address computed at run time and
that also fails to explore cleanly from its start; and no table is proven until a real board has run the game.

Needs Python 3 with numpy, and the two files tools/sh2map.py and tools/cps3crypt.py next to this one.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import zipfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sh2map  # noqa: E402
from cps3crypt import mask_table  # noqa: E402

BASE = 0x06000000
# the keys MAME's driver lists (cps3.cpp); None: key 0, data stored plain
GAMES = {
    'sfiii2': ('Street Fighter III 2nd Impact', None),
    'sfiii': ('Street Fighter III New Generation', (0xB5FE053E, 0xFC03925A)),
    'sfiii3': ('Street Fighter III 3rd Strike', (0xA55432B4, 0x0C129981)),
    'jojo': ("JoJo's Venture", (0x02203EE3, 0x01301972)),
    'jojoba': ("JoJo's Bizarre Adventure (HFTF)", (0x23323EE3, 0x03021972)),
    'redearth': ('Red Earth / Warzard', (0x9E300AB1, 0xA175B82C)),
    'warzard': ('Red Earth / Warzard', (0x9E300AB1, 0xA175B82C)),
}
PAD = (0xFFFF, 0x0000, 0x0009)      # what fills the gaps between routines: nothing, zero, nop

# --ultrabios: what a game needs to run from a Darksoft UltraSIMM cart, whose BIOS (UltraBIOS / SuperBIOS) is laid
# out like 3rd Strike's and keeps the region its menu selects in RAM. These are Darksoft's own changes, read off
# his files: (address, official halfword, new halfword). The other games boot from the official bytes as they
# are (they read the region and the no-CD flag from BIOS ROM bytes that BIOS has); Red Earth does not: it stops
# at "NO CD-ROM DRIVE".
ULTRABIOS = {
    # Red Earth 961121: the CD-drive routine at 06003AB4 returns at once (rts / nop) and the check at 0601F50A
    # always passes (tst r0,r0 -> cmp/eq r0,r0); the region is read from 0207F000 (three literals, was BIOS
    # 0001FEDB) and its values are mapped to this BIOS's numbering
    'redearth': [(0x06003AB4, 0xD030, 0x000B), (0x06003AB6, 0x6101, 0x0009),
                 (0x06010DE8, 0x0001, 0x0207), (0x06010DEA, 0xFEDB, 0xF000),
                 (0x06010DF4, 0x8802, 0x8808), (0x06010E0C, 0x8808, 0x8802),
                 (0x06010E14, 0x62DF, 0xE200), (0x06010E24, 0xE300, 0xE301),
                 (0x06010EC4, 0x0001, 0x0207), (0x06010EC6, 0xFEDB, 0xF000),
                 (0x060110DE, 0xC90F, 0xE000), (0x06011120, 0x8804, 0x8877), (0x06011122, 0x8B22, 0x8B5A),
                 (0x06011218, 0x0001, 0x0207), (0x0601121A, 0xFEDB, 0xF000),
                 (0x0601F50A, 0x2008, 0x3000)],
}
ULTRABIOS['warzard'] = ULTRABIOS['redearth']


def read_set(path, rev=None):
    """(chip name prefix, program image as stored: big-endian bytes from 06000000) from a MAME set."""
    if os.path.isdir(path):
        names = {n: os.path.join(path, n) for n in os.listdir(path)}
        get = lambda n: open(names[n], 'rb').read()  # noqa: E731
    elif zipfile.is_zipfile(path):
        z = zipfile.ZipFile(path)
        names = {os.path.basename(i.filename): i for i in z.infolist()}
        get = lambda n: z.read(names[n])  # noqa: E731
    else:
        sys.exit(f'{path}: not a folder and not a .zip')
    # chip names: <game>-simm<1-6>.<n>; merged sets add a revision, as in "sfiii3(__990608)-simm1.0", and may
    # hold SIMM 2 under the plain name
    chips = {}
    for n in names:
        mo = re.match(r'^([a-z0-9]+)(\([^)]*\))?-simm([12])\.([0-3])$', n)
        if mo:
            chips.setdefault((mo.group(1), int(mo.group(3))), {}).setdefault(mo.group(2) or '', {})[int(mo.group(4))] = n
    games = sorted({g for g, simm in chips if simm == 1})
    if len(games) != 1:
        sys.exit(f'{path}: expected the program chips of one game (<name>-simm1.0 .. simm1.3); found '
                 f'{", ".join(games) or "none"}. A CD version keeps its program on the CD image: use a NO CD set '
                 'or a set that holds the SIMM contents.')
    pre = games[0]
    simms, used = [], []
    for simm in (1, 2):
        revs = chips.get((pre, simm), {})
        if not revs:
            if simm == 1:
                sys.exit(f'{path}: no SIMM 1 chips')
            break
        if len(revs) > 1 and rev is None:
            sys.exit(f'{path}: SIMM {simm} is there in several revisions ({", ".join(sorted(revs))}): say which '
                     'with --rev (a part of the name is enough)')
        pick = [r for r in revs if rev is None or rev in r] or ([''] if '' in revs else [])
        if len(pick) != 1:
            sys.exit(f'{path}: --rev {rev} fits {len(pick)} of the SIMM {simm} revisions ({", ".join(sorted(revs))})')
        lanes = revs[pick[0]]
        if sorted(lanes) != [0, 1, 2, 3]:
            sys.exit(f'{path}: SIMM {simm} is incomplete (needs chips .0 to .3)')
        data = [np.frombuffer(get(lanes[k]), dtype=np.uint8) for k in range(4)]
        if len({len(d) for d in data}) != 1:
            sys.exit(f'{path}: the chips of SIMM {simm} differ in size')
        simms.append(np.stack(data, axis=1).tobytes())      # byte k of chip n is byte 4k + n of the program
        used += [lanes[k] for k in range(4)]
    print('chips: ' + ', '.join(used))
    return pre, b''.join(simms)


def runs_of(sel):
    """[first halfword index, count, ...] of the True runs of a bool array."""
    d = np.diff(np.concatenate(([0], sel.astype(np.int8), [0])))
    starts, ends = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
    return [int(x) for pair in zip(starts, ends - starts) for x in pair]


def spans(sel, limit=None):
    r = runs_of(sel)
    out = [(BASE + 2 * r[k], r[k + 1]) for k in range(0, len(r), 2)]
    return out if limit is None else out[:limit]


def to_bool(addrs, n):
    a = np.zeros(n, bool)
    idx = [(x - BASE) // 2 for x in addrs if BASE <= x < BASE + 2 * n]
    a[idx] = True
    return a


def analyze(stored, key, log=print, changes=()):
    """(plain program, instruction halfwords, padding halfwords, data halfwords, flow object) for a program image
    as dumped. key: (key1, key2), or None for the key-0 form. changes: (address, old halfword, new halfword) to
    make in the plain program before it is analyzed (keyed games only)."""
    n = len(stored) // 2
    s16 = np.frombuffer(stored, dtype='>u2')
    if changes:
        if key is None:
            sys.exit('changes to a key-0 image are not supported')
        m = mask_table(BASE, len(stored), *key)
        s16 = s16.copy()
        for addr, old, new in changes:
            i = (addr - BASE) // 2
            if int(s16[i] ^ m[i]) != old:
                sys.exit(f'{addr:08X} holds {int(s16[i] ^ m[i]):04X}, not {old:04X}: not the revision these changes '
                         'were made for; nothing written')
            s16[i] = new ^ int(m[i])
        stored = s16.astype('>u2').tobytes()
    if key is None:
        m = mask_table(BASE, len(stored))
        f = sh2map.analyze(stored, BASE, log, mask=m)
        seen = s16 ^ m                              # every halfword as the CPU would fetch it
    else:
        m = mask_table(BASE, len(stored), *key)
        seen = s16 ^ m
        f = sh2map.analyze(seen.astype('>u2').tobytes(), BASE, log)
    inst = to_bool(f.code, n)
    data = to_bool(set(f.lit) | f.table_hw, n)
    region = np.zeros(n, bool)
    for lo, hi in f.regions:
        region[(lo - BASE) // 2:(hi - BASE) // 2] = True
    rest = region & ~inst & ~data
    pad = rest & np.isin(seen, PAD)
    if key is None:
        plain = np.where(inst | pad, seen, s16)     # the cart decodes what it executes; padding is stored so too
    else:
        plain = seen
    f.region_mask, f.rest = region, rest & ~pad
    return plain.astype('>u2').tobytes(), inst, pad, data, f


def cmd_table(a):
    pre, stored = read_set(a.set, a.rev)
    game = a.game or pre
    if game not in GAMES:
        sys.exit(f'chips named "{pre}": not a game this knows; say which with --game ({", ".join(GAMES)})')
    title, key = GAMES[game]
    print(f'{title}: {len(stored) // 0x800000} program SIMM(s), '
          + ('stored for key 0 (instructions XORed, data plain)' if key is None
             else f'stored XORed whole with the key {key[0]:08X} {key[1]:08X}'))
    changes = ()
    if a.ultrabios:
        changes = ULTRABIOS.get(game, ())
        print(f'--ultrabios: {len(changes)} halfwords changed (Darksoft\'s changes for his BIOS)' if changes else
              '--ultrabios: this game needs no change to boot from the UltraBIOS')
    plain, inst, pad, data, f = analyze(stored, key, log=lambda line: print('  ' + line), changes=changes)
    flow = to_bool(f.flow_code, len(inst))
    print(f'code area: ' + ', '.join(f'{lo:08X}-{hi:08X}' for lo, hi in f.regions))
    print(f'instructions: {int(inst.sum())} halfwords ({int(flow.sum())} reached from references, '
          f'{int((inst & ~flow).sum())} more in stretches nothing refers to)')
    print(f'in the code area besides: {int((data & f.region_mask).sum())} halfwords of data the code reads '
          f'(literals, switch tables), {int(pad.sum())} of padding (FFFF, 0000, nop), {int(f.rest.sum())} others')
    p16 = np.frombuffer(plain, dtype='>u2')
    left = spans(f.rest)
    if left:
        print(f'the others, {len(left)} stretches (tables reached through a register, as a rule; look at them):')
        for addr, cnt in left[:40]:
            i = (addr - BASE) // 2
            print(f'  {addr:08X} +{cnt:<4}', ' '.join(f'{int(p16[k]):04X}' for k in range(i, min(i + cnt, i + 10))))
        if len(left) > 40:
            print(f'  ... and {len(left) - 40} more')
    os.makedirs(a.out, exist_ok=True)
    name = os.path.join(a.out, game)
    doc = {'format': 'cps3-instruction-table-1', 'game': title, 'chips': pre, 'base': f'{BASE:08X}',
           'bytes': len(plain), 'plain_sha256': hashlib.sha256(plain).hexdigest(),
           'code_regions': [[f'{lo:08X}', f'{hi:08X}'] for lo, hi in f.regions],
           'instructions': int(inst.sum()), 'padding': int(pad.sum()),
           'instruction_runs': runs_of(inst), 'padding_runs': runs_of(pad)}
    with open(name + '-table.json', 'w') as h:
        json.dump(doc, h, separators=(',', ':'))
        h.write('\n')
    open(name + '-table.bin', 'wb').write(np.packbits(inst).tobytes())
    print(f'written: {name}-table.json, {name}-table.bin')
    if a.images:
        m0 = mask_table(BASE, len(plain))
        sel = inst | pad if key is None else inst      # an official key-0 image has its padding XORed too
        custom = np.where(sel, p16 ^ m0, p16).astype('>u2').tobytes()
        open(name + '-standard.bin', 'wb').write(plain)
        open(name + '-custom.bin', 'wb').write(custom)
        print(f'written: {name}-standard.bin, {name}-custom.bin (game data: keep them to yourself)')
        if key is None:
            print('  the Custom image is the dump itself: ' + ('yes' if custom == stored else 'NO'))


def cmd_check(a):
    if a.pack:
        from darksoft import read_program_bank
        root = os.path.join(a.pack, 'SIMM 1-2')
        std, cus = read_program_bank(root, a.bank, 'Standard'), read_program_bank(root, a.bank, 'Custom')
    elif len(a.images) == 2:
        std, cus = open(a.images[0], 'rb').read(), open(a.images[1], 'rb').read()
    else:
        sys.exit('check: give a Standard and a Custom image, or --pack and --bank')
    if len(std) != len(cus):
        sys.exit('the two images differ in size')
    s16, c16 = np.frombuffer(std, dtype='>u2'), np.frombuffer(cus, dtype='>u2')
    m = mask_table(BASE, len(std))
    live = m != 0                                   # where the mask is 0 the two forms are the same bytes
    enc = (c16 == (s16 ^ m)) & live
    other = (c16 != s16) & ~enc
    if not enc.any():
        sys.exit('the Custom image has no halfword stored XORed with the key-0 mask: it is not in Custom form')
    if int(other.sum()) > 64:
        sys.exit(f'{int(other.sum())} halfwords of the Custom image are neither the Standard value nor its XORed '
                 'form: the two are not the same program (another revision?)')
    f = sh2map.analyze(std, BASE, lambda line: None)
    n = len(s16)
    flow, code = to_bool(f.flow_code, n), to_bool(f.code, n)
    data = to_bool(set(f.lit) | f.table_hw, n)
    print(f'Custom image: {int(enc.sum())} halfwords stored as instructions; the analysis of the Standard program '
          f'finds {int((code & live).sum())} ({int((flow & live).sum())} reached from references)')
    print(f'both: {int((enc & code).sum())}')
    for title, sel in (('reached from references, stored PLAIN in the Custom image (a security cart executes '
                        'garbage if it gets there)', flow & ~enc & live),
                       ('in stretches nothing refers to, stored plain (never run unless something reaches them '
                        'through a computed address)', code & ~flow & ~enc & live),
                       ('stored encrypted, read by the code as DATA (the read returns garbage)', enc & data),
                       ('stored encrypted, not an instruction to the analysis', enc & ~code & ~data)):
        sp = spans(sel)
        print(f'{title}: {int(sel.sum())} halfwords in {len(sp)} stretches')
        for addr, cnt in sp[:a.list]:
            i = (addr - BASE) // 2
            print(f'  {addr:08X} +{cnt:<4}', ' '.join(f'{int(s16[k]):04X}' for k in range(i, min(i + cnt, i + 10))))
        if len(sp) > a.list:
            print(f'  ... and {len(sp) - a.list} more (--list N shows more)')
    if other.any():
        print(f'{int(other.sum())} halfwords differ in some other way (checksum bytes, as a rule): '
              + ', '.join(f'{x:08X}' for x, _ in spans(other, 8)))


def main(argv=None):
    ap = argparse.ArgumentParser(description='CPS-3 instruction tables from a dump of the game.',
                                 epilog='See the text at the top of this file for what the commands do.')
    sub = ap.add_subparsers(dest='cmd', required=True)
    t = sub.add_parser('table', help='make the instruction table of an official NO CD set')
    t.add_argument('set')
    t.add_argument('--game', choices=sorted(GAMES))
    t.add_argument('--rev', help='which revision, when the set holds several')
    t.add_argument('--out', default='.')
    t.add_argument('--images', action='store_true', help='also write the Standard and Custom program images')
    t.add_argument('--ultrabios', action='store_true',
                   help='Red Earth: make Darksoft\'s changes that let it run from an UltraSIMM cart without a CD drive')
    t.set_defaults(func=cmd_table)
    c = sub.add_parser('check', help='check a Custom SH2 image against its Standard one')
    c.add_argument('images', nargs='*')
    c.add_argument('--pack')
    c.add_argument('--bank', type=int)
    c.add_argument('--list', type=int, default=20)
    c.set_defaults(func=cmd_check)
    a = ap.parse_args(argv)
    a.func(a)


if __name__ == '__main__':
    main()
