# Othello LED Board on the TM4C123 (Reversi-ously Smart)

A physical 8x8 Othello board that plays against you. Every square has an infrared sensor that sees when a piece is placed and an RGB LED that lights the piece in its player's color. The board enforces the rules, flips captured discs by changing their LED color, and runs a Minimax AI on the TM4C123 LaunchPad with no PC attached.

Senior capstone project, CECS 490A/B, California State University, Long Beach (Fall 2026).

---

## Authors

**Paris Talebi**  
College of Engineering  
California State University, Long Beach  
Long Beach, USA  
paris.talebi01@student.csulb.edu  

**Alfredo Regla**  
College of Engineering  
California State University, Long Beach  
Long Beach, USA  
Alfredo.Regla@student.csulb.edu  

**Gerald Calero**  
College of Engineering  
California State University, Long Beach  
Long Beach, USA  
Gerald.Calero01@student.csulb.edu  

**Hector (TODO: last name)**  
College of Engineering  
California State University, Long Beach  
Long Beach, USA  
TODO: email  

### Contributions

- Paris Talebi: game logic and AI (Python prototype, then the C version on the board), game flow and LED feedback, hardware integration, soldering and testing of the sensor matrix
- Alfredo Regla: sensor matrix hardware and scanning, ADC detection with per-cell calibration, WS2812B LED driver, PCB
- Hector: enclosure and internal support design in Onshape
- Gerald Calero: 3D printing

---

## Overview

You place frosted acrylic discs on a wood-covered board. Under each square, a TCRT5000 reflective sensor detects whether a disc is there and a WS2812B LED shines up through it. The sensors can't tell what color a disc is, so the firmware remembers who owns each square and colors the LED to match. When a move captures discs, the board doesn't ask you to flip anything. The captured discs change color one at a time.

You can play against the AI or against another person. In AI mode the board shows where the AI wants to play, and you put a disc there for it.

---

## Features

- Full Othello rules: legal moves, flips, passes and game end
- Two modes: one player against the AI, or two players
- Color picking on the board: each player chooses a color from a 3x3 grid of LED colors, and the AI takes the complementary color
- Legal moves glow dimly, so beginners can see where they're allowed to play
- A piece only counts after its square blinks 3 times, which keeps a hand passing over the board from being read as a move
- A piece on a square where it doesn't belong blinks red, and a disc that goes missing blinks until it is put back
- AI with 5 difficulty levels and a time limit for every move (see below)
- Per-square sensor calibration at power-up, with each square's own detection threshold
- Serial log of every move, the AI's search depth and its thinking time (115200 baud)

---

## Demo

