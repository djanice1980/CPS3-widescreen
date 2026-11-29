#!/usr/bin/env python3
"""2nd Impact (bank 2): the instructions Darksoft's Standard SH2 file still holds encrypted.

    standard_fix.py make  <pack dir> <out .json>
    standard_fix.py apply <pack dir> <fix .json> <patched pack dir>
    standard_fix.py check <pack dir> <patched pack dir> <fix .json>

2nd Impact is the one CPS-3 game Capcom stored for key 0: instructions XORed with the key-0 mask, data plain.
Darksoft's Custom SH2 file of it is the official image (14 bytes of his own apart). His Standard SH2 file is that
image decoded with his table of what is an instruction, and the table has gaps: where it misses an instruction,
the Standard file holds the still encrypted halfword, and a standard SH-2 would execute garbage if it got there.
None of those places was reached in 34 test runs of the game; this makes the file right all the same.

"make" reads the pack's own Custom file the way a key-0 cart does (tools/sh2map.py with the mask: a halfword is
decoded when it is followed as an instruction and read as stored when it is data), so no table from anyone goes
in, and lists the halfwords of the Standard file that are still in their stored form though they are instructions
or the padding between routines (Capcom stored that XORed too). The list is addresses and lengths only.

"apply" decodes those halfwords in the Standard file of a patched copy of the pack (the folder cps3ws builds), in
place, and sets the byte that keeps SIMM 1's byte sum. It does nothing, and says so, if the bank is not the
program the list was made for (another issue of the pack). "check" proves the result without the list: the
patched Standard file must be the pack's Custom file with exactly the halfwords the cart reading calls
instructions or padding decoded.
"""
import hashlib
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sh2map  # noqa: E402
from cps3crypt import mask16, mask_table  # noqa: E402
from darksoft import NBANK, read_program_bank, read_simm_words, simm_paths, split_simm_words  # noqa: E402

