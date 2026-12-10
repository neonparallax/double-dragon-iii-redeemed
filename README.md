# Double Dragon III: The Rosetta Stone — English Translation and Redeemed

**NES: a new English translation of the Japanese *Double Dragon III*, and Redeemed, a small fix for its difficulty.**

Two releases, each a complete patch for the original Japanese ROM:

- **English Translation**: the Japanese game, fully playable in English. Gameplay is untouched.
- **Redeemed**: the translation plus checkpoints, an extra continue and a continue counter. Combat, damage, enemies and bosses are untouched. Optional: **Redeemed + Pit Damage**.

![Opening](screenshots/opening.png) ![Hiruko](screenshots/hiruko.png) ![Dialogue](screenshots/dialogue.png)

![Ending](screenshots/ending.png) ![Continue counter](screenshots/continue.png)

## Downloads

Get the zips from the [latest release](../../releases/latest), or the patches directly:

| Patch | What it is |
|---|---|
| [`Double Dragon III - The Rosetta Stone (English Translation 1.0).bps`](patches/Double%20Dragon%20III%20-%20The%20Rosetta%20Stone%20(English%20Translation%201.0).bps) | The translation |
| [`Double Dragon III - The Rosetta Stone (Redeemed 1.0).bps`](patches/Double%20Dragon%20III%20-%20The%20Rosetta%20Stone%20(Redeemed%201.0).bps) | Translation + Redeemed |
| [`Double Dragon III - The Rosetta Stone (Redeemed 1.0 + Pit Damage 1.0).bps`](patches/Double%20Dragon%20III%20-%20The%20Rosetta%20Stone%20(Redeemed%201.0%20%2B%20Pit%20Damage%201.0).bps) | Translation + Redeemed + Pit Damage |

Pick **one** patch and apply it to the original Japanese ROM; they don't stack. Use any BPS patcher (Floating IPS, beat, RomPatcher.js). BPS checks the ROM first and refuses the wrong one. **No ROMs are provided.**

### Base ROM

`Double Dragon III - The Rosetta Stone (Japan).nes` (No-Intro), **without** a header

| | CRC32 | SHA-1 |
|---|---|---|
| Base, without header (No-Intro) | `6AE69227` | `c989ddc71baad83b6b724479a98247f6a20a1ebe` |
| English Translation 1.0 | `F02F2456` | `e9f779579b82e2a39c4251ba1adf3b7db14b9c4d` |
| Redeemed 1.0 | `6D1C52DD` | `38e760e8515ca42880d042de0bb75a5eeefb609d` |
| Redeemed 1.0 + Pit Damage 1.0 | `CF8BF661` | `03de30dfc664313437b4e24aa7085652472680bd` |

If your copy has a 16-byte iNES header (CRC32 `40759AB5` with it), remove the header first. The patched game comes out with its own header, ready to play.

## English Translation

A new translation from the Japanese, written to read naturally in English while keeping what the original says.

- **Everything with text is translated:** all 28 dialogue boxes, the opening story, Hiruko's prophecy and the epilogues.
- **Mixed-case font:** lowercase letters drawn to match the game's own capitals.
- **Speaker names** on every dialogue box ("Chin: …").
- **Reading time:** the original shows every dialogue box for the same 2 seconds. Boxes now stay up in proportion to their length (2 to about 4 seconds), and **A or B skips** to the next one.
- **Two players:** the opening says "they" when two play, and the epilogues fit how the game went (see below).

### A correction to the original

The original epilogues always describe Billy and Jimmy together, even after one brother has died in a two-player game. In a 2-player game where a brother fell, the survivor's epilogue now honors him instead. Jimmy's epilogue also now follows Billy's, instead of coming after Chin's and Ranzou's. Nothing else in the ending changes.

The menus, mission titles and weapon names were already in English in the Japanese version and are unchanged. Difficulty and gameplay are exactly the Japanese original's.

## Redeemed

*A small fix, not an overhaul.* Double Dragon III is the hardest of the NES trilogy for reasons that have nothing to do with the fighting: you get no continues until Mission 4, then exactly one for the rest of the game, and that one sends you back to the very start of the mission. Double Dragon I and II let you recover from a mistake; III doesn't. Redeemed makes a loss cost what it costs in the rest of the series and changes nothing else.

- **Checkpoints.** Each mission has one, at the building entrance (Mission 5: the pyramid). Use a continue after reaching it and you restart there instead of at the mission start.
- **Continues.** 1 continue from the start of the game, usable in any mission (the original has none until Mission 4). Reaching Mission 4 still gives the original's continue on top, for at most 2.
- Every continue brings back all the fighters you've recruited, at full health with full weapons, as the original's continue does.
- **Continue counter:** the continue screen shows how many you have ("CONTINUE 2", "CONTINUE 1"). With none left, it's game over, as in the original.

Enemies, damage, bosses, pits and levels are untouched. Redeemed includes the English Translation.

### Pit Damage (optional)

Falling into a pit or onto spikes costs 12 health and the same fighter drops back in, instead of losing that fighter. A fall with 12 health or less still kills. Enemies that fall still die. The series never did this, so it's a separate choice: **Redeemed + Pit Damage** is the same game with this one change.

## Technical notes

- The PRG ROM is expanded from 128K to 256K (banks 16–31) to make room for the English text and story screens. The mapper is still MMC3 with 128K CHR, a standard board size, so the result runs on any emulator, flash cart or FPGA system that runs the original, and fits a real cartridge.
- The font page in CHR keeps the original glyphs; lowercase and the raised capitals, digits and punctuation use the kana tiles the translation no longer needs.
- Dialogue text lives in its own bank, with a 28 × 4 line pointer table; story screens are re-encoded into banks 18–19.

## Testing

- Every dialogue box, both openings (1P and 2P) and all four ending cases (1P, 2P, 2P with either brother fallen) checked in an emulator.
- Redeemed, checked in an emulator during development: checkpoints in every mission, story progress after a checkpoint restart, the continue count, and Pit Damage (the same fighter returns 12 lower per fall).
- Real hardware: full play-through on an Analogue NT Mini Noir.

The `tools/` folder has the Python scripts that build all three patches from a ROM you supply (`python3 release.py 1.0 --rom "Double Dragon III - The Rosetta Stone (Japan).nes"`). It reproduces the release byte for byte. No ROM is included.

## Credits

- **NeonStreetlight**: English script, design, hardware testing
- Made with the help of **Claude** (Anthropic): literal translation drafts, ROM hacking, test tools

*Double Dragon III: The Rosetta Stone* is © Technos Japan / Arc System Works. This project distributes patches only.