### Full game against the AI
Video coming soon.
<!-- TODO: replace with [![Watch demo](https://img.youtube.com/vi/VIDEO_ID/0.jpg)](https://youtu.be/VIDEO_ID) -->

### Two-player game and color picking
Video coming soon.
<!-- TODO: replace with [![Watch demo](https://img.youtube.com/vi/VIDEO_ID/0.jpg)](https://youtu.be/VIDEO_ID) -->

### Photos

Sensor and LED board during assembly:

<img src="media/photos/pcb_full_assembly.webp" alt="Sensor and LED board during assembly" width="420">

<!-- TODO: add a photo of the finished board in its enclosure: media/photos/finished_board.jpg -->

---

## How it works

The main loop runs about 30 times a second:

1. Scan. Each row of IR emitters is switched on in turn through a MOSFET. Every column is read with the ADC once with all emitters off and again with the row on. The difference between the two readings is that square's signal, so steady room light cancels out. A full scan of the 64 squares takes about 32 ms.
2. Detect. At power-up, with the board empty, every square records its own empty signal. A square holds a piece when its signal rises above that by more than half of the rise it showed with a piece on it during testing (at least 150 mV). Two scans in a row have to agree.
3. Game step. The game compares the detected pieces with the board it remembers, applies the 3-blink rule, and moves to the next turn. On the AI's turn it runs the search.
4. Draw. Every square's color goes out to the 64-LED chain.

### The AI

Minimax with alpha-beta pruning. The board is scored as:

```
score = positional weights (AI discs - human discs)
      + 10 x (AI legal moves - human legal moves)
```

A finished game is scored by its real result (disc difference x 10000), so the AI never walks into a lost ending that looks good on paper. It also handles passes inside the search.

The search uses iterative deepening: it searches 1 move ahead, then 2, then 3, and keeps the move from the deepest search that finished before the time limit. Each side of the board is stored as one 64-bit number, so all legal moves come from a few shifts instead of checking 64 squares one by one.

The weight table came from AI-vs-AI matches where only the weights changed. A classic table (corners +100, X-squares -50) with mobility x10 won 89% of 300 games at depth 4 against the first table we used (corners +4, X-squares -4, edges +2), and 88% of 120 games at depth 6.

Difficulty is set with `GAME_AI_LEVEL` in `firmware/othello_game.h`:

| Level | Name | Searches up to | Time limit | Typical time on the board |
|---|---|---|---|---|
| 1 | Beginner | 1 move | 0.3 s | under 0.01 s |
| 2 | Easy | 2 moves | 0.5 s | under 0.01 s |
| 3 | Medium | 4 moves | 1.0 s | about 0.1 s |
| 4 | Hard | 6 moves | 2.0 s | 0.5 to 1.8 s |
| 5 | Expert | 12 moves | 3.0 s | 3 s (usually 6 moves, deeper near the end) |

The typical times were measured by running the compiled firmware in a Cortex-M4 emulator at 80 MHz. Real board times can differ by about 30%, but no level goes over its time limit.

---

## Hardware

| Part | Description | Qty |
|---|---|---|
| EK-TM4C123GXL LaunchPad | ARM Cortex-M4F, 80 MHz | 1 |
| TCRT5000 | Reflective IR sensor, one per square | 64 |
| WS2812B | Addressable RGB LED, one per square | 64 |
| IRLZ44N | Logic-level N-channel MOSFET, one per sensor row | 8 |
| LM2596 buck converter | 12 V adapter down to 4.0 V | 1 |
| Custom PCB | 8x8 sensor and LED board (JLCPCB) | 1 |
| Frosted acrylic discs | Laser-cut game pieces | 64 + spares |
| Wood top plate | 6.35 mm (1/4 in), laser-cut and engraved | 1 |
| 3D-printed support | Holds the board inside the wooden enclosure | 1 |

- Each IR emitter has a 330 ohm resistor, and each column has a 10k pull-up to 3.3 V. The columns are read as analog inputs, so they must never go above 3.3 V.
- The LED data comes straight from PA2 at 3.3 V. The LEDs run at 4.0 V because a WS2812B needs its data line to reach about 70% of its supply, and 3.3 V is too low for a 5 V supply.
- The schematic below includes an SN74AHCT125N buffer and an AMS1117-3.3 regulator. The current build drives the LED data directly from PA2 and powers the LEDs at 4.0 V instead.

Schematics: [full board](hardware/schematics/full_board_schematic.webp), [LaunchPad pins](hardware/schematics/tm4c123gxl_pins.webp), [regulator and buffer](hardware/schematics/voltage_regulator_buffer.webp)

### Pin assignments

| Signal | TM4C123 pins |
|---|---|
| Rows r1 to r8 (MOSFET gates) | PB0, PB1, PB2, PB3, PB4, PB5, PE2, PE3 |
| Columns c1 to c8 (ADC inputs) | PD0, PD1, PD2, PD3, PE0, PE4, PE5, PE1 |
| Column ADC channels c1 to c8 | AIN7, AIN6, AIN5, AIN4, AIN3, AIN9, AIN8, AIN2 |
| LED data | PA2 |
| SW1 (restart, dead-square confirm) | PF4 |
| Serial log | PA0, PA1 (UART0, 115200 8N1) |
| Not used | PB6, PB7 (tied to PD0 and PD1 on the LaunchPad through R9 and R10) |

The LEDs snake down the columns: column 1 runs down (LEDs 0 to 7), column 2 runs back up (8 to 15), and so on. The table is `SensorToLED` in `firmware/main.c`.

---

## Playing a game

1. Take every piece off the board and press RESET. The LEDs turn blue for about a second while the sensors calibrate. Keep your hands away.
2. A short color sweep runs. If any pieces are still on the board, they blink white until you lift them.
3. Choose a mode: a small "1" and "2" appear with a green square under each. Put a piece under 1 to play the AI or under 2 for two players.
4. A big "1" shows that player 1 picks a color next. Put a piece on a color in the 3x3 grid. In two-player mode, player 2 picks next.
5. Put a piece on each of the 4 glowing center squares.
6. Play. Your legal moves glow dimly. On the AI's turn its square blinks fast, and you put a piece there for it.
7. A player with no legal move passes, and the border blinks in that player's color. At the end, the winner's discs blink and then the winner's number shows. Lift all pieces to start a new game.

Holding SW1 for 1 second restarts from the mode screen.

---

## Project structure

```
othello-led-board-tm4c123/
├── firmware/                # Keil uVision project for the TM4C123
│   ├── othello.uvprojx      # open this in Keil
│   ├── main.c               # startup, calibration, scan loop, LED output, serial log
│   ├── othello_game.c/.h    # game flow, 3-blink rule, LED colors, settings
│   ├── othello_ai.c/.h      # Minimax AI, weights, difficulty levels
│   ├── othello_rules.c/.h   # Othello rules on 64-bit bitboards
│   ├── GPIO.c/.h            # sensor matrix: rows, ADC columns, calibration
│   ├── WS2812.c/.h          # WS2812B LED driver on PA2
│   ├── PLL.c/.h             # 80 MHz clock, cycle counter, Delay_us
│   ├── startup.s            # startup code (4 KB stack)
│   └── tm4c123gh6pm.h       # register definitions
├── python-prototype/        # first version of the game and AI (Python, Tkinter)
├── tests/                   # PC tests for the rules, AI and game flow (gcc)
├── hardware/schematics/     # KiCad schematic exports
├── docs/project_report.md   # senior design report
├── media/                   # photos and demo videos
└── README.md
```

---

## Building and flashing

1. Open `firmware/othello.uvprojx` in Keil uVision 5 (ARM Compiler 6, device TM4C123GH6PM).
2. Under Options for Target > Debug, select Stellaris ICDI. Debugger settings are not stored in the repo.
3. Connect the LaunchPad's debug USB port and the board supply.
4. Build with F7, flash with F8, then press reset with the board empty.

Keep the C optimization level at -O2. The LED driver times each bit in software, and at -O0 the LEDs show white or wrong colors.

---

## Tests

The rules, the AI and the game flow can be tested on a PC with gcc:

```
cd tests
./run_tests.sh
```

- Rules against the Python prototype's `game.py`: 18,727 positions from 300 random games, no differences in legal moves or flips
- AI against the prototype's `ai.py`: the same depth-4 score on 198 of 198 positions (positions where `ai.py`'s pass bug applies were left out)
- Alpha-beta against plain Minimax without pruning: the same result on 200 of 200 positions
- Full games through the game flow on a simulated board, in both modes and at levels 1 to 3: 367 checks, none failed
- Every difficulty level stays within its time limit

---

## Tuning

| Setting | File | Default | What it does |
|---|---|---|---|
| `GAME_AI_LEVEL` | `othello_game.h` | 3 | AI difficulty, 1 to 5 |
| `CONFIRM_BLINKS`, `BLINK_ON_MS`, `BLINK_OFF_MS` | `othello_game.h` | 3, 500, 500 | How long a piece has to stay before it counts |
| `DEAD_CELLS` | `othello_game.h` | r2c6 | Squares whose sensor doesn't detect. Press SW1 after placing a piece there |
| `LED_BRIGHTNESS` | `main.c` | 80 of 255 | Keeps a full board's current draw down |
| `LOG_SERIAL` / `REPORT` | `main.c` | 1 / 0 | Game log / raw sensor values on the serial port |
| `SETTLE_US` / `GAP_US` | `GPIO.h` | 2000 / 2000 | Emitter on / off time per row |
| `ON_PERCENT` / `OFF_PERCENT` | `GPIO.h` | 50 / 30 | Share of each square's measured rise needed to turn on / stay on |
| `MIN_RISE_MV` | `GPIO.h` | 150 | Smallest detection threshold |

---

## Python prototype

The game and AI were first written in Python with a Tkinter GUI (`python-prototype/`, run `python main.py`). It plays human (black) against a depth-6 Minimax AI. The C firmware started as a port of this code. The port fixed three problems in the prototype: the search stopped instead of passing when a side had no move, finished games were scored with the heuristic instead of the real result, and the human's moves were searched worst-first. A depth-6 move that took about 14 seconds in Python on a laptop takes under 2 seconds on the 80 MHz LaunchPad.

---

## Status and known issues

- The sensor scan, calibration and LED output work on the assembled board.
- The current game flow (modes, color picking, 3-blink rule, difficulty levels) has been tested in software and in an ARM emulator. It still needs a full test on the real board.
- The r2c6 sensor reads near the top of its range even when the square is empty, so it doesn't detect pieces. Place the piece and press SW1. The r2c2 sensor uses a default threshold until it is measured.
- The LEDs pause while the AI thinks, because the search runs in the main loop.
- Strong IR light (sunlight, halogen or incandescent lamps) can swamp the sensors. LED and fluorescent room lights are fine.
- The thresholds were measured at 4.0 V with 2000/2000 us timing. Changing the supply voltage or the timing means measuring again.
- Planned: ST7735R display for the score and whose turn it is.
