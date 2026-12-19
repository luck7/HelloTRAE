# Development

## Tech Stack

- Python 3.10+
- Pygame Zero (no other third-party dependencies unless explicitly required)

## Project Structure

```text
.
├── main.py                 # Pygame Zero entry point, contains the game logic
├── tests/
│   └── test_level.py       # Level data and canvas geometry validation
├── scripts/                # One-off resource processing scripts
│   ├── extract_sprites.py
│   ├── rename_sprites.py
│   └── build_screen_title.py
├── images/                 # Sprite and title images
├── sounds/                 # Sound effects
├── music/                  # Background music
├── fonts/                  # Font resources
├── docs/                   # Design, Development, and Roadmap documents
├── requirements.txt
├── pyproject.toml
└── run.bat
```

## Main Modules

- `main.py`: holds the game loop, input handling, entity management, and drawing.
- `tests/test_level.py`: basic validation of level definitions and canvas geometry.

## Asset Pipeline

- Sprites are exported from `images/sprite_sheet.png` into individual PNGs (see `scripts/extract_sprites.py`).
- The start-screen image is rebuilt with `scripts/build_screen_title.py`, which pulls the cursor element from the sprite sheet and composes logo/menu/copyright from the original `images/BattleCity.png` reference.

## Scripts

- `extract_sprites.py`: slice the sprite sheet into individual sprite files.
- `rename_sprites.py`: rename generated sprite files to a consistent naming scheme.
- `build_screen_title.py`: rebuild `images/screen_title.png` (256x240) from the sprite sheet and the reference image.

## Testing

- Run the tests with `python -m pytest` or the configured test runner.

## Common Tasks

- Syntax check: `python -m py_compile main.py`.
- Rebuild the start-screen image: `python scripts/build_screen_title.py`.
- Start the game: `pgzrun main.py`.

## Future Work

- Add more levels and level editor support.
- Add sound/music controls.
- Improve input handling and pause menu.
