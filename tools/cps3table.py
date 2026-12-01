#!/usr/bin/env python3
"""cps3table: which halfwords of a CPS-3 program are instructions, from a dump of the game alone.

A CPS-3 security cart with its key lost ("dead", key 0) and Darksoft's Custom SH2 files work the same way: the CPU
XORs a halfword with a mask of its address when it FETCHES it as an instruction and reads data as it is stored. To
write a program for such a CPU you need a table that says, halfword by halfword, what is an instruction. This tool
makes that table, and checks an existing one. It needs no play tracing and no emulator.

    cps3table.py identify <set or plain image> [--game NAME] [--rev TEXT] [--ultrabios]
    cps3table.py table <set> [--game NAME] [--rev TEXT] [--out DIR] [--images] [--ultrabios] [--widescreen]
                       [--makoto-fix]
    cps3table.py convert <image> --to custom|standard [--out DIR] [--name NAME]
    cps3table.py mame <Custom image> --table <name>-table.json --bios <key-0 BIOS> [--gfx SET] --out DIR
    cps3table.py from-darksoft <pack dir> --bank N --out DIR [--game NAME]
    cps3table.py to-darksoft <set or plain image> --pack <pack dir> --bank N [--widescreen] [--makoto-fix]
                             [--write]
    cps3table.py copy-bank <pack dir> --pack <other pack dir> --bank N|all [--to-bank M] [--write]
    cps3table.py to-mame <set or pack dir> --out DIR [--bank N] [--gfx-variant TEXT] [--format mame|mister|both]
                         [--mister] [--bios SET] [--makoto-fix]
    cps3table.py pack-list <pack dir>
    cps3table.py slots --out <new pack dir> [--pack <pack dir>] --slot N=SOURCE ... [--widescreen N,N|all]
                       [--makoto-fix N,N|all] [--nos DIR] [--write]
    cps3table.py to-nos <pack dir> --out DIR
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

--ultrabios makes, before the table is built, the changes Darksoft makes to a game for his UltraSIMM kit, read off
his own files: the region is read from the RAM byte his BIOS menu sets (and in 3rd Strike the no-CD flag from
its RAM byte), the cart ID becomes CAP-33S-1, and for Red Earth 961121 the CD-drive check is taken out (without
that its official program stops at "NO CD-ROM DRIVE" on his BIOS), and so is the call that sends a command to the
CD drive (his Warzard fix of the 2021-04-02 pack). So table and images are those of the program
as it sits in a bank of his pack. It is on by default in "to-darksoft".

"identify" says what a set (or a plain program image) is, and writes nothing: the game, the revision when the
program is one of the official ones known by checksum, Darksoft's changes that would be made, and whether one of
this project's widescreen patches fits it. "table" and "to-darksoft" print the same lines before they start.

--widescreen applies that widescreen patch before the table is built (in "table" and in "to-darksoft"), so the
table, the images and the bank are those of the widescreen game. A patch fits when the program holds, at every
place the patch changes, exactly the bytes the patch was made against; that is checked first, and nothing is
written when it does not. The patches are the files in ../patches next to this tool (--patches DIR for another
place); they exist for New Generation 970204, Red Earth / Warzard 961121, JoJo's Venture 981202 and 990128,
JoJo HFTF 990913, 990927 and 991015, 3rd Strike 990512 and 990608 (2nd Impact has a wide screen setting of its
own and needs none). The patch says which of its bytes are instructions; those are taken as they are, the rest
of it as data, and the game around it is analyzed as always. Red Earth's patch keeps its code in SIMM 2 (06F00000 on), which the game itself
does not have: its images come out two SIMMs long, and MAME's Red Earth machine, which has one, cannot run them.

--makoto-fix (in "table", "to-darksoft" and "to-mame"; "slots --makoto-fix N,N|all") puts in Darksoft's fix of
the Ken vs Makoto reset of 3rd Strike 990512: the game resets when Ken's neutral throw KOs Makoto. Capcom fixed
it in 990608, which also changed the game's balance, so tournaments play 990512. His fix, read off his UniCD
images, is one halfword of data (0638FC62: 000A -> 000B) and two dots in the date the game shows (99.05.12), so
the fixed program can be told apart. It goes into 990512 only, with or without the widescreen patch, and the
tool stops when the program is not that one. "identify", "pack-list" and the others say when it fits or is in.
Darksoft's own UltraSIMM bank 6 ("Makoto Fix") is 990608, not this fix.

"convert" is for any program, a patched game or software of your own, as a raw image (the bytes from 06000000 on
as the CPU sees them, 8 or 16 MB). A standard SH-2 runs the plain program and needs no table; only the security
cart's CPU does.
    --to custom     the image is a plain (Standard SH2) program: its instructions are found, and it is written
                    with them XORed with the key-0 mask (<name>-custom.bin), with the table
    --to standard   the image is in key-0 (Custom SH2) form: it is followed the way the cart reads it, and written
                    plain (<name>-standard.bin), with the table
Standard to Custom is the direction the analysis was measured on. Custom to Standard is exact for an image that
stores its padding XORed (Capcom's 2nd Impact); for one that stores it plain, a table right in front of a routine
nothing refers to can lose its last halfwords to that routine (4 to 18 halfwords per program in my round trips,
207 for Warzard); the tool says how many such starts it saw, and --data keeps a range as data.
docs/cps3table.md is the step-by-step guide, including how to test a Custom image in MAME ("mame" below).

"mame" makes a folder for MAME's dead-cart machine (sfiii2n) from a Custom image, its table and a key-0 BIOS, and
an audit script: run with it, MAME reports every halfword the CPU executed that the table does not call an
instruction (EXEC) and every instruction halfword the program read as data (READ).

"from-darksoft" takes one bank (0 to 7) of a Darksoft UltraSIMM pack apart: the Standard and the Custom program
as raw images, and with --game a folder of MAME chips (the program XORed with that game's key, the graphics chips
of SIMM 3 to 6) that runs as that game's NO CD set once its BIOS chip is added.
"to-darksoft" is the way back: an official set or a plain program of your own goes into one bank of a pack, as the
Standard SH2 program, as the Custom SH2 program (its table is made on the way; the hints apply) and, from a set,
with its graphics chips. It changes the pack's files in place, so it only writes with --write, and you give it a
COPY of your pack. Two things are done as Darksoft does them unless you say --no-ultrabios or --no-sums: his
changes to the program (see --ultrabios above), and the sum bytes. The test menu's SIMM check compares the byte
sum of each SIMM with a table in the BIOS (3F E9 DF 8E E1 50 for SIMM 1 to 6); one byte per SIMM is set so the
sums fit (067FEE07 and 06FFEE07 in the program, 1FF703 of the last chip of a graphics SIMM). For SIMM 2 to 6 this
gives his own bytes; SIMM 1 he does not bring to the table's value, this does. Official sets put into the banks
that hold his version of the same program come out byte for byte as his files, that one SIMM 1 byte apart.
With "--simm1 darksoft" that byte is his too: SIMM 1 gets the byte he has there when the program is one of his own
(the tool knows his SIMM 1 files of the 2021-01-09 pack by checksum) and is left alone when it is not. Then the
Standard SH2 file made from an official set is his file. His Custom SH2 files cannot be made again from a set:
they carry his own table, which no analysis gives back (2nd Impact apart, whose official dump is the Custom
form). For those, and for going back to anything of his, use "copy-bank".

"copy-bank" copies one bank of a pack into a bank of another pack as it is: the Standard SH2 program, the Custom
SH2 program and the graphics, byte for byte. With your untouched original pack as the source it puts Darksoft's
own version of a game back into a pack you have changed; "--bank all" does it for all eight banks, which makes
the pack Darksoft's again. Like "to-darksoft" it only writes with --write.

"to-mame" makes the widescreen game for an emulator of the board with its real key: MAME's ordinary machines and
the MiSTer core. It takes your official set, puts the widescreen patch in (it stops when none fits) and writes the
program back encrypted with the game's key, as <out>/mame/<set>.zip under MAME's own chip names, with the
graphics and the NO CD BIOS chip of your set. Darksoft's changes are NOT made here: his region change reads RAM
that only his BIOS fills, and these emulators run the official BIOS, so the region stays where the official game
reads it. --format picks what is written: mame (the default), mister (<out>/mister with an MRA for Jotego's
jtcps3 core and its zip) or both; --mister is the same as --format both. The source can also be a Darksoft pack
with --bank N: his changes for his BIOS (region and no-CD literals, revision groups, the cart ID, the SIMM sum
bytes) are taken out again first, so the program is the official one (plus the patch) for the official BIOS. The
BIOS checks the game code in the cart ID, which he changes; the official code is put back, read from the BIOS
chip of --bios when given (needed for New Generation, and for MiSTer, since a pack has no official BIOS). When a
pack has several SIMM 5 files that differ for the bank, --gfx-variant says which. Not for Red Earth (its patch
needs a second program SIMM that the Red Earth machine lacks) and not for 4rd Strike; the project's app makes
those from a Darksoft pack. It needs cps3sets.py, darksoft.py and darksoft_gfx.py next to this tool.

"slots" makes a NEW pack folder with the game of your choice in each of the eight slots (banks). The pack given
with --pack is only read: the new folder starts as a copy of it (or, without --pack, as eight empty banks), and
each "--slot N=SOURCE" then puts a game into slot N. SOURCE is "bank:K" (bank K of the pack: Standard SH2
program, Custom SH2 program and graphics, byte for byte, as "copy-bank" does) or a set or plain image of yours
(written as "to-darksoft" writes it, with Darksoft's changes and the sum bytes unless --no-ultrabios or
--no-sums). A set of yours may also be a game folder of one of Darksoft's "standard SH2" UniCD images, unpacked
(NG, WZ, JO, JB, S1, S2; the image's top folder is 2nd Impact): its program is his Standard version of the game,
and its graphics come along. "identify" and "to-darksoft" take such a folder too. "--widescreen 3,4" puts the widescreen patch into those slots (a slot named there and not with
--slot is the pack's own bank), and each slot named must hold a program a patch fits; "--widescreen all" puts it
into every slot where one fits. For a bank of the pack that means its Standard program is taken as it is
(Darksoft's changes as the pack has them), patched and written again with a table of this tool. "--makoto-fix 6"
works the same way for the Makoto fix (above): each slot named must hold 3rd Strike 990512, and "all" takes the
slots that do. Every slot of the new pack that holds Darksoft's own Standard SH2 file of 2nd Impact gets that
file corrected, unless --no-standard-fix: his file still holds 348 instruction halfwords encrypted, and the
Standard program is made anew from the bank's Custom program (the official program with his changes). A pack with two
files of one graphics SIMM (2021-04-02) gets every game's graphics in both. The sources, the patches and the
pack's files are all checked before the new folder is made; an error after that says the folder is unfinished.
"pack-list" says what each bank of a pack holds, as far as the tool can tell (Darksoft's own files by checksum,
other programs by the widescreen patch that fits them or is in them).

"to-nos" writes the files of a cps3-nos kit (github.com/herzmx/cps3-nos; NOS10 to NOS60) from a Darksoft pack:
the same eight games in the same order, in that kit's byte order. Each program SIMM is written twice, as
NOS10_Standard / NOS20_Standard and NOS10_Custom / NOS20_Custom; you write the pair that fits the CPU of the
cartridge. "slots --nos DIR" does it for the pack it has just made. This follows that project's description
of its files and was checked against its own conversion script; it has not been run on such a kit.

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
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import sys
import zipfile
import zlib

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

# ---- what Darksoft changes in a game for his UltraSIMM kit ----------------------------------------------------
# Read off his own files (each official program at hand, held against his bank of it). His BIOS (UltraBIOS / SuperBIOS)
# is laid out like 3rd Strike's and keeps the region its menu selects in RAM.
REGION_RAM, NOCD_RAM = 0x0207F000, 0x0207F004
# 32-bit literals: the BIOS ROM byte the game reads -> the RAM byte his BIOS menu sets. 3rd Strike (both revisions):
# region and no-CD flag; 2nd Impact and JoJo HFTF 990927: the region only (those games read the no-CD flag from the
# BIOS byte, which his BIOS has); Red Earth: its own region address. New Generation and JoJo's Venture: by the
# same rule as their sister game (no official set and Darksoft file of one revision were at hand to check).
LITERALS = {'sfiii': {0x0001FECB: REGION_RAM}, 'sfiii2': {0x0001FECB: REGION_RAM},
            'sfiii3': {0x0001FECB: REGION_RAM, 0x0001FECC: NOCD_RAM},
            'jojo': {0x0001FECB: REGION_RAM}, 'jojoba': {0x0001FECB: REGION_RAM},
            'redearth': {0x0001FEDB: REGION_RAM}, 'warzard': {0x0001FEDB: REGION_RAM}}
# Darksoft's fix of the Ken vs Makoto reset in 3rd Strike 990512 (the game resets when Ken's neutral throw KOs
# Makoto; Capcom fixed it in 990608, which also changed the game's balance, so tournaments keep 990512). His notes
# to the UniCD image "..._Unmodified_MakotoFix" (S1, 2019) call it a one-byte fix with two dots added to the date the
# game shows (99.05.12) so the fixed program can be told apart; the same three halfwords are in bank 5 of his
# UltraSIMM packs (2021-01-09 and 2021-04-02), which is 990512. His Standard and Custom images hold the same bytes
# there: data, stored plain. (address, Capcom's halfword, his halfword)
MAKOTO_FIX = [(0x0613D9D4, 0x2030, 0x2E30), (0x0613D9D8, 0x2031, 0x2E31), (0x0638FC62, 0x000A, 0x000B)]
# His Warzard fix (the 2021-04-02 pack, file ..._WarzardFIX.bin; not in 2021-01-09): at 060024C0 the call (jsr @r3)
# to the routine at 0600E864, which writes a command to the CD drive's SCSI controller at 05140000, becomes a nop.
# An instruction: his Custom file stores the nop encrypted.
WARZARD_FIX = [(0x060024C0, 0x430B, 0x0009)]
# Changes of one revision, (address, official halfword, his): made only where every official halfword is there.
REVISION = {
    # Red Earth 961121: the CD-drive routine at 06003AB4 returns at once (rts / nop), the check at 0601F50A always
    # passes (tst r0,r0 -> cmp/eq r0,r0), and the region values are mapped to this BIOS's numbering. Without
    # these the official program stops at "NO CD-ROM DRIVE".
    'redearth': [[(0x06003AB4, 0xD030, 0x000B), (0x06003AB6, 0x6101, 0x0009), (0x06010DF4, 0x8802, 0x8808),
                  (0x06010E0C, 0x8808, 0x8802), (0x06010E14, 0x62DF, 0xE200), (0x06010E24, 0xE300, 0xE301),
                  (0x060110DE, 0xC90F, 0xE000), (0x06011120, 0x8804, 0x8877), (0x06011122, 0x8B22, 0x8B5A),
                  (0x0601F50A, 0x2008, 0x3000)], WARZARD_FIX],
    # 3rd Strike 990512: his Makoto fix (above)
    'sfiii3': [MAKOTO_FIX],
    # JoJo HFTF 990927: an asterisk in the title string. 991015 (he made no version of it): the same halfword of
    # the same string, which sits 0x4C lower there
    'jojoba': [[(0x061C9D5E, 0x2020, 0x202A)], [(0x061C9D12, 0x2020, 0x202A)]],
}
REVISION['warzard'] = REVISION['redearth']
CART_ID = b'33S-1'                 # every bank of his pack calls itself CAP-33S-1, as his BIOS does
# The test menu's SIMM check (3rd Strike, New Generation, both JoJo games) compares the byte sum of each SIMM with
# a table in the BIOS; his BIOS keeps 3rd Strike's. He brings SIMM 2 to 6 of every bank to these sums with one
# byte per SIMM: 06FFEE07 in the program, 1FF703 of the last chip in a graphics SIMM. (SIMM 1 he leaves, and it
# shows NG with his own files; here it is brought to the table's value with the byte he changes there, 067FEE07.)
SIMM_SUMS = {1: 0x3F, 2: 0xE9, 3: 0xDF, 4: 0x8E, 5: 0xE1, 6: 0x50}
SUM_BYTE = 0x7FEE07
GFX_SUM_BYTE = 0x1FF703


def darksoft_changes(game, image):
    """([(address, old halfword, new halfword)], [what they are]) for a program whose DATA is plain in `image`
    (a plain program, or a key-0 image: everything he changes there is data)."""
    p16 = np.frombuffer(image, dtype='>u2')
    out, notes = {}, []
    w = (p16[0::2].astype(np.uint32) << 16) | p16[1::2]
    for old, new in LITERALS.get(game, {}).items():
        hits = [BASE + 4 * int(i) for i in np.nonzero(w == old)[0]]
        for a in hits:
            out[a], out[a + 2] = (old >> 16, new >> 16), (old & 0xFFFF, new & 0xFFFF)
        if hits:
            notes.append(f'{len(hits)} literal(s) {old:08X} -> {new:08X} ({"region" if new == REGION_RAM else "no-CD flag"} '
                         f'from the RAM byte the BIOS menu sets) at ' + ', '.join(f'{a:08X}' for a in hits))
    for group in REVISION.get(game, []):
        if all(int(p16[(a - BASE) // 2]) == old for a, old, _ in group if a - BASE < len(image)) \
                and all(a - BASE < len(image) for a, _, _ in group):
            for a, old, new in group:
                out[a] = (old, new)
            notes.append(("his Makoto fix (the Ken vs Makoto reset; the date reads 99.05.12): " if group is MAKOTO_FIX
                          else "his Warzard fix of 2021-04-02 (a call that commands the CD drive taken out): "
                          if group is WARZARD_FIX else f'{len(group)} halfword(s) of this revision: ')
                         + ', '.join(f'{a:08X}' for a, _, _ in group))
    for base in range(0, len(image), 0x800000):
        off = base + 0x7FFFE0
        if image[off:off + 4] == b'CAP-':
            end = off + 4
            while end < off + 15 and 0x21 <= image[end] < 0x7F:
                end += 1
            code = image[off + 4:end]
            new = CART_ID.ljust(len(code), b' ')
            if len(code) >= len(CART_ID) and code != new:
                for k in range(0, 16, 2):
                    a = off + k
                    region = bytes(image[a:a + 2])
                    patched = bytearray(image[off:off + 16])
                    patched[4:4 + len(new)] = new
                    if bytes(patched[k:k + 2]) != region:
                        out[BASE + a] = (int.from_bytes(region, 'big'), int.from_bytes(patched[k:k + 2], 'big'))
                notes.append(f'cart ID at {BASE + off:08X}: CAP-{code.decode("ascii", "replace")} -> CAP-{new.decode()}')
    return [(a, o, n) for a, (o, n) in sorted(out.items())], notes


# The cart ID at 067FFFE0 matters at boot: the BIOS compares its first 8 bytes ("CAP-JJM-") with its own ID at 1FEC0
# and stops at "There is not enough memory installed on the PCB" when they differ (the number after the second dash
# is not compared). That is why his banks all say 33S-1, the code of his 3rd Strike BIOS. The whole ID of a revision,
# by the widescreen patch made for it, where an official set of that revision was at hand (read from its program):
OFFICIAL_CART_ID = {'bank5-sfiii-3rd-strike': b'33S-1', 'bank6-sfiii-makoto-fix': b'33S-2',
                    'jojos-venture-990128': b'JJK-161', 'jojos-bizarre-adventure-990927': b'JJM-120',
                    'jojos-bizarre-adventure-991015': b'JJM-121'}
# and the game code of each key family, from those programs and their BIOSes. New Generation's is not known here: it
# is read from the BIOS given (BIOS_ID in the decrypted BIOS).
FAMILY_CODE = {'sfiii3': b'33S', 'jojo': b'JJK', 'jojoba': b'JJM'}
BIOS_ID = 0x1FEC0

def makoto_state(plain):
    """'fits' (3rd Strike 990512 as Capcom made it at those places), 'applied' (his fix is in) or 'no'."""
    got = [int.from_bytes(plain[a - BASE:a - BASE + 2], 'big') if a - BASE + 2 <= len(plain) else -1
           for a, _, _ in MAKOTO_FIX]
    if got == [old for _, old, _ in MAKOTO_FIX]:
        return 'fits'
    if got == [new for _, _, new in MAKOTO_FIX]:
        return 'applied'
    return 'no'


def makoto(stored, key, want):
    """`stored` with Darksoft's Makoto fix put in when `want` (it must fit), and a line that says what was found."""
    state = makoto_state(as_plain(stored, key))
    if want:
        if state == 'no':
            sys.exit("--makoto-fix: Darksoft's Makoto fix is for 3rd Strike 990512, and this program is not that "
                     'one; nothing written')
        if state == 'applied':
            print('Makoto fix: in this program already')
            return stored
        print("Makoto fix: put in (Darksoft's: 0638FC62 000A -> 000B, and the date the game shows reads 99.05.12)")
        return with_changes(stored, key, MAKOTO_FIX)
    if state == 'fits':
        print("Makoto fix: Darksoft's fix of the Ken vs Makoto reset fits this program (--makoto-fix puts it in)")
    elif state == 'applied':
        print("Makoto fix: Darksoft's fix of the Ken vs Makoto reset is in this program")
    return stored


