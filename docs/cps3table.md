# cps3table: from a program to a Custom SH2 image, step by step

This is the how-to for `tools/cps3table.py`. It covers:

1. [What the two forms are](#1-the-two-forms-of-a-cps-3-program)
2. [What you need and where to get it](#2-what-you-need)
3. [Making the table of an official game](#3-the-table-of-an-official-game)
4. [Your own program: Standard SH2 to Custom SH2](#4-your-own-program-standard-sh2-to-custom-sh2)
5. [Testing the result in MAME, and what to do when the audit finds something](#5-test-it-in-mame)
6. [The other direction: Custom SH2 to Standard SH2](#6-the-other-direction-custom-sh2-to-standard-sh2)
7. [MAME sets and Darksoft packs, both ways](#7-mame-sets-and-darksoft-packs-both-ways)
8. [The widescreen patch for an official game](#8-the-widescreen-patch-for-an-official-game)
9. [Darksoft's own versions: going back to them, and making them again](#9-darksofts-own-versions-going-back-to-them-and-making-them-again)
10. [Checking an image someone else made](#10-checking-an-existing-custom-sh2-image)
11. [What the tool cannot promise](#11-what-the-tool-cannot-promise)

Every command below is complete. Text in `<angle brackets>` is a placeholder you replace.

If you came for a particular job, start here: [Common jobs, step by step](#common-jobs-step-by-step) (a
widescreen Darksoft pack for a Standard or a Custom SH2 board, back to Darksoft's own pack, MiSTer files, MAME
sets).

## Common jobs, step by step

Six jobs people ask for, each shown two ways that do the same thing:

- **in the window version**, the CPS3 Conversion Tool: get it from
  https://github.com/djanice1980/cps3-conversion-tool/releases/latest (ready-made for Linux and Windows; its
  README says how to start it);
- **as a command** of the Python tool in this project (what you need for it is in
  [section 2](#2-what-you-need)).

Text in `<angle brackets>` is a placeholder you replace. The numbered sections further down explain what happens
underneath.

**Before any job that touches a Darksoft pack: make a copy of the pack folder and work on the copy.** The pack
folder is the one that holds `SIMM 1-2` and `SIMM 3-6`. Keep the original untouched; job 3 needs it. The tool
writes into the pack you name and nowhere else, and only when you tick "really write" (window) or add `--write`
(command).

What is in which bank of the pack, and what the tool needs for it:

| Bank | Game | Revision | Your MAME NO CD set of that revision | `--game` name | Widescreen patch |
|---|---|---|---|---|---|
| 0 | Street Fighter III: New Generation | 970204 | `sfiiin` or `sfiiina` | `sfiii` | yes |
| 1 | Warzard / Red Earth | 961121 | `redearthn` | `redearth` | yes |
| 2 | Street Fighter III: 2nd Impact | 970930 | `sfiii2n` | `sfiii2` | not needed (the game has its own setting) |
| 3 | JoJo's Venture | 981202 | `jojonr2` | `jojo` | yes |
| 4 | JoJo's Bizarre Adventure (HFTF) | 990913 | `jojobanr2` | `jojoba` | yes |
| 5 | Street Fighter III: 3rd Strike, with Darksoft's Makoto fix | 990512 | `sfiii3nr1` | `sfiii3` | yes |
| 6 | 3rd Strike, "Makoto Fix" (Capcom's own fixed revision) | 990608 | `sfiii3n` (program only) | `sfiii3` | yes |
| 7 | 4rd Strike (a hack) | based on 990608 | none | `sfiii3` | yes |

A widescreen patch fits one revision only. If your set is another revision, the tool says "none fits" and
writes nothing; use the bank's own program instead (job 1, "without an official set").

**3rd Strike, the Makoto fix and the two revisions.** In 3rd Strike 990512 the game resets when Ken's neutral
throw KOs Makoto. Capcom fixed that in 990608, which also changed the game's balance (Oro's and Urien's
unblockables, for one), so tournaments play 990512 with Darksoft's fix of the reset: one halfword of data
(0638FC62: 000A becomes 000B) and two dots in the date the game shows, which then reads 99.05.12. His notes to
his UniCD images describe it; the same three halfwords are in bank 5 of his UltraSIMM packs (2021-01-09 and
2021-04-02). So **bank 5 is the tournament version**, and **bank 6, which he calls "Makoto Fix", is Capcom's
990608** with only his changes for his BIOS. The tool puts his fix in as part of his changes (`--ultrabios`,
on in `to-darksoft` and `slots`), so a 990512 set written into a pack gets it. Where his changes are not made,
`--makoto-fix` puts it in: in `to-mame` (from a set; a pack bank that has it keeps it), in `table`, in
`to-darksoft --no-ultrabios`, and in `slots` as `--makoto-fix N,N|all`. It fits 990512 only, and the tool stops
for any other program. In the window it is the box **Put in Darksoft's Makoto fix** (**Makoto fix** per slot in
**Build a pack**), which can be ticked only where the fix fits and is not in already. `identify` and `pack-list`
say where it fits or is in.

Tested in MAME (machine `sfiii3nr1`, a two-player match with Makoto's health set to 1, so that the first knee
of Ken's neutral throw is the KO): on the official 990512 the game stops for good 127 frames after the KO, when
the throw lets go. It takes an illegal-instruction exception with the program counter at 00140013 and sits in
the loop every fatal error of the game ends in; on a board that shows as a reset. With the fix, on the same
inputs, Makoto falls, Ken wins the round and round 2 starts. Two controls on the official program run on
normally: a punch as the KO, and the same throw without the KO. The halfword at 0638FC62 is the row Makoto's
"caught by Ken's knee bash" script jumps to when she is dead: Capcom's 10 is the release row itself, so the row
that sets up her fall never runs and the game calls through an empty table entry; 11 is the row the other
characters' scripts point at. Not tested on a board, and only with the first knee as the KO.

**Newer revisions of the two JoJo games.** The pack's Standard SH2 files hold older revisions of them. There
are widescreen patches for three newer ones as well, so you can put a newer revision into the bank instead, from
your own set, with the same command as any other game:

| Bank | Game | Newer revision | Your MAME NO CD set | Note |
|---|---|---|---|---|
| 3 | JoJo's Venture | 990128, the last one | `jojon` | |
| 4 | JoJo's Bizarre Adventure (HFTF) | 990927 | `jojobanr1` | |
| 4 | JoJo's Bizarre Adventure (HFTF) | 991015, the last one | `jojoban` (Japan) or `jojoba` (Europe): the same game chips | Darksoft made no version of this revision; his changes are made in it by the same rules as in 990927 |

The chips of all three HFTF revisions have the same file names. `identify` (window: the lines under the
loaded set) says which revision a set holds.

The 990913 revision of HFTF that the pack holds can jump to address 0 in a long two-player game (it does so
without any patch too; [README](../README.md#status-and-known-issues)).

### Job 1: a Standard SH2 Darksoft pack with widescreen, all fixes, and the region from UltraBIOS

### Job 2: the same for a Custom SH2 board

These are one job. A Darksoft pack holds every game twice, as `Standard SH2` files and as `Custom SH2` files,
and the tool writes both in the same run. Which ones you flash depends on your board (the last step).

**The whole pack in one go:** if all you want is the complete widescreen pack, the CPS3 Widescreen app of this
project does all eight banks from your Darksoft pack with one button ([README, "The app"](../README.md#the-app)).
The steps below do the same game by game, and can start from your own official sets.

**One game, in the window:** the tab **Build a pack** does this too, and more safely, as it writes a new pack
folder (job 6). The steps here change a copy of your pack in place.

1. Open the tab **Advanced**, then **Edit a pack in place**, and go to its part **Set or program into a bank**.
2. **Source:** choose your set of the game (the `.zip`). Below the field the tool says what it recognized and
   whether a widescreen patch fits.
3. Tick **Apply the widescreen patch**.
4. **Pack folder (a copy):** choose the copy of your pack. **Bank:** the game's bank from the table above.
5. Leave **Darksoft's changes for his BIOS** ticked. That is what makes the game take its region from the
   UltraBIOS menu.
6. Leave **sum bytes for the test menu's SIMM check** ticked, and **SIMM 1's sum byte** on "as the SIMM check
   expects".
7. If your pack has two SIMM 5 files (the 2021-04-02 pack has `SIMM5_Final_MakotoFIX.bin` and
   `SIMM5_Final_reTHIRD.bin`), write under **SIMM 5 variant** which one gets the game's graphics: the text
   between "Final" and ".bin", for example `_reTHIRD`. Otherwise the run stops and says so.
8. Tick **really write into the pack (it must be a copy)** and press **Run and write into the pack**. The
   report at the bottom ends with "bank N of ... written".

![Edit a pack in place after a run](img/cps3tool/03-pack-edit.png)

**One game, as a command:**

```bash
python3 tools/cps3table.py to-darksoft <your set>.zip --pack "<copy of the pack>" --bank <bank> --widescreen --write
```

For bank 6 add `--no-gfx`, so the bank keeps its own graphics (in the 2021-01-09 pack 8,428 bytes of its SIMM 5
differ from Capcom's; what that change does I do not know). For a pack with two SIMM 5 files add
`--gfx-variant <the text between "Final" and ".bin">`, as in step 7.

**Without an official set**, take the program out of the pack itself and put it back patched. Two commands per
bank; the `--game` name is in the table:

```bash
python3 tools/cps3table.py from-darksoft "<original pack>" --bank <bank> --out banks
```

```bash
python3 tools/cps3table.py to-darksoft banks/bank<bank>-standard.bin --game <name> --pack "<copy of the pack>" --bank <bank> --widescreen --no-gfx --write
```

In the window: the first is **Advanced**, **Take a bank apart**, the second is the same steps as above with `banks/bank<bank>-standard.bin` as the **Source**, the game picked under **Game**, and
**leave the bank's graphics as they are** ticked.

**Bank 2, 2nd Impact,** gets no widescreen patch, but its Standard SH2 file has a fix (348 instructions that
Darksoft's file still holds encrypted). **Build a pack** and `slots` make that fix by themselves: every slot of the
new pack that holds Darksoft's Standard file of 2nd Impact gets the Standard program made anew from the bank's
own Custom program, which is the official program with his changes. The plan says so for each such slot; the
box **correct Darksoft's Standard SH2 file of 2nd Impact** (`--no-standard-fix` as a command) turns it off. No
set of yours is needed for it, and the graphics stay as they are. From your official set it is the same program:

```bash
python3 tools/cps3table.py to-darksoft sfiii2n.zip --pack "<copy of the pack>" --bank 2 --write
```

or from the pack alone, three commands:

```bash
python3 tools/cps3table.py from-darksoft "<original pack>" --bank 2 --out banks
```

```bash
python3 tools/cps3table.py convert banks/bank2-custom.bin --to standard --out banks
```

```bash
python3 tools/cps3table.py to-darksoft banks/bank2-custom-standard.bin --game sfiii2 --pack "<copy of the pack>" --bank 2 --no-gfx --write
```

**What "all fixes" means here.** Each bank written this way has:

- the widescreen patch (a SCREEN MODE item in the game's test menu; nothing changes until you set it to WIDE);
- the Custom SH2 file stored with the tool's own instruction table, which does not have the mistakes found in
  Darksoft's tables ([README, "Corrections to the Darksoft files"](../README.md#corrections-to-the-darksoft-files));
- for 2nd Impact, the correctly decoded Standard SH2 file;
- the byte sums the test menu's SIMM check expects, SIMM 1 included (Darksoft's own files show SIMM 1 NG);
- Darksoft's own changes for his BIOS, so the region and the no-CD setting come from the UltraBIOS menu.

**Which files to flash:**

- Standard SH2 board (the CPU replaced by a plain SH-2): the four files in `SIMM 1-2/Standard SH2`, and the
  files in `SIMM 3-6`.
- Custom SH2 board (Capcom's security CPU, key 0): the four files in `SIMM 1-2/Custom SH2`, and the files in
  `SIMM 3-6`.

Flash them the way you flash any Darksoft pack. Then turn widescreen on in each game
([README, "Turning widescreen on"](../README.md#turning-widescreen-on)).

Before you trust a Custom SH2 pack, check each bank you wrote:

```bash
python3 tools/cps3table.py check --pack "<copy of the pack>" --bank <bank>
```

The line that matters is "reached from references, stored PLAIN in the Custom image": it must say 0. A
widescreen bank also shows a few halfwords under the other headings (filler instructions of the patch, and one
value of the game that the patch no longer uses); those are expected. Know the limit: everything here was
tested in MAME, on a model of the security CPU. None of it has run on a real board with that CPU.

Tested on a copy of the 2021-01-09 pack: the job was run for all eight banks, banks 1, 5 and 6 from official
sets, banks 0, 1, 3, 4 and 7 from the pack's own programs, bank 2 from the pack's own Custom file. Every
Standard SH2 file came out byte for byte as in this project's released widescreen pack, the sum bytes apart.
The Custom SH2 files of six banks were run in MAME against the released pack's
([section 8](#8-the-widescreen-patch-for-an-official-game) has the numbers). No official sets of New Generation,
JoJo's Venture 981202 and JoJo HFTF 990913 were at hand, so for those three only the road "without an official
set" was run.

### Job 3: back to Darksoft's own pack

If you worked on a copy, your original pack is still Darksoft's own, and the simplest way back is to flash the
original. To turn a changed pack back into his, copy his banks over it.

**In the window:** tab **Advanced**, **Edit a pack in place**, part **Copy a bank from another pack** (scroll
down). **Source pack folder:** your untouched original. **Target pack (a copy):** the pack you changed.
**Bank:** "all eight banks" (or just one). For a pack with two SIMM 5 files, write one of them under **SIMM 5
variant** (for example `_reTHIRD`). Press Run once with the write box unticked: the report says for every bank
how many bytes differ. Then tick **really write into the target pack** and press Run again.

![Copying all eight banks back, dry run](img/cps3tool/04-copy-bank.png)

**As a command:**

```bash
python3 tools/cps3table.py copy-bank "<original pack>" --pack "<the pack you changed>" --bank all --write
```

Without `--write` it only reports. `--bank 5` instead of `--bank all` puts back one game. A pack with two SIMM 5
files needs `--gfx-variant` (window: **SIMM 5 variant**), and one run copies that one SIMM 5 file: run it once
for each, or add `--no-gfx` when you only changed programs. Afterwards a second
run without `--write` says "the bank holds it already" for every part: the pack is his again, byte for byte.
[Section 9](#9-darksofts-own-versions-going-back-to-them-and-making-them-again) has more, including how to
make his Standard SH2 file from an official set.

Tested: after `--bank all --write` from the stock pack into a pack with rewritten banks, all eight banks of
both program kinds and all four graphics SIMMs were identical to the stock pack.

### Job 4: MiSTer files, widescreen, without the UltraBIOS region change

A MiSTer runs the game with the official BIOS, and Darksoft's region change reads memory that only his BIOS
fills. So this job does not make his changes: the region stays where the official game reads it, and the core's
"BIOS region" setting works as for the unpatched game. (Jotego's jtcps3 core decrypts the program with the
game's key, as MAME does, so it takes neither the Standard nor the Custom file of a pack, but the set in its
original encrypted form. The tool writes that.)

The game comes from your MAME set of it, or from a bank of a Darksoft pack. From a pack, the tool first takes
Darksoft's changes for his BIOS out again (the region and no-CD reads, his revision changes, the cart ID, the
SIMM sum bytes), so the program is the official one, plus the widescreen patch. His Makoto fix in bank 5 stays:
it fixes the game, and has nothing to do with his BIOS. For your own 990512 set, tick **Put in Darksoft's Makoto
fix** (`--makoto-fix`) to get the same. The cart ID matters: the
official BIOS compares the game code in it with its own and shows "There is not enough memory installed on the
PCB" when they differ, and Darksoft sets the 3rd Strike code in every bank. The MiSTer files need the game's NO CD
BIOS chip, and a pack has none, so name a MAME set of yours that has it.

**In the window:** tab **MAME / MiSTer**.

1. **Take the game from:** "a MAME set" (then **Set:** your set of the game) or "a bank of a Darksoft pack"
   (then **Pack folder:** the pack, which is only read, and **Bank:** the game; the list says what each bank
   holds).
2. **Set with the BIOS chip:** empty for a MAME set that holds the chip; for a pack, a MAME set of yours with
   the game's NO CD BIOS chip.
3. **Output folder:** any new folder.
4. **Write:** "MiSTer" or "both" (MAME and MiSTer). Press **Run**.

![The MAME / MiSTer tab, from a bank of a pack, after a run](img/cps3tool/02-mame-from-pack.png)

**As a command,** from a set or from a bank of a pack:

```bash
python3 tools/cps3table.py to-mame <your set>.zip --out <folder> --format mister
```

```bash
python3 tools/cps3table.py to-mame "<pack folder>" --bank <bank> --bios <a set of yours with the BIOS chip>.zip --out <folder> --format mister
```

`--format both` writes the MAME set as well (`--mister` means the same).

In `<folder>/mister` you get `_Arcade/_CPS3 Widescreen/<game> (widescreen).mra`, `games/mame/<name>.zip` and a
`README.txt`. Copy the two folders to the root of the MiSTer's SD card (`/media/fat`). The jtcps3 core must
already be installed, and while it is in beta it needs `jtbeta.zip` in `games/mame`, as Jotego's own CPS3 MRAs
do. Then set SCREEN MODE to WIDE in the game's service menu.

- The set must hold the game's NO CD BIOS chip. If the tool says it found none, name another set of yours
  that has it: `--bios <that set>.zip` (window: **Set with the BIOS chip**).
- It works for New Generation, JoJo's Venture 981202 and 990128, JoJo HFTF 990913, 990927 and 991015, and 3rd Strike
  990512 and 990608; from a pack, for banks 0 and 3 to 6. Not
  for Red Earth (its patch needs a second program SIMM, which the Red Earth machine does not have) and not for
  4rd Strike (bank 7, not an official game). For those two, the CPS3 Widescreen app makes MiSTer files from a Darksoft
  pack ([README, "MiSTer"](../README.md#mister)); they carry Darksoft's region change.
- New Generation (bank 0) from a pack always needs **Set with the BIOS chip**: the tool does not know its game
  code, so it reads it from that chip.
- When a pack has two SIMM 5 files that differ in the bank, pick one under **SIMM 5 file** (`--gfx-variant`).
  In the 2021-04-02 pack they differ only in bank 6.

Tested as far as it can be without a MiSTer: the tool assembles the MRA the way MiSTer does and checks that
the result decrypts to the patched program and a valid BIOS, and the zip holds the same chips as the MAME set
of job 5a, which was run. It has not been run on a MiSTer. From a pack (the 2021-04-02 pack): bank 5 keeps
Darksoft's Makoto fix (a fix of the game, not one of his changes for his BIOS) and gives the same MAME set, chip
for chip, as the official 3rd Strike 990512 set with `--makoto-fix`; bank 6's program is the official 990608
one, byte for byte, with the bank's own graphics; bank 4 boots in MAME
(`jojobanr2`, with the NO CD BIOS chip of a European set). Banks 0 and 3 could not be run: no NO CD BIOS chip of
New Generation or JoJo's Venture was at hand.

### Job 5: MAME, widescreen, without the UltraBIOS region change

MAME can run a CPS-3 game two ways, and "Custom SH2" can mean either. Pick the one you want.

**5a. The normal MAME set** (MAME's machine for the game, with its real key: this is what plays the game).
Same run as job 4, with **Write** on "MAME" (the default; `--format mame`). It works from a set or from a bank
of a pack. From a pack, **Set with the BIOS chip** is optional here, except for New Generation: MAME takes the
BIOS chip from your own set of the game when you give both folders in `-rompath` (separated by `;`).

```bash
python3 tools/cps3table.py to-mame <your set>.zip --out <folder>
```

```bash
python3 tools/cps3table.py to-mame "<pack folder>" --bank <bank> --out <folder>
```

It writes `<folder>/mame/<MAME set>.zip` and prints the line that starts it, for example:

```bash
mame sfiii3nr1 -rompath "<folder>/mame" -nvram_directory "<folder>/mame/nvram"
```

Use that line as it is. The separate `nvram` folder matters: MAME keeps a copy of a CPS-3 game's program in
`nvram/<set>` and boots from that copy from then on, so a folder shared with the unpatched game runs whichever
of the two was there first. MAME will say the program chips have wrong checksums; that is expected. In the
game: F2, SCREEN MODE, WIDE, save.

**5b. The key-0 form, as a board with the security CPU runs it** (MAME's dead-cart machine, `sfiii2n`). This is
for testing a Custom SH2 image, not for playing. You need a BIOS for a key-0 cart, from your own board
(section 2). Two steps:

```bash
python3 tools/cps3table.py table <your set>.zip --widescreen --images --out wide
```

```bash
python3 tools/cps3table.py mame wide/<name>-custom.bin --table wide/<name>-table.json --bios <key-0 BIOS file> --gfx <your set>.zip --out mametest
```

The second command prints the two MAME lines to run it, plain and with the audit
([section 5](#5-test-it-in-mame)). In the window: the first is **Advanced**, **Instruction table**, with "Apply the
widescreen patch" and "also write program images" ticked; the second is **Advanced**, **MAME key-0 test**.

![Instruction table: recognized, widescreen ticked, after a run](img/cps3tool/05-instruction-table.png)

![The MAME key-0 test part](img/cps3tool/06-key0-test.png)

Without Darksoft's changes the official program runs on his Custom SH2 UltraBIOS as it is, except Red Earth,
which then stops at "NO CD-ROM DRIVE": add `--ultrabios` to the first command for Red Earth.

Tested with MAME 0.289. 5a, 3rd Strike 990512 and 990608: with SCREEN MODE on NORMAL the set plays a scripted
game picture for picture like the official set (20 of 20 pictures over 12,000 frames each); after SCREEN MODE
was set to WIDE in the service menu the same game runs 495 pixels wide. 5b, 3rd Strike 990512, the two
commands as written and Darksoft's Custom SH2 UltraBIOS: a 1P game of 12,000 frames, 425 million data reads
checked against the table without a fault. The other games were not run through `to-mame` (no official sets of
their patched revisions at hand).

### Job 6: choose the slot of each game, and files for a cps3-nos kit

A Darksoft kit holds eight games, one per bank; here I call a bank a **slot**. This job makes a new pack with
the game you want in each slot. The games come from a Darksoft pack, from your own sets, or both. Each slot is
a whole bank of the same address space, so a program and its graphics are the same bytes in whichever slot
they sit.

The result is always a **new pack folder**. The pack you start from is only read, so this job needs no copy
of it.

**In the window:**

1. Open the tab **Build a pack**.
2. **Pack to start from (only read):** choose a pack folder, or leave it empty to start with eight empty slots.
   The widescreen pack the CPS3 Widescreen app makes is a good start: its banks already have the patch and the
   fixes.
3. **Your own sets:** press **Add a set...** for each set you want to use. Each line says what the tool
   recognizes the set as.
4. For each of **Slot 0** to **Slot 7** pick what goes in: "as the pack has it", one of the pack's banks, or
   one of your sets. Tick **widescreen** where you want the patch put in; the box can be ticked when a patch
   fits what you picked, and on "as the pack has it" when a patch fits that slot's own bank.
5. Leave **Darksoft's changes for his BIOS** and the **sum bytes** ticked, as in job 1.
6. **New pack folder:** a new or empty folder.
7. Press **Show the plan** to read what will be done, then **Make the pack**. The report ends with a list of
   what each bank of the new pack holds.

![Build a pack after a run](img/cps3tool/01-build-a-pack.png)

**As a command.** `bank:K` is bank K of the pack given with `--pack`; anything else is a set or a plain
image of yours. This example moves 3rd Strike into slot 0, puts your own JoJo sets with widescreen into slots
3 and 4, and leaves the other slots as the pack has them. First without `--write`, to read the plan:

```bash
python3 tools/cps3table.py slots --pack "<your pack>" --out "<new pack folder>" --slot 0=bank:5 --slot 3=jojo.zip --slot 4=jojoba.zip --widescreen 3,4
```

```bash
python3 tools/cps3table.py slots --pack "<your pack>" --out "<new pack folder>" --slot 0=bank:5 --slot 3=jojo.zip --slot 4=jojoba.zip --widescreen 3,4 --write
```

What each kind of source gives:

- **A bank of the pack** is copied as it is: the Standard SH2 program, the Custom SH2 program and the
  graphics, byte for byte.
- **A bank of the pack with widescreen:** the bank is copied, then its Standard SH2 program gets the patch
  and both program files are written again, the Custom SH2 one with this tool's table. Nothing else in the
  program changes: Darksoft's changes are in it or not, as the pack has them.
- **A set of yours** is written as in job 1: with Darksoft's changes for his BIOS and the sum bytes, and with
  the patch when you asked for it. A merged set that holds several revisions of a game needs
  `--rev N=TEXT` for its slot N, for example `--rev 3=990608`; the tool names the revisions it finds.

**The newest 3rd Strike in slot 5, the tournament one in slot 6.** In this project's widescreen pack bank 5 is
990512 with Darksoft's Makoto fix and bank 6 is 990608, both with the patch, so swapping the two does it:

```bash
python3 tools/cps3table.py slots --pack "<your pack>" --out "<new pack folder>" --slot 5=bank:6 --slot 6=bank:5 --write
```

A pack that has no 990512 bank left takes it from your official set instead (his changes for his BIOS put the
fix in): `--slot 6=sfiii3nr1.zip --widescreen 6`.

A slot named in `--makoto-fix N,N|all` gets the fix where his changes do not put it in already (a 990512 bank of
a pack without it, or a set with `--no-ultrabios`), in the same way as `--widescreen`.

`--widescreen 4` with no `--slot 4` puts the patch into the pack's own bank 4. Each slot named after
`--widescreen` must hold a program a patch fits, or the tool stops and says which; `--widescreen all` takes
every slot where one fits and names the others. The sets, the patches and the pack's files are all checked
before the new folder is made, so a mistake stops the run with nothing written. If a write fails after that
(a full disk, for example), the tool says the new folder is unfinished; delete it and run again.

To see what a pack holds:

```bash
python3 tools/cps3table.py pack-list "<pack folder>"
```

**Files for a cps3-nos kit.** [cps3-nos](https://github.com/herzmx/cps3-nos) is another eight-game SIMM set. It
is written with the files `NOS10` to `NOS60`, which hold the same eight games in another byte order. The tool
writes them from any Darksoft pack; in the window that is the tick **also write the cps3-nos files** on the
tab **Build a pack**, or the tab **cps3-nos**.

```bash
python3 tools/cps3table.py to-nos "<pack folder>" --out "<folder for the NOS files>"
```

or, in the same run that makes the pack, add `--nos "<folder for the NOS files>"` to the `slots` command.

It writes `NOS10_Standard` and `NOS20_Standard`, `NOS10_Custom` and `NOS20_Custom` (the two program SIMMs,
64 MB each), and `NOS30` to `NOS60` (the graphics SIMMs, 128 MB each). Of the program files you write the
Standard pair or the Custom pair, by the CPU of the cartridge, as with a Darksoft pack. How the files get
onto the kit is in that project's README.

Tested: a pack was made from the 2021-01-09 pack with three banks moved to other slots and one kept in its
slot, all four with widescreen put in, two official sets written with widescreen, and two slots left alone. The untouched slots are byte for byte
the source pack's. The moved banks' Standard SH2 programs are, the sum bytes apart, the ones of this
project's widescreen pack, with the graphics of the bank they came from, and `check` finds no instruction
stored plain in their Custom SH2 programs. The two sets came out as job 1 writes them. A bank patched in its
own slot by `--widescreen` alone changes only that bank's programs; the other banks and all graphics stay
byte for byte the source pack's. The NOS files of that
pack are byte for byte what the cps3-nos project's own conversion script gives for the same pack. The same on
the 2021-04-02 pack, which has two files of graphics SIMM 5 (Makoto Fix and reTHIRD): a moved bank keeps the
graphics of each file, a set gets the same graphics in both, and each file gives its own NOS file
(`NOS50_MakotoFIX`, `NOS50_reTHIRD`). **None of
this has run on a real board, and the NOS files have not been written to a cps3-nos kit:** I do not have
one.


## 1. The two forms of a CPS-3 program

A CPS-3 board runs its program on an SH-2 CPU. There are two kinds of board in use today:

- **Standard SH2:** the CPU has been replaced by a plain SH-2 (HD6417095). It runs the program as it is. No
  table is needed.
- **Custom SH2:** the board still has Capcom's security-cart CPU, with its key lost or reset to 0. This CPU
  changes every 16-bit halfword it fetches **as an instruction** by XORing it with a mask that depends on the
  halfword's address. Data it reads is not changed.

So a program for a Custom SH2 board must be stored with exactly its instruction halfwords XORed with that mask
in advance, and everything else plain. Which halfwords are instructions is the **table**. A wrong table does
not always crash: four out of five random 16-bit values are legal SH-2 instructions, so a wrongly stored
instruction usually runs as some other instruction, and wrongly stored data is simply read as garbage. That is
why section 5 matters.

A **program image** in this guide is a raw file of the program's bytes from address 06000000 on, in the order
the CPU sees them: 8 MB for a game with one program SIMM, 16 MB for two. (A MAME set stores the same bytes in
four chips per SIMM: byte k of chip n is byte 4k + n of the image.)

## 2. What you need

- **Python 3 with numpy.**
  - Arch / CachyOS / Manjaro: `sudo pacman -S --needed python python-numpy`
  - Debian / Ubuntu / Mint: `sudo apt install python3 python3-numpy`
  - Fedora: `sudo dnf install python3 python3-numpy`
  - Windows: install Python from https://www.python.org/downloads/ (tick "Add python.exe to PATH" in the
    installer), then in a Command Prompt run `py -m pip install numpy`. On Windows write `py` where this guide
    writes `python3`.
  - To check: `python3 -c "import numpy; print(numpy.__version__)"` prints a version number.
- **The tool:** three files that must sit in one folder: `cps3table.py`, `sh2map.py`, `cps3crypt.py`. Get them
  by downloading the project (green "Code" button, "Download ZIP", on
  https://github.com/djanice1980/CPS3-widescreen) and unpacking it; they are in its `tools` folder. Or with
  git: `git clone https://github.com/djanice1980/CPS3-widescreen.git`. The commands below are run from the
  unpacked project folder. Keep the folder as it is: `--widescreen` reads the patch files in `patches`, next to
  `tools`, and `to-mame` uses three more files of `tools` (`cps3sets.py`, `darksoft.py`, `darksoft_gfx.py`).
- **Or the window version** instead of Python: the CPS3 Conversion Tool,
  https://github.com/djanice1980/cps3-conversion-tool. It is the same tool as one program with a window and
  the same commands, and writes the same files byte for byte.
- **Only for section 5, MAME** (tested with 0.289; any recent official build has the debugger and Lua this
  uses).
  - Arch: `sudo pacman -S mame`. Debian / Ubuntu: `sudo apt install mame`. Fedora: `sudo dnf install mame`.
  - Windows: download from https://www.mamedev.org/release.html and unpack it; run `mame.exe` from that
    folder.
- **Only for section 5, a BIOS for a Custom SH2 cart** (512 KB) and, if your program uses the game's
  graphics, a set that has the graphics chips (`<name>-simm3.0` and so on). You supply these from your own
  board and dumps. Everything in this guide was tested with Darksoft's Custom SH2 UltraBIOS v1.0 (the NO CD
  file); other key-0 BIOSes were not tried.

## 3. The table of an official game

```bash
python3 tools/cps3table.py table <your set>.zip --out tables
```

`<your set>.zip` is one of your own MAME sets that holds the program chips (`<name>-simm1.0` to `simm1.3`, and
`simm2.0` to `simm2.3` where the game has them): a NO CD set, or a merged set. The game is recognized by the
chip names. The command prints what it found and writes into the folder `tables`:

| File | What it is |
|---|---|
| `<name>-table.json` | the table as runs, the code area, and the SHA-256 of the plain program it describes |
| `<name>-table.bin` | the table as a bitmap: one bit per halfword from 06000000 on, most significant bit first, 1 = instruction. One byte covers 16 bytes of program. |

Add `--images` to also get the program in both forms, `<name>-standard.bin` and `<name>-custom.bin`. Those
files are game data: keep them to yourself.

Options: `--rev <text>` picks a revision when a merged set holds several. `--ultrabios` is for Red Earth only:
its official program stops at "NO CD-ROM DRIVE" on a Darksoft UltraSIMM cart, and the option makes Darksoft's
own 16 halfwords of changes before the table is built. `--widescreen` puts this project's widescreen patch into
the game first, when one fits it (section 8).

## 4. Your own program: Standard SH2 to Custom SH2

Write and test your program for a Standard SH2 first: that is the plain program. Then:

```bash
python3 tools/cps3table.py convert <my program>.bin --to custom --out out
```

`<my program>.bin` is the plain program image (8 or 16 MB, see section 1). The command writes
`out/<my program>-custom.bin`, the image for a Custom SH2 board, and the two table files.

How it decides what is an instruction: it follows the program from the reset vector through every branch and
call, every code address the code loads, every pointer to code anywhere in the image and every switch table.
Then it tries the stretches of the code area that nothing refers to, and takes those that read as code.

### Read the report

- `instructions: N halfwords (A reached from references, B more in stretches nothing refers to)`. The first
  number is solid. The second is the tool's judgment.
- `the others, N stretches`: parts of the code area that are neither instructions nor data the code is seen
  to read. As a rule they are tables reached through a register. Look at the list once: if you recognize one
  of your routines there, it was missed (next paragraph).

### If you know better than the tool, say so

You wrote the program, so you may know what the tool cannot see. Three options, each of which can be given
more than once; addresses are hex:

| Option | Use it when |
|---|---|
| `--entry <address>` | a routine is reached only through an address your program computes at run time (a jump through a table of offsets you build yourself, say). The tool follows the code from there like from the reset vector. |
| `--code <first>-<last>` | a range is instructions, whatever the analysis says. |
| `--data <first>-<last>` | a range is data, whatever the analysis says (a table that happens to read like code). |

Example:

```bash
python3 tools/cps3table.py convert <my program>.bin --to custom --out out --entry 0601A2C0 --data 0612D8EC-0612D8F3
```

If your build produces a listing that says exactly which bytes are instructions, that beats any analysis: give
those ranges with `--code` and the data ranges with `--data`.

## 5. Test it in MAME

MAME has a machine that behaves like a security cart with key 0 (it runs 2nd Impact, which Capcom stored that
way). This step puts your Custom image on that machine and watches whether the table holds.

### Make the test folder

```bash
python3 tools/cps3table.py mame out/<my program>-custom.bin --table out/<my program>-table.json --bios <Custom SH2 BIOS>.u2 --gfx <set with the graphics chips>.zip --out mametest
```

Leave `--gfx` out if your program brings no game graphics. `mametest` must be a new folder. The command prints
the two MAME commands for it. MAME will report wrong checksums for the chips: that is expected, the set name
`sfiii2n` is only borrowed for its machine.

### Run it

Plain run, to see that it works at all:

```bash
mame sfiii2n -rompath "<full path of mametest>"
```

With Darksoft's UltraBIOS a region menu comes first; press a punch button to leave it.

Audited run:

```bash
mame sfiii2n -rompath "<full path of mametest>" -debug -debugger none -autoboot_script "<full path of mametest>/audit.lua"
```

Use the program as thoroughly as you can: every mode, every screen, the test menu. The audit only sees what
you make the program do. Then close MAME and open `mametest/audit.txt`. The last line sums up:

```
DONE 285670550 data reads checked, 6136 breakpoints set: 0 halfwords executed that are not in the table, 0 instruction halfwords read as data
```

Two zeros mean: in everything you ran, no instruction was missing from the table and no data was marked as an
instruction.

### When it reports something

- **`EXEC <address>`**: the CPU executed a halfword the table does not call an instruction. On a real cart it
  would have executed garbage there. The address is where execution entered the missed code, so add
  `--entry <address>` to the `convert` command, convert again, make a new test folder, run again.
- **`READ <address> by pc <pc>`**: the program read, as data, a halfword the table calls an instruction. On a
  real cart that read returns the XORed value. Two cases:
  - Many addresses in a row, read by one or two `pc` values: a table of yours was taken for code. Add
    `--data <first>-<last>` covering the addresses, convert again, test again.
  - A handful of addresses that really are instructions: your program reads its own code. (Both JoJo games do:
    they load two registers from the first instructions of a routine when they start a task. It is harmless
    there.) Nothing in the table can make such a read return the plain value on a cart; if the value matters,
    change the program.

Repeat until the audit is clean for everything you can make the program do.

The same check for an image and table you already trust is a good habit before flashing anything.

## 6. The other direction: Custom SH2 to Standard SH2

```bash
python3 tools/cps3table.py convert <custom image>.bin --to standard --out out
```

The tool follows the image the way the cart does (a halfword is decoded when it is followed as an instruction,
read as stored when it is data) and writes the plain program, `out/<name>-standard.bin`, with the table.

How exact this is depends on how the image stores the padding between routines, which the tool detects and
reports:

- **Padding stored XORed** (Capcom's own 2nd Impact image): exact. The official dump converted to Standard and
  back to Custom is the dump again, byte for byte.
- **Padding stored plain** (Darksoft's Custom SH2 files, and the images this tool writes): exact for everything
  the program's references reach. For a routine that nothing refers to, the image alone cannot always say
  where it starts if a table sits right in front of it: the table's last halfwords, XORed, read as valid
  instructions four times out of five. In my tests, eleven programs were converted to Custom and back: one
  came back exactly, nine differed in 4 to 18 halfwords, and Warzard in 207. The tool
  prints how many such doubtful starts it saw and the first addresses. If you know a table is there, name it
  with `--data`.

If you have the official set of the game, do not use this direction: `table --images` on the set gives the
exact plain program, because the set is decrypted whole with the game's key.

## 7. MAME sets and Darksoft packs, both ways

A Darksoft UltraSIMM pack keeps eight games ("banks" 0 to 7) in a handful of big files: the program twice, as
`Standard SH2` and as `Custom SH2` files, and the graphics in `SIMM 3-6`. A MAME set keeps one game as 2 MB
chips, with the program XORed with the game's key. The tool converts one bank at a time. `<pack>` below is the
folder that holds the two folders `SIMM 1-2` and `SIMM 3-6` (unpack the pack's .7z first).

### A bank of a Darksoft pack as a MAME set

```bash
python3 tools/cps3table.py from-darksoft "<pack>" --bank <0-7> --game <name> --out <new folder>
```

`<name>` is the game whose MAME machine and key the chips are made for: `sfiii` (New Generation), `sfiii2`,
`sfiii3`, `jojo`, `jojoba` or `redearth`. The command writes the bank's two program images
(`bank<N>-standard.bin`, `bank<N>-custom.bin`) and a folder `<name>` with the chips `<name>-simm1.0` to
`simm6.7`. To run it in MAME, copy that folder into a folder of your own under the name of the NO CD set you
want to run it as (`sfiii3nr1`, say), add that set's BIOS chip from your own set, and start MAME with
`-rompath` pointing at the folder above it. MAME takes the chips it knows by name and reports wrong checksums
where the bank differs from the official set. Leave `--game` out to get only the two program images.

If the pack has two files for a SIMM (the 2021-04-02 pack has `SIMM5_Final_MakotoFIX.bin` and
`SIMM5_Final_reTHIRD.bin`), say which with `--gfx-variant _MakotoFIX`.

Two things to expect, as these chips hold the bank as it is, Darksoft's changes and all. A Darksoft bank takes
its region from a RAM byte that his BIOS menu sets; under MAME's own BIOS that byte is 0, so the game can start
in another region than on the cart. And he writes the 3rd Strike cart ID (CAP-33S-1) into every bank, while the
official BIOS compares the game code in it with its own at boot: a game whose BIOS has another code stops at
"There is not enough memory installed on the PCB" (seen with bank 4, JoJo HFTF). To play a bank in MAME, use `to-mame "<pack>" --bank <N>` instead (job
5a): it takes his changes out again first.

Tested: bank 5 of the 2021-01-09 pack comes out with all 32 graphics chips identical to the official 3rd
Strike set, and program chips that differ from it only in Darksoft's own 17 bytes; run in MAME 0.289 as
`sfiii3nr1` with that set's BIOS chip, it boots to the title screen.

### A MAME set, or your own program, into a bank of a Darksoft pack

**Work on a copy of your pack.** This command changes the pack's files in place. Without `--write` it only
says what it would do.

```bash
python3 tools/cps3table.py to-darksoft <set>.zip --pack "<copy of the pack>" --bank <0-7> --write
```

It decrypts the set, writes the plain program into the bank of the `Standard SH2` files, makes the table and
writes the program with its instructions XORed into the bank of the `Custom SH2` files, and puts the set's
graphics chips into the bank of the `SIMM 3-6` files. The other seven banks are not touched. Instead of a set
you can give a game folder of one of Darksoft's "standard SH2" UniCD images (unpacked: `NG`, `WZ`, `JO`, `JB`,
`S1`, `S2`, and the image's top folder for 2nd Impact; its program is his Standard version of the game and its
graphics come along), or a plain program image of your own (section 4), with `--gfx <set>.zip` for the graphics or
`--no-gfx` to leave the bank's graphics as they are. The hint options of section 4 apply, and `--ultrabios`
for Red Earth. `--widescreen` puts this project's widescreen patch into the program first (section 8). To get
Darksoft's own version of a game, or to go back to it, see section 9.

Two things are done the way Darksoft does them, unless you turn them off:

- **His changes to the program** (`--no-ultrabios` turns them off). They were read off his own files: the
  region is read from the RAM byte his BIOS menu sets, and in 3rd Strike the no-CD flag from its RAM byte; the
  cart ID becomes `CAP-33S-1`; for Red Earth 961121 the CD-drive check is taken out, and the call that commands
  the CD drive (his Warzard fix of the 2021-04-02 pack); 3rd Strike 990512 gets his Makoto fix; a cosmetic text
  change of his is made in JoJo HFTF 990927 (and the same one in HFTF 991015, a revision he made no version of). The command prints each change with its address.
  For New Generation and JoJo's Venture the region change is made by the same rule as in their sister games;
  there was no official set and Darksoft file of the same revision to check it against.
- **The sum bytes** (`--no-sums` turns them off). The test menu's SIMM check compares the byte sum of each SIMM
  with a table in the BIOS, `3F E9 DF 8E E1 50` for SIMM 1 to 6. One byte per SIMM is set so the sums fit:
  `067FEE07` and `06FFEE07` in the program, and `1FF703` of the last chip of each graphics SIMM. For SIMM 2 to
  6 these are Darksoft's own bytes. SIMM 1 he does not bring to the table's value (it shows NG with his files);
  this command does, with the byte he changes there. If your own program keeps data at one of these places,
  use `--no-sums`.

Also good to know:

- **A game with one program SIMM** (Red Earth) gets an empty SIMM 2 (FF), and graphics chips the set does not
  have keep what the bank had before. A graphics SIMM the game has no chip in is left alone.
- **Red Earth's own memory check** is another screen than the SIMM check of the later games and shows NG for
  every SIMM on his BIOS, with his file too.

Tested on a copy of the 2021-01-09 pack. Each of five official sets was written into the bank that holds
Darksoft's version of the same program (3rd Strike 990512 and 990608, 2nd Impact, JoJo HFTF 990927, Red Earth):
program and graphics come out as in his files, byte for byte, except the one SIMM 1 sum byte. (For JoJo HFTF
his file of that revision is the Custom one, which also differs from ours in which halfwords are stored XORed;
for 2nd Impact the Standard file is the corrected one, see the README.) On MAME's dead-cart
machine the SIMM check then shows SIMM 1 to 5 OK for the three banks tried (JoJo's Venture, JoJo HFTF, 3rd
Strike), where his own files show SIMM 1 NG. (SIMM 6 cannot be judged there: that MAME machine has none.)

With both turned off (`--no-ultrabios --no-sums`), the official JoJo's Venture set written into bank 7 changed
bank 7 and nothing else in every file, and that bank taken out again as a MAME set gave the official chips
back, all 26 identical. Not tested: flashing such a pack to a board.

## 8. The widescreen patch for an official game

The tool knows this project's widescreen patches and can put one into a game on the way: the table, the images
and the bank are then those of the widescreen game. First see what you have:

```bash
python3 tools/cps3table.py identify <your set>.zip
```

It writes nothing. It prints the game, the revision when the program is one of the official ones the tool
knows by checksum, and whether a patch fits:

```
Street Fighter III 3rd Strike: 2 program SIMM(s), stored XORed whole with the key A55432B4 0C129981
recognized: Street Fighter III 3rd Strike 990512, the official program (checksum)
widescreen patch: bank5-sfiii-3rd-strike fits this program (made for Street Fighter III 3rd Strike 990512: 39 places, 8202 bytes)
```

`table` and `to-darksoft` print the same lines before they start. To apply the patch, add `--widescreen`:

```bash
python3 tools/cps3table.py table <your set>.zip --widescreen --images --out wide
```

```bash
python3 tools/cps3table.py to-darksoft <your set>.zip --pack "<copy of the pack>" --bank <0-7> --widescreen --write
```

What to know:

- **Which games.** There is a patch for New Generation 970204, Red Earth / Warzard 961121, JoJo's Venture
  981202 and 990128, JoJo HFTF 990913, 990927 and 991015, 3rd Strike 990512 and 3rd Strike 990608 (Darksoft's
  bank 6, "Makoto Fix"), and one for the
  hack 4rd Strike. 2nd Impact needs none: it has a wide screen setting of its own in its test menu. A patch is
  made for one revision. For a revision without a patch (JoJo HFTF 991015, say) the tool says that none fits,
  and `--widescreen` stops without writing anything.
- **How it decides.** A patch fits when the program holds, at every place the patch changes, exactly the bytes
  the patch was made against. So it also works on a plain program image, for example a bank of a Darksoft pack
  taken out with `from-darksoft`, and it says so when the patch is already in the program.
- **Where the patches come from.** They are the `bank*.json` files in the project's `patches` folder, next to
  `tools`. If you moved the tool away from them, say where they are with `--patches <folder>`.
- **How the table is made.** The game is analyzed as it was, before the patch goes in. Then the patch's bytes
  are put in, and inside them an instruction is exactly what the patch file lists as one (that list comes from
  the compiler's listings); the rest of the patch is data. The game is not analyzed after patching, on
  purpose: a patch that replaces an instruction leaves the literal that instruction used with nothing
  referring to it, and an analysis would then try that literal as code.
- **Red Earth.** Its patch keeps its code in SIMM 2 (from 06F00000), which the game itself does not have. The
  images come out two SIMMs long (16 MB), with the unused part empty (FF). That is fine in a bank of a Darksoft
  pack and on MAME's dead-cart machine, but MAME's own Red Earth machine has one program SIMM and cannot run
  it.
- **With Darksoft's changes or without.** The patches do not touch the places Darksoft changes, so
  `--widescreen` works with and without `--ultrabios`. For a Darksoft pack you want both, which is what
  `to-darksoft --widescreen` does.
- **Turning it on in the game.** The patch adds a SCREEN MODE item (NORMAL / WIDE) to the game's settings page
  in the test menu; it does not force WIDE. The README's section "Turning widescreen on" has the steps.

Tested with MAME 0.289 on its dead-cart machine, with Darksoft's Custom SH2 UltraBIOS. `to-darksoft --widescreen`
wrote seven banks of a copy of the 2021-01-09 pack: banks 1, 5 and 6 from the official Red Earth and 3rd Strike
sets, banks 0, 3, 4 and 7 from the pack's own Standard SH2 programs. Every Standard SH2 program came out as in
this project's released widescreen pack, byte for byte, apart from the SIMM 1 sum byte (and Red Earth's unused
SIMM 2). In the Custom SH2 programs the patch is stored exactly as in the released pack; the table of the game
around it is the tool's own. Six of the tool-made Custom images (not 4rd Strike) were then run against the
released pack's with the same inputs: SCREEN MODE set to WIDE in the test menu and saved (13 of 13 pictures
identical for each game, and the same EEPROM contents), then a 1P and a 2P script of 40,000 frames each, in
NORMAL and in WIDE: 480 of 480 pictures identical, and about 36 billion data reads checked against the table
without a fault. Not tested: a real board.

## 9. Darksoft's own versions: going back to them, and making them again

Nothing here takes Darksoft's versions away from you, as long as you do what section 7 says and work on a copy
of your pack: the original pack is never written to. This section is for when you want his version of a game
back in a pack you have changed, or want to make his version from an official set.

### Going back: copy the bank from your original pack

```bash
python3 tools/cps3table.py copy-bank "<original pack>" --pack "<the pack you changed>" --bank <0-7> --write
```

`<original pack>` is the folder of the untouched Darksoft pack (the one that holds `SIMM 1-2` and `SIMM 3-6`),
`<the pack you changed>` is your working copy. The command copies that one bank as it is: the Standard SH2
program, the Custom SH2 program and the graphics of SIMM 3 to 6, byte for byte. The other seven banks are not
touched. Without `--write` it only reports how many bytes differ, which is also the way to check that a bank
is still Darksoft's own (it says "the bank holds it already" three times). Options: `--no-gfx` copies the two
program files only; `--to-bank <0-7>` writes the bank under another number.

This is the one way that gives everything of his exactly, and the only way for his Custom SH2 files (see
below). If you no longer have the original pack, download it again from where you got it; this project does
not carry it.

### Making his version from an official set

```bash
python3 tools/cps3table.py to-darksoft <your set>.zip --pack "<copy of the pack>" --bank <0-7> --simm1 darksoft --write
```

That is `to-darksoft` as in section 7, without `--widescreen`, and with one option more. By default the tool
does what Darksoft does (his changes to the program, his sum bytes for SIMM 2 to 6) and one thing he does not:
it brings SIMM 1's byte sum to the value the test menu's SIMM check expects. `--simm1 darksoft` leaves that out
and puts in the byte he has at `067FEE07` instead. No rule gives that byte (his SIMM 1 sums differ from bank
to bank), so the tool knows his SIMM 1 files of the 2021-01-09 pack by checksum: when the program it is about
to write is one of them, it sets his byte and says "this SIMM 1 is his file, byte for byte"; when it is not, it
leaves the byte alone and says so.

What comes out as his file, and what cannot:

| You give | Bank | His file, byte for byte | Not his |
|---|---|---|---|
| 3rd Strike 990512 | 5 | Standard SH2 program, graphics | Custom SH2 program |
| 3rd Strike 990608 | 6 | Standard SH2 program; graphics of SIMM 3, 4 and 6 | Custom SH2 program; SIMM 5 graphics (see below) |
| Red Earth 961121 | 1 | SIMM 1 of the Standard SH2 program, graphics | Custom SH2 program; SIMM 2 (see below) |
| 2nd Impact 970930 | 2 | Custom SH2 program, graphics | Standard SH2 program (see below) |

- **His Custom SH2 files cannot be made again from a set.** A Custom file is the program plus a table of what
  is an instruction, and his files carry his own table, made by tracing play. The tool's table comes from the
  analysis; it agrees with his almost everywhere, and where it does not, his is partly wrong (README,
  "Corrections to the Darksoft files"). 2nd Impact is the exception, because its official dump already is the
  Custom form. For any other Custom file of his, use `copy-bank`.
- **2nd Impact's Standard file** is his Custom file decoded with his table, so it still holds 348 instruction
  halfwords in encrypted form. The tool writes the correctly decoded program. For his file as it is, use
  `copy-bank`.
- **Bank 6 ("Makoto Fix") is Capcom's 990608,** the revision in which Capcom fixed the Ken vs Makoto reset;
  the program is the official one with his changes for his BIOS. The fix tournaments use is Darksoft's own, in
  his bank 5 (990512): see "3rd Strike, the Makoto fix and the two revisions" above. In the 2021-01-09 pack
  8,428 bytes of bank 6's SIMM 5 graphics differ from Capcom's (what that change does I do not know); an official
  set carries Capcom's, so add `--no-gfx` to keep the ones the bank has. In the 2021-04-02 pack,
  `SIMM5_Final_MakotoFIX.bin` holds Capcom's graphics in bank 6, and `SIMM5_Final_reTHIRD.bin` differs from them
  there in 121,051 bytes.
- **Red Earth's SIMM 2** is not used by the game. His bank holds leftovers of another game there; the tool
  writes it empty. `copy-bank` gives his.
- **The other games.** His Standard programs of New Generation, JoJo's Venture 981202 and JoJo HFTF 990913 are
  known to the tool by checksum in the same way, but no official set of those revisions was at hand to try
  them with. His JoJo HFTF 990927 exists only as a Custom file (bank 4).
- **Taking the widescreen patch out again** is the same thing: write the official set into the bank without
  `--widescreen`, or copy the bank from the original pack.

Tested on a copy of the 2021-01-09 pack. With `--simm1 darksoft`, the official 3rd Strike 990512 set gave bank
5's Standard SH2 program and graphics identical to Darksoft's files; 3rd Strike 990608 gave bank 6's Standard
SH2 program and the graphics of SIMM 3, 4 and 6 identical; Red Earth gave SIMM 1 of bank 1's Standard SH2
program and all graphics identical; 2nd Impact gave bank 2's Custom SH2 program and graphics identical.
`copy-bank`: a bank overwritten with the widescreen version and then copied back from the stock pack was the
stock pack's again in all six files, and the banks not named were untouched throughout.

## 10. Checking an existing Custom SH2 image

```bash
python3 tools/cps3table.py check <standard image>.bin <custom image>.bin
```

It lists the instructions the program's own code flow reaches that the Custom image stores plain (a cart would
execute garbage there), the stretches nothing refers to that it stores plain (dead unless something reaches
them through a computed address), and what it stores XORed that is not an instruction.

The two images must be 8 MB (one SIMM) or 16 MB (two); a file of another size is refused before anything is
read. The files in `SIMM 1-2` of a Darksoft pack are 32 MB and hold half of every word of eight games, so they
are not program images: give the pack and a bank instead, `check --pack "<pack>" --bank <0-7>`.

## 11. What the tool cannot promise

- **Code that is reached only through an address computed at run time and that also does not read as code
  from its start** is missed. That is what `--entry`, the "others" list and the audit are for.
- **Data that reads like a routine** (a few small numbers ending in 000B, say) can be taken for code if it
  directly follows code. The audit shows it as `READ` when the program uses the data.
- **The audit only covers what you ran.** Open the test menu too, not only the game. The tool of v1.6.0 took
  six places in Red Earth's test-menu font for code (pixel words that read as a branch into the code next to
  the font); a Custom image made with it showed broken letters there. Eight long play scripts had not caught
  it, because none of them opens the test menu. The rule that let it through is fixed.
- **MAME's model of the cart** (instruction fetches XORed, data reads raw) is the best one there is, and
  Capcom's own 2nd Impact image fits it exactly, but nothing replaces a run on a real board.

How good it is, measured: on 2nd Impact, the one game whose official image holds Capcom's own split, the
analysis of the plain program finds exactly the 448,407 instruction halfwords the cart reading finds, none
wrong and none missed. Run against Darksoft's hand-made tables of the same programs, it has every instruction
of his for 3rd Strike, JoJo HFTF 990927 and Red Earth apart from a few halfwords that are his mistakes or
padding, and the games behave identically under both tables over 40,000 frames of eight different input
scripts. The numbers are in the [README](../README.md#cps3table-instruction-tables-from-a-dump).
