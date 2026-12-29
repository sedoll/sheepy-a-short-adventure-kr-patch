<p align="right">
  <a href="README.md">한국어</a> | <b>English</b>
</p>

# Sheepy: A Short Adventure — Unofficial Korean Patch

An unofficial Korean localization patch for the free Steam indie platformer **Sheepy: A Short Adventure**.  
To preserve the game's pixel-art aesthetic, all 15 in-game SpriteFont bitmap atlases were rebuilt using the **DungGeunMo+ (둥근모꼴+, Public Domain)** pixel font while preserving the original glow/shadow styles and line spacing.

![Title Screen](screenshots/01_title.jpg)

---

## Features

- **100% Korean Translation (188 strings total)**
  - Main menu, pause menu, options, warnings, and control prompts
  - Chapter titles, boss names, and boss subtitles
  - All 21 in-game notes across Zones 1–5
  - All audio log / voiceover subtitles (Detective, Janitor, Elevators, Archaeologist, Engineer, Scientist, Security, Gods)
  - Ending credits
- **DungGeunMo Pixel Font & Original Visual Styling**
  - Preserves each SpriteFont's original visual style: white glow (UI & notes), cyan glow (chapters, bosses, credits), and black drop-shadow (subtitles).
  - Keeps original gamepad/keyboard button icons (`Ⓨ`, `ⓧ`, `Ⓔ`, `♡`) intact.
- **Korean Flag in Language Selection**
  - Replaces the first language slot (English, Column 1) with **Korean (한국어)** and a custom 48×32 pixel-art South Korean flag.
- **Zero-Dependency One-Click Windows Installer**
  - Runs using built-in Windows PowerShell (no Python or external runtime required) and automatically backs up the original `package.nw` as `package.nw.bak`.
  - Contains **no copyrighted game assets**—only translation data, Public Domain font atlases, and the patcher script applied locally to the user's own `package.nw`.

---

## In-Game Screenshots

| Title Screen | Boss Intro |
| :---: | :---: |
| ![Title Screen](screenshots/01_title.jpg) | ![Boss Intro](screenshots/02_boss.jpg) |

| Audio Log Subtitles | In-Game Notes |
| :---: | :---: |
| ![Audio Log Subtitles](screenshots/03_subtitles.jpg) | ![In-Game Notes](screenshots/04_notes.jpg) |

---

## Installation (Windows / Steam)

1. Download the latest ZIP from **[Releases](https://github.com/sedoll/sheepy-a-short-adventure-kr-patch/releases)** (or **[Code] → [Download ZIP]**) and extract it.
2. Double-click **`install_patch.bat`** in the extracted folder.
   - Automatically detects common Steam install directories (e.g., `C:\Program Files (x86)\Steam\steamapps\common\Sheepy A Short Adventure`).
   - If not detected automatically, enter your game folder path when prompted or place the extracted files inside the game folder and run again.
3. Launch the game and select the **South Korean flag (한국어)** on the language selection screen.

---

## Uninstall / Restore Original

- Double-click **`uninstall_patch.bat`** to immediately restore the automatic backup (`package.nw.bak`).
- Alternatively, right-click the game in Steam → **Properties → Installed Files → Verify integrity of game files**.

---

## Technical Notes

- **Engine**: Construct 3 / NW.js (`package.nw`)
- **Patch Structure**:
  - Updates Column 1 of `languages.json` with Korean strings (all 188 entries across `Z = 0..4`).
  - Generates 6 SpriteFont bitmap atlases (`kr_font_*.png`) from `DungGeunMo.ttf` and a 48×32 flag sprite (`kr_flag.png`).
  - Adjusts `lineHeight` and `charSpacing` across all 15 SpriteFont objects to match Construct 3's SpriteFont line-height formula (`charHeight × scale + lineHeight`).
- Source scripts for building/customizing the patch are available in `scripts/translations_kr.py` and `scripts/build_patch.py`.

---

## License & Credits

- **Game Copyright**: All rights to *Sheepy: A Short Adventure* belong to its original creators (MrSuicideSheep / Thomas).
- **Font**: [DungGeunMo+ (둥근모꼴+)](https://cactus.tistory.com/193) ([Noonnu](https://noonnu.cc/font_page/250)) — Public Domain (Original DungGeunMo by Kim Jung-tae, Fixedsys Excelsior by Darien Gavin Valentine, packaged by cactus)
- **Patch Scripts & Translation Data**: MIT License ([LICENSE](LICENSE))