def undo_darksoft_changes(game, image, patch=None, code=None):
    """Darksoft's changes taken back out of a plain program of his kit, for the official BIOS: ([(address, his
    halfword, official halfword)], [what they are]). The literals and the revision's halfwords by the rules above;
    the cart ID: the official one of the revision (`patch`: the name of its widescreen patch) where it is known,
    else the game code `code` (three letters) with his number after it; the sum bytes 067FEE07 and 06FFEE07 back
    to 00, as every official program of these games has them."""
    p16 = np.frombuffer(image, dtype='>u2')
    out, notes = {}, []
    w = (p16[0::2].astype(np.uint32) << 16) | p16[1::2]
    for old, new in LITERALS.get(game, {}).items():
        hits = [BASE + 4 * int(i) for i in np.nonzero(w == new)[0]]
        for a in hits:
            out[a], out[a + 2] = (new >> 16, old >> 16), (new & 0xFFFF, old & 0xFFFF)
        if hits:
            notes.append(f'{len(hits)} literal(s) {new:08X} -> {old:08X} (the {"region" if new == REGION_RAM else "no-CD flag"} '
                         'read from the BIOS again) at ' + ', '.join(f'{a:08X}' for a in hits))
    for group in REVISION.get(game, []):
        if all(a - BASE < len(image) and int(p16[(a - BASE) // 2]) == his for a, _, his in group):
            if group is MAKOTO_FIX:     # a fix of the game, not a change for his BIOS: it stays
                notes.append("his Makoto fix kept (a fix of the game, not a change for his BIOS; the date reads "
                             '99.05.12)')
                continue
            for a, old, his in group:
                out[a] = (his, old)
            notes.append(f'{len(group)} halfword(s) of this revision back to the official ones: '
                         + ', '.join(f'{a:08X}' for a, _, _ in group))
    official = OFFICIAL_CART_ID.get(patch) or (code + CART_ID[3:] if code else None)
    for base in range(0, len(image), 0x800000):
        off = base + 0x7FFFE0
        if image[off:off + 4] != b'CAP-' or image[off + 4:off + 4 + len(CART_ID)] != CART_ID:
            continue
        if official is None:
            notes.append(f'cart ID at {BASE + off:08X}: CAP-{CART_ID.decode()} left (the game code of this game is not '
                         'known here)')
            continue
        now = bytes(image[off + 4:off + 4 + len(official)])
        if now == official or now != CART_ID.ljust(len(official), b' '):
            continue
        for k in range(0, len(official) + 4, 2):
            a = off + k
            was = bytes(image[a:a + 2])
            want = bytearray(was)
            for j in (0, 1):
                if 4 <= k + j < 4 + len(official):
                    want[j] = official[k + j - 4]
            if bytes(want) != was:
                out[BASE + a] = (int.from_bytes(was, 'big'), int.from_bytes(want, 'big'))
        notes.append(f'cart ID at {BASE + off:08X}: CAP-{now.decode()} -> CAP-{official.decode()}'
                     + ('' if patch in OFFICIAL_CART_ID else ' (the game code the BIOS checks; the number after it is '
                                                             'not known here, and the BIOS does not compare it)'))
    for simm in (1, 2):
        off = (simm - 1) * 0x800000 + SUM_BYTE
        if off < len(image) and image[off] != 0:
            a = BASE + off - 1
            out[a] = (int(p16[(off - 1) // 2]), int(p16[(off - 1) // 2]) & 0xFF00)
            notes.append(f'SIMM {simm} sum byte {BASE + off:08X}: {image[off]:02X} -> 00')
    return [(a, o, n) for a, (o, n) in sorted(out.items())], notes


# SIMM 1 he does not bring to the table's value, and no rule gives the byte he has at 067FEE07 (his SIMM 1 sums are
# 4C AD 9C A0 DF 21 04 9D for banks 0 to 7). So his byte is kept here for each of his own SIMM 1 files, Standard
# and Custom, of the 2021-01-09 pack: SHA-256 of the SIMM 1 program with that byte set to 00 -> his byte.
DARKSOFT_SIMM1 = {
    'e42487ce75185204db20c5630ffbcbcbf4c05158198acb4993a90bf386059774': 0xFD,   # bank 0 New Generation, Standard SH2
    'be0f6733c026086842fa253fa8730a23bc4688ecbe48fb206015f195b05d19b3': 0x03,   # bank 1 Red Earth / Warzard, Standard SH2
    '7c85c4735a81be23f3c665f28dd06d8dca835ec45e1547378f415fb1c05ffc4c': 0x03,   # the same of 2021-04-02 (his Warzard fix)
    '386ef7eea7a120cca1c0bf0900f0dcc85d5d6a2ccb67d96132d2fa2b0ae2d036': 0xDD,   # bank 2 2nd Impact, Standard SH2
    'cd643fd75daaf75380f8d68eee4038bd4e546cfbac6ff9cc2090597566a1b55c': 0xF6,   # bank 3 JoJo's Venture, Standard SH2
    '6a8c87b03116e17aba7b9bdee71a21806a743a8b6ca107c506f2fcf8fd9f8504': 0xC4,   # bank 4 JoJo HFTF, Standard SH2
    '07bfbe444aaf3779559f8902919fe6828cca5eb7eb729eb8da24bad68762ca89': 0xDB,   # bank 5 3rd Strike, Standard SH2
    '8e48fc68b93bf6141e8ea3e591b0067bfb9c3a4eaf3da9e35e406c76a9218fa6': 0x18,   # bank 6 3rd Strike Makoto Fix, Standard SH2
    '5e46d09d87c54a735eda93aa53da7cdf450261b9ed9bd2d886c52e530136dda5': 0x00,   # bank 7 4rd Strike, both files
    '65ef7ce2057ffe4d0e06f549c9a84d264427422d5e9f10f2afddf338c1c209a6': 0x6C,   # bank 0 New Generation, Custom SH2
    'fae7dc20950876d098afefec24093b594de9f38a8a3602ed1031f546b50f235a': 0x49,   # bank 1 Red Earth / Warzard, Custom SH2
    '5afb8ce2f713b4b42a004ab4371ecc86de5c016619664358c2e610903bfb9a8c': 0x49,   # the same of 2021-04-02 (his Warzard fix)
    '5f7e5b201c14398365f44a8c544a083cb4cd033e91781e2ab6f7b49fa40d4b56': 0x2E,   # bank 2 2nd Impact, Custom SH2
    '7354f1c43240be34cbe500217b673e363d376e6e4da8463790768f275b29239f': 0x86,   # bank 3 JoJo's Venture, Custom SH2
    'db3f5cd22fc7f62684db4d012f3d9cd4d1a46449461c2a99781c43f665d6d519': 0xD1,   # bank 4 JoJo HFTF, Custom SH2
    '39847754edbf21db69c61e643aab60a04d9c719f59e9bf8e44fa7244f12be802': 0xAA,   # bank 5 3rd Strike, Custom SH2
    '99258425f938b677edb61cfb5827f042272504d42be2c3497ed26d8020de51a2': 0x0D,   # bank 6 3rd Strike Makoto Fix, Custom SH2
}


def fix_program_sums(image, inst=None, log=print, label='', simm1='table'):
    """Bring each program SIMM's byte sum to the BIOS table's value with Darksoft's byte. image: bytearray of the
    whole bank (16 MB) as it will be stored. inst: the table, to make sure the byte is not an instruction.
    simm1 'darksoft': SIMM 1 gets his own byte when it is one of his files, and is left alone when it is not."""
    for simm in (1, 2):
        base = (simm - 1) * 0x800000
        off = base + SUM_BYTE
        if inst is not None and off // 2 < len(inst) and inst[off // 2]:
            log(f'{label}SIMM {simm}: the sum byte {BASE + off:08X} is an instruction in this program: sum left as it is')
            continue
        if simm == 1 and simm1 == 'darksoft':
            probe = bytearray(image[:0x800000])
            probe[off] = 0
            his = DARKSOFT_SIMM1.get(hashlib.sha256(probe).hexdigest())
            if his is None:
                log(f'{label}SIMM 1: not one of Darksoft\'s own SIMM 1 files: byte {BASE + off:08X} left as it is '
                    f'({image[off]:02X}, byte sum {sum(image[:0x800000]) & 0xFF:02X}; the SIMM check will show '
                    'SIMM 1 NG)')
            else:
                image[off] = his
                log(f'{label}SIMM 1: Darksoft\'s own byte ({BASE + off:08X} = {his:02X}, byte sum '
                    f'{sum(image[:0x800000]) & 0xFF:02X}): this SIMM 1 is his file, byte for byte')
            continue
        was = sum(image[base:base + 0x800000]) & 0xFF
        image[off] = (image[off] + SIMM_SUMS[simm] - was) & 0xFF
        log(f'{label}SIMM {simm}: byte sum {was:02X} -> {SIMM_SUMS[simm]:02X} (byte {BASE + off:08X} = {image[off]:02X})')


# ---- recognizing a program, and this project's widescreen patches ------------------------------------------------
# SHA-256 of the program as the official set stores it (the SIMM 1 and 2 chips interleaved)
OFFICIAL = {
    '8ad7d630d0eb93c0d8541ca0f2699389415606fc69f79552a0f0f8cdee3e47ef': 'Street Fighter III 3rd Strike 990512',
    'b34dc7bf6bcaf5e05e7f4254fcfa10d6e870c18f60adb16d91d3c9eae9c93fec': 'Street Fighter III 3rd Strike 990608',
    'dcb6a22d7c9f0b1d7eedf404781206478570dcc8ae30d09e64ae1eb6380b3e12': 'Red Earth / Warzard 961121',
    '7e5bea9b42534bdfdfabc9fefb8037c07323d82351efa83f8de978327586ee8f': "JoJo's Venture 990128",
    '14551eb0853bc92db2888a649770308083cc071241bb135aa7316f96283aac46': "JoJo's Bizarre Adventure (HFTF) 990927",
    'f4388814c3c979cbcd0faafd540556062e805b42f60f70b77f7f04c78626a756': "JoJo's Bizarre Adventure (HFTF) 991015",
    '127ea590b588006b79cc787fb9cc1a4af9d6944bf2720fc518570a3001d52a87': 'Street Fighter III 2nd Impact 970930',
}
PATCH_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'patches')
# (patch file, the program it was made for), tried in this order: the first that fits is the one. 4rd Strike is a
# hack of 3rd Strike 990608 that uses the room Makoto Fix's patch puts its code in, so its patch comes after.
WIDESCREEN = [
    ('bank0-sfiii-new-generation', 'Street Fighter III New Generation 970204'),
    ('bank1-warzard', 'Red Earth / Warzard 961121'),
    ('bank3-jojos-venture', "JoJo's Venture 981202"),
    ('jojos-venture-990128', "JoJo's Venture 990128"),
    ('bank4-jojos-bizarre-adventure', "JoJo's Bizarre Adventure (HFTF) 990913"),
    ('jojos-bizarre-adventure-990927', "JoJo's Bizarre Adventure (HFTF) 990927"),
    ('jojos-bizarre-adventure-991015', "JoJo's Bizarre Adventure (HFTF) 991015"),
    ('bank5-sfiii-3rd-strike', 'Street Fighter III 3rd Strike 990512'),
    ('bank6-sfiii-makoto-fix', 'Street Fighter III 3rd Strike 990608'),
    ('bank7-sfiii-4rd-strike', 'Street Fighter III 4rd Strike'),
]
SIMM = 0x800000


def load_patches(folder):
    """[(name, program it is for, [(offset, old bytes, new bytes, [(offset in the run, bytes)] instructions)])]"""
    out = []
    for name, label in WIDESCREEN:
        path = os.path.join(folder, name + '.json')
        if not os.path.isfile(path):
            continue
        doc = json.load(open(path))
        base = int(doc['base'], 16)
        runs = [(int(r['addr'], 16) - base, bytes.fromhex(r['old']), bytes.fromhex(r['new']),
                 [(int(o), int(n)) for o, n in r['code']]) for r in doc['runs']]
        out.append((name, label, runs))
    return out


def patch_state(image, runs):
    """('fits' | 'applied' | 'no', how many of the runs fit). A run fits where the image holds the bytes the patch
    was made against, or where it lies in a SIMM 2 that the image does not have or that is empty (FF) there."""
    fit = done = 0
    for off, old, new, _ in runs:
        have = image[off:off + len(old)]
        if have == old or (off >= SIMM and (off >= len(image) or have == b'\xff' * len(old))):
            fit += 1
        elif have == new:
            done += 1
    if fit == len(runs):
        return 'fits', fit
    return ('applied' if done == len(runs) else 'no'), fit


def find_patch(image, folder):
    """(the patch that fits `image` or None, the lines that say what was found)."""
    if not os.path.isdir(folder):
        return None, [f'widescreen patch: no patch files here ({folder}); --patches DIR says where they are']
    patches = load_patches(folder)
    best = None
    for name, label, runs in patches:
        state, fit = patch_state(image, runs)
        size = sum(len(new) for _, _, new, _ in runs)
        if state == 'fits':
            return (name, label, runs), [f'widescreen patch: {name} fits this program (made for {label}: '
                                         f'{len(runs)} places, {size} bytes)']
        if state == 'applied':
            return None, [f'widescreen patch: {name} is already in this program (made for {label})']
        if best is None or fit * best[2] > best[1] * len(runs):
            best = (name, fit, len(runs))
    line = 'widescreen patch: none fits this program'
    if best and best[1]:
        line += f' (the nearest, {best[0]}, fits at {best[1]} of its {best[2]} places: another revision)'
    return None, [line, '  patches there are for: ' + '; '.join(label for _, label, _ in patches)]


def lay_patch(plain, inst, data, regions, runs):
    """Put a patch into a plain program whose table is known: (the patched program, the code regions with the
    patch's own). inst and data are changed in place: in the bytes the patch writes, an instruction is what the
    patch file lists as one, and the rest is data.

    The game is analyzed BEFORE the patch goes in, not after. A patch that replaces an instruction leaves the
    literal that instruction read with nothing referring to it, and an analysis of the patched program then tries
    that literal as the start of the routine behind it (3rd Strike 990512: the two halfwords at 060B88E0)."""
    img = bytearray(plain)
    regions = list(regions)
    for off, _, new, ranges in runs:
        lo, hi = off // 2, (off + len(new)) // 2
        img[off:off + len(new)] = new
        inst[lo:hi] = False
        for o, n in ranges:
            inst[(off + o) // 2:(off + o + n) // 2] = True
        data[lo:hi] = ~inst[lo:hi]
        if ranges:
            regions.append((BASE + off, BASE + off + len(new)))
    merged = []
    for lo, hi in sorted(regions):                  # runs that touch, or have only alignment between them, are one
        if merged and lo <= merged[-1][1] + 16:
            merged[-1] = (merged[-1][0], max(hi, merged[-1][1]))
        else:
            merged.append((lo, hi))
    return bytes(img), merged


def as_plain(stored, key):
    """The program with its data plain: decrypted with the game key; a plain or key-0 image as it is."""
    if key in (None, 'plain'):
        return stored
    return (np.frombuffer(stored, dtype='>u2') ^ mask_table(BASE, len(stored), *key)).astype('>u2').tobytes()


def with_changes(stored, key, changes):
    """`stored` with (address, old halfword, new halfword) made in the plain program; the form stays the same."""
    if not changes:
        return stored
    n = len(stored) // 2
    # in a key-0 image and in a plain one the changes are made on the stored halfwords: they are data, or
    # (Red Earth's code changes) the image is plain
    m = mask_table(BASE, len(stored), *key) if key not in (None, 'plain') else np.zeros(n, dtype=np.uint16)
    s16 = np.frombuffer(stored, dtype='>u2').copy()
    for addr, old, new in changes:
        i = (addr - BASE) // 2
        if int(s16[i] ^ m[i]) != old:
            sys.exit(f'{addr:08X} holds {int(s16[i] ^ m[i]):04X}, not {old:04X}: not the program these changes '
                     'were made for; nothing written')
        s16[i] = new ^ int(m[i])
    return s16.astype('>u2').tobytes()


def identify(game, stored, key, ultrabios, a, official=True):
    """Print what the program is and which widescreen patch fits it. Returns (stored with Darksoft's changes when
    asked for, the patch that fits or None)."""
    if official:
        known = OFFICIAL.get(hashlib.sha256(stored).hexdigest())
        print('recognized: ' + (f'{known}, the official program (checksum)' if known
                                else 'not an official program this knows by checksum (another revision, or changed)'))
    if ultrabios:
        if game is None:
            print("Darksoft's changes: the game is not known (a plain image and no --game): only the cart ID is looked at")
        stored = with_changes(stored, key, show_changes(game, stored, key))
    elif ultrabios is not None:
        print("Darksoft's changes for his BIOS: not made (--no-ultrabios)")
    stored = makoto(stored, key, getattr(a, 'makoto_fix', False))
    if key is None or game == 'sfiii2':
        print('widescreen patch: none; ' + ('a key-0 set is 2nd Impact, which' if key is None else '2nd Impact')
              + ' has a wide screen setting of its own')
        return stored, None
    patch, lines = find_patch(as_plain(stored, key), a.patches or PATCH_DIR)
    for line in lines:
        print(line)
    return stored, patch


def widescreen(stored, key, patch, a):
    """(stored, key, patch runs) as analyze() takes them: with --widescreen the plain program, still unpatched,
    and the runs analyze() is to lay over it. A program of one SIMM gets an empty second one when the patch
    reaches into it."""
    if not a.widescreen:
        if patch:
            print('  not applied (--widescreen applies it)')
        return stored, key, None
    if patch is None:
        sys.exit('--widescreen: no widescreen patch fits this program (see above); nothing written')
    name, label, runs = patch
    plain = as_plain(stored, key)
    grew = max(off + len(new) for off, _, new, _ in runs) > len(plain)
    if grew:
        plain += b'\xff' * (2 * SIMM - len(plain))
    print(f'  applied: {sum(len(new) for _, _, new, _ in runs)} bytes at {len(runs)} places, '
          f'{sum(n for _, _, _, c in runs for _, n in c) // 2} of its halfwords instructions'
          + ('; its code is in SIMM 2, which this game does not have: the program is two SIMMs long now'
             if grew else ''))
    return plain, 'plain', runs


def cmd_identify(a):
    if is_unicd(a.source):
        stored, gfx, found = read_unicd(a.source)
        game = a.game or found
        print(f'{a.source}: a game folder of a UniCD image, a plain (Standard SH2) program'
              + (f' of {GAMES[game][0]}' if game else '') + f'; {len(gfx)} graphics chips')
        identify(game, stored, 'plain', a.ultrabios or None, a, official=False)
        return
    if os.path.isfile(a.source) and not zipfile.is_zipfile(a.source):
        stored = open(a.source, 'rb').read()
        if len(stored) not in (SIMM, 2 * SIMM):
            sys.exit(f'{a.source}: a plain program image is 8 or 16 MB; or give a MAME set (.zip or folder)')
        print(f'{a.source}: taken as a plain (Standard SH2) program' + (f' of {GAMES[a.game][0]}' if a.game else ''))
        identify(a.game, stored, 'plain', a.ultrabios or None, a, official=False)
        return
    pre, stored = read_set(a.source, a.rev)
    game = a.game or pre
    if game not in GAMES:
        sys.exit(f'chips named "{pre}": not a game this knows; say which with --game ({", ".join(GAMES)})')
    title, key = GAMES[game]
    print(f'{title}: {len(stored) // SIMM} program SIMM(s), '
          + ('stored for key 0 (instructions XORed, data plain)' if key is None
             else f'stored XORed whole with the key {key[0]:08X} {key[1]:08X}'))
    identify(game, stored, key, a.ultrabios or None, a)


# ---- a game folder of one of Darksoft's UniCD images as a source -------------------------------------------------
# A UniCD image (UniCD-CPS3_for_standard_SH2_V4*.iso and its sisters) holds one folder per game (NG, WZ, JO, JB, S1,
# S2; 2nd Impact's files sit in the root), and in it the SIMMs' contents as the BIOS writes them: 10* and 20* are the
# two program SIMMs (8 MB each, the bytes from 06000000 on), N0* and N1* the two halves of graphics SIMM N. Chip
# simmN.M of a MAME set is every second byte (from byte M % 2 on) of one 4 MB half of file N<M // 4>: the first half
# for M % 4 < 2. Held against his UltraSIMM pack of 2021-04-02, the programs of the "standard SH2" images are his
# Standard banks (plain programs with his changes in them) and those of the "custom SH2" images his Custom banks.
UNICD_MARKS = [(b'3rd STRIKE', 'sfiii3'), (b'STREET FIGHTER $ 2ND IMPACT', 'sfiii2'), (b'HERITAGE', 'jojoba'),
               (b'VENTURE', 'jojo'), (b'NEW GENERATION', 'sfiii'),
               (b'CAPCOM CO., LTD. 1996 ALL RIGHTS RESERVED.', 'redearth')]


def unicd_files(path):
    """{two-digit file number: path} of the 8 MB SIMM files in a UniCD game folder; {} when it is not one."""
    if not os.path.isdir(path):
        return {}
    out = {}
    for n in sorted(os.listdir(path)):
        f = os.path.join(path, n)
        if re.match(r'^[1-6][01][0-9A-Za-z]*$', n) and os.path.isfile(f) and os.path.getsize(f) == SIMM:
            out.setdefault(n[:2], f)
    return out if '10' in out else {}


def is_unicd(path):
    return bool(unicd_files(path))


def read_unicd(path):
    """(the plain program, 16 MB; {(simm 3-6, chip): bytes}; the game by its title text or None) of a UniCD game
    folder. Stops for a folder of a "custom SH2" image: its program is in the Custom form."""
    files = unicd_files(path)
    simm1 = open(files['10'], 'rb').read()
    p16 = np.frombuffer(simm1, dtype='>u2')
    # a program has thousands of nops (0009); read through the key-0 mask a plain program shows almost none
    if int(((p16 ^ mask_table(BASE, SIMM)) == 9).sum()) > int((p16 == 9).sum()):
        sys.exit(f'{path}: the program is in the Custom SH2 form (a game folder of a "custom SH2" UniCD image). Take '
                 'the same game from the "standard SH2" image: it holds the same program plain, and the Custom '
                 'form is made from that')
    simm2 = open(files['20'], 'rb').read() if '20' in files else b'\xff' * SIMM
    gfx = {}
    for n in (3, 4, 5, 6):
        for half in (0, 1):
            f = files.get(f'{n}{half}')
            if f is None:
                continue
            d = np.fromfile(f, dtype=np.uint8)
            for k in range(4):
                gfx[(n, 4 * half + k)] = d[k % 2::2][(k // 2) * 0x200000:(k // 2 + 1) * 0x200000].tobytes()
    game = next((g for mark, g in UNICD_MARKS if mark in simm1), None)
    return simm1 + simm2, gfx, game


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


def parse_hints(a):
    """(entries, code ranges, data ranges) from --entry / --code / --data: addresses and inclusive ranges, hex."""
    def addr(x):
        v = int(x, 16)
        if v & 1 or not BASE <= v < BASE + 0x1000000:
            sys.exit(f'{x}: an even address from 06000000 to 06FFFFFE is expected')
        return v

    def rng(x):
        lo, _, hi = x.partition('-')
        hi = hi or lo
        hi = f'{int(hi, 16) & ~1:X}'               # the last BYTE of a range may be given: 0611C8C0-0611C8C7
        lo, hi = addr(lo), addr(hi)
        if hi < lo:
            sys.exit(f'{x}: the range runs backwards')
        return lo, hi
    return ([addr(x) for x in a.entry or []], [rng(x) for x in a.code or []], [rng(x) for x in a.data or []])


def analyze(stored, key, log=print, changes=(), hints=((), (), ()), patch=None):
    """(plain program, instruction halfwords, padding halfwords, data halfwords, flow object) for a program image
    as dumped. key: (key1, key2); None for the key-0 form; 'plain' for a program that is not encrypted at all.
    changes: (address, old halfword, new halfword) to make in the plain program before it is analyzed.
    patch: the runs of a patch to put into the program once it is analyzed (key 'plain' only; see lay_patch).
    The hints come after it and still win."""
    stored = with_changes(stored, key, changes)
    n = len(stored) // 2
    s16 = np.frombuffer(stored, dtype='>u2')
    entries, force_code, force_data = hints
    if key == 'plain':
        f = sh2map.analyze(stored, BASE, log, entries=entries)
        seen = s16
    elif key is None:
        m = mask_table(BASE, len(stored))
        f = sh2map.analyze(stored, BASE, log, mask=m, entries=entries)
        seen = s16 ^ m                              # every halfword as the CPU would fetch it
    else:
        m = mask_table(BASE, len(stored), *key)
        seen = s16 ^ m
        f = sh2map.analyze(seen.astype('>u2').tobytes(), BASE, log, entries=entries)
    inst = to_bool(f.code, n)
    data = to_bool(set(f.lit) | f.table_hw, n)
    f.patch_inst = np.zeros(n, bool)                # the instructions that are a patch's
    if patch:
        if key != 'plain':
            raise ValueError('a patch goes into a plain program')
        stored, f.regions = lay_patch(stored, inst, data, f.regions, patch)
        seen = s16 = np.frombuffer(stored, dtype='>u2')
        for off, _, new, _ in patch:
            f.patch_inst[off // 2:(off + len(new)) // 2] = inst[off // 2:(off + len(new)) // 2]
        size = sum(len(new) for _, _, new, _ in patch) // 2
        code = sum(k for _, _, _, ranges in patch for _, k in ranges) // 2
        log(f'widescreen patch put in after the analysis: of its {size} halfwords {code} are instructions and '
            f'{size - code} data, as the patch file lists them')
    for lo, hi in force_code:                       # what the user says outright wins over the analysis
        inst[(lo - BASE) // 2:(hi - BASE) // 2 + 1] = True
    for lo, hi in force_data:
        inst[(lo - BASE) // 2:(hi - BASE) // 2 + 1] = False
    if hints[0] or force_code or force_data:
        log(f'hints: {len(hints[0])} entry address(es) followed, {len(force_code)} range(s) taken as instructions, '
            f'{len(force_data)} as data')
    region = np.zeros(n, bool)
    for lo, hi in f.regions:
        region[(lo - BASE) // 2:(hi - BASE) // 2] = True
    rest = region & ~inst & ~data
    pad = rest & np.isin(seen, PAD)
    f.pad_xored = False
    if key is None:
        # Capcom's own key-0 image (2nd Impact) has the padding between routines XORed like an instruction;
        # Darksoft's Custom files and the ones this tool writes leave it plain. One or two halfwords that decode
        # to a padding value by chance do not make an image of the first kind.
        f.pad_xored = not f.plain_pad
        if not f.pad_xored:
            pad = np.zeros(n, bool)
        plain = np.where(inst | pad, seen, s16)     # the cart decodes what it executes
    else:
        plain = seen
    f.region_mask, f.rest = region, rest & ~pad
    return plain.astype('>u2').tobytes(), inst, pad, data, f


def show_changes(game, stored, key):
    """Darksoft's changes for this program, printed; `stored` as dumped."""
    if key in (None, 'plain'):
        view = stored
    else:
        view = (np.frombuffer(stored, dtype='>u2') ^ mask_table(BASE, len(stored), *key)).astype('>u2').tobytes()
    changes, notes = darksoft_changes(game, view)
    print(f"Darksoft's changes for his BIOS: {len(changes)} halfwords" + ('' if changes else ' (nothing to change)'))
    for line in notes:
        print('  ' + line)
    return changes


def cmd_table(a):
    pre, stored = read_set(a.set, a.rev)
    game = a.game or pre
    if game not in GAMES:
        sys.exit(f'chips named "{pre}": not a game this knows; say which with --game ({", ".join(GAMES)})')
    title, key = GAMES[game]
    print(f'{title}: {len(stored) // 0x800000} program SIMM(s), '
          + ('stored for key 0 (instructions XORed, data plain)' if key is None
             else f'stored XORed whole with the key {key[0]:08X} {key[1]:08X}'))
    dump = stored
    stored, patch = identify(game, stored, key, a.ultrabios or None, a)
    stored, key, marks = widescreen(stored, key, patch, a)
    plain, inst, pad, data, f = analyze(stored, key, log=lambda line: print('  ' + line), hints=parse_hints(a),
                                        patch=marks)
    finish(game, title, pre, plain, inst, pad, data, f, a.out,
           ('standard', 'custom') if a.images else (), dump if key is None else None,
           patch[0] if marks else None)


def finish(name, title, chips, plain, inst, pad, data, f, out, images, dump=None, patch=None):
    """Print what the analysis found and write the table files and the images asked for."""
    flow = to_bool(f.flow_code, len(inst))
    mine = f.patch_inst
    if mine.any():                                  # stock code the patch replaced is no instruction any more
        flow &= inst & ~mine
    print(f'code area: ' + ', '.join(f'{lo:08X}-{hi:08X}' for lo, hi in f.regions))
    print(f'instructions: {int(inst.sum())} halfwords ({int(flow.sum())} reached from references, '
          f'{int((inst & ~flow & ~mine).sum())} more in stretches nothing refers to'
          + (f', {int(mine.sum())} of the widescreen patch' if mine.any() else '') + ')')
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
    os.makedirs(out, exist_ok=True)
    name = os.path.join(out, name)
    doc = {'format': 'cps3-instruction-table-1', 'game': title, 'chips': chips, 'base': f'{BASE:08X}',
           'bytes': len(plain), 'plain_sha256': hashlib.sha256(plain).hexdigest(),
           'code_regions': [[f'{lo:08X}', f'{hi:08X}'] for lo, hi in f.regions],
           'instructions': int(inst.sum()), 'padding': int(pad.sum()),
           'padding_stored': 'xored' if f.pad_xored else 'plain',
           'instruction_runs': runs_of(inst), 'padding_runs': runs_of(pad), 'data_runs': runs_of(data)}
    if patch:
        doc['widescreen_patch'] = patch
    with open(name + '-table.json', 'w') as h:
        json.dump(doc, h, separators=(',', ':'))
        h.write('\n')
    open(name + '-table.bin', 'wb').write(np.packbits(inst).tobytes())
    print(f'written: {name}-table.json, {name}-table.bin')
    if images:
        m0 = mask_table(BASE, len(plain))
        sel = inst | pad if f.pad_xored else inst      # an official key-0 image has its padding XORed too
        custom = np.where(sel, p16 ^ m0, p16).astype('>u2').tobytes()
        for kind, img in (('standard', plain), ('custom', custom)):
            if kind in images:
                open(f'{name}-{kind}.bin', 'wb').write(img)
        print('written: ' + ', '.join(f'{name}-{kind}.bin' for kind in images)
              + ' (program data: keep an image of a game to yourself)')
        if dump is not None:
            print('  the Custom image is the input itself: ' + ('yes' if custom == dump else 'NO'))


def cmd_convert(a):
    """A raw program image (bytes from 06000000 on, as the CPU sees them) from one form to the other."""
    img = open(a.image, 'rb').read()
    if len(img) not in (0x800000, 0x1000000):
        sys.exit(f'{a.image}: {len(img)} bytes; a program image is 8 MB (one SIMM) or 16 MB (two)')
    name = a.name or os.path.splitext(os.path.basename(a.image))[0]
    say = lambda line: print('  ' + line)  # noqa: E731
    if a.to == 'custom':
        print(f'{a.image}: taken as a plain (Standard SH2) program; finding its instructions')
        plain, inst, pad, data, f = analyze(img, 'plain', log=say, hints=parse_hints(a))
        finish(name, name, None, plain, inst, pad, data, f, a.out, ('custom',))
    else:
        s16 = np.frombuffer(img, dtype='>u2')
        print(f'{a.image}: taken as a key-0 (Custom SH2) image; following it the way the cart does')
        plain, inst, pad, data, f = analyze(img, None, log=say, hints=parse_hints(a))
        if f.loose:
            print(f'  {len(f.loose)} stretches nothing refers to start behind data the image does not explain; if a '
                  'table sits right in front of one of them, its last halfwords may have been taken for '
                  'instructions (--data keeps a range as data). First ones: '
                  + ', '.join(f'{x:08X}' for x in sorted(f.loose)[:8]))
        if f.pad_xored:
            print(f'  the padding between routines is stored XORed too ({int(pad.sum())} halfwords), as in '
                  'Capcom\'s own 2nd Impact image')
        finish(name, name, None, plain, inst, pad, data, f, a.out, ('standard',))


def cmd_check(a):
    if a.pack:
        from darksoft import read_program_bank
        root = os.path.join(a.pack, 'SIMM 1-2')
        std, cus = read_program_bank(root, a.bank, 'Standard'), read_program_bank(root, a.bank, 'Custom')
    elif len(a.images) == 2:
        for p in a.images:
            size = os.path.getsize(p)
            if size not in (SIMM, 2 * SIMM):
                sys.exit(f'{p}: {size} bytes; a program image is 8 MB (one SIMM) or 16 MB (two)'
                         + ('. This looks like a file of a Darksoft pack, which holds half of every word of eight '
                            'games: give the pack folder and a bank instead (--pack DIR --bank N)'
                            if size == 4 * SIMM else ''))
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


AUDIT_LUA = r'''-- Made by cps3table.py: audits a Custom SH2 image against its table while it runs on MAME's dead-cart machine.
--   mame sfiii2n -rompath "@DIR@" -debug -debugger none -autoboot_script "@DIR@/audit.lua"
-- Play the program (or let it run), then close MAME. Findings are in "@DIR@/audit.txt":
--   EXEC <address>              the CPU executed a halfword the table does not call an instruction. On a security
--                               cart it would have executed garbage there: the table lacks an instruction.
--   READ <address> by pc <pc>   the program read, as data, a halfword the table calls an instruction. On a security
--                               cart the read returns the XORed value: the table calls data an instruction, or
--                               the program reads its own code (then the reads come from very few places).
local cpu = manager.machine.devices[":maincpu"]
local space = cpu.spaces["program"]
local dir = "@DIR@"
local f = io.open(dir .. "/audit.enc", "rb"); local enc = f:read("a"); f:close()
local out = io.open(dir .. "/audit.txt", "w")
local n = 0
for line in io.lines(dir .. "/audit.bp") do
  local a = tonumber(line, 16)
  if a then
    local id = cpu.debug:bpset(a, "1", "")
    cpu.debug:bpclear(id)        -- the action needs the breakpoint's own number: the next one set gets id + 1
    cpu.debug:bpset(a, "1", string.format('printf "EXEC %%08X",pc; bpdisable %X; g', id + 1))
    n = n + 1
  end
end
local seen, nread, reads = {}, 0, 0
local byte = string.byte
local function check(a)
  if byte(enc, ((a - 0x06000000) >> 1) + 1) == 1 and not seen[a] then
    seen[a] = true
    nread = nread + 1
    if nread <= 5000 then out:write(string.format("READ %08X by pc %08X\n", a, cpu.state["PC"].value)); out:flush() end
  end
end
cps3_audit_tap = space:install_read_tap(@LO@, @HI@ - 1, "cps3audit", function(offset, data, mask)
  reads = reads + 1
  if mask & 0xFFFF0000 ~= 0 then check(offset) end
  if mask & 0x0000FFFF ~= 0 then check(offset + 2) end
end)
cps3_audit_stop = emu.add_machine_stop_notifier(function()
  local nexec = 0
  for _, line in ipairs(manager.machine.debugger.consolelog) do
    local a = string.match(line, "EXEC (%x+)")
    if a then out:write("EXEC " .. a .. "\n"); nexec = nexec + 1 end
  end
  out:write(string.format("DONE %d data reads checked, %d breakpoints set: %d halfwords executed that are not in the table, "
    .. "%d instruction halfwords read as data\n", reads, n, nexec, nread))
  out:close()
end)
print("cps3table audit: " .. n .. " breakpoints, data reads watched in " .. string.format("%08X-%08X", @LO@, @HI@))
local nxt = os.getenv("CPS3_AUDIT_NEXT")
if nxt then dofile(nxt) end
'''


def cmd_mame(a):
    """A MAME rom folder that runs a Custom SH2 image the way a dead security cart does, and the audit files."""
    img = open(a.image, 'rb').read()
    if len(img) not in (0x800000, 0x1000000):
        sys.exit(f'{a.image}: {len(img)} bytes; a program image is 8 MB (one SIMM) or 16 MB (two)')
    doc = json.load(open(a.table))
    if doc.get('format') != 'cps3-instruction-table-1' or 'data_runs' not in doc:
        sys.exit(f'{a.table}: not a table file written by this version of cps3table.py')
    if doc['bytes'] != len(img):
        sys.exit('the table was made for an image of another size')
    out = os.path.abspath(a.out)
    d = os.path.join(out, 'sfiii2n')
    if os.path.exists(out) and os.listdir(out):
        sys.exit(f'{out} exists and is not empty: give a new folder')
    os.makedirs(d)
    blank = b'\xff' * 0x200000
    data = np.frombuffer(img, dtype=np.uint8)
    for simm in (1, 2):
        part = data[(simm - 1) * 0x800000:simm * 0x800000]
        for k in range(4):
            open(os.path.join(d, f'sfiii2-simm{simm}.{k}'), 'wb').write(
                part.reshape(-1, 4)[:, k].tobytes() if len(part) else blank)
    shutil.copyfile(a.bios, os.path.join(d, 'sfiii2_asia_nocd.29f400.u2'))
    have = {}
    if a.gfx:
        if os.path.isdir(a.gfx):
            names = {n: os.path.join(a.gfx, n) for n in os.listdir(a.gfx)}
            get = lambda n: open(names[n], 'rb').read()  # noqa: E731
        else:
            z = zipfile.ZipFile(a.gfx)
            names = {os.path.basename(i.filename): i for i in z.infolist()}
            get = lambda n: z.read(names[n])  # noqa: E731
        for n in names:
            mo = re.search(r'-simm([345])\.([0-7])$', n)
            if mo:
                have[(int(mo.group(1)), int(mo.group(2)))] = n
    for simm in (3, 4, 5):
        for k in range(8):
            open(os.path.join(d, f'sfiii2-simm{simm}.{k}'), 'wb').write(get(have[(simm, k)]) if (simm, k) in have else blank)
    n = len(img) // 2

    def runs(r):
        x = np.zeros(n, bool)
        for k in range(0, len(r), 2):
            x[r[k]:r[k] + r[k + 1]] = True
        return x
    inst, pad, known = runs(doc['instruction_runs']), runs(doc['padding_runs']), runs(doc['data_runs'])
    stored_inst = inst | pad if doc.get('padding_stored') == 'xored' else inst
    region = np.zeros(n, bool)
    for lo, hi in doc['code_regions']:
        region[(int(lo, 16) - BASE) // 2:(int(hi, 16) - BASE) // 2] = True
    bp = region & ~stored_inst & ~known
    open(os.path.join(out, 'audit.enc'), 'wb').write(stored_inst.astype(np.uint8).tobytes())
    with open(os.path.join(out, 'audit.bp'), 'w') as h:
        h.write(''.join(f'{BASE + 2 * int(i):08X}\n' for i in np.nonzero(bp)[0]))
    lo, hi = doc['code_regions'][0][0], doc['code_regions'][-1][1]
    lua = AUDIT_LUA.replace('@DIR@', out.replace('\\', '/')).replace('@LO@', '0x' + lo).replace('@HI@', '0x' + hi)
    open(os.path.join(out, 'audit.lua'), 'w').write(lua)
    print(f'{d}: BIOS, program ({len(img) // 0x800000} SIMM), {len(have)} graphics chips'
          + ('' if have else ' (none given: the program runs without graphics data)'))
    print(f'audit files: {int(stored_inst.sum())} halfwords stored as instructions, {int(bp.sum())} breakpoints on the '
          'halfwords of the code area that are neither instructions nor data the code is seen to read')
    print('to run it:')
    print(f'  mame sfiii2n -rompath "{out}"')
    print('to run it with the audit (play, then close MAME; findings in audit.txt):')
    print(f'  mame sfiii2n -rompath "{out}" -debug -debugger none -autoboot_script "{out}/audit.lua"')
    print('MAME will say the chips have wrong checksums: that is expected, the set name sfiii2n is only borrowed '
          'for its machine (key 0).')


# ---- Darksoft UltraSIMM pack files -----------------------------------------------------------------------------
# "SIMM 1-2/<Standard|Custom> SH2/SIMM<1|2>_Jumper_<U9|U10>_<kind>SH2*.bin": 32 MB each, 8 banks of 4 MB. A
# big-endian program word is (U9 halfword << 16) | U10 halfword, both stored little-endian. "SIMM 3-6/SIMM<n>_Final*.bin":
# 128 MB each, 8 banks of 16 MB; MAME's chip simm<n>.<i> is every other byte of the bank (the odd bytes for even i,
# the even bytes for odd i), starting (3 - i // 2) * 2 MB into that lane.
NBANK = 8


def pack_file(pack, sub, stem, variant=None):
    """The file <pack>/<sub>/<stem>*.bin; packs add suffixes to changed files (..._WarzardFIX.bin)."""
    d = os.path.join(pack, sub)
    fs = sorted(f for f in (os.listdir(d) if os.path.isdir(d) else []) if f.startswith(stem) and f.endswith('.bin'))
    if variant is not None:
        fs = [f for f in fs if f[len(stem):-4] == variant]
    if len(fs) != 1:
        sys.exit(f'{d}: expected one file {stem}*.bin' + (f' with the suffix "{variant}"' if variant else '')
                 + f', found {len(fs)} ({", ".join(fs) or "none"})'
                 + ('; say which with --gfx-variant (the part of the name after "Final", "" for none)' if len(fs) > 1 else ''))
    return os.path.join(d, fs[0])


def pack_program(pack, bank, kind, write=None):
    """Read (write=None) or write the bank's 16 MB program image, big-endian bytes, of 'Standard' or 'Custom'."""
    out = []
    for simm in (1, 2):
        halves = []
        for u in ('U9', 'U10'):
            path = pack_file(pack, f'SIMM 1-2/{kind} SH2', f'SIMM{simm}_Jumper_{u}_{kind}SH2')
            mm = np.memmap(path, dtype='<u2', mode='r' if write is None else 'r+')
            if len(mm) % NBANK:
                sys.exit(f'{path}: not a Darksoft program file')
            per = len(mm) // NBANK
            halves.append((mm, per))
        (u9, per), (u10, _) = halves
        if write is None:
            w = (u9[bank * per:(bank + 1) * per].astype(np.uint32) << 16) | u10[bank * per:(bank + 1) * per]
            out.append(w.astype('>u4').tobytes())
        else:
            w = np.frombuffer(write[(simm - 1) * 0x800000:simm * 0x800000], dtype='>u4').astype(np.uint32)
            if len(w) != per:
                sys.exit('the program image does not fill a bank')
            u9[bank * per:(bank + 1) * per] = (w >> 16).astype('<u2')
            u10[bank * per:(bank + 1) * per] = (w & 0xFFFF).astype('<u2')
            u9.flush()
            u10.flush()
    return b''.join(out)


def pack_gfx(pack, bank, variant=None, write=None):
    """Read the bank's graphics chips {(simm 3-6, chip 0-7): bytes}, or write the ones given in `write`."""
    out = {}
    for n in (3, 4, 5, 6):
        d = os.path.join(pack, 'SIMM 3-6')
        stem = f'SIMM{n}_Final'
        fs = sorted(f for f in (os.listdir(d) if os.path.isdir(d) else []) if f.startswith(stem) and f.endswith('.bin'))
        if len(fs) > 1:                              # 2021-04-02: SIMM5_Final_MakotoFIX.bin and ..._reTHIRD.bin
            if variant is None:
                sys.exit(f'{d} has several files for SIMM {n} ({", ".join(fs)}): say which with --gfx-variant '
                         '(the text between "Final" and ".bin", for example _MakotoFIX)')
            fs = [f for f in fs if f[len(stem):-4] == variant]
        if len(fs) != 1:
            sys.exit(f'{d}: no file {stem}' + (variant or '') + '.bin')
        path = os.path.join(d, fs[0])
        mm = np.memmap(path, dtype=np.uint8, mode='r' if write is None else 'r+')
        blk = mm[bank * 0x1000000:(bank + 1) * 0x1000000]
        for i in range(8):
            lane = blk[1 - i % 2::2]
            o = (3 - i // 2) * 0x200000
            if write is None:
                out[(n, i)] = lane[o:o + 0x200000].tobytes()
            elif (n, i) in write:
                lane[o:o + 0x200000] = np.frombuffer(write[(n, i)], dtype=np.uint8)
        if write is not None:
            mm.flush()
    return out


def read_gfx_chips(path):
    """{(simm 3-6, chip): bytes} from a MAME set (.zip or folder)."""
    if os.path.isdir(path):
        names = {n: os.path.join(path, n) for n in os.listdir(path)}
        get = lambda n: open(names[n], 'rb').read()  # noqa: E731
    else:
        z = zipfile.ZipFile(path)
        names = {os.path.basename(i.filename): i for i in z.infolist()}
        get = lambda n: z.read(names[n])  # noqa: E731
    out = {}
    for n in names:
        mo = re.search(r'-simm([3-6])\.([0-7])$', n)
        if mo:
            d = get(n)
            if len(d) != 0x200000:
                sys.exit(f'{n}: a graphics chip is 2 MB')
            out[(int(mo.group(1)), int(mo.group(2)))] = d
    return out


def cmd_from_darksoft(a):
    """One bank of a Darksoft pack as raw program images and, with --game, as a MAME set."""
    if not 0 <= a.bank < NBANK:
        sys.exit('--bank is 0 to 7')
    std, cus = pack_program(a.pack, a.bank, 'Standard'), pack_program(a.pack, a.bank, 'Custom')
    os.makedirs(a.out, exist_ok=True)
    open(os.path.join(a.out, f'bank{a.bank}-standard.bin'), 'wb').write(std)
    open(os.path.join(a.out, f'bank{a.bank}-custom.bin'), 'wb').write(cus)
    print(f'bank {a.bank}: written {a.out}/bank{a.bank}-standard.bin and bank{a.bank}-custom.bin (16 MB program images)')
    if not a.game:
        print('no --game: no MAME set made')
        return
    title, key = GAMES[a.game]
    d = os.path.join(a.out, a.game)
    os.makedirs(d, exist_ok=True)
    if key is None:
        prog = cus                                   # 2nd Impact's machine runs the key-0 form as it is
        note = 'the Custom SH2 program as it is (key 0)'
    else:
        prog = (np.frombuffer(std, dtype='>u2') ^ mask_table(BASE, len(std), *key)).astype('>u2').tobytes()
        note = f'the Standard SH2 program XORed whole with the key {key[0]:08X} {key[1]:08X}'
    lanes = np.frombuffer(prog, dtype=np.uint8).reshape(-1, 4)
    for simm in (1, 2):
        for k in range(4):
            open(os.path.join(d, f'{a.game}-simm{simm}.{k}'), 'wb').write(
                lanes[(simm - 1) * 0x200000:simm * 0x200000, k].tobytes())
    gfx = pack_gfx(a.pack, a.bank, a.gfx_variant)
    for (n, i), data in gfx.items():
        open(os.path.join(d, f'{a.game}-simm{n}.{i}'), 'wb').write(data)
    print(f'{d}: MAME chips for {title}: {a.game}-simm1.0 .. simm2.3 ({note}) and {len(gfx)} graphics chips '
          f'{a.game}-simm3.0 .. simm6.7')
    print('add the BIOS chip of the MAME set you want to run it as (a NO CD one), and name the folder after that '
          'set. MAME takes the chips it knows by name and reports wrong checksums where the bank differs from the '
          'official set.')


# ---- the widescreen game as a MAME set and as MiSTer files ----------------------------------------------------------
# The patch -> the MAME NO CD set that runs that program, and what the MiSTer file says. (tools/cps3sets.py has the
# machines, the BIOS chips and the MRA layout; they are the ones tools/export_sets.py uses for a patched pack.)
MAME_SETS = {
    'bank0-sfiii-new-generation': dict(mame='sfiiina', key='sfiii', eeprom='sfiiina', id='sfiiinwo', year=1997,
                                       title='Street Fighter III: New Generation', buttons='BUTTONS6'),
    'bank3-jojos-venture': dict(mame='jojonr2', key='jojo', eeprom='jojon', id='jojowo', year=1998,
                                title="JoJo's Venture", buttons='BUTTONS_JOJO'),
    'bank4-jojos-bizarre-adventure': dict(mame='jojobanr2', key='jojoba', eeprom='jojobanr2', id='jojobawo', year=1999,
                                          title="JoJo's Bizarre Adventure: Heritage for the Future",
                                          buttons='BUTTONS_JOJO'),
    'jojos-venture-990128': dict(mame='jojon', key='jojo', eeprom='jojon', id='jojonwo', year=1999,
                                 title="JoJo's Venture (990128)", buttons='BUTTONS_JOJO'),
    'jojos-bizarre-adventure-990927': dict(mame='jojobanr1', key='jojoba', eeprom='jojobanr2', id='jojobanr1wo',
                                           year=1999, buttons='BUTTONS_JOJO',
                                           title="JoJo's Bizarre Adventure: Heritage for the Future (990927)"),
    'jojos-bizarre-adventure-991015': dict(mame='jojoban', key='jojoba', eeprom='jojobanr2', id='jojobanwo',
                                           year=1999, buttons='BUTTONS_JOJO',
                                           title="JoJo's Bizarre Adventure: Heritage for the Future (991015)"),
    'bank5-sfiii-3rd-strike': dict(mame='sfiii3nr1', key='sfiii3', eeprom='sfiii3nr1', id='sfiii3wo', year=1999,
                                   title='Street Fighter III 3rd Strike: Fight for the Future', buttons='BUTTONS6'),
    'bank6-sfiii-makoto-fix': dict(mame='sfiii3n', key='sfiii3', eeprom='sfiii3n', id='sfiii3nwo', year=1999,
                                   title='Street Fighter III 3rd Strike: Fight for the Future (990608)',
                                   buttons='BUTTONS6'),
}
NO_MAME_SET = {
    'bank1-warzard': "Red Earth's patch keeps its code in SIMM 2, and MAME's Red Earth machine (and the MiSTer core's) "
                     'has one program SIMM. The app of this project runs Warzard on the 3rd Strike machine instead '
                     '(README, "MAME").',
    'bank7-sfiii-4rd-strike': '4rd Strike is a hack with graphics of its own, not an official set: the app of this '
                              'project makes its MAME and MiSTer files from a Darksoft pack (README, "MAME").',
}
MISTER_TEXT = """Widescreen CPS3 game for MiSTer (Jotego's jtcps3 core), made by tools/cps3table.py from your own set or pack

Copy the folders to the MiSTer SD card root (/media/fat):
    _Arcade/_CPS3 Widescreen/*.mra   -> /media/fat/_Arcade/_CPS3 Widescreen/
    games/mame/*.zip                  -> /media/fat/games/mame/
The core itself (jtcps3) must already be installed in /media/fat/_Arcade/cores/, and while Jotego's CPS3 core is
in beta it also needs jtbeta.zip in games/mame, the same as his own CPS3 MRAs. The MRA uses only its own zip, so
your normal CPS3 zips stay untouched.

The program is the official one with the widescreen patch and nothing else: the region is read from the BIOS, so
the core's "BIOS region" setting works as for the unpatched game. (From a Darksoft pack, his changes for his BIOS
are taken out first.) Turn widescreen on in the game's service menu: SCREEN MODE, then save.

The MRA follows Jotego's published CPS3 MRAs (same header, ROM order and interleave); the tool checked that it
assembles to the program it was made from. It has not been run on a MiSTer.
"""


def find_bios(path, family, C):
    """(crc, bytes, file name) of the first NO CD BIOS chip of that key family in a MAME set, or None."""
    if os.path.isdir(path):
        members = [(n, (lambda p=os.path.join(path, n): open(p, 'rb').read()), None) for n in sorted(os.listdir(path))
                   if os.path.isfile(os.path.join(path, n)) and os.path.getsize(os.path.join(path, n)) == C.BIOS_SIZE]
    elif zipfile.is_zipfile(path):
        z = zipfile.ZipFile(path)
        members = [(os.path.basename(i.filename), (lambda i=i: z.read(i)), f'{i.CRC:08x}')
                   for i in sorted(z.infolist(), key=lambda i: i.filename) if i.file_size == C.BIOS_SIZE]
    else:
        sys.exit(f'{path}: not a folder and not a .zip')
    for name, get, crc in members:
        data = get() if crc is None else None
        crc = crc or f'{zlib.crc32(data):08x}'
        if crc in C.BIOSES and C.BIOSES[crc][0] == family:
            return crc, data if data is not None else get(), name
    return None


def pack_gfx_for(pack, bank, variant):
    """The bank's graphics chips; where the pack has several files for a SIMM and no variant is named, the files
    must hold the same bytes for this bank."""
    d = os.path.join(pack, 'SIMM 3-6')
    stem = 'SIMM5_Final'
    vs = sorted(f[len(stem):-4] for f in (os.listdir(d) if os.path.isdir(d) else [])
                if f.startswith(stem) and f.endswith('.bin'))
    if variant is not None or len(vs) < 2:
        return pack_gfx(pack, bank, variant)
    chips = [pack_gfx(pack, bank, v) for v in vs]
    if any(c != chips[0] for c in chips[1:]):
        sys.exit(f'to-mame: the pack has several SIMM 5 files and they differ in bank {bank}: say which with '
                 '--gfx-variant (' + ', '.join(f'"{v}"' for v in vs) + ')')
    print(f'graphics: the pack\'s SIMM 5 files ({", ".join(vs)}) hold the same bytes for bank {bank}')
    return chips[0]


def pack_for_mame(a, C):
    """(plain program with the widescreen patch, the patch, the graphics chips) from bank --bank of a Darksoft pack:
    his program with his changes for his BIOS taken out again."""
    if a.game or a.rev:
        sys.exit('to-mame: --game and --rev are for a MAME set; a bank of a pack says what it is itself')
    if a.bank is None or not 0 <= a.bank < NBANK:
        sys.exit('to-mame: a Darksoft pack needs --bank, 0 to 7')
    std = pack_program(a.source, a.bank, 'Standard')
    print(f'{a.source}, bank {a.bank}: the Standard SH2 program')
    found = None
    patches = load_patches(a.patches or PATCH_DIR) if os.path.isdir(a.patches or PATCH_DIR) else []
    for patch in patches:
        state, _ = patch_state(std, patch[2])
        if state in ('fits', 'applied'):
            found = patch, state
            break
    if found is None:
        sys.exit(f'to-mame: no widescreen patch fits bank {a.bank}, and none is in it; nothing written (to-mame makes '
                 'the widescreen games only, and 2nd Impact has a wide screen setting of its own; pack-list says what '
                 'each bank holds)')
    (name, label, runs), state = found
    print(f'widescreen patch: {name} ' + ('is already in this program' if state == 'applied' else 'fits this program')
          + f' (made for {label})')
    if name not in MAME_SETS:
        sys.exit(f'to-mame: {NO_MAME_SET[name]} Nothing written')
    game = MAME_SETS[name]['key']
    code = FAMILY_CODE.get(game)
    bios = find_bios(a.bios, game, C) if a.bios else None
    if bios:
        bid = C.crypt_words(bios[1], 0, game)[BIOS_ID:BIOS_ID + 8]
        if bid[:4] == b'CAP-' and bid[7:8] == b'-':
            code = bid[4:7]
    if code is None:
        sys.exit(f'to-mame: the BIOS checks the game code in the program\'s cart ID, and the code of '
                 f'{GAMES[game][0]} is not known here: name a set of yours with its NO CD BIOS chip with --bios, and '
                 'the code is read from that chip')
    changes, notes = undo_darksoft_changes(game, std, name, code)
    print(f"Darksoft's changes for his BIOS taken out: {len(changes)} halfwords"
          + (' (none found)' if not changes else ''))
    for line in notes:
        print('  ' + line)
    plain = bytearray(makoto(with_changes(std, 'plain', changes), 'plain', a.makoto_fix))
    if patch_state(bytes(plain), runs)[0] != state:
        sys.exit(f'to-mame: {name} no longer fits once his changes are out; nothing written')
    if state == 'fits':
        for off, _, new, _ in runs:
            plain[off:off + len(new)] = new
        print(f'  applied: {sum(len(new) for _, _, new, _ in runs)} bytes at {len(runs)} places')
    return bytes(plain), (name, label, runs), pack_gfx_for(a.source, a.bank, a.gfx_variant)


def makoto_title(plain):
    """' [Makoto fix]' for a program with Darksoft's Makoto fix in it, so its MRA is not named as the one without."""
    return ' [Makoto fix]' if makoto_state(plain) == 'applied' else ''


def is_pack(path):
    return os.path.isdir(os.path.join(path, 'SIMM 1-2'))


def cmd_to_mame(a):
    """An official set, or a bank of a Darksoft pack, with the widescreen patch as a MAME NO CD set and as MiSTer
    files (--format)."""
    try:
        import cps3sets as C
    except ImportError as e:
        sys.exit(f'to-mame needs cps3sets.py, darksoft.py and darksoft_gfx.py next to this tool ({e})')
    fmt = a.format or ('both' if a.mister else 'mame')
    if a.format and a.mister and a.format != 'both':
        sys.exit('to-mame: --mister is --format both; leave one of them out')
    if is_pack(a.source):
        plain, (name, label, runs), gfx = pack_for_mame(a, C)
        conf = MAME_SETS[name]
        fam = conf['key']
        bios_from = a.bios
        write_set(a, C, plain, name, conf, fam, gfx, bios_from, fmt,
                  title=conf['title'] + f' [Darksoft pack, bank {a.bank}]' + makoto_title(plain),
                  origin=f'tools/cps3table.py from bank {a.bank} of your\n     Darksoft pack: his program with his changes '
                         'for his BIOS taken out and the widescreen patch, the region read from the BIOS')
        return
    if a.bank is not None or a.gfx_variant is not None:
        sys.exit(f'to-mame: --bank and --gfx-variant are for a Darksoft pack, and {a.source} is not one (no "SIMM 1-2" '
                 'in it)')
    pre, stored = read_set(a.source, a.rev)
    game = a.game or pre
    if game not in GAMES:
        sys.exit(f'chips named "{pre}": not a game this knows; say which with --game ({", ".join(GAMES)})')
    title, key = GAMES[game]
    print(f'{title}: {len(stored) // SIMM} program SIMM(s), '
          + ('stored for key 0 (instructions XORed, data plain)' if key is None
             else f'stored XORed whole with the key {key[0]:08X} {key[1]:08X}'))
    stored, patch = identify(game, stored, key, None, a)
    if key is None:
        sys.exit('to-mame: nothing to make. 2nd Impact has a wide screen setting of its own; your set is what MAME '
                 'and MiSTer run')
    if patch is None:
        sys.exit('to-mame: no widescreen patch fits this program (see above); nothing written')
    name, label, runs = patch
    if name not in MAME_SETS:
        sys.exit(f'to-mame: {NO_MAME_SET[name]} Nothing written')
    conf = MAME_SETS[name]
    fam = conf['key']
    if C.KEYS[fam] != key:
        sys.exit(f'to-mame: {name} is a patch for the {fam} key, and this set is stored with another')
    plain = bytearray(as_plain(stored, key))
    for off, _, new, _ in runs:
        plain[off:off + len(new)] = new
    plain = bytes(plain)
    print(f'  applied: {sum(len(new) for _, _, new, _ in runs)} bytes at {len(runs)} places. Darksoft\'s changes '
          'are not made: the region is read from the BIOS, as in the official game')
    write_set(a, C, plain, name, conf, fam, read_gfx_chips(a.source), a.bios or a.source, fmt,
              title=conf['title'] + ' [official program]' + makoto_title(plain),
              origin='tools/cps3table.py from your own\n     set: the official program with the widescreen patch, the '
                     'region read from the BIOS')


def write_set(a, C, plain, name, conf, fam, gfx, bios_from, fmt, title, origin):
    """The MAME set (fmt 'mame' or 'both') and the MiSTer files (fmt 'mister' or 'both') of a plain program with
    the widescreen patch in it. bios_from: where to look for the NO CD BIOS chip (None: nowhere)."""
    simms = C.MACHINES[fam]
    if 2 in simms and len(plain) < 2 * SIMM:
        sys.exit(f'to-mame: MAME set {conf["mame"]} has two program SIMMs and this set holds one')
    files = {}
    lanes = np.frombuffer(C.crypt_words(plain, BASE, fam), dtype=np.uint8).reshape(-1, 4)
    for simm in (1, 2):
        if simm in simms:
            for i in range(4):
                files[f'{fam}-simm{simm}.{i}'] = lanes[(simm - 1) * 0x200000:simm * 0x200000, i].tobytes()
    for simm, n in simms.items():
        for i in range(n if simm > 2 else 0):
            if (simm, i) not in gfx:
                sys.exit(f'to-mame: the set has no graphics chip simm{simm}.{i}, which MAME set {conf["mame"]} needs')
            files[f'{fam}-simm{simm}.{i}'] = gfx[(simm, i)]
    bios = find_bios(bios_from, fam, C) if bios_from else None
    ones = ', '.join(f'{v[1]}' for v in C.BIOSES.values() if v[0] == fam)
    if bios:
        crc, data, member = bios
        files[C.BIOS_NAME[fam]] = data
        print(f'BIOS: {member} from {bios_from} ({C.BIOSES[crc][1]}), written as {C.BIOS_NAME[fam]}')
    elif fmt != 'mame':
        sys.exit(f'to-mame: no NO CD BIOS chip of this game in {bios_from}; the MiSTer files need one. Name a set of '
                 f'yours that has it with --bios ({ones})' if bios_from else
                 'to-mame: the MiSTer files need the NO CD BIOS chip of this game, and a Darksoft pack has none (his '
                 f'BIOS is his own): name a MAME set of yours that has it with --bios ({ones})')
    elif bios_from:
        print(f'BIOS: none in {bios_from}; the set is written without one, and MAME then takes the BIOS chip from '
              'your own set of the game (give both folders in -rompath), or name a set with --bios')
    else:
        print('BIOS: none (a Darksoft pack has none of the official ones); the set is written without one, and MAME '
              'then takes the BIOS chip from your own set of the game (give both folders in -rompath), or name a set '
              'with --bios')
    # the chips must decrypt back to the patched program
    for simm in (1, 2):
        if simm in simms:
            enc = bytearray(SIMM)
            for i in range(4):
                enc[i::4] = files[f'{fam}-simm{simm}.{i}']
            if C.crypt_words(bytes(enc), BASE + (simm - 1) * SIMM, fam) != plain[(simm - 1) * SIMM:simm * SIMM]:
                sys.exit('to-mame: internal check failed (the chips do not decrypt to the program); nothing written')
    if fmt != 'mister':
        d = os.path.join(a.out, 'mame')
        os.makedirs(d, exist_ok=True)
        zip_path = os.path.join(d, conf['mame'] + '.zip')
        C.write_zip(zip_path, files)
        print(f'written: {zip_path} ({len(files)} chips; MAME set {conf["mame"]})')
        print('to run it (its OWN nvram folder matters: MAME keeps a copy of the program SIMMs in nvram/<set> and '
              'boots from that copy afterwards, so a folder shared with the unpatched game runs whichever was there '
              'first):')
        print(f'  mame {conf["mame"]} -rompath "{d}" -nvram_directory "{d}/nvram"')
        print('MAME says the program chips have wrong checksums; that is expected. Widescreen: service menu (F2), '
              'SCREEN MODE, WIDE, save.')
    if fmt == 'mame':
        return
    g = dict(conf, prefix=fam, machine=fam, bank=None, buttons=getattr(C, conf['buttons']), title=title)
    zname = conf['id'] + '.zip'
    stream = C.assemble(C.mra_text(g, zname, fam, files, '0' * 32, origin), lambda n, _z: files[n])
    text = C.mra_text(g, zname, fam, files, C.md5(stream), origin)
    h = stream[:32]
    for simm in (1, 2):
        if simm in simms:
            at = 32 + (int.from_bytes(h[2 * C.STREAM.index(simm):][:2], 'big') << 16)
            raw = bytearray(stream[at:at + SIMM])      # program SIMMs go in as 16-bit little endian
            raw[0::2], raw[1::2] = raw[1::2], raw[0::2]
            if C.crypt_words(bytes(raw), BASE + (simm - 1) * SIMM, fam) != plain[(simm - 1) * SIMM:simm * SIMM]:
                sys.exit('to-mame: internal check failed (the MRA does not assemble to the program)')
    if not C.bios_plain_ok(C.crypt_words(stream[32:32 + C.BIOS_SIZE], 0, fam)):
        sys.exit('to-mame: internal check failed (the BIOS in the MRA stream does not decrypt)')
    m = os.path.join(a.out, 'mister')
    zd, md = os.path.join(m, 'games', 'mame'), os.path.join(m, '_Arcade', '_CPS3 Widescreen')
    os.makedirs(zd, exist_ok=True)
    os.makedirs(md, exist_ok=True)
    C.write_zip(os.path.join(zd, zname), files)
    mra = os.path.join(md, g['title'].replace(': ', ' - ').replace(' / ', ' - ').replace('/', '-') + ' (widescreen).mra')
    open(mra, 'w', encoding='utf-8', newline='\n').write(text)
    open(os.path.join(m, 'README.txt'), 'w', encoding='utf-8', newline='\n').write(MISTER_TEXT)
    print(f'written for MiSTer: {mra}')
    print(f'                    {os.path.join(zd, zname)}  (assembles to {len(stream):#x} bytes, md5 {C.md5(stream)})')
    print(f'                    {os.path.join(m, "README.txt")} says where they go on the SD card')


def cmd_copy_bank(a):
    """One bank of a pack, or all eight, copied into another pack as it is: both program files and the graphics."""
    if a.bank == 'all':
        if a.to_bank is not None:
            sys.exit('--bank all copies every bank to its own number: leave --to-bank out')
        banks = list(range(NBANK))
    elif a.bank.isdigit() and int(a.bank) < NBANK:
        banks = [int(a.bank)]
    else:
        sys.exit('--bank is 0 to 7, or all')
    if a.to_bank is not None and not 0 <= a.to_bank < NBANK:
        sys.exit('--bank and --to-bank are 0 to 7')
    tv = a.gfx_variant if a.to_gfx_variant is None else a.to_gfx_variant
    for bank in banks:
        to = bank if a.to_bank is None else a.to_bank
        if os.path.realpath(a.source) == os.path.realpath(a.pack) and to == bank:
            sys.exit('the source pack and --pack are the same folder and the same bank: nothing to copy')
        print(f'bank {bank} of {a.source} -> bank {to} of {a.pack}')
        parts = []
        for kind in ('Standard', 'Custom'):
            src, now = pack_program(a.source, bank, kind), pack_program(a.pack, to, kind)
            diff = int((np.frombuffer(src, dtype=np.uint8) != np.frombuffer(now, dtype=np.uint8)).sum())
            print(f'  {kind} SH2 program: {diff} bytes differ' + ('' if diff else ' (the bank holds it already)'))
            parts.append((kind, src))
        gfx = {}
        if not a.no_gfx:
            gfx, now = pack_gfx(a.source, bank, a.gfx_variant), pack_gfx(a.pack, to, tv)
            diff = sum(int((np.frombuffer(gfx[k], dtype=np.uint8) != np.frombuffer(now[k], dtype=np.uint8)).sum())
                       for k in gfx)
            print(f'  graphics, SIMM 3 to 6: {diff} bytes differ' + ('' if diff else ' (the bank holds them already)'))
        else:
            print('  graphics: left as they are (--no-gfx)')
        if not a.write:
            print(f'nothing written (no --write). With --write, bank {to} of {a.pack} becomes a copy of that bank.')
            continue
        for kind, src in parts:
            pack_program(a.pack, to, kind, write=src)
        if gfx:
            pack_gfx(a.pack, to, tv, write=gfx)
        print(f'bank {to} of {a.pack} written: Standard SH2 and Custom SH2 program files'
              + (', graphics' if gfx else ''))


def cmd_to_darksoft(a):
    """A MAME set or a plain program image into one bank of a Darksoft pack: Standard, Custom and graphics."""
    if not 0 <= a.bank < NBANK:
        sys.exit('--bank is 0 to 7')
    say = lambda line: print('  ' + line)  # noqa: E731
    gfx = {}
    image = getattr(a, 'image', None)         # slots: a bank's program, handed over as bytes (source names it)
    if image is not None or (os.path.isfile(a.source) and not zipfile.is_zipfile(a.source)):
        stored = image if image is not None else open(a.source, 'rb').read()
        if len(stored) not in (0x800000, 0x1000000):
            sys.exit(f'{a.source}: a plain program image is 8 or 16 MB; or give a MAME set (.zip or folder)')
        if getattr(a, 'key0', False):       # slots: the Custom program of a 2nd Impact bank
            print(f'{a.source}: its Custom SH2 program, read as the cartridge reads it')
            key, game, official = None, 'sfiii2', False
        else:
            print(f'{a.source}: taken as a plain (Standard SH2) program')
            key, game, official = 'plain', a.game, False
    elif is_unicd(a.source):
        stored, gfx, found = read_unicd(a.source)
        key, game, official = 'plain', a.game or found, False
        print(f'{a.source}: a game folder of a UniCD image, a plain (Standard SH2) program'
              + (f' of {GAMES[game][0]}' if game else '') + f'; {len(gfx)} graphics chips')
    else:
        pre, stored = read_set(a.source, a.rev)
        game = a.game or pre
        if game not in GAMES:
            sys.exit(f'chips named "{pre}": not a game this knows; say which with --game ({", ".join(GAMES)})')
        title, key = GAMES[game]
        print(f'{title}: ' + ('stored for key 0' if key is None else 'stored with the game key'))
        gfx = read_gfx_chips(a.source)
        official = True
    stored, patch = identify(game, stored, key, a.ultrabios, a, official)
    stored, key, marks = widescreen(stored, key, patch, a)
    if a.gfx:
        gfx = read_gfx_chips(a.gfx)
    plain, inst, pad, data, f = analyze(stored, key, log=say, hints=parse_hints(a), patch=marks)
    p16 = np.frombuffer(plain, dtype='>u2')
    stored_inst = inst | pad if f.pad_xored else inst   # an official key-0 image has its padding XORed too: keep it
    custom = np.where(stored_inst, p16 ^ mask_table(BASE, len(plain)), p16).astype('>u2').tobytes()
    fill = b'\xff' * (0x1000000 - len(plain))        # a game with one program SIMM: SIMM 2 stays empty
    print(f'program: {len(plain) // 0x800000} SIMM, {int(inst.sum())} instruction halfwords; graphics chips: {len(gfx)}')
    std_img, cus_img = bytearray(plain + fill), bytearray(custom + fill)
    if a.sums:
        print('byte sums for the SIMM check (the table in the BIOS: SIMM 1-6 = 3F E9 DF 8E E1 50):')
        fix_program_sums(std_img, None, say, 'Standard ', a.simm1)
        fix_program_sums(cus_img, stored_inst, say, 'Custom   ', a.simm1)
    else:
        print('byte sums: not adjusted (--no-sums); the SIMM check of the test menu will show the changed SIMMs as NG')
    for kind in ('Standard', 'Custom'):
        for simm in (1, 2):
            for u in ('U9', 'U10'):
                pack_file(a.pack, f'SIMM 1-2/{kind} SH2', f'SIMM{simm}_Jumper_{u}_{kind}SH2')   # all there?
    do_gfx = bool(gfx) and not a.no_gfx
    if do_gfx and a.sums:
        # the graphics SIMMs as they will be in the bank: the chips written, the others as the bank has them
        now = pack_gfx(a.pack, a.bank, a.gfx_variant)
        gfx = dict(gfx)
        for n in (3, 4, 5, 6):
            mine = [i for i in range(8) if (n, i) in gfx]
            total = sum(int(np.frombuffer(gfx.get((n, i), now[(n, i)]), dtype=np.uint8).sum()) for i in range(8)) & 0xFF
            if not mine:
                say(f'graphics SIMM {n}: no chip of this game, left as the bank has it (byte sum {total:02X}, table '
                    f'{SIMM_SUMS[n]:02X})')
                continue
            chip = bytearray(gfx[(n, mine[-1])])
            chip[GFX_SUM_BYTE] = (chip[GFX_SUM_BYTE] + SIMM_SUMS[n] - total) & 0xFF
            gfx[(n, mine[-1])] = bytes(chip)
            say(f'graphics SIMM {n}: byte sum {total:02X} -> {SIMM_SUMS[n]:02X} (byte {GFX_SUM_BYTE:06X} of chip '
                f'simm{n}.{mine[-1]} = {chip[GFX_SUM_BYTE]:02X})')
    if not a.write:
        print(f'nothing written (no --write). With --write, bank {a.bank} of {a.pack} would get the Standard SH2 '
              'program, the Custom SH2 program and the graphics chips. Work on a COPY of your pack.')
        return
    pack_program(a.pack, a.bank, 'Standard', write=bytes(std_img))
    pack_program(a.pack, a.bank, 'Custom', write=bytes(cus_img))
    if do_gfx:
        pack_gfx(a.pack, a.bank, a.gfx_variant, write=gfx)
    print(f'bank {a.bank} of {a.pack} written: Standard SH2 and Custom SH2 program files'
          + (f', {len(gfx)} graphics chips' if do_gfx else ', graphics left as they were'))


# ---- a pack built slot by slot, and the files of a cps3-nos kit ---------------------------------------------------
# What each of Darksoft's own Standard SH2 banks is: SHA-256 of the SIMM 1 program with the sum byte 067FEE07 set
# to 00 (as in DARKSOFT_SIMM1) -> the game.
BANK_NAMES = {
    'e42487ce75185204db20c5630ffbcbcbf4c05158198acb4993a90bf386059774': 'Street Fighter III New Generation 970204',
    'be0f6733c026086842fa253fa8730a23bc4688ecbe48fb206015f195b05d19b3': 'Red Earth / Warzard 961121',
    '7c85c4735a81be23f3c665f28dd06d8dca835ec45e1547378f415fb1c05ffc4c': 'Red Earth / Warzard 961121 (with his Warzard fix of 2021-04-02)',
    '386ef7eea7a120cca1c0bf0900f0dcc85d5d6a2ccb67d96132d2fa2b0ae2d036': 'Street Fighter III 2nd Impact 970930',
    'cd643fd75daaf75380f8d68eee4038bd4e546cfbac6ff9cc2090597566a1b55c': "JoJo's Venture 981202",
    '6a8c87b03116e17aba7b9bdee71a21806a743a8b6ca107c506f2fcf8fd9f8504': "JoJo's Bizarre Adventure (HFTF) 990913",
    '07bfbe444aaf3779559f8902919fe6828cca5eb7eb729eb8da24bad68762ca89': 'Street Fighter III 3rd Strike 990512',
    '8e48fc68b93bf6141e8ea3e591b0067bfb9c3a4eaf3da9e35e406c76a9218fa6':
        'Street Fighter III 3rd Strike 990608 (his "Makoto Fix" bank: Capcom\'s fixed revision)',
    '5e46d09d87c54a735eda93aa53da7cdf450261b9ed9bd2d886c52e530136dda5': 'Street Fighter III 4rd Strike',
}
# Darksoft's Standard SH2 file of 2nd Impact (in BANK_NAMES above). 2nd Impact is officially a key-0 program, so
# his Custom file is the official program and his Standard file is that program decoded with his table: where the
# table lacks an instruction (348 halfwords), the Standard file still holds it encrypted. slots makes the Standard
# program anew from the bank's Custom program.
DARKSOFT_2I = '386ef7eea7a120cca1c0bf0900f0dcc85d5d6a2ccb67d96132d2fa2b0ae2d036'
# That program with every instruction decoded (the same SHA-256 rule): what slots writes, and what the official set
# gives with Darksoft's changes.
CORRECTED = {
    '86c1e4b98b4d9d0fb81c91802d493d6c78df9adade0a8f090c9ce3e7dc95c762': 'Street Fighter III 2nd Impact 970930, the Standard SH2 file corrected',
}


def standard_fix_fits(std):
    """Is this Standard SH2 program Darksoft's own file of 2nd Impact?"""
    simm1 = bytearray(std[:SIMM])
    simm1[SUM_BYTE] = 0
    return hashlib.sha256(simm1).hexdigest() == DARKSOFT_2I


# The game a program is, by its title text, for a program that no checksum and no patch names. Looked for in the plain program in this order, the
# first found is the one: 3rd Strike still holds 2nd Impact's title, and HFTF holds "VENTURE".
BANK_MARKS = [(b'3rd STRIKE', 'Street Fighter III 3rd Strike'),
              (b'STREET FIGHTER $ 2ND IMPACT', 'Street Fighter III 2nd Impact'),
              (b'HERITAGE', "JoJo's Bizarre Adventure (HFTF)"),
              (b'VENTURE', "JoJo's Venture"),
              (b'NEW GENERATION', 'Street Fighter III New Generation')]


def bank_name(std, patches):
    """What the Standard SH2 program of a bank is, as far as this tool can tell: (text, a widescreen patch fits)."""
    simm1 = bytearray(std[:SIMM])
    if simm1 == b'\xff' * SIMM or not any(simm1):
        return 'empty', False
    text, fits = bank_name_of(std, simm1, patches)
    if makoto_state(std) == 'applied':
        text = text.replace(', with the widescreen patch', '') + ", with Darksoft's Makoto fix" + (
            ' and the widescreen patch' if ', with the widescreen patch' in text else '')
    return text, fits


def bank_name_of(std, simm1, patches):
    simm1[SUM_BYTE] = 0
    digest = hashlib.sha256(simm1).hexdigest()
    if digest in CORRECTED:
        return CORRECTED[digest], False
    known = BANK_NAMES.get(digest)
    fits = None
    for _, label, runs in patches:
        state, _ = patch_state(std, runs)
        if state == 'applied':
            return f'{label}, with the widescreen patch', False
        if state == 'fits' and fits is None:
            fits = label
    if known:
        return f"{known}, Darksoft's own file", fits is not None
    if fits:
        return fits, True
    for mark, name in BANK_MARKS:
        if mark in std:
            return f'{name} (by its title text; not a version this tool knows by checksum)', False
    return 'a program this tool has no name for', False


def fit_state(plain, patches):
    """('fits' | 'applied' | 'no', the label of that patch or None): the first patch that fits the plain program,
    or that is in it already."""
    for _, label, runs in patches:
        state, _ = patch_state(plain, runs)
        if state in ('fits', 'applied'):
            return state, label
    return 'no', None


def slot_source(src, game, rev, ultrabios, patches):
    """(what a set or plain image named with --slot is, its fit_state, its makoto_state: 'darksoft' when Darksoft's
    changes put his Makoto fix in). Read before anything is
    written, so that a source that cannot go in stops the run while the new pack is still unmade. The patch is judged
    as the write judges it: on the program with Darksoft's changes made when they are asked for."""
    if os.path.isfile(src) and not zipfile.is_zipfile(src):
        size = os.path.getsize(src)
        if size not in (SIMM, 2 * SIMM):
            sys.exit(f'--slot: {src}: a plain program image is 8 or 16 MB; or give a MAME set (.zip or folder)')
        stored, key, g = open(src, 'rb').read(), 'plain', game
        text = 'a plain program image' + (f' of {GAMES[game][0]}' if game else '')
    elif is_unicd(src):
        stored, _, found = read_unicd(src)
        key, g = 'plain', game or found
        std = bank_name(stored, patches)[0]
        text = f'a game folder of a UniCD image: {std}'
        if g == 'sfiii2':
            return text + '; 2nd Impact has a wide screen setting of its own', ('no', None), 'no'
    else:
        try:
            with contextlib.redirect_stdout(io.StringIO()):     # its "chips:" line belongs to the write, not the plan
                pre, stored = read_set(src, rev)
        except SystemExit as e:
            if e.code in (None, 0) or '--rev' not in str(e.code):
                raise
            sys.exit(f'{e.code}\nin slots, --rev is written N=TEXT for slot N (as --rev 3=990608)')
        g = game or pre
        if g not in GAMES:
            sys.exit(f'--slot: {src}: chips named "{pre}": not a game this knows; say which with --game N=NAME '
                     f'({", ".join(GAMES)})')
        title, key = GAMES[g]
        known = OFFICIAL.get(hashlib.sha256(stored).hexdigest())
        text = f'{known}, the official program' if known else f'{title}, not an official program this knows by checksum'
        if key is None or g == 'sfiii2':
            return text + '; 2nd Impact has a wide screen setting of its own', ('no', None), 'no'
    before = makoto_state(as_plain(stored, key))
    if ultrabios:
        changes, _ = darksoft_changes(g, as_plain(stored, key))
        stored = with_changes(stored, key, changes)
    plain = as_plain(stored, key)
    after = makoto_state(plain)
    return text, fit_state(plain, patches), 'darksoft' if (before, after) == ('fits', 'applied') else after


def check_pack(pack):
    """Stop unless every file of the pack is there and has its size: checked before anything is written."""
    if not os.path.isdir(os.path.join(pack, 'SIMM 1-2')):
        sys.exit(f'{pack}: not a Darksoft pack folder (it holds no "SIMM 1-2")')
    for sub, stem, size in PACK_FILES:
        d = os.path.join(pack, sub)
        names = sorted(n for n in (os.listdir(d) if os.path.isdir(d) else []) if n.startswith(stem) and n.endswith('.bin'))
        if not names:
            sys.exit(f'{d}: no file {stem}*.bin; not a whole Darksoft pack')
        if len(names) > 1 and not sub.startswith('SIMM 3-6'):
            sys.exit(f'{d}: {len(names)} files {stem}*.bin ({", ".join(names)}); a program SIMM is one file')
        for name in names:
            got = os.path.getsize(os.path.join(d, name))
            if got != size:
                sys.exit(f'{os.path.join(d, name)}: {got} bytes; a Darksoft file of this SIMM is {size >> 20} MB')


def patches_or_none(a):
    folder = a.patches or PATCH_DIR
    return load_patches(folder) if os.path.isdir(folder) else []


def cmd_pack_list(a):
    """What each bank of a Darksoft pack holds."""
    patches = patches_or_none(a)
    for bank in range(NBANK):
        text, fits = bank_name(pack_program(a.pack, bank, 'Standard'), patches)
        print(f'bank {bank}: {text}' + ('; a widescreen patch fits' if fits else ''))


PACK_FILES = [(f'SIMM 1-2/{kind} SH2', f'SIMM{simm}_Jumper_{u}_{kind}SH2', NBANK * SIMM // 2)
              for kind in ('Standard', 'Custom') for simm in (1, 2) for u in ('U9', 'U10')] \
    + [('SIMM 3-6', f'SIMM{n}_Final', NBANK * 0x1000000) for n in (3, 4, 5, 6)]


def new_pack(source, out):
    """Make the pack folder `out`: a copy of the pack `source`, or with source None eight empty banks (FF)."""
    for sub, stem, size in PACK_FILES:
        os.makedirs(os.path.join(out, sub), exist_ok=True)
        if source is None:
            with open(os.path.join(out, sub, stem + '.bin'), 'wb') as f:
                for _ in range(size // 0x100000):
                    f.write(b'\xff' * 0x100000)
            continue
        d = os.path.join(source, sub)
        names = sorted(n for n in (os.listdir(d) if os.path.isdir(d) else []) if n.startswith(stem) and n.endswith('.bin'))
        if not names:
            sys.exit(f'{d}: no file {stem}*.bin; not a whole Darksoft pack')
        for name in names:
            shutil.copyfile(os.path.join(d, name), os.path.join(out, sub, name))


def gfx_variants(pack):
    """The suffixes of the graphics SIMM that the pack has several files of (2021-04-02: _MakotoFIX and _reTHIRD of
    SIMM 5), or [None] when every graphics SIMM is one file."""
    d = os.path.join(pack, 'SIMM 3-6')
    for n in (3, 4, 5, 6):
        stem = f'SIMM{n}_Final'
        fs = sorted(f for f in (os.listdir(d) if os.path.isdir(d) else []) if f.startswith(stem) and f.endswith('.bin'))
        if len(fs) > 1:
            return [f[len(stem):-4] for f in fs]
    return [None]


def slot_numbers(text, what):
    """'all' or '0,3,5' -> the set of slot numbers."""
    if text is None:
        return set()
    if text == 'all':
        return set(range(NBANK))
    out = set()
    for part in text.split(','):
        if not part.isdigit() or int(part) >= NBANK:
            sys.exit(f'{what}: slot numbers 0 to 7 with commas between them, or "all" (got "{text}")')
        out.add(int(part))
    return out


def cmd_slots(a):
    """A new Darksoft pack with the game of your choice in each slot (bank): banks of a pack, and your own sets.

    Everything that can stop the run is checked before the new pack is made: the sources, the patches asked for,
    the pack's files and their sizes, and that --out and --nos are new or empty folders."""
    plan, games = {}, {}
    for item in a.slot or []:
        n, eq, src = item.partition('=')
        if not eq or not n.isdigit() or int(n) >= NBANK or not src:
            sys.exit(f'--slot {item}: write it as N=SOURCE, N from 0 to 7, SOURCE a set, a plain image, or bank:K')
        if int(n) in plan:
            sys.exit(f'--slot {n} is given twice')
        if src.startswith('bank:'):
            k = src[5:]
            if not k.isdigit() or int(k) >= NBANK:
                sys.exit(f'--slot {item}: bank:K takes a bank number from 0 to 7')
            if not a.pack:
                sys.exit(f'--slot {item}: bank:K is a bank of the pack given with --pack, and there is none')
            src = int(k)
        elif not os.path.exists(src):
            sys.exit(f'--slot {item}: {src} is not there')
        plan[int(n)] = src
    for item in a.game or []:
        n, eq, g = item.partition('=')
        if not eq or not n.isdigit() or int(n) not in plan or isinstance(plan[int(n)], int) or g not in GAMES:
            sys.exit(f'--game {item}: write it as N=NAME for a slot given a set or a plain image with --slot '
                     f'({", ".join(sorted(GAMES))})')
        games[int(n)] = g
    revs = {}
    for item in a.rev or []:
        n, eq, r = item.partition('=')
        if not eq or not n.isdigit() or int(n) not in plan or isinstance(plan[int(n)], int) or not r:
            sys.exit(f'--rev {item}: write it as N=TEXT for a slot given a set with --slot (TEXT: a part of the '
                     'revision in the chip names, as with --rev of table)')
        revs[int(n)] = r
    wide_all = a.widescreen == 'all'
    wide_slots = slot_numbers(a.widescreen, '--widescreen')
    fix_all = getattr(a, 'makoto_fix', None) == 'all'
    std_fix_on = getattr(a, 'standard_fix', True)
    std_fix = set()                 # slots that hold Darksoft's Standard file of 2nd Impact: corrected
    STD_FIX_NOTE = "; its Standard SH2 program corrected (Darksoft's file leaves instructions encrypted)"
    fix_slots = slot_numbers(getattr(a, 'makoto_fix', None), '--makoto-fix')
    own = set()                     # slots that --widescreen or --makoto-fix alone name: the pack's own bank, changed
    for what, slots, every in (('--widescreen', wide_slots, wide_all), ('--makoto-fix', fix_slots, fix_all)):
        for n in sorted(slots - set(plan)):
            if a.pack:
                plan[n] = n
                own.add(n)
            elif not every:
                sys.exit(f'{what} {n}: slot {n} takes nothing (no --slot {n}=..., and no --pack to keep its bank from)')
    if not plan:
        sys.exit('nothing to do: give at least one --slot N=SOURCE')
    keep_gfx = slot_numbers(a.no_gfx, '--no-gfx')
    if a.no_gfx == 'all':
        keep_gfx = {n for n in keep_gfx if n in plan and not isinstance(plan[n], int)}
    for n in sorted(keep_gfx):
        if n not in plan or isinstance(plan[n], int):
            sys.exit(f'--no-gfx {n}: slot {n} is not given a set or a plain image (a bank is copied with its graphics)')
    if a.pack and not os.path.isdir(os.path.join(a.pack, 'SIMM 1-2')):
        sys.exit(f'{a.pack}: not a Darksoft pack folder (it holds no "SIMM 1-2")')
    if a.pack and os.path.realpath(a.pack) == os.path.realpath(a.out):
        sys.exit('--out is the pack itself: the result is always a new folder, and the pack is only read')
    for what, folder in (('--out', a.out), ('--nos', a.nos)):
        if folder and os.path.exists(folder) and (not os.path.isdir(folder) or os.listdir(folder)):
            sys.exit(f'{what} {folder} is there already and not empty: name a new folder, nothing is overwritten')
    if a.nos and os.path.realpath(a.nos) == os.path.realpath(a.out):
        sys.exit('--nos is the same folder as --out: the cps3-nos files go into a folder of their own')
    if a.pack:
        check_pack(a.pack)
    patches = patches_or_none(a)
    print('the new pack: ' + (f'a copy of {a.pack}' if a.pack else 'eight empty banks') + ', with')
    for n in range(NBANK):
        src = plan.get(n)
        want = n in wide_slots
        if src is None:
            if a.pack and std_fix_on:
                std = pack_program(a.pack, n, 'Standard')
                if standard_fix_fits(std):
                    print(f'  slot {n}: as the pack has it ({bank_name(std, patches)[0]}){STD_FIX_NOTE}')
                    plan[n] = n
                    std_fix.add(n)
                    continue
            print(f'  slot {n}: ' + ('as the pack has it' if a.pack else 'empty'))
            continue
        if isinstance(src, int):
            std = pack_program(a.pack, src, 'Standard')
            text, _ = bank_name(std, patches)
            state, _ = fit_state(std, patches)
            mstate = makoto_state(std)
            line = f'  slot {n}: bank {src} of the pack ({text})'
            if std_fix_on and standard_fix_fits(std):
                std_fix.add(n)
        else:
            text, (state, label), mstate = slot_source(src, games.get(n), revs.get(n), a.ultrabios, patches)
            line = f'  slot {n}: {src} ({text}' + (f'; the patch for {label} fits' if state == 'fits' else '') + ')'
        note = ''
        puts = []
        if want and state == 'fits':
            puts.append('the widescreen patch')
        elif want:
            wide_slots.discard(n)
            if state == 'applied':
                note += '; the widescreen patch is in it already'
            elif wide_all:
                note += '; no widescreen patch fits it'
            else:
                sys.exit(f'{line.strip()}\n--widescreen {n}: no widescreen patch fits that program; nothing written')
        if mstate == 'darksoft':                    # his changes for his BIOS put it in, asked for or not
            fix_slots.discard(n)
            note += "; Darksoft's changes put in his Makoto fix"
        elif n in fix_slots and mstate == 'fits':
            puts.insert(0, "Darksoft's Makoto fix")
        elif n in fix_slots:
            fix_slots.discard(n)
            if mstate == 'applied':
                note += '; the Makoto fix is in it already'
            elif not fix_all:
                sys.exit(f'{line.strip()}\n--makoto-fix {n}: the Makoto fix is for 3rd Strike 990512, and that program '
                         'is not that one; nothing written')
        if puts:
            line += ', with ' + ' and '.join(puts) + ' put in'
        if n in std_fix:
            note += STD_FIX_NOTE
        line += note
        if n in own and n not in wide_slots | fix_slots | std_fix:     # the pack's own bank, and nothing to put into it
            print(f'  slot {n}: as the pack has it ({text}){note}')
            del plan[n]
            continue
        print(line + ('; its graphics left as the pack has them (--no-gfx)' if n in keep_gfx else ''))
    if not plan:
        sys.exit('nothing to do: no slot changes')
    if not a.write:
        print(f'nothing written (no --write). With --write, {a.out} is made'
              + (f', and the cps3-nos files in {a.nos}' if a.nos else '') + '.')
        return
    new_pack(a.pack, a.out)
    print(f'{a.out}: ' + ('the pack copied' if a.pack else 'an empty pack made'))
    try:
        write_slots(a, plan, games, revs, wide_slots, keep_gfx, fix_slots, std_fix)
    except SystemExit as e:
        if e.code in (None, 0):
            raise
        sys.exit(f'{e.code}\n{a.out}: left unfinished by the error above; delete that folder before the next try '
                 '(the pack you started from is only read)')
    print(f'{a.out}: done. Its banks now:')
    cmd_pack_list(argparse.Namespace(pack=a.out, patches=a.patches))
    if a.nos:
        try:
            cmd_to_nos(argparse.Namespace(pack=a.out, out=a.nos))
        except SystemExit as e:
            if e.code in (None, 0):
                raise
            sys.exit(f'{e.code}\n{a.nos}: the cps3-nos files are unfinished; delete that folder and run to-nos on '
                     f'{a.out} (the new pack itself is complete)')


def write_slots(a, plan, games, revs, wide_slots, keep_gfx, fix_slots=frozenset(), std_fix=frozenset()):
    """The writing part of slots: each planned slot into the new pack a.out."""
    variants = [a.gfx_variant] if a.gfx_variant is not None else gfx_variants(a.out)
    common = dict(pack=a.out, sums=a.sums, simm1=a.simm1, gfx=None, write=True,
                  entry=None, code=None, data=None, patches=a.patches)
    for n in sorted(plan):
        src = plan[n]
        print(f'== slot {n}')
        if isinstance(src, int):
            if src != n:
                for v in variants:
                    cmd_copy_bank(argparse.Namespace(source=a.pack, pack=a.out, bank=str(src), to_bank=n, no_gfx=False,
                                                     gfx_variant=v, to_gfx_variant=None, write=True))
            elif n not in wide_slots | fix_slots | std_fix:
                print(f'bank {n} is the pack\'s own already: nothing to do')
            if n in std_fix:
                print("Darksoft's Standard SH2 file of 2nd Impact leaves instructions encrypted: the Standard program "
                      "is made anew from the bank's Custom program (the official program with his changes)")
                cmd_to_darksoft(argparse.Namespace(source=f'bank {src} of the pack', key0=True,
                                                   image=pack_program(a.pack, src, 'Custom'), bank=n, game=None, rev=None,
                                                   no_gfx=True, ultrabios=None, gfx_variant=variants[0],
                                                   widescreen=False, makoto_fix=False, **common))
            if n in wide_slots | fix_slots:
                # a bank of a pack is taken as it is: Darksoft's changes are in it or not, as the pack has them
                what = ' and '.join(w for w, on in (("Darksoft's Makoto fix", n in fix_slots),
                                                    ('the widescreen patch', n in wide_slots)) if on)
                print("a bank of a pack is taken as it is (Darksoft's changes as the pack has them): only "
                      f'{what} and the sum bytes change')
                cmd_to_darksoft(argparse.Namespace(source=f'bank {src} of the pack',
                                                   image=pack_program(a.pack, src, 'Standard'), bank=n, game=None, rev=None,
                                                   no_gfx=True, ultrabios=None, gfx_variant=variants[0],
                                                   widescreen=n in wide_slots, makoto_fix=n in fix_slots, **common))
        else:
            cmd_to_darksoft(argparse.Namespace(source=src, bank=n, game=games.get(n), rev=revs.get(n), no_gfx=n in keep_gfx,
                                               ultrabios=a.ultrabios, gfx_variant=variants[0],
                                               widescreen=n in wide_slots, makoto_fix=n in fix_slots, **common))
            if n not in keep_gfx and len(variants) > 1:
                gfx = pack_gfx(a.out, n, variants[0])       # the pack's other graphics file of that SIMM: the same game
                for v in variants[1:]:
                    pack_gfx(a.out, n, v, write=gfx)
                print(f'bank {n}: the same graphics written into the pack\'s other file(s) of that SIMM ('
                      + ', '.join(v or 'no suffix' for v in variants[1:]) + ')')


def nos_files(pack):
    """[(file name, what it is, a function that yields the file in parts)]: the cps3-nos files of a pack.

    A cps3-nos kit (github.com/herzmx/cps3-nos) holds eight games as a Darksoft kit does, in files that are the
    SIMMs' contents in plain order, game after game: NOS10 and NOS20 are the two program SIMMs (8 MB per game, the
    bytes as the CPU reads them), NOS30 to NOS60 the graphics SIMMs (16 MB per game, as on the game's CD). A
    Darksoft program file pair holds the same words split into two 16-bit halves (U9, U10) with the bytes swapped;
    a Darksoft graphics file holds each game's four 4 MB quarters in reverse order with the bytes swapped."""
    out = []
    for kind in ('Standard', 'Custom'):
        for simm in (1, 2):
            out.append((f'NOS{simm}0_{kind}', f'program SIMM {simm}, {kind} SH2',
                        lambda kind=kind, simm=simm: (pack_program(pack, bank, kind)[(simm - 1) * SIMM:simm * SIMM]
                                                      for bank in range(NBANK))))
    d = os.path.join(pack, 'SIMM 3-6')
    for n in (3, 4, 5, 6):
        stem = f'SIMM{n}_Final'
        fs = sorted(f for f in (os.listdir(d) if os.path.isdir(d) else []) if f.startswith(stem) and f.endswith('.bin'))
        if not fs:
            sys.exit(f'{d}: no file {stem}*.bin')
        for name in fs:
            def parts(path=os.path.join(d, name)):
                mm = np.memmap(path, dtype=np.uint8, mode='r')
                if len(mm) != NBANK * 0x1000000:
                    sys.exit(f'{path}: not a Darksoft graphics file (128 MB)')
                for bank in range(NBANK):
                    blk = np.asarray(mm[bank * 0x1000000:(bank + 1) * 0x1000000])
                    yield blk.reshape(4, 0x400000)[::-1].reshape(-1, 2)[:, ::-1].tobytes()
            out.append((f'NOS{n}0{name[len(stem):-4]}', f'graphics SIMM {n}, from {name}', parts))
    return out


def cmd_to_nos(a):
    """The files a cps3-nos kit is written with (NOS10 to NOS60), from a Darksoft pack."""
    check_pack(a.pack)                      # every file there with its size, before any NOS file is begun
    files = nos_files(a.pack)
    there = [name for name, _, _ in files if os.path.exists(os.path.join(a.out, name))]
    if there:
        sys.exit(f'{a.out} holds {", ".join(there)} already: name another folder, nothing is overwritten')
    os.makedirs(a.out, exist_ok=True)
    print(f'cps3-nos files of {a.pack}: its eight banks as the kit\'s eight games, in the same order')
    for name, what, parts in files:
        size = 0
        h = hashlib.sha256()
        with open(os.path.join(a.out, name), 'wb') as f:
            for part in parts():
                f.write(part)
                h.update(part)
                size += len(part)
        print(f'  {name}: {what}, {size // 0x100000} MB, sha256 {h.hexdigest()[:16]}')
    print(f'written: {len(files)} files in {a.out}. Of the program files write the Standard ones or the Custom ones, '
          'by the CPU of the cartridge, as with a Darksoft pack.')


def wide(parser, apply=True):
    if apply:
        parser.add_argument('--widescreen', action='store_true',
                            help='apply this project\'s widescreen patch first, when one fits the program')
    parser.add_argument('--patches', metavar='DIR', help='where the patch files are (default: ../patches next to this tool)')


def makoto_option(parser):
    parser.add_argument('--makoto-fix', action='store_true',
                        help="put in Darksoft's fix of the Ken vs Makoto reset (3rd Strike 990512 only)")


def hints(parser):
    parser.add_argument('--entry', action='append', metavar='ADDR',
                        help='an address that is code though nothing refers to it (hex; may be given more than once)')
    parser.add_argument('--code', action='append', metavar='ADDR-ADDR',
                        help='a range (inclusive, hex) to take as instructions whatever the analysis says')
    parser.add_argument('--data', action='append', metavar='ADDR-ADDR',
                        help='a range (inclusive, hex) to take as data whatever the analysis says')


def main(argv=None):
    ap = argparse.ArgumentParser(description='CPS-3 instruction tables from a dump of the game.',
                                 epilog='See the text at the top of this file for what the commands do.')
    sub = ap.add_subparsers(dest='cmd', required=True)
    i = sub.add_parser('identify', help='say what a set or plain image is and whether a widescreen patch fits it')
    i.add_argument('source', help='a MAME set (.zip or folder) or a plain program image')
    i.add_argument('--game', choices=sorted(GAMES))
    i.add_argument('--rev', help='which revision, when the set holds several')
    i.add_argument('--ultrabios', action='store_true',
                   help='look at the program with Darksoft\'s changes for his BIOS made')
    wide(i, apply=False)
    i.set_defaults(func=cmd_identify)
    t = sub.add_parser('table', help='make the instruction table of an official NO CD set')
    t.add_argument('set')
    t.add_argument('--game', choices=sorted(GAMES))
    t.add_argument('--rev', help='which revision, when the set holds several')
    t.add_argument('--out', default='.')
    t.add_argument('--images', action='store_true', help='also write the Standard and Custom program images')
    hints(t)
    t.add_argument('--ultrabios', action='store_true',
                   help='make Darksoft\'s changes for his BIOS first (region from his menu, cart ID, Red Earth\'s CD check)')
    wide(t)
    makoto_option(t)
    t.set_defaults(func=cmd_table)
    c = sub.add_parser('check', help='check a Custom SH2 image against its Standard one')
    c.add_argument('images', nargs='*')
    c.add_argument('--pack')
    c.add_argument('--bank', type=int)
    c.add_argument('--list', type=int, default=20)
    c.set_defaults(func=cmd_check)
    v = sub.add_parser('convert', help='convert a raw program image between the Standard and the Custom form')
    v.add_argument('image')
    v.add_argument('--to', required=True, choices=['custom', 'standard'])
    v.add_argument('--out', default='.')
    v.add_argument('--name', help='name for the files written (default: the image\'s file name)')
    hints(v)
    v.set_defaults(func=cmd_convert)
    m = sub.add_parser('mame', help='make a MAME folder that runs a Custom SH2 image as a dead security cart does')
    m.add_argument('image', help='the Custom SH2 program image')
    m.add_argument('--table', required=True, help='its <name>-table.json')
    m.add_argument('--bios', required=True, help='a Custom SH2 (key 0) BIOS, 512 KB')
    m.add_argument('--gfx', help='a set (.zip or folder) with the graphics chips <name>-simm3.0 ... simm5.7')
    m.add_argument('--out', required=True, help='a new folder')
    m.set_defaults(func=cmd_mame)
    fd = sub.add_parser('from-darksoft', help='one bank of a Darksoft pack as program images and a MAME set')
    fd.add_argument('pack', help='the folder that holds "SIMM 1-2" and "SIMM 3-6"')
    fd.add_argument('--bank', type=int, required=True)
    fd.add_argument('--game', choices=sorted(GAMES), help='make MAME chips for this game\'s machine and key')
    fd.add_argument('--gfx-variant', help='which SIMM 5 file when the pack has several (the text after "Final")')
    fd.add_argument('--out', required=True)
    fd.set_defaults(func=cmd_from_darksoft)
    td = sub.add_parser('to-darksoft', help='a MAME set or a plain program into one bank of a Darksoft pack')
    td.add_argument('source', help='a MAME set (.zip or folder) or a plain program image')
    td.add_argument('--pack', required=True, help='the folder that holds "SIMM 1-2" and "SIMM 3-6": a COPY')
    td.add_argument('--bank', type=int, required=True)
    td.add_argument('--game', choices=sorted(GAMES))
    td.add_argument('--rev')
    td.add_argument('--ultrabios', action=argparse.BooleanOptionalAction, default=True,
                    help='make Darksoft\'s changes for his BIOS (region from his menu, cart ID, Red Earth\'s CD '
                         'check); on unless --no-ultrabios')
    td.add_argument('--sums', action=argparse.BooleanOptionalAction, default=True,
                    help='bring every SIMM\'s byte sum to the value the test menu\'s SIMM check expects; on unless '
                         '--no-sums')
    td.add_argument('--simm1', choices=['table', 'darksoft'], default='table',
                    help='the sum byte of SIMM 1: "table" (default) brings its sum to the value the SIMM check '
                         'expects; "darksoft" puts in his own byte when the program is one of his, for a file '
                         'that is his byte for byte, and leaves the byte alone otherwise')
    td.add_argument('--gfx', help='a set to take the graphics chips from (default: the source set)')
    td.add_argument('--no-gfx', action='store_true', help='leave the bank\'s graphics as they are')
    td.add_argument('--gfx-variant')
    td.add_argument('--write', action='store_true', help='really write into the pack (without it: a dry run)')
    hints(td)
    wide(td)
    makoto_option(td)
    td.set_defaults(func=cmd_to_darksoft)
    cb = sub.add_parser('copy-bank', help='copy one bank of a Darksoft pack into another pack as it is')
    cb.add_argument('source', help='the pack to take the bank from (your untouched original, say)')
    cb.add_argument('--pack', required=True, help='the pack to write into: a COPY')
    cb.add_argument('--bank', required=True, help='the bank to take, 0 to 7, or "all" for every bank')
    cb.add_argument('--to-bank', type=int, help='the bank to write (default: the same number)')
    cb.add_argument('--no-gfx', action='store_true', help='copy the two program files only')
    cb.add_argument('--gfx-variant', help='which SIMM 5 file of the source when it has several')
    cb.add_argument('--to-gfx-variant', help='which SIMM 5 file of --pack when it has several (default: as the source)')
    cb.add_argument('--write', action='store_true', help='really write into --pack (without it: a dry run)')
    cb.set_defaults(func=cmd_copy_bank)
    tm = sub.add_parser('to-mame', help='an official set or a bank of a Darksoft pack with the widescreen patch as a '
                                        'MAME set and MiSTer files')
    tm.add_argument('source', help='your MAME set of the game (.zip or folder), or a Darksoft pack folder with --bank')
    tm.add_argument('--out', required=True, help='the folder to write into')
    tm.add_argument('--game', choices=sorted(GAMES))
    tm.add_argument('--rev', help='which revision, when the set holds several')
    tm.add_argument('--bank', type=int, help='the bank of the pack, 0 to 7')
    tm.add_argument('--gfx-variant', help='which SIMM 5 file of the pack when it has several that differ in the bank')
    tm.add_argument('--bios', help='a set of yours to take the NO CD BIOS chip from, when the source has none')
    tm.add_argument('--format', choices=['mame', 'mister', 'both'],
                    help='what to write: the MAME set, the MiSTer files (MRA and zip) or both (default: mame)')
    tm.add_argument('--mister', action='store_true', help='the same as --format both')
    wide(tm, apply=False)
    makoto_option(tm)
    tm.set_defaults(func=cmd_to_mame)
    pl = sub.add_parser('pack-list', help='say what each bank of a Darksoft pack holds')
    pl.add_argument('pack', help='the folder that holds "SIMM 1-2" and "SIMM 3-6"')
    wide(pl, apply=False)
    pl.set_defaults(func=cmd_pack_list)
    sl = sub.add_parser('slots', help='a new Darksoft pack with the game of your choice in each slot')
    sl.add_argument('--out', required=True, help='the pack folder to make: a new or empty folder')
    sl.add_argument('--pack', help='the pack to start from (only read); without it, eight empty banks')
    sl.add_argument('--slot', action='append', metavar='N=SOURCE',
                    help='what goes into slot N (0 to 7): bank:K for bank K of --pack, or a set or plain image; '
                         'may be given up to eight times')
    sl.add_argument('--widescreen', metavar='N,N|all',
                    help='the slots to put the widescreen patch into; a slot named here and not with --slot is the '
                         'pack\'s own bank; a number named must have a patch that fits, "all" takes the slots where '
                         'one does')
    sl.add_argument('--makoto-fix', metavar='N,N|all',
                    help="the slots to put Darksoft's fix of the Ken vs Makoto reset into (3rd Strike 990512 only); "
                         'a slot named here and not with --slot is the pack\'s own bank; "all" takes the slots it fits')
    sl.add_argument('--standard-fix', action=argparse.BooleanOptionalAction, default=True,
                    help="correct Darksoft's Standard SH2 file of 2nd Impact wherever the new pack holds it (his file "
                         'leaves 348 instruction halfwords encrypted); on unless --no-standard-fix')
    sl.add_argument('--game', action='append', metavar='N=NAME',
                    help='the game of slot N, for a plain image (or a set with chips this tool does not name)')
    sl.add_argument('--rev', action='append', metavar='N=TEXT',
                    help='for a set of slot N that holds several revisions: which one (a part of its chip names)')
    sl.add_argument('--no-gfx', metavar='N,N|all',
                    help='the slots given a set or image whose graphics stay as the new pack has them')
    sl.add_argument('--ultrabios', action=argparse.BooleanOptionalAction, default=True,
                    help='make Darksoft\'s changes for his BIOS in the sets written; on unless --no-ultrabios')
    sl.add_argument('--sums', action=argparse.BooleanOptionalAction, default=True,
                    help='the sum bytes of the SIMM check for the sets written; on unless --no-sums')
    sl.add_argument('--simm1', choices=['table', 'darksoft'], default='table')
    sl.add_argument('--gfx-variant', help='work on this graphics file only, when the pack has several of a SIMM')
    sl.add_argument('--nos', metavar='DIR', help='also write the cps3-nos files of the new pack into DIR')
    sl.add_argument('--write', action='store_true', help='really make the pack (without it: only the plan)')
    wide(sl, apply=False)
    sl.set_defaults(func=cmd_slots)
    tn = sub.add_parser('to-nos', help='the files of a cps3-nos kit (NOS10 to NOS60) from a Darksoft pack')
    tn.add_argument('pack', help='the folder that holds "SIMM 1-2" and "SIMM 3-6"')
    tn.add_argument('--out', required=True, help='the folder to write the NOS files into')
    tn.set_defaults(func=cmd_to_nos)
    a = ap.parse_args(argv)
    a.func(a)


if __name__ == '__main__':
    main()
