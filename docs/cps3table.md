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
  unpacked project folder.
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
  instructions four times out of five. In our tests, eleven programs were converted to Custom and back: one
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

One thing to expect: a Darksoft bank takes its region from a RAM byte that his BIOS menu sets. Under MAME's own
BIOS that byte is 0, so the game can start in another region than on the cart.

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
you can give a plain program image of your own (section 4), with `--gfx <set>.zip` for the graphics or
`--no-gfx` to leave the bank's graphics as they are. The hint options of section 4 apply, and `--ultrabios`
for Red Earth. `--widescreen` puts this project's widescreen patch into the program first (section 8). To get
Darksoft's own version of a game, or to go back to it, see section 9.

Two things are done the way Darksoft does them, unless you turn them off:

- **His changes to the program** (`--no-ultrabios` turns them off). They were read off his own files: the
  region is read from the RAM byte his BIOS menu sets, and in 3rd Strike the no-CD flag from its RAM byte; the
  cart ID becomes `CAP-33S-1`; for Red Earth 961121 the CD-drive check is taken out; two cosmetic text changes
  of his are made in 3rd Strike 990512 and JoJo HFTF 990927. The command prints each change with its address.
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
  981202, JoJo HFTF 990913, 3rd Strike 990512 and 3rd Strike 990608 (the base of Makoto Fix), and one for the
  hack 4rd Strike. 2nd Impact needs none: it has a wide screen setting of its own in its test menu. A patch is
  made for one revision. For another revision of the same game (JoJo's Venture 990128, JoJo HFTF 990927) the
  tool says that none fits, and `--widescreen` stops without writing anything.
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
- **Bank 6 is Makoto Fix:** the program is official 3rd Strike 990608, the fix is in the graphics of SIMM 5. An
  official set carries the unfixed graphics, so add `--no-gfx` to keep the ones the bank has.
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
