# Design

## Overview

The project is a 2D, top-down, action-strategy game inspired by the classic FC game *Battle City*. Players control a tank, destroy enemy units, and clear the level. The game is built with Python and Pygame Zero, using the repository's sprite sheet and image assets.

## Gameplay

- **Controls**: arrow keys / WASD for tank movement; space (or configured fire button) to shoot.
- **Tanks**: player tank (1-player mode initially), enemy tanks (AI-controlled) move and shoot automatically.
- **Tiles**: brick walls (destroyable), steel walls (indestructible, must be bypassed), grass, water, and base tiles.
- **Bullets**: player and enemy bullets destroy brick walls and tanks; steel walls cannot be destroyed.
- **Bases**: player base is destroyed when hit or when player lives reach zero; game over then.
- **Victory**: when all enemy tanks on the level are destroyed, the level is cleared.
- **Menu**: the start screen uses the original FC layout (score line, `BATTLE CITY` logo, `1 PLAYER` / `2 PLAYERS`, blinking tank cursor, copyright).

## Art & Assets

- All sprites come from `images/sprite_sheet.png`.
- `images/screen_title.png` is a 256x240 reconstruction of the original start screen, composed from sprite-sheet elements and the original `BattleCity.png` reference where glyph tiles are not present.
- Colors match the classic palette (e.g., yellow player tanks, red enemy tanks).

## Audio

- Sound effects and background music are stored in `sounds/` and `music/`.

## Extensibility

- Level data is defined in Python and can be extended with new tile sets, tank types, and enemy behaviors.