BASE = 0x06000000
BANK = 2
SUM_FIX = 0x067FEE07                 # Darksoft's byte that keeps SIMM 1's byte sum
PAD = (0xFFFF, 0x0000, 0x0009)
FORMAT = 'cps3ws-standard-fix-1'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def cart_reading(cus, log):
    """(instruction or padding, per halfword) of a key-0 image, from the image alone."""
    c16 = np.frombuffer(cus, dtype='>u2')
    m = mask_table(BASE, len(cus))
    f = sh2map.analyze(cus, BASE, log, mask=m)
    n = len(c16)
    inst, data, region = np.zeros(n, bool), np.zeros(n, bool), np.zeros(n, bool)
    inst[[(a - BASE) // 2 for a in f.code]] = True
    data[[(a - BASE) // 2 for a in set(f.lit) | f.table_hw if BASE <= a < BASE + len(cus)]] = True
    for lo, hi in f.regions:
        region[(lo - BASE) // 2:(hi - BASE) // 2] = True
    pad = region & ~inst & ~data & np.isin(c16 ^ m, PAD)
    return inst, pad, m


def spans(sel):
    d = np.diff(np.concatenate(([0], sel.astype(np.int8), [0])))
    starts, ends = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
    return [[f'{BASE + 2 * int(s):08X}', 2 * int(e - s)] for s, e in zip(starts, ends)]


def fixed_image(std, decode):
    """The Standard bank with the listed halfwords decoded and SIMM 1's byte sum kept."""
    out = bytearray(std)
    before = sum(out[:0x800000]) % 256
    for a, n in decode:
        a = int(a, 16)
        if not BASE <= a < BASE + 0x800000 or a + n > BASE + 0x800000:
            sys.exit('the list names an address outside SIMM 1')
        for x in range(a, a + n, 2):
            off = x - BASE
            v = int.from_bytes(out[off:off + 2], 'big') ^ mask16(x)
            out[off:off + 2] = v.to_bytes(2, 'big')
    fix = SUM_FIX - BASE
    out[fix] = (out[fix] + before - sum(out[:0x800000])) % 256
    assert sum(out[:0x800000]) % 256 == before
    return bytes(out)


def make(pack, out_path, log=print):
    root = os.path.join(pack, 'SIMM 1-2')
    std, cus = read_program_bank(root, BANK, 'Standard'), read_program_bank(root, BANK, 'Custom')
    s16, c16 = np.frombuffer(std, dtype='>u2'), np.frombuffer(cus, dtype='>u2')
    inst, pad, m = cart_reading(cus, lambda line: log('  ' + line))
    live = m != 0
    stored = (s16 == c16) & live                    # the Standard file holds the stored form here
    decoded = (s16 == (c16 ^ m)) & live
    other = ~stored & ~decoded & live
    want = inst | pad
    log(f'bank {BANK}: the cart reading finds {int(inst.sum())} instruction halfwords and {int(pad.sum())} of '
        f'padding; the Standard file has {int((decoded & want).sum())} of them decoded')
    todo = want & stored
    wrong = decoded & ~want                         # decoded though the cart reading does not call it code
    log(f'  still in stored form: {int((todo & inst).sum())} instructions, {int((todo & pad).sum())} padding')
    log(f'  decoded in the Standard file without being either: {int(wrong.sum())} halfwords'
        + ''.join(f'\n    {a} +{n // 2}' for a, n in spans(wrong)[:12]))
    if other.sum() > 8:
        sys.exit(f'{int(other.sum())} halfwords of the two files do not belong together: not the same program')
    if todo[0x400000:].any():
        sys.exit('instructions in SIMM 2: not expected')
    decode = spans(todo)
    doc = {'format': FORMAT, 'game': 'Street Fighter III 2nd Impact', 'bank': BANK,
           'standard_sha256': sha(std), 'custom_sha256': sha(cus), 'fixed_sha256': sha(fixed_image(std, decode)),
           'instructions': int((todo & inst).sum()), 'padding': int((todo & pad).sum()), 'decode': decode}
    with open(out_path, 'w') as h:
        json.dump(doc, h, separators=(',', ':'))
        h.write('\n')
    log(f'{out_path}: {int(todo.sum())} halfwords in {len(decode)} runs')


def load(path):
    doc = json.load(open(path))
    if doc.get('format') != FORMAT:
        sys.exit(f'{path} is not a Standard SH2 fix list')
    return doc


def apply(pack, fix_path, patched, log=print):
    """Returns True if the bank was changed."""
    doc = load(fix_path)
    root = os.path.join(patched, 'SIMM 1-2')
    std = read_program_bank(root, doc['bank'], 'Standard')
    cus = read_program_bank(os.path.join(pack, 'SIMM 1-2'), doc['bank'], 'Custom')
    if sha(std) == doc['fixed_sha256']:
        log(f'Standard bank {doc["bank"]} ({doc["game"]}): already corrected')
        return False
    if sha(std) != doc['standard_sha256'] or sha(cus) != doc['custom_sha256']:
        log(f'Standard bank {doc["bank"]} ({doc["game"]}): not the program the correction was made for (another '
            'issue of the pack); left as it is')
        return False
    new = fixed_image(std, doc['decode'])
    if sha(new) != doc['fixed_sha256']:
        sys.exit(f'Standard bank {doc["bank"]}: the corrected program is not the expected one; nothing written')
    u9, u10 = simm_paths(root, 1, 'Standard')
    words = read_simm_words(u9, u10).copy()
    per = len(words) // NBANK
    words[doc['bank'] * per:(doc['bank'] + 1) * per] = np.frombuffer(new[:0x800000], dtype='>u4').astype(np.uint32)
    b9, b10 = split_simm_words(words)
    open(u9, 'wb').write(b9)
    open(u10, 'wb').write(b10)
    log(f'Standard SIMM1 bank {doc["bank"]} ({doc["game"]}): {doc["instructions"]} instruction halfwords and '
        f'{doc["padding"]} of padding that were still encrypted decoded; byte sum kept at '
        f'{sum(new[:0x800000]) % 256:02X}')
    return True


def check(pack, patched, fix_path, log=print):
    doc = load(fix_path)
    b = doc['bank']
    cus = read_program_bank(os.path.join(pack, 'SIMM 1-2'), b, 'Custom')
    old = read_program_bank(os.path.join(pack, 'SIMM 1-2'), b, 'Standard')
    new = read_program_bank(os.path.join(patched, 'SIMM 1-2'), b, 'Standard')
    if sha(old) != doc['standard_sha256']:
        log(f'bank {b}: not the program the correction was made for; nothing to check')
        return
    n16, c16 = np.frombuffer(new, dtype='>u2'), np.frombuffer(cus, dtype='>u2')
    inst, pad, m = cart_reading(cus, lambda line: None)
    sumhw = np.zeros(len(n16), bool)
    sumhw[[(SUM_FIX - BASE) // 2, (SUM_FIX + 0x800000 - BASE) // 2]] = True     # each file keeps its own sums
    expect = np.where(inst | pad, c16 ^ m, c16)
    bad = (n16 != expect) & ~sumhw
    if bad.any():
        idx = np.nonzero(bad)[0][:8]
        sys.exit(f'bank {b} MISMATCH: ' + ', '.join(f'{BASE + 2 * int(i):08X} (has {int(n16[i]):04X}, expected '
                                                    f'{int(expect[i]):04X})' for i in idx))
    sums = [sum(x[:0x800000]) % 256 for x in (old, new)]
    if sums[0] != sums[1] or old[0x800000:] != new[0x800000:]:
        sys.exit(f'bank {b}: SIMM 1 byte sum {sums[0]:02X} -> {sums[1]:02X}, or SIMM 2 changed')
    changed = int((np.frombuffer(old, dtype='>u2') != n16).sum())
    log(f'bank {b}: OK: the Standard file is the Custom file (the official key-0 image) with its {int(inst.sum())} '
        f'instruction halfwords and {int(pad.sum())} of padding decoded, nothing else; {changed} halfwords changed, '
        f'SIMM 1 byte sum kept at {sums[1]:02X}')


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) == 3 and argv[0] == 'make':
        make(argv[1], argv[2])
    elif len(argv) == 4 and argv[0] == 'apply':
        apply(argv[1], argv[2], argv[3])
    elif len(argv) == 4 and argv[0] == 'check':
        check(argv[1], argv[2], argv[3])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
