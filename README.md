# CPS3 Widescreen

Widescreen (495 x 224) for seven Capcom CPS3 games, switched on and off from each game's own service menu with a
new SCREEN MODE setting. With the setting on NORMAL the Street Fighter III and JoJo games draw the same picture
as before, and so does Warzard since v1.3.0 (checked frame by frame in MAME against the unpatched games, through
scripted fights too).

The patch is applied to your own **Darksoft CPS-3 multi-game pack** (the 2021-01-09 or 2021-04-02 release).
From that one pack it can make any of three things:

| Output   | What you get                                                                   |
|----------|--------------------------------------------------------------------------------|
| darksoft | The patched pack, ready to flash to Darksoft UltraSIMM program and graphics SIMMs |
| mame     | MAME NO CD ROM sets, one folder per game                                       |
| mister   | MRA files and ROM zips for Jotego's CPS3 core (jtcps3) on MiSTer              |

No ROM data is included in this repository or its releases. You need the Darksoft pack, and for the MAME and
MiSTer outputs one MAME set of your own (see [What you need](#what-you-need)).

The easiest way is the app: download it, double-click it, choose your pack, click **Make files**. It runs on
Linux and on Windows, including under Wine, and has the instructions built in. See [The app](#the-app).

## Games

| Darksoft bank | Game                                              | Darksoft files patched          |
|---------------|---------------------------------------------------|---------------------------------|
| 0             | Street Fighter III: New Generation                | Standard SH2 and Custom SH2     |
| 1             | Warzard (Red Earth)                               | Standard SH2 and Custom SH2     |
| 3             | JoJo's Venture                                    | Standard SH2 and Custom SH2 (*) |
| 4             | JoJo's Bizarre Adventure: Heritage for the Future | Standard SH2 and Custom SH2 (*) |
| 5             | Street Fighter III 3rd Strike                     | Standard SH2 and Custom SH2     |
| 6             | Street Fighter III 3rd Strike: Makoto Fix         | Standard SH2 and Custom SH2     |
| 7             | Street Fighter III 4rd Strike                     | Standard SH2 and Custom SH2     |

Bank 5 is 3rd Strike 990512 with Darksoft's own fix of the reset when Ken's neutral throw KOs Makoto: the
version tournaments play. Bank 6, which he calls "Makoto Fix", is Capcom's 990608, the revision in which Capcom
fixed that reset (and changed the game's balance). See
[the guide](docs/cps3table.md#common-jobs-step-by-step) under "3rd Strike, the Makoto fix and the two revisions".

Bank 2 (2nd Impact) is not made wide: it already has a widescreen option of its own. From v1.6.0 the tool
corrects that bank's `Standard SH2` file, and a few places in the `Custom SH2` files of four other games, where
Darksoft's files store a halfword in the wrong form. Nothing about how the games play changes; see
[Corrections to the Darksoft files](#corrections-to-the-darksoft-files).

(*) Darksoft's bank 3 and 4 Custom SH2 files hold different revisions of the two JoJo games, which the patch
does not fit. The patched pack replaces those two Custom SH2 banks with the revision of the Standard SH2 files,
patched and stored the way a security cart needs it. This is new in v1.5.0, was checked in MAME only and has
never run on a board: see [JoJo on a Custom SH2 board](#jojo-on-a-custom-sh2-board).

**Newer revisions of the two JoJo games.** The pack's Standard SH2 files hold JoJo's Venture 981202 and JoJo HFTF
990913. There are widescreen patches for JoJo's Venture 990128 (the last revision) and for JoJo HFTF 990927 and
991015 (the last revision) as well.
The app does not use them, since the pack does not hold those programs; the conversion tool puts either one
into a bank from your own set, with widescreen and everything else (`to-darksoft <your set>.zip --bank 3
--widescreen`; [guide](docs/cps3table.md#common-jobs-step-by-step)).
[How they were made and tested](#the-newer-jojo-revisions).

What widescreen does:

- Fights show more of each stage on both sides.
- The fight HUD (life bars, timer, meters, score) is centered on the wider screen.
- In 3rd Strike, Makoto Fix and 4rd Strike, life and damage stay the same as in 4:3. (The game's own unfinished
  wide mode raises the life total, which also changes damage; the patch keeps the 4:3 value.)

## Screenshots

The same moment of the same scripted fight in each game, with SCREEN MODE on NORMAL (left) and on WIDE (right).
The pictures are MAME 0.289 snapshots of the patched games, shown the way a 4:3 and a 16:9 display show them.

**Street Fighter III: New Generation**

![New Generation, NORMAL and WIDE](docs/screenshots/new-generation.png)

**Warzard (Red Earth)**

![Warzard, NORMAL and WIDE](docs/screenshots/warzard.png)

**JoJo's Venture**

![JoJo's Venture, NORMAL and WIDE](docs/screenshots/jojos-venture.png)

**JoJo's Bizarre Adventure: Heritage for the Future**

![JoJo HFTF, NORMAL and WIDE](docs/screenshots/jojo-hftf.png)

**Street Fighter III 3rd Strike**

![3rd Strike, NORMAL and WIDE](docs/screenshots/3rd-strike.png)

**Street Fighter III 3rd Strike: Makoto Fix**

![Makoto Fix, NORMAL and WIDE](docs/screenshots/makoto-fix.png)

**Street Fighter III 4rd Strike**

![4rd Strike, NORMAL and WIDE](docs/screenshots/4rd-strike.png)

## What you need

- **The Darksoft CPS-3 pack**, `Darksoft CPS-3 2021-01-09.7z` or `Darksoft CPS-3 2021-04-02.7z` (or the folder
  you extracted it to: the one that holds `SIMM 1-2` and `SIMM 3-6`). See
  [The two Darksoft releases](#the-two-darksoft-releases) for how they differ.
- **For the MAME and MiSTer outputs:** your MAME `sfiii3nr1.zip` or `sfiii3n.zip` (3rd Strike, NO CD). Only its
  BIOS chip is used. If you also have `sfiiina`/`sfiiin`, `jojon`/`jojonr1`/`jojonr2` or
  `jojoban`/`jojobanr1`/`jojobanr2`, New Generation and the JoJo games use their own BIOS and their own MAME
  sets instead (see [MAME](#mame)).
- **About 3 GB of free disk space** for all three outputs (less for one).

## The app

Download from the [latest release](https://github.com/djanice1980/CPS3-widescreen/releases/latest):

| Your system | File |
|---|---|
| Linux (64-bit PC: Ubuntu 20.04, Debian 11, Fedora, Arch and newer) | `CPS3-Widescreen-linux-x86_64` |
| Windows 10 or 11 (64-bit), or Wine on Linux | `CPS3-Widescreen-windows-x64.exe` |

Nothing to install: each is a single file.

**Linux:** downloaded files are not allowed to run until you say so. In your file manager, right-click the file,
choose Properties, and on the Permissions tab tick "Allow executing file as program" (KDE: "Is executable"). Then
double-click it. (In a terminal: `chmod +x CPS3-Widescreen-linux-x86_64` and `./CPS3-Widescreen-linux-x86_64`.)

**Windows:** double-click the .exe. The app is not code-signed, so Windows may show "Windows protected your PC":
click **More info**, then **Run anyway**.

**Wine:** double-click the .exe if your desktop opens .exe files with Wine, or run
`wine CPS3-Widescreen-windows-x64.exe`. Your Linux files are on drive Z: in its file dialogs.

Then, in the app:

1. **Your Darksoft CPS-3 pack:** choose the .7z you downloaded (or the folder you extracted it to; only its
   `SIMM 1-2` and `SIMM 3-6` folders are read).
2. **What to make:** tick the Darksoft pack, MAME sets, MiSTer files, or any mix.
3. **Your MAME ROM folder** (MAME and MiSTer only): the folder that holds `sfiii3nr1.zip` or `sfiii3n.zip`.
4. **Save to:** an empty folder is best.
5. Click **Make files**. It takes a few minutes; **Open output folder** shows the results.

Everything is made in a work folder and moved into the output folder only when all of it is complete. If the app
stops for any reason (a wrong pack, no BIOS, a full disk, closing the window), the output folder is left as it
was and the message says what to fix.

The Instructions tab in the app covers flashing, turning widescreen on, MAME and MiSTer, the same as the sections
below.

## Command line (optional)

The app and `tools/make_pack.sh` do the same work with the same code (`tools/cps3ws.py`). To use the command line
you need **Python 3 with numpy, git, and 7-Zip**. Install them:

  Arch / CachyOS / Manjaro:
  ```bash
  sudo pacman -S --needed python python-numpy 7zip git
  ```
  Debian / Ubuntu / Mint:
  ```bash
  sudo apt install python3 python3-numpy p7zip-full git
  ```
  Fedora:
  ```bash
  sudo dnf install python3 python3-numpy p7zip p7zip-plugins git
  ```
  Windows: use WSL. In PowerShell run `wsl --install`, restart, open "Ubuntu" from the Start menu, and use the
  Debian / Ubuntu line above inside it. Your Windows drives are under `/mnt/c`, `/mnt/d` and so on, so a pack in
  your Downloads folder is `/mnt/c/Users/<your Windows user name>/Downloads/Darksoft CPS-3 2021-01-09.7z`.

  macOS has not been tried (the script uses GNU `realpath`); use Linux, WSL or a Linux VM.

  To check what you already have: `python3 -c "import numpy"` prints nothing when numpy is installed, and
  `7z` prints its version banner when 7-Zip is installed.

You do not need a compiler: the patches are prebuilt in `patches/`. (To build them yourself, see
[Building the patches from source](#building-the-patches-from-source).)

### Running make_pack.sh

Get the code, either with git:

```bash
git clone https://github.com/djanice1980/CPS3-widescreen.git
```

or by downloading the source zip from the [latest release](https://github.com/djanice1980/CPS3-widescreen/releases/latest)
and unzipping it. Then, from inside the `CPS3-widescreen` folder:

```bash
cd CPS3-widescreen
```

Run `tools/make_pack.sh <Darksoft pack> <output folder> --format <formats> [--roms <folder with your MAME sets>]`.
Replace the two paths in these examples with your own:

All three outputs:
```bash
tools/make_pack.sh ~/Downloads/"Darksoft CPS-3 2021-01-09.7z" out --format all --roms ~/mame/roms
```
Only the Darksoft pack (no MAME set needed):
```bash
tools/make_pack.sh ~/Downloads/"Darksoft CPS-3 2021-01-09.7z" out --format darksoft
```
Only MAME, or only MiSTer:
```bash
tools/make_pack.sh ~/Downloads/"Darksoft CPS-3 2021-01-09.7z" out --format mame --roms ~/mame/roms
```
```bash
tools/make_pack.sh ~/Downloads/"Darksoft CPS-3 2021-01-09.7z" out --format mister --roms ~/mame/roms
```

`--format` takes `darksoft`, `mame`, `mister` (several separated by commas) or `all`; without it you get
`darksoft`. `--roms` is the folder that holds your MAME zips (it can be given more than once). The run takes a
couple of minutes and needs about 3 GB of free space for `all`. Everything is made in `.cps3ws-work` inside the
output folder and moved into place when complete; a run that stops leaves the output folder as it was.

The tool checks every patched address against the bytes the patch expects and stops if any differ, so a
different or modified pack is refused. It also checks that the Custom
SH2 files decrypt back to the Standard ones and that every MAME set and MRA decodes back to the patched program.

You get, in the output folder:

```
Darksoft CPS-3 2021-01-09 - widescreen (...).zip   the patched Darksoft pack
MAME/                                               one folder per game, plus README.txt
MiSTer/_Arcade/_CPS3 Widescreen/*.mra               MiSTer MRA files
MiSTer/games/mame/*.zip                             their ROM zips, plus MiSTer/README.txt
```

## Turning widescreen on

Each game gets a SCREEN MODE item (NORMAL / WIDE) in its settings page of the test menu:

1. Enter the test menu (the TEST button on the board; F2 in MAME).
2. Open the game's settings page (the one with difficulty, rounds and so on).
3. Set SCREEN MODE to WIDE. In Warzard's Japanese menu it is スクリーンモード, ノーマル / ワイド.
4. Save and leave the test menu the way that game normally saves its settings (for New Generation that is item
   4, save and return). Warzard switches as soon as you save. If another game is still 4:3 after you leave the
   test menu, reset the machine (F3 in MAME).

The setting is stored in the game's EEPROM settings like any other option, so it survives power-off.

## The two Darksoft releases

Both work, and the tool tells you which one it was given. The 2021-04-02 release differs from 2021-01-09 in two
places, found by comparing the two packs bank by bank (everything else is byte-identical):

- **Warzard (bank 1):** `SIMM1_Jumper_U9_..._WarzardFIX.bin` changes one instruction, at 060024C0: a call to
  0600E864 becomes a no-op. That routine writes to 05140000, which is the CPS3's SCSI controller (the WD33C93 in
  MAME's CPS3 driver), so the call sends a command to the CD-ROM drive. A board running from Darksoft SIMMs has
  no CD-ROM drive; forum reports from the time call this release's change the Warzard no-CD fix. The widescreen
  patch does not touch that code and works with either release. `cps3table` makes this change with Darksoft's
  other changes when it writes an official Red Earth set into a pack.
- **Makoto Fix (bank 6) graphics:** `SIMM 3-6` now has two SIMM 5 files instead of one:
  `SIMM5_Final_MakotoFIX.bin` (Capcom's own graphics in bank 6, where 2021-01-09 has 8,428 bytes changed) and
  `SIMM5_Final_reTHIRD.bin` (the reTHIRD mod, 121,051 bytes changed there). Both differ from 2021-01-09 only in
  bank 6, and the bank 6 program is the same for both. You
  flash one of them. The MAME and MiSTer outputs make both, as "Makoto Fix" and "Makoto Fix (reTHIRD)".

## Darksoft

Unzip the patched pack and flash it the same way you flash the original Darksoft pack, following Darksoft's
instructions for your UltraSIMM kit. Use the `Standard SH2` program files on a board with a standard
(HD6417095) SH2, and the `Custom SH2` files on a board that still uses the original security-cart CPU. Only the
program SIMM files (`SIMM 1-2`) differ from the original pack; `SIMM 3-6` are copied unchanged. With the
2021-04-02 pack, flash one of the two SIMM 5 files, as you would with the original.

The `Standard SH2` file of 2nd Impact (bank 2) and the `Custom SH2` files of New Generation, Warzard, 3rd
Strike and Makoto Fix also carry the small corrections described under
[Corrections to the Darksoft files](#corrections-to-the-darksoft-files).

In the `Custom SH2` files, the two JoJo banks (3 and 4) now hold the same revision of each game as the
`Standard SH2` files, not the revision Darksoft put there (see
[JoJo on a Custom SH2 board](#jojo-on-a-custom-sh2-board)). That has never been run on a board. If a JoJo game
misbehaves on your Custom SH2 board, flash the original pack's `Custom SH2` files again and please open an
issue. Reports from Custom SH2 boards are wanted either way: what to try is under
[Status and known issues](#status-and-known-issues).

## MAME

Each folder under `MAME/` is one game, stored as the MAME NO CD set named inside it. The files differ from
MAME's own sets, so MAME reports wrong checksums and then runs the game anyway.

Run a game with its folder as the ROM path **and its own nvram folder**:

```bash
mame -rompath "out/MAME/sfiii-3rd-strike" -nvram_directory "out/MAME/sfiii-3rd-strike/nvram" sfiii3nr1
```

The nvram folder matters. MAME saves CPS3 program SIMMs into `nvram/<set name>/` and boots from those copies
afterwards, so a game that shares an nvram folder with the unpatched game, or with another folder here that uses
the same set name, boots whichever program ran there first. `MAME/README.txt` lists the set name of each folder.

Set names:

- 3rd Strike is `sfiii3nr1`. Makoto Fix and 4rd Strike are `sfiii3n` (they are 3rd Strike hacks).
- Warzard is always `sfiii3n`. MAME's Red Earth machine has no second program SIMM, and that is where Warzard's
  widescreen code lives. Red Earth's inputs are the same as 3rd Strike's, so only the button names differ.
- New Generation and the JoJo games are `sfiiina`, `jojonr2` and `jojobanr2` when your `--roms` folder has a
  BIOS for that game. Without one they run as `sfiii3n` on the 3rd Strike BIOS. A CPS3 BIOS only works on its
  own game's MAME machine, so it cannot be moved to another set.
- The BIOS sets the region. On the 3rd Strike Japan BIOS, Warzard and the JoJo games show their Japanese
  versions.

## MiSTer

This is for Jotego's CPS3 core (`jtcps3`). Copy the output to the root of the MiSTer SD card (`/media/fat`):

- `MiSTer/_Arcade/_CPS3 Widescreen/` to `/media/fat/_Arcade/_CPS3 Widescreen/`
- `MiSTer/games/mame/*.zip` to `/media/fat/games/mame/`

The core itself must already be installed in `/media/fat/_Arcade/cores/`. While the core is in beta it also
needs Jotego's `jtbeta.zip` in `games/mame`, the same as his own CPS3 MRAs. Each MRA uses only its own zip
(`sfiii3w.zip`, `warzardw.zip` and so on), so your normal CPS3 zips are untouched, and its own setname, so the
saved settings are kept apart from the unpatched games.

The MRAs use the same header, ROM order and interleave as Jotego's published CPS3 MRAs. Given an unmodified
`sfiii3nr1` set, the generator reproduces the checksum Jotego publishes for it exactly.

## Status and known issues

- Tested in MAME 0.289: all seven games boot from all three outputs' data, and run in both modes. Not yet
  confirmed on a real CPS3 board or on a MiSTer. Reports are welcome in
  [Issues](https://github.com/djanice1980/CPS3-widescreen/issues).
- **Wanted: test reports from Custom SH2 boards.** No board with the original security-cart CPU was available
  for this project, and MAME has no such board, so the `Custom SH2` files are the least tested part of it. If
  you run one, a short report in [Issues](https://github.com/djanice1980/CPS3-widescreen/issues) helps a lot,
  also when everything works. What to try:
  1. 3rd Strike: open the game settings page of the test menu and set SCREEN MODE to WIDE. Up to v1.4.1 this
     is the step that failed when the file was run in MAME the way a security cart runs it.
  2. JoJo's Venture and JoJo HFTF: does the game boot, does the memory test in the test menu pass, can SCREEN
     MODE be set to WIDE, and do a few rounds play without a freeze? These two banks are new in v1.5.0.
  3. New Generation, Warzard and Makoto Fix the same way, if you have the time.

  Please say which cartridge BIOS you use (SuperBIOS or UltraBIOS, CD or no-CD), which Darksoft pack the files
  were made from, and the version of this tool. If a JoJo game misbehaves, flashing the original pack's
  `Custom SH2` files brings back what you had.
- The apps: the Linux app ran end to end (all three outputs from the 2021-04-02 .7z) on Ubuntu 20.04 and opens on
  Ubuntu 24.04, Fedora 42 and Arch; its "Choose..." buttons were tested with the real desktop choosers (zenity on
  Ubuntu 24.04, kdialog on Arch). The Windows app ran end to end under Wine 11.22. Both gave the same files as
  the command line (the zips hold identical files; only their compression differs slightly). The Windows app has
  not been run on real Windows yet.
- The MAME sets made with a game's own BIOS (New Generation, JoJo) follow MAME's own layout for those sets but
  were not run here.
- Some non-fight screens (continue, game over, results, a few intro scenes) are still drawn at 4:3 width, with
  black side bars or an offset picture.
- JoJo's Venture and JoJo HFTF in WIDE, all four revisions: up to v1.6.0 the strips to the left and right of
  the 4:3 picture showed whatever a background layer held there on screens that are not a fight. On HFTF's
  title screen after a game that was stray tiles on the left and a checker pattern on the right; on the score
  ranking the background ran to the right edge and left a black strip on the left, so the screen looked off
  center. Fixed in v1.6.1: outside fights both strips are black now (see
  [the JoJo section](#jojos-venture-and-jojos-bizarre-adventure-heritage-for-the-future)). What is left:
  - While a super move freezes the fight (the flash with the character's face), the picture is 4:3 in the
    middle with the black strips, as it was centered before, and goes wide again when the fight goes on.
  - JoJo's Venture, the introduction before a fight: the game's black letterbox blocks are 384 pixels wide, so
    a bit of the background shows past their ends in the corners of the wide picture.
  - If the game scrolls a text row by a number of pixels that is not a multiple of 8, up to 7 pixels beside a
    strip can stay uncovered on that row. Not seen in the test runs.
- 3rd Strike, Makoto Fix and 4rd Strike in WIDE: the label of a timed super art (such as Yun's Genei-Jin) now
  moves with the gauge, but this fix was not replayed in MAME (it needs that character with a full gauge). The
  bonus stage's score digits may still sit at their 4:3 column (seen in the source, not tried).
- **JoJo's Venture and JoJo HFTF on a real Darksoft board:** up to v1.1.1 the patch kept its variables on the RAM
  bytes the Darksoft versions of the games read at boot (region at 0207F000, no-CD flag at 0207F004), so the
  game ran the CD-ROM drive scan the flag exists to skip. Fixed in v1.2.0: the variables moved to 0207C000, and
  with the two bytes set as a Darksoft board has them the patched boot is identical to the unpatched one in
  MAME. It is still not confirmed on hardware.
- **3rd Strike on a Custom SH2 board, up to v1.4.1:** the SCREEN MODE item calls one routine of the game
  (060A3F1A) whose first instruction Darksoft's Custom SH2 file stores unencrypted, because nothing in the
  unpatched game refers to it. Run in MAME the way a security cart runs the file, the settings page lost its
  cursor and SCREEN MODE could not be changed, so WIDE could not be turned on. Fixed in v1.5.0: that
  instruction is stored encrypted, and the build now looks in every bank for instructions of the game that
  only the patch runs. Two instructions of the Warzard patch that happened to equal the bytes already at their
  address were left unencrypted in the same way (no test run reached them); also fixed. Standard SH2 boards
  and Makoto Fix were not affected. Like everything else here this was checked in MAME, not on a board.
- **JoJo's Venture and JoJo HFTF on a Custom SH2 board (new in v1.5.0): never run on hardware.** Their Custom
  SH2 banks are written anew from the Standard SH2 program (see
  [JoJo on a Custom SH2 board](#jojo-on-a-custom-sh2-board)), which rests on knowing which halfwords are
  instructions. What was checked, in MAME 0.289 with scripted runs of the patched games (attract mode, 1P and
  2P fights, the test menu with the memory test, NORMAL and WIDE):
  - every halfword the CPU fetched as an instruction is stored encrypted (118,357 in Venture, 129,507 in
    HFTF; counted with the v1.4.0 patch, before v1.4.1 changed one routine of it), and every halfword it read
    as data is stored plain, with one exception that every version of these
    games has: the task switch loads SR and GBR for a new task from bytes 4 to 11 of the task's own first
    routine, so those 8 halfwords per game are both run and read. The unpatched game already gets arbitrary
    values there (interrupt level 0 for one task, 15 for another), and for HFTF the new file gives the same
    values as Darksoft's own Custom SH2 file;
  - run the way a security cart runs the new Custom SH2 file (every fetch decoded with the mask of its
    address, every data read as stored), both games gave the same picture as the plain game on all 1,288
    compared frames (this version's files, 8 runs per game: attract mode, a 1P and a 2P fight and the settings
    page, NORMAL and WIDE; one frame in 100), and no fetch was decoded wrongly. Earlier builds of the same
    images gave 2,576 of 2,576 with the data reads alone;
  - those runs reach about a fifth of each program's code. For the rest the map rests on the code-flow
    analysis and on Darksoft's file of the other revision. Halfwords with neither Darksoft's file nor MAME
    behind them, not even loosely: 16,052 of 766,174 in Venture (2.1%) and 5,464 of 934,170 in HFTF (0.6%);
    most are routines this revision has and the other does not;
  - with Darksoft's own Custom SH2 no-CD UltraBIOS (v1.0) as the BIOS of MAME's dead-cart machine (2nd Impact
    NO CD: key 0, instructions decoded, data as stored) and the two `Custom SH2` banks loaded exactly as they
    are flashed: the region menu comes up, both games start from it, SCREEN MODE sets to WIDE in the test
    menu, and a 1P and a 2P fight each run 12,600 frames in WIDE. Darksoft's own Custom SH2 JoJo files boot
    the same way. No script imitates the cart here, but it is still MAME's model of the CPU;
  - the UltraBIOS itself, disassembled: the code that sets the two RAM bytes these revisions read (region at
    0207F000, no-CD flag at 0207F004) is the same in the Custom SH2 and the Standard SH2 BIOS and does not
    depend on the game. Up and down choose the region; starting with light punch leaves the no-CD flag at 0,
    starting with medium punch sets it. The game is started through its vector table, with no check of its
    data on the way.

  What MAME cannot show: that a security cart behaves as MAME models it.
- **Does MAME hide a wrongly stored instruction?** Darksoft's experience from 2012 is that MAME ignored one where
  the real machine throws an exception. MAME 0.289 does not ignore it: with an illegal opcode planted in the
  per-frame loop of official 2nd Impact (`FFFF` at 06000868), the CPU took the game's illegal-instruction
  handler (vector 4, 06000418). In the 1P and 2P fights of the two JoJo Custom SH2 banks, and of the corrected
  New Generation, Warzard, 3rd Strike and Makoto Fix ones, no exception handler was reached. The limit is
  elsewhere: 82% of all 16-bit values are legal SH-2 opcodes, so a wrongly stored instruction usually runs
  as some other instruction, on MAME and on a board alike, and a test only vouches for the code it ran.
- **The corrections to Darksoft's files (v1.6.0)** were checked three ways: the corrected 2nd Impact Standard
  SH2 file equals the official image decoded by `tools/cps3table.py` except Darksoft's own 14 bytes; the
  corrected pack differs from the v1.5.0 one in exactly the listed halfwords and each file's sum byte; and the
  four corrected Custom SH2 banks, run on MAME's dead-cart machine with the UltraBIOS, gave the same 41
  snapshots each over 12,600 frames as the v1.5.0 files.
- **The test menu's SIMM check (8-2) in the two JoJo games:** the game compares an 8-bit sum of each SIMM with
  a table in the BIOS, not in the game. On MAME's dead-cart machine with the Custom SH2 UltraBIOS, SIMM1 shows
  NG and SIMM2 OK, with Darksoft's own unpatched Custom SH2 JoJo files and with the patched ones alike. The
  MAME sets this tool makes for the two JoJo games with a 3rd Strike BIOS show SIMM1 and SIMM2 as NG, with or
  without the patch. The patch does not change either result and play is not affected. What a real board
  shows was not checked.
- Warzard on NORMAL: up to v1.2.x all text went through a copy in RAM in both modes, which cost CPU time every
  frame; a few effects are timed by the game's idle loop, so some frames differed from the unpatched game and
  scripted fights played out differently. Since v1.3.0 the game's own text code runs untouched on NORMAL and
  only WIDE uses the copy. In MAME the patched game is now identical to the unpatched one on every sampled
  frame of a 9,000-frame scripted run that differed before (and its scheduler averages the same passes per
  frame, 338.3 against 338.4).
- At the edges of the wider view, some stage objects can appear a moment late.
- Stage ends in WIDE were checked in MAME by walking both players to each end of every stage: 3rd Strike,
  Makoto Fix and 4rd Strike (21 stages each), New Generation (19 stage backgrounds), Warzard (10), JoJo HFTF
  (37 stage numbers) and JoJo's Venture (30). What that found is fixed (see
  [What the patch changes](#what-the-patch-changes-in-each-game)). 3rd Strike, New Generation, Warzard and
  JoJo HFTF were also looked at zoomed in; Makoto Fix, 4rd Strike and JoJo's Venture, which share their
  stages with those, were checked by automatic scans for black blocks. Warzard's stages were forced in a
  two-player match, which is not how the game reaches all of them.
- JoJo's Venture and JoJo HFTF in WIDE, the bridge stage: at the two ends of the stage the fighters stop 40
  to 48 pixels short of the screen edge, because the picture cannot slide all the way to the stage end there
  (see the same section).

## cps3table: instruction tables from a dump

`tools/cps3table.py` is a tool of its own, of use to anyone who makes Custom SH2 (security cart) versions of
CPS-3 programs. It needs Python 3 with numpy and the files `tools/sh2map.py` and `tools/cps3crypt.py` next to it;
nothing else of this project.

**Step-by-step directions, including how to convert your own program and test it in MAME, are in
[docs/cps3table.md](docs/cps3table.md).**

A security cart whose key is lost, and Darksoft's Custom SH2 files, work like this: the CPU XORs a halfword with
a mask of its address when it fetches it as an instruction, and reads data as it is stored. To store a program
for such a CPU you need a table that says, halfword by halfword, what is an instruction. The tool makes that
table from a dump of the game, without play tracing and without an emulator:

```bash
python3 tools/cps3table.py table sfiii3nr1.zip --out tables
```

The argument is one of your own MAME NO CD sets (a .zip or a folder with the chips `<name>-simm1.0` and so on).
It writes `<name>-table.json` (the table as runs, with the SHA-256 of the program it describes) and
`<name>-table.bin` (one bit per halfword from 06000000 on, most significant bit first, so one table byte covers
16 program bytes). With `--images` it also writes the program in both forms, `<name>-standard.bin` and
`<name>-custom.bin`; those hold game data and are for your own use.

- **2nd Impact** (`sfiii2`) is the one game Capcom stored for key 0: instructions XORed, data plain. Its dump
  holds the split itself. The tool follows the image the way the cart does (a halfword is decoded when it is
  followed as an instruction and read as stored when it is data), so no table from anyone goes in.
- **The other five games** are stored XORed whole with the game's key, instructions and data alike, so their
  dumps give the true program and say nothing about the split. The tool decrypts the program and analyzes it:
  it follows every reference (reset vectors, branches, calls, pointers to code, switch tables) and then tries
  the stretches of the code area that nothing refers to.

Merged sets with a revision in the chip names (`sfiii3(__990608)-simm1.0`) are read too. `--ultrabios` is for
Red Earth, whose official program stops at "NO CD-ROM DRIVE" on an UltraSIMM cart: it makes Darksoft's own 16
halfwords of changes first (the CD-drive routine returns at once, one check always passes, the region comes
from the RAM byte his BIOS menu sets). The other games boot from the official bytes as they are.

`convert` does the same for any raw program image, a patched game or software of your own, in either direction
(`--to custom` or `--to standard`), with hints for what only you can know (`--entry`, `--code`, `--data`). `mame`
makes a folder that runs a Custom SH2 image on MAME's dead-cart machine, with an audit that reports any
instruction the table lacks and any data it marks as an instruction.

`from-darksoft` turns one bank of a Darksoft pack into a MAME set, and `to-darksoft` puts a MAME set or your own
program into a bank of a (copy of a) pack, as Standard SH2 program, Custom SH2 program and graphics, with
Darksoft's own changes for his BIOS and the sum bytes the test menu's SIMM check wants.

`identify` says what a set or a plain program image is: the game, the revision when it is one of the official
programs known by checksum, and whether one of this project's widescreen patches fits it. With `--widescreen`,
`table` and `to-darksoft` put that patch into the game on the way, so an official set of a patched revision
goes straight to a widescreen table, widescreen images or a widescreen bank (guide, section 8).

Darksoft's own versions stay within reach: `copy-bank` puts a bank of your original pack back into a pack you
have changed, byte for byte (`--bank all` for the whole pack), and `to-darksoft --simm1 darksoft` makes his
Standard SH2 file from an official set of the same revision (guide, section 9, which also says what cannot be
made again from a set).

`to-mame` writes the widescreen game as a MAME NO CD set, as files for the MiSTer core, or both (`--format`),
from an official set or from a bank of a Darksoft pack. It leaves Darksoft's region change out, because those
run the official BIOS: the region stays where the official game reads it. From a pack it takes his changes for
his BIOS out again first, the cart ID among them: the official BIOS checks the game code in it and refuses to
boot ("not enough memory installed") when it is his 3rd Strike code. His Makoto fix in bank 5 stays, as it is a
fix of the game; `--makoto-fix` puts it into an official 990512 set. (The app's MAME and MiSTer output, made
from a Darksoft pack, carries his change.) Tested in MAME with both 3rd Strike revisions: picture for picture like the official set
with SCREEN MODE on NORMAL, 495 pixels wide on WIDE.

`slots` makes a new pack with the game of your choice in each of the eight slots (banks): banks of a Darksoft
pack, which is only read, and your own sets, each with the widescreen patch if you want it (and, for 3rd Strike
990512, Darksoft's Makoto fix: `--makoto-fix`). `pack-list` says what
each bank of a pack holds. `to-nos` writes the files of a [cps3-nos](https://github.com/herzmx/cps3-nos) kit
(`NOS10` to `NOS60`) from a Darksoft pack: the same eight games in that kit's byte order. Its output is byte
for byte what that project's own conversion script gives; I have no such kit, so it has not been written to
one ([guide, job 6](docs/cps3table.md#job-6-choose-the-slot-of-each-game-and-files-for-a-cps3-nos-kit)).

The guide opens with the five jobs people ask for, step by step and with pictures: a widescreen Darksoft pack
for a Standard or a Custom SH2 board, back to Darksoft's own pack, MiSTer files, MAME sets
([docs/cps3table.md](docs/cps3table.md#common-jobs-step-by-step)). The same tool exists as one program with a
window, the CPS3 Conversion Tool: https://github.com/djanice1980/cps3-conversion-tool

A second command checks an existing Custom SH2 image against its Standard SH2 one, as two raw files or as one
bank of a Darksoft pack:

```bash
python3 tools/cps3table.py check --pack "Darksoft CPS-3 2021-01-09" --bank 0
```

It lists the instructions the program's own code flow reaches that the Custom image stores plain (a security
cart would execute garbage there), and the halfwords it stores encrypted that are not instructions.

How good the table is, measured:

- On the official 2nd Impact image, the cart reading finds 448,407 instruction halfwords. What is left of the
  code area is 1,793 halfwords of padding (FFFF, 0000, nop; Capcom stored those XORed too), one pointer table
  and two byte tables. Written back out in Custom form, the result is the dump itself, byte for byte.
- The analysis of the decrypted 2nd Impact program, which has no cipher to tell data from code, finds the same
  448,407 halfwords: none wrong, none missed.
- **Red Earth, corrected after v1.6.0.** The table the v1.6.0 tool made for Red Earth called 36 halfwords of
  data instructions: 24 in the test-menu font at 0600D000-0600D6BF (six places where pixel words read as a
  `bra` into the code next to the font) and 12 in a byte table at 060F1558. A Custom SH2 image made with that
  table shows broken letters in the test menu. It was found when the test menu was first run under the audit;
  the long play tests never open it. The sweep no longer takes a branch that merely lands in known code as
  evidence that a stretch is code. Nothing else moved: the tables of 2nd Impact (still none wrong, none
  missed), New Generation, both JoJo games in all revisions and both 3rd Strike revisions are the same as
  before. The released pack was never affected: its Warzard Custom SH2 bank keeps Darksoft's table there.
- Against Darksoft's tables of the same programs it agrees on 562,883 of 562,887 instruction halfwords of 3rd
  Strike, 319,636 of 319,689 of New Generation and 481,655 of 481,670 of Warzard.
- The official 3rd Strike set (`sfiii3nr1`) decrypted whole with its key is Darksoft's Standard SH2 program
  except 17 bytes of his own changes (the region and no-CD literals, the sum bytes), which confirms that the
  Standard SH2 files are the true programs.
- Three of Darksoft's Custom SH2 banks turned out to hold exactly the program of an official set in key-0 form,
  his own changed bytes apart: 3rd Strike 990608 (bank 6), JoJo HFTF 990927 (bank 4) and Red Earth 961121
  (bank 1). For each, the table made from the official set was put on Darksoft's own program bytes and the two
  images, differing in nothing but the table, were run side by side on MAME's dead-cart machine for 12,600
  frames of the same inputs. 3rd Strike and Red Earth: all 41 snapshots identical. HFTF: they part after 2,600
  frames, and the whole difference is the six table halfwords described under
  [Corrections to the Darksoft files](#corrections-to-the-darksoft-files): with those stored plain in
  Darksoft's image the two runs are identical again. A read watchpoint shows the game reading those bytes as
  data (from 061C3856) and never executing them.
- Every table it writes was read back: the bitmap equals the JSON runs, and the Standard image with the table
  applied is the Custom image, for all six official sets tried.

That testing found two mistakes in the analysis, both fixed, and both of a kind an exception-free run does not
show (the game went on, differently):

- In Red Earth it took four halfwords of a table of small numbers (0611C8C0: `0004 0002 000B 000C`) for a tiny
  routine. The game reads them as data, and with them encrypted it behaved differently from frame 2,300 on. A
  short stretch that nothing refers to now has to follow code to count.
- In JoJo HFTF 990927 it missed 33 routines (2,439 halfwords) that nothing visible refers to and that sit
  behind a literal pool between two parts of the code. A gap between two code regions that explores as code is
  now joined to them.

Neither changes the tables this project ships: the two JoJo maps come out byte-identical.

The long test (v1.6.0), on MAME 0.289. Eight input scripts of 40,000 frames each (11 minutes of play): four 1P
games and four 2P versus games, each with other characters, all six buttons and the four directions at random,
a coin and the start buttons again every 20 seconds.

- **Against the ordinary machine.** Each Custom SH2 bank this project ships ran on the dead-cart machine, and the
  same patched program ran on MAME's ordinary CPS-3 machine, where a real key decrypts everything and no table
  exists, with the same inputs. Pictures were compared every 1,000 frames. New Generation, Warzard, JoJo's Venture
  and JoJo HFTF: 320 of 320 pixel-identical, each. 3rd Strike and Makoto Fix cannot be compared whole (the
  dead-cart machine has no SIMM 6, so their backgrounds stay black there); of what it does draw, 299 and 302
  of 320 pictures agree, and the others are frames where it draws nothing at all or a stage object covers a
  fighter. This is the strongest check there is short of a board.
- **Audit of every data read.** While the dead-cart machine ran, every data read in the code area was checked
  against the table (about 12 billion reads per image), and every halfword of the code area that is stored
  plain and is not known data had a breakpoint. Ten images (the six shipped banks and four images made by
  `tools/cps3table.py` from official sets): no plain halfword was executed and no halfword stored as an
  instruction was read as data, with one exception that is the games' own doing: both JoJo games read eight
  halfwords of their own code as data when they start a task (they load the status register and GBR from
  them). Making those reads return the plain values changes no picture.
- **Table against table.** Darksoft's program bytes under his table and under ours, for 3rd Strike 990608, Red
  Earth and JoJo HFTF 990927 (his six table halfwords stored plain): 320 of 320 pictures identical, each. The
  v1.5.0 Custom SH2 banks of New Generation, Warzard, 3rd Strike and Makoto Fix against the corrected ones: 160
  of 160, each.
- **A crash that is the game's.** In one 2P script JoJo HFTF jumps to address 0 after about 27,500 frames. It
  does so without the widescreen patch too, and on the ordinary machine, where the same match plays out pixel
  for pixel up to the same call (0616D5AA). It is in the 990913 revision that the pack's Standard SH2 file
  holds, not in anything this project adds.

What the long test does not cover: WIDE mode (the runs were in NORMAL), the test menu, and whatever those eight
scripts never reached.

What it cannot promise: code that is reached only through an address computed at run time and that also fails
to explore cleanly from its start would be missed. And no table is proven until a real board has run the game.

## Building the patches from source

`patches/` is generated; you only need this to change the patches. `--build` compiles everything from source
and refreshes `patches/` before making the outputs:

```bash
tools/make_pack.sh ~/Downloads/"Darksoft CPS-3 2021-01-09.7z" out --format all --build
```

On top of the requirements above it needs:

- **wine and make**, for the original Hitachi SHC compiler that builds 3rd Strike and New Generation code:
  Arch `sudo pacman -S --needed wine make`, Debian/Ubuntu `sudo apt install wine make`.
- **The two decompilation projects** by gibletto, in `vendor/`, at the commits this was built against:
  ```bash
  git clone https://github.com/gibletto/sfIII3-cps3-decomp vendor/sfIII3-cps3-decomp
  ```
  ```bash
  git -C vendor/sfIII3-cps3-decomp checkout d440837003292a6521f85f0c57752c7b5f30255b
  ```
  ```bash
  git clone https://github.com/gibletto/sfIII-cps3-decomp vendor/sfIII-cps3-decomp
  ```
  ```bash
  git -C vendor/sfIII-cps3-decomp checkout f9b0553a44bd15bf82b71290f29e3aebf3e33edd
  ```
- **Your MAME `sfiii3nr1.zip`** in `rom/` (the 3rd Strike build takes its graphics data from it).

## Building the apps

The release files are built from this repository, on Linux, with Docker (Linux app) and Wine (Windows app):

```bash
app/build_linux.sh
```
```bash
DISPLAY=:0 app/build_windows.sh
```

`build_linux.sh` builds in a Debian 11 container (so the app runs on glibc 2.31 and newer). `build_windows.sh`
sets up its own Wine prefix in `build/wine-app` with the official Windows Python 3.12.10 from python.org (MD5
checked) and PyInstaller, numpy and py7zr from PyPI. Both write to `build/app/`. `app/test_linux.sh` and
`app/test_windows.sh` run the built apps on a virtual display (Xvfb in a container), fill in the form, make the
files and save a screenshot, without opening windows on your desktop. `PICK=zenity` or `PICK=kdialog` with
`app/test_linux.sh` also presses a real "Choose folder..." button and accepts the desktop chooser that opens. To run the app from source instead:
`python3 app/cps3ws_app.py` (needs python3-tk and numpy, plus py7zr or 7z for .7z packs).

## What the patch changes in each game

How each patched game differs from the game in the Darksoft pack. With SCREEN MODE on NORMAL every game draws
what the unpatched game draws; the differences below show in WIDE, apart from the new menu item.

### All seven games

- **A SCREEN MODE item** (NORMAL / WIDE) on the game settings page of the test menu, in the English and the
  Japanese menus, saved with the game's other settings.
- **The memory test is not disturbed:** the checksum byte of each program SIMM is set so the SIMM's sum is what
  it was. (The SIMM check of the two JoJo games has its own entry under
  [Status and known issues](#status-and-known-issues).)
- **Darksoft Custom SH2 files:** new instructions are stored encrypted the way Darksoft stores the rest of each
  bank, and so is any instruction of the game that only the patch runs and Darksoft's file stores plain (one
  in 3rd Strike; since v1.5.0). For the two JoJo games the whole Custom SH2 bank is written anew (since
  v1.5.0, see [JoJo on a Custom SH2 board](#jojo-on-a-custom-sh2-board)).

### Street Fighter III: New Generation

New Generation still contains its complete original wide mode. Only its menu item was gone.

- **Menu:** the GAME CONFIGURATION page is the game's own page again with SCREEN MODE as item 6 and EXIT as
  item 7. The item uses the game's own routine and strings.
- **One stage end (new in v1.4.0):** on stage 6, at the left end, the first screen column was black on the top
  30 lines in WIDE. One scroll limit value is changed by one pixel so the view stops before it.
- **Nothing else is changed.** The fight, the HUD, the other stage limits and the effects in WIDE are the
  game's own.

### Street Fighter III 3rd Strike, Makoto Fix and 4rd Strike

3rd Strike has a leftover wide mode that no menu reaches and that was never finished. The patch turns it on and
finishes the parts that were visibly wrong. The three programs are patched with the same code: it is compiled
from gibletto's byte-matching decompilation with the original compiler, then relinked to the addresses of the
Makoto Fix and 4rd Strike programs.

- **Menu:** SCREEN MODE is item 8 of the GAME CONFIGURATION page and EXIT moves to item 9. 3rd Strike's
  Japanese menu font no longer has the character needed for "wide", so the patch makes one from another glyph.
- **Life bars and damage:** the leftover wide mode raises full life from 160 to 192 while the life bars are
  still drawn for 160, so a bar does not move until a sixth of the life is gone, and damage is scaled
  differently. The patch keeps 160, so life and damage in WIDE are the same as in 4:3.
- **Fight HUD centered:** in the leftover wide mode the life bars, timer, stun gauges, names, portraits and
  super art gauges stay in the left 384 pixels of the 496-pixel screen. The patch replaces 25 HUD routines
  with copies that draw 7 text columns (56 pixels) further right. Score, win marks, combo counters and the
  INSERT COIN text are left alone, because the game already places those by screen mode.
- **Messages centered:** the same for the pictures in the middle of the screen (K.O., YOU WIN, YOU LOSE,
  PERFECT, TIME OVER, DRAW GAME), the "here comes a new challenger" banner and the screen clear at the end of
  a match.
- **Stage ends (new in v1.4.0):** the game's own wide-mode scroll limits let the view go past the end of the
  artwork on five stages, which showed as a blank block at the screen edge when the view reached that end.
  Six limit values are corrected so the view stops where the artwork ends:

  | Stage | End | What showed before |
  |---|---|---|
  | Chun-Li's | left | 26 pixels with no artwork, the lower half black |
  | Russia, night | left | 40 black pixels, full height |
  | Castle roof | right | 9 black pixels on the upper part |
  | Castle roof | left | the tree cut off 7 pixels early |
  | Subway, day and night | right | 6 black pixels where the train ends |

  On the savanna stage (Elena's) the backdrop itself was 4 pixels short at the left end, which a scroll limit
  cannot hide: the backdrop scrolls a sixteenth as fast as the floor. Since v1.4.1 the routine that places it
  holds it still for the last stretch in WIDE.

  The game uses these values only in WIDE, so NORMAL is not affected. The unpatched game shows the same
  blocks when its leftover wide mode is forced on (checked on Chun-Li's stage). In WIDE the view's travel
  is shorter by 10 to 40 pixels at each corrected end; every one of these stages is still at least as wide
  in WIDE as in 4:3.

### JoJo's Venture and JoJo's Bizarre Adventure: Heritage for the Future

These games have no wide mode. There is no decompilation of them, so the patch was written against the
machine code, with the addresses found by tracing the games in MAME.

- **Display:** WIDE switches the board to its 496-pixel screen mode, the one 3rd Strike uses.
- **Sprites and backgrounds:** everything is moved through the game's own horizontal offset, the one its
  screen shake uses. Outside fights the 4:3 picture sits in the middle of the wider screen. In a fight the
  wider view follows the camera and stops at the stage edges, so the extra width shows stage and never what
  lies past its end.
- **HUD, menus and messages:** these are all on the text layer, which the hardware cannot shift right by the
  needed 56 pixels. In WIDE the game's text routines run from copies that draw into a buffer in RAM, and once
  a frame the buffer is copied to the screen 7 columns further right. A short dispatcher at each text routine
  picks the original or the copy by the screen mode.
- **The bridge stage (new in v1.4.1):** this stage draws its background only in a window of about 520 pixels
  around the 4:3 view, where every other stage is drawn end to end. At the stage's two ends the wider view ran
  out of that window and showed a black block 31 to 48 pixels wide. On this stage the view now stays inside
  the window, so at the ends it shows a little of what the game draws past the 4:3 edge, and the fighters stop
  40 to 48 pixels short of the screen edge.
- **Side strips outside fights (new in v1.6.1):** outside a fight the game's picture is 384 pixels wide, and
  what its background layers hold past that is not meant to be seen: leftover tiles, or a picture that ends
  short on one side. On every screen that is not a fight the module now covers the two 56-pixel strips with
  black, so the 4:3 picture sits in the middle between two even bars. It does that on the text layer, which is
  drawn over everything else: once a frame it fills the 7 columns at each side with one solid 8x8 character.
  The game has no such character in a color that is always black, so the module makes it: it looks for a black
  entry in the text colors (palette 11, pen 2, was black at every moment looked at; any other black entry
  otherwise), writes the solid character into one of 12 character slots that is empty at that moment, and
  gives the slot back, emptied, as soon as the bars go or the game draws into it or uses it. If there is no
  black color or no free slot, that frame has no bars.
  The screens whose background does fill the wide picture are left alone: MODE SELECT and the character
  select. HFTF has a flag byte for them (02033A58, the same address in both revisions); JoJo's Venture has
  none that tells its select screen from the introduction before a fight, so there the patch goes through one
  object routine of the select screen (060B232A in 981202, 060B252A in 990128) and counts the screen as up for
  as long as that routine runs.
- **Menu:** SCREEN MODE is added to the game settings list before EXIT. It is read at boot, so it takes
  effect after a reset.
- **Memory check:** when a SIMM fails the game halts on purpose; in WIDE the last results are now drawn before
  that halt.
- **Fights play as in 4:3:** the camera, the stage limits and the collisions are untouched. Only what is drawn
  moves.

#### JoJo on a Custom SH2 board

A security cart's CPU decrypts what it fetches as instructions and reads data as stored, so a `Custom SH2`
file holds every instruction halfword XORed with a mask that depends on its address, and data plain. For the
other games Darksoft's Custom SH2 file is the Standard SH2 program stored that way, and the patch only adds its
own bytes in the same form. For the two JoJo games Darksoft's Custom SH2 files hold other revisions, so the
tool writes those two banks anew: the Standard SH2 program, patched, with its instructions encrypted. That needs
to know, for each of the roughly 700,000 halfwords of code and data in each program, whether the CPU fetches it
as an instruction. `patches/bank3-jojos-venture-custom-map.json` and
`patches/bank4-jojos-bizarre-adventure-custom-map.json` hold that (run lengths only, no program bytes), made
by `tools/custom_map.py` from three sources:

- **Code flow** (`tools/sh2map.py`): every reference in the plain program is followed (the vector table,
  calls, pointers to code, switch tables), and the stretches nothing refers to are taken as code when they
  decode cleanly. Run on the banks where Darksoft's Custom SH2 file is the same program, it finds 562,883 of
  the 562,887 instruction halfwords of 3rd Strike, 319,636 of 319,689 of New Generation and 481,655 of 481,670
  of Warzard, and marks 301, 183 and 279 more that Darksoft stores plain (code nothing refers to). On 2nd
  Impact, whose official image holds Capcom's own split, it finds exactly the instructions the cart finds
  (see [cps3table](#cps3table-instruction-tables-from-a-dump)).
- **Darksoft's own Custom SH2 file of the other revision**, wherever the two revisions hold the same code at
  shifted addresses: it has 97% (Venture) and 99.6% (HFTF) of the map's instructions as instructions and none
  of its literal pools and switch tables as instructions. Where the code flow marks an unreferenced stretch
  that Darksoft stores plain, the map follows Darksoft, halfword by halfword; a few routines nothing refers
  to are therefore stored part encrypted, part plain. The two disagree outright in one place: 1,875 halfwords
  at the end of Venture's code (061755F0-06176628, the C runtime library). The code flow reaches them and
  Darksoft's file stores them plain, although its own encrypted code holds pointers into them. The map has
  them as instructions. The only other difference is the byte table in front of the library's shift routine:
  Darksoft's files encrypt its last bytes, the map has them plain, as Capcom's own 2nd Impact image does.
- **MAME**, as a check of the result: the patched Standard SH2 game was run with every instruction fetch and
  every data read of the program recorded, and again with the data reads returning what the new Custom SH2
  file holds (which is how the game would see it on a security cart). A second check needs no such script:
  MAME's dead-cart machine with Darksoft's Custom SH2 UltraBIOS, the two banks loaded as they are flashed.
  See the numbers under [Status and known issues](#status-and-known-issues).

`tools/check_custom.py` verifies each written bank: it must be the patched Standard SH2 program with exactly
the map's halfwords encrypted, and each SIMM's byte sum must equal the Standard SH2 file's.

### The newer JoJo revisions

The patches for JoJo's Venture 990128 and JoJo HFTF 990927 are the same module and the same hooks as for 981202
and 990913, built for the newer programs. A later revision is the same program with its code and data moved:
in HFTF by a shift that grows to +0x158 through the image, in JoJo's Venture by more and less at different
places, and there the RAM variables moved too (the camera by +0x18, the settings by +0x2BA4).
`tools/revmap.py` finds every address the patch build uses in the newer program and says what each one rests
on: the instructions at the address found once in the new program (PC-relative displacements masked), the
pointers that refer to it paired between the two programs (the camera position alone has 557 such pairs), or
the unchanged stretch it lies in. The build (`tools/build_jojoba.py jojo128` / `jojoba927`) then asserts, as for
the old revisions, what every literal, table slot and hooked instruction holds before it changes it, and that
the room the module takes is empty.

Tested in MAME on its dead-cart machine with Darksoft's Custom SH2 UltraBIOS, both games, as Custom SH2 images
with Darksoft's changes (the form they have in a bank of his pack):

- With SCREEN MODE on NORMAL the patched game is picture for picture the unpatched revision: 40 of 40 pictures
  per game over a 1P and a 2P script of 40,000 frames each.
- The unpatched games never read the ROM stretch the patch puts its code in, and never touch the RAM it uses,
  in those runs and in the test menu; only the BIOS memory test at boot goes over that RAM.
- SCREEN MODE sets to WIDE in the test menu and is saved; from that EEPROM the same two scripts run 495 pixels
  wide, and so do the ten test-menu scripts.
- In every run each data read was checked against the instruction table (over 10 billion per game), and no
  halfword was executed that the table does not call an instruction. The SIMM check of the test menu reads
  the whole program, as it must, and both games read eight halfwords of their own code at task start, as the
  old revisions do.

The same two games on MAME's ordinary machines, where the real key decrypts everything (sets `jojon` and
`jojobanr1`), as the sets `cps3table.py to-mame` writes: the official program with the patch, no Darksoft
changes, the region read from the BIOS. The BIOS was each game's own Japan CD BIOS (for JoJo's Venture the one
of a real cart; its dump is MAME's `jojo_japan` chip to the byte and decrypts with the JoJo key), in a
test-only copy made NO CD. A CD BIOS stops at "CD-ROM is not set"; the CD and the NO CD BIOS chips of 3rd
Strike and of 2nd Impact differ, the region byte apart, in bit 0 of the byte at 0001FECC, and with that one
bit set the JoJo BIOS starts the game.

- SCREEN MODE on NORMAL: the widescreen set is picture for picture the official program, 84 of 84 pictures per
  game over a scripted 1P and 2P game.
- SCREEN MODE sets to WIDE in the Japanese service menu and is saved; the same games and the ten test-menu
  scripts then run 495 pixels wide.

**JoJo HFTF 991015 (new in v1.6.2),** the last revision of the game, was done the same way, mapped from 990927
(`tools/build_jojoba.py jojoba1015`). The code the patch touches sits 0x4C lower than in 990927 from the text
routines on; the camera task and the RAM variables are where they were (the camera position has 654 pointer
pairs between the two programs). Darksoft made no version of this revision, so his changes for his BIOS are
made in it by the rules read off his 990927 file: the one literal that reads the region from the BIOS
(061B7B90) points at his RAM byte, the cart ID becomes CAP-33S-1, and the title string gets his asterisk
(061C9D12).

- Dead-cart machine with Darksoft's Custom SH2 UltraBIOS, as a Custom SH2 image with those changes: with SCREEN
  MODE on NORMAL, 40 of 40 pictures identical to the unpatched revision over the 1P and the 2P script of 40,000
  frames; the unpatched game never touches the ROM stretch and the RAM the patch uses (only the BIOS memory
  test goes over that RAM); WIDE sets in the test menu and is saved, and the two scripts and the ten test-menu
  scripts run 495 pixels wide. Over 11 billion data reads were checked against the instruction table over the
  18 runs, and no halfword was executed that the table does not call an instruction.
- MAME's ordinary machine (set `jojoba`: Europe, NO CD), with that set's own NO CD BIOS chip, so no test copy
  of a BIOS was needed here: with SCREEN MODE on NORMAL the widescreen set is picture for picture the official
  program, 84 of 84 over a scripted 1P and 2P game. WIDE sets in the service menu and is saved; the two games,
  the attract loop and the ten test-menu scripts run 495 pixels wide, with the black side strips on the same
  screens as in the other revisions.

Not tested: a real board.

### Corrections to the Darksoft files

New in v1.6.0. These are not part of the widescreen patch; they put right halfwords that Darksoft's files store
in the wrong form. They were found with `tools/cps3table.py` after the official 2nd Impact image showed how far
the code-flow analysis can be trusted (see [cps3table](#cps3table-instruction-tables-from-a-dump)). None of
them changed a single frame in the test runs, and none has run on a board.

- **2nd Impact, `Standard SH2` file (bank 2).** Darksoft's Custom SH2 file of 2nd Impact is the official image
  (14 bytes of his own apart). His Standard SH2 file is that image decoded with his table, and the table misses
  348 instruction halfwords: there the file still holds the encrypted value, and a standard SH-2 would execute
  garbage if it got there. Examples: the `jmp @r3` and its delay slot at 0602FBB0, the second branch of a tail
  call in a stage handler; the delay slot of a loop at 060ED76C, in a string routine only the crash monitor's
  disassembler calls. 34 test runs of the official game (attract mode, 1P and 2P fights across the roster)
  never executed any of them, so this is unlikely to be something you have seen. The tool decodes the 348
  instructions and 1,787 halfwords of padding; the file is then the official image decoded, nothing else
  (`tools/standard_fix.py check` proves that from the pack's own Custom file). The list
  (`patches/bank2-sfiii-2nd-impact-standard-fix.json`) holds addresses only. A pack whose bank 2 is another
  program is left as it is.
- **New Generation, `Custom SH2` file (bank 0).** 38 instruction halfwords that the program's own code flow
  reaches are stored plain: the delay slot of a return at 060899F6, a routine's first instructions at
  06090E5E, two "return 0" stubs at 060B65B4, a branch at 063C0076 and cases of a switch at 063CE284, 063CE4C8
  and 063CE554. A security cart would execute garbage there. They are now stored encrypted.
- **Warzard, 3rd Strike and Makoto Fix, `Custom SH2` files (banks 1, 5, 6).** The last 8 bytes of the byte
  table in front of the C library's 64-bit shift routine (`00 0C 22 36 48 58 66 72`; Warzard 0612804C, 3rd
  Strike 0612D8EC, Makoto Fix 0612DA38) are stored encrypted. They are data the routine reads with `mov.b`, and
  the third of those four halfwords (`4858`) is not an SH-2 instruction at all. Capcom's own 2nd Impact image stores its
  version of the table plain to the last byte, and Darksoft's files store the older version of the same table
  (`.. 48 56 62 6C`), which these games carry too, plain. They are now stored plain. The JoJo banks, written
  from my own table, had them plain already.

What was left alone: instructions in stretches nothing refers to that Darksoft's Custom SH2 files store plain
(145 halfwords in New Generation, a few hundred in the others). Nothing reaches them, so they do not run.

`tools/custom_gaps.py` makes the Custom SH2 lists and `tools/standard_fix.py` the 2nd Impact one, both from the
pack alone; `tools/make_pack.sh --build` runs them.

### Warzard (Red Earth)

Warzard has no wide mode either and is patched the same way as the JoJo games, with these differences.

- **Where the code lives:** the patch's code is in program SIMM 2, which the 8 MB game does not use itself.
- **Sprites and backgrounds:** the horizontal offset is changed only while the game writes the scroll
  registers in the vertical blank, so the game's own logic never sees it.
- **Backdrops that do not scroll (new in v1.4.1):** some stages have a background layer that stays put while
  the floor scrolls. The patch used to slide it with everything else, and on the ice stage the sky ran out of
  picture: a black block up to 48 pixels wide in the top third of the screen at the stage's ends. Such layers
  now stay centered.
- **The view is held at the stage ends on every stage (new in v1.4.1):** two stages (the bonus stage with the
  statue and the stage with the stone faces) move their view through different code from the other eight, and
  the patch did not hold the wider view at their ends: it ran 56 pixels past each end. On the bonus stage the
  artwork also stops short of the stage's right end, and a 27-pixel slice of the left wall showed on the right
  edge of the screen. The view now stops at the ends on these two stages as well, and on the bonus stage where
  the artwork stops. It also stays put after a K.O.; before, the picture slid back to the middle once the
  fight was over.
- **Text on NORMAL:** the game's own text code runs untouched (since v1.3.0); only WIDE uses the copy.
- **Menu:** SCREEN MODE is on both the English and the Japanese settings page, and the width changes as soon
  as the setting is saved. The Japanese font has no character for "wide" here either, so the patch makes one.
- **Memory check:** each line appears as it is printed, in both modes.

## License

Copyright (C) 2026 David Janice

This program is free software: you can redistribute it and/or modify it under the terms of the GNU Affero
General Public License as published by the Free Software Foundation, version 3. It is distributed WITHOUT ANY
WARRANTY; see [LICENSE](LICENSE) for the full terms.

If you reuse or adapt this code, keep this copyright notice and credit this project, and release your version
under the same license with its source.

The license covers this project's own code and patches only. It grants no rights to Capcom's games, ROM data or
trademarks. The 3rd Strike family and New Generation code is built on gibletto's decompilations, which are
themselves AGPL-3.0.

## Credits

- [gibletto](https://github.com/gibletto)'s 3rd Strike and New Generation decompilations and rebuilt SHC
  toolchain, which the 3rd Strike family and New Generation patches are built from (AGPL-3.0). Parts of those
  were ported from [crowded-street/3s-decomp](https://github.com/crowded-street/3s-decomp).
- [Jotego](https://github.com/jotego/jtcores)'s CPS3 core, whose published MRAs define the MiSTer layout.
- MAME's CPS3 driver, for the decryption keys and ROM layout.
- Darksoft, for the multi-game kit and pack these patches target.

Street Fighter, JoJo's Venture, JoJo's Bizarre Adventure, Warzard and Red Earth are trademarks of Capcom (JoJo's
Bizarre Adventure under license from Hirohiko Araki / Shueisha). This project is not affiliated with Capcom,
Darksoft or Jotego and contains none of their ROM data.
