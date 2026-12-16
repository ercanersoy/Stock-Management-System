# Stock Management System

A text-mode stock (inventory) management program for **the IBM PC (Intel
8088) and later compatible machines**, written entirely in 8088 assembly language for the
[flat assembler (FASM)](https://flatassembler.net). It runs on **MDA,
CGA, Hercules, EGA, PGC, MCGA and VGA** display adapters, always with the
same green on black look.

## Features

- Needs an IBM PC or compatible with an 8088 or later processor, DOS 2.0 or
  later and about 128 KB of RAM. It uses only 8086/8088 instructions, so it
  runs on the original IBM PC as well as on the PC/XT, PC/AT and later
  machines.
- Writes directly to the text buffer (see [Display adapters](#display-adapters)).
- Up to 1000 items, kept sorted by item code.
- Sections are selected with the function keys F1-F10 only - there is no
  arrow key menu. F11 and F12 are not used; F7 and F8 open sub-menus whose
  options are chosen with the number keys:

| Key | Section | Description |
|-----|---------|-------------|
| F1  | Search  | Filters items by code or name while you type (case insensitive). PgUp/PgDn pages through the results, Esc clears the search. |
| F2  | Add     | Adds a new item. |
| F3  | Update  | Loads an item by code and edits it. A quantity of `+n` or `-n` adds or removes stock (the result must stay within 0-65535), an empty quantity keeps the current one; changing the code re-sorts the item. |
| F4  | Delete  | Finds an item by code, shows it and deletes it (optionally after a Y/N confirmation). |
| F5  | Config  | Edits the settings stored in `STOCK.CFG`: company name, low stock level, confirm deletes, autosave. |
| F6  | Help    | Key summary, file overview and About information (version 1.1). |
| F7  | Report  | Sub-menu: **1** low stock items, **2** out of stock items, **3** stock value (number of items, total quantity, total value = quantity x unit price summed over all items, number of low and out of stock items). Lists page with PgUp/PgDn, Esc returns to the menu. |
| F8  | Tools   | Sub-menu: **1** reload `DATA.DAT` from disk (with a Y/N question only if there are unsaved changes), **2** back up the database to `DATA.BAK`, **3** display adapter information (adapter, monitor, text mode, CGA snow suppression, video mode at start-up). |
| F9  | Save    | Writes `DATA.DAT` immediately. |
| F10 | Exit    | Quits (offers to save unsaved changes). |

The key bar at the bottom shows the keys in the usual DOS style
(`1Search 2Add ... 10Exit`, the number is the function key); the label of
the active section is shown in bright text instead of reverse video. The title bar shows the program name,
the company name (centred), `Modified` while there are unsaved changes and
the number of items.

In forms: **Enter/Tab** moves to the next field, **Shift+Tab** to the previous
one (Tab and Shift+Tab wrap around), **Backspace** erases the last
character. Pressing **Enter on the last field** saves the form. **Esc**
clears the form in Add, cancels the edit in Update, discards the changes in
Config and clears the item code field in Update and Delete.

Item codes are converted to upper case while typing, and the character `;`
cannot be typed in any field, since it separates the fields of `DATA.DAT`.
In the price field a comma may be typed instead of the decimal point. A new
item with an empty quantity gets 0, an empty price is stored as `0.00`.

Below the search list a status line shows the number of matches out of all
items, the page and the low stock level.

In the sub-menus of F7 and F8 the number keys choose an option and **Esc**
inside an option returns to the menu. F1-F8 switch to another section, F9
saves and F10 exits from anywhere, also from a sub-menu.

Y/N questions on the message line (delete, reload, save before exit) must be
answered with **Y**, **N** or **Esc**; F9 does not save while a question is
open. A section key (F1-F8) pressed at a question cancels it and opens that
section. At the "save before exit?" question **N** exits without saving,
while **Esc** or **F10** cancels the exit.

Items whose quantity is at or below the configured low stock level are shown
in bright text and marked `LOW` in the search list and the reports.

## Files

### `DATA.DAT` - database (plain text)

One item per line, fields separated by `;`:

```
# STOCK.COM database - one item per line:
# CODE;NAME;QUANTITY;UNIT;PRICE
```

| Field    | Rules |
|----------|-------|
| CODE     | Required, unique, up to 10 characters: `A-Z 0-9 - _ . /` (stored upper case). A longer code makes the line invalid. |
| NAME     | Required, up to 30 characters (longer names are shortened) |
| QUANTITY | Required, 0-65535 (leading zeros are allowed) |
| UNIT     | Up to 6 characters, e.g. `PCS`, `BOX`, `M` (longer units are shortened) |
| PRICE    | Up to 7 digits and 2 decimals, `.` or `,` as the decimal separator; empty means 0. Always stored with a point and 2 decimals, e.g. `12` as `12.00`, `3,5` as `3.50` |

Spaces around the fields are removed. Lines starting with `#` and empty lines
are ignored. A line longer than 127 characters (or one containing a NUL byte)
is invalid, since its last fields could not be read completely. Lines may
end with CR/LF or LF only (the program writes CR/LF), and a Ctrl+Z character
ends the file. Names and units may use the national characters of the DOS
code page (e.g. Turkish letters in CP857). If the file does not exist, the
program starts with an empty database.

Invalid and duplicate lines, and lines beyond the limit of 1000 items, are
skipped when loading and counted on the message line. They are not lost: the first save after such a load keeps the
old `DATA.DAT` as `DATA.BAK`, so the skipped lines can be corrected there and
copied back.

### `DATA.BAK` - backup

Written by F8, option 2 (a copy of the database in memory), or by the first
save after lines were skipped while loading (the old `DATA.DAT`, see above).
An older `DATA.BAK` is replaced.

### `STOCK.CFG` - configuration (plain text)

```
COMPANY=
LOWSTOCK=10
CONFIRM=YES
AUTOSAVE=YES
```

| Key      | Meaning |
|----------|---------|
| COMPANY  | Company name shown in the title bar (max 30 characters, empty by default) |
| LOWSTOCK | Items with a quantity at or below this level are flagged `LOW` |
| CONFIRM  | `YES`/`NO` - ask before deleting an item |
| AUTOSAVE | `YES`/`NO` - write `DATA.DAT` after every change; with `NO` use F9 or save when exiting |

Lines starting with `;` or `#` are comments. Key names are not case
sensitive and spaces around keys and values are removed. `LOWSTOCK` accepts
0-65535. For `CONFIRM` and `AUTOSAVE` only the first character counts: `Y`
or `1` means yes, `N` or `0` means no. Unknown keys and invalid values are
ignored, so the defaults stay in effect.

The file is created with default values if it is missing; a file that
exists but cannot be read is left unchanged and the defaults are used.
Saving in F5 writes the whole file again with an explanatory comment
header, so comments of your own are not kept. Switching `AUTOSAVE` on in F5
while there are unsaved changes writes `DATA.DAT` at once.

### Safe saving

`DATA.DAT`, `DATA.BAK` and `STOCK.CFG` are first written to `STOCK.$$$`, which
replaces the real file only after it has been written completely. A full disk
or a write error therefore never destroys the previous version. Ctrl+C and
Ctrl+Break are ignored while the program runs, and on DOS 3.1 and later disk
errors (also those DOS reports when it closes a file) are reported on the
message line instead of the "Abort, Retry, Fail?" prompt. If `DATA.DAT` exists but cannot be read, the
program stops without changing anything instead of starting with a
partial database.

## Display adapters

The adapter is detected at start-up (VGA/MCGA and EGA BIOS calls, the
current video mode, the Hercules vertical sync bit and the PGC communication
buffer). With two adapters installed the one in use is taken. F8, option 3 shows the result.

| Adapter | Text mode | Look |
|---------|-----------|------|
| MDA, Hercules | 7 (`B000:0000`) | monochrome attributes: normal, bright, underline, reverse |
| EGA / VGA with a monochrome monitor | 7 (`B000:0000`) | as above |
| CGA, PGC (CGA emulation), EGA, MCGA, VGA with a colour monitor | 3 (`B800:0000`) | green on black: green, light green, black on green; input fields are padded with `_` since colour adapters cannot underline |

A colour EGA/VGA always gets mode 3, even if mode 7 was active when the
program was started, so the screen stays green on black.

On a CGA every write to the screen waits for the horizontal retrace, so the
original IBM CGA shows no "snow". The video mode that was active at start-up
is restored on exit (an EGA/VGA that was in 43 or 50 line mode returns
with 25 lines).

## Building

Building needs FASM and Python 3 (for the documentation) on Linux or any
system with `make`:

```
make
```

This produces in the `bin` directory (which is not stored in the
repository):

| File | Contents |
|------|----------|
| `STOCK.COM`   | The program |
| `READMEUS.TXT` | The documentation in American English (CP437) |
| `READMEUK.TXT` | The documentation in British English (CP437) |
| `READMETR.TXT` | The documentation in Turkish (CP857) |

The text files are made from the `README_*.md` files by
`tools/md2txt.py` (wrapped at 78 columns, CR/LF line endings), so they can
be read on DOS with `TYPE` or `MORE`. `make clean` removes the `bin` directory.

On DOS the program alone can be built with FASM directly:

```
MD BIN
FASM SRC\STOCK.ASM BIN\STOCK.COM
```

## Running

Copy `STOCK.COM` to a directory and run `STOCK` from there. The data files
are read from and written to the current directory: `STOCK.CFG` is created
at start-up if it is missing, `DATA.DAT` with the first save. Saving needs
room for one extra copy of the file being written (`STOCK.$$$`).

The program needs DOS 2.0 or later and about 128 KB of free memory (64 KB
for the program, 64000 bytes for the items); otherwise it prints a message
and quits. It ends with the message "Stock Management System - goodbye.".

In DOSBox the adapter is chosen with `machine=` (`hercules`, `cga`, `ega`,
`vgaonly`); DOSBox-X also offers `mda` and `mcga`.

## Source layout

| File | Contents |
|------|----------|
| `src/STOCK.ASM`    | Entry point, main loop |
| `src/CONST.INC`    | Constants, record layout, macros |
| `src/VIDEO.INC`    | Adapter detection, video mode, direct text output (CGA snow safe), cursor, speaker beep |
| `src/STRING.INC`   | String and number routines (incl. 64 bit totals), string builder |
| `src/FILEIO.INC`   | Buffered DOS file I/O |
| `src/DB.INC`       | In-memory database, `DATA.DAT` load/save |
| `src/CONFIG.INC`   | `STOCK.CFG` load/save |
| `src/UI.INC`       | Screen frame, message line, keyboard, sub-menus, form engine |
| `src/SECTIONS.INC` | The Search, Add, Update, Delete, Config, Help, Reports and Tools sections |
| `src/DATA.INC`     | Strings, forms and variables |
| `tools/md2txt.py`  | Markdown to plain text converter used for the `READMEUS.TXT`, `READMEUK.TXT` and `READMETR.TXT` files |

## Licence

MIT licence - see [LICENSE](LICENSE).

Copyright (c) 2026 Ercan Ersoy. Written with the Claude Opus 5.5 model.
