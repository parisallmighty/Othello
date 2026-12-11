# Reversi-ously Smart: Senior Design Report

**Course:** CECS 490A/B, Senior Capstone Design  
**Project title:** Reversi-ously Smart  
**Institution:** California State University, Long Beach  
**Team 7:** Paris Talebi, Alfredo Regla, Gerald Calero, Hector (TODO: last name)

---

## 1. Project overview

### 1.1 Introduction

Othello, also called Reversi, is a two-player strategy game on an 8x8 grid. Players take turns placing discs. When a new disc traps a straight line of the opponent's discs, those discs flip to the placing player's color. The player with more discs when neither side can move wins.

A traditional board has a few problems:
- Beginners get no help seeing which moves are legal
- Players flip discs by hand after every move, and mistakes happen
- Nothing stops an illegal move
- There is no way to practice against a computer

### 1.2 Problem statement

Othello+ is an electronic Othello board that detects pieces on its own, enforces the rules, shows each disc's owner with an LED under it, and includes an AI opponent that runs on the board itself.

### 1.3 Objectives

- Combine an 8x8 infrared sensor matrix, 64 addressable RGB LEDs and the game logic in one system
- Detect piece placements, check that moves are legal, and keep track of who owns each square
- Support human vs. human and human vs. AI games
- Build a sturdy enclosure that holds all of the electronics
- Run a Minimax AI on the microcontroller that plays a competitive game

### 1.4 Development phases

**CECS 490A:** research, design, part selection and circuit planning. The game logic and AI were written and tested in Python first.

**CECS 490B:** building and integration. Completed: sensor and LED board, custom PCB, wood top plate, acrylic pieces, 3D-printed internal support, and the C firmware (game logic and AI ported from Python).

---

## 2. Customer needs

### 2.1 Minimum needs
- Automatic piece detection on all 64 squares
- An LED color for each player's discs
- Full rule enforcement, including move checking and automatic flipping (shown by LED color)
- Human vs. human games
- Show whose turn it is and the score

### 2.2 Assumed needs
- Works for a full game without failing
- No missed or false detections
- Stable power for 64 LEDs and the microcontroller
- Holds up to normal play

### 2.3 Unrecognized needs
- AI opponent using Minimax
- Blinking LED showing where the AI wants to play
- MOSFET row switching so the sensor matrix needs few GPIO pins
- Protection against room light in the sensor readings

---

## 3. Design specifications

| Specification | Target | Verification |
|---|---|---|
| Piece detection | 99% or better on all 64 squares | 10 placements per square |
| Board scan time | 50 ms or less for the full 8x8 matrix | Timing measurement |
| LED update | Correct within one scan | Visual check |
| Move validation | All rules enforced | Edge-case tests |
| AI response time | 3 s or less per move | Stopwatch |
| GPIO pins for the sensor matrix | 12 or fewer | Schematic pin count |
| Logic voltage | 3.3 V | Multimeter |
| LED and sensor supply | 4.0 V (LM2596 buck converter) | Multimeter |
| LED current (worst case) | 3.5 A or less | Current measurement |
| Game mode selection | Chosen on the board | Functional test |

### 3.1 Final hardware

| Component | Final choice |
|---|---|
| Microcontroller | EK-TM4C123GXL LaunchPad, 80 MHz |
| Playing grid | 8x8 (64 squares) |
| IR sensors | 64x TCRT5000 |
| RGB LEDs | 64x WS2812B |
| Row switches | 8x IRLZ44N logic-level MOSFETs |
| Power | 12 V adapter into an LM2596 buck converter set to 4.0 V |
| Logic voltage | 3.3 V from the LaunchPad |
| Buttons | SW1 on the LaunchPad (restart, confirm a dead square) |
| Display | ST7735R 1.8 in TFT (planned, not built yet) |
| Game modes | Human vs. human, human vs. AI |
| AI | Minimax with alpha-beta pruning, 5 difficulty levels |

### 3.2 Final mechanical design

| Component | Final choice |
|---|---|
| Board | 11 x 11 in, 8x8 grid of 1.375 in squares |
| Top surface | 6.35 mm (1/4 in) laser-cut, engraved wood |
| Game pieces | Frosted acrylic discs, laser-cut |
| Internal support | Custom 3D-printed (FDM) |
| Enclosure | Wooden crate, 11 x 11 x 4 in |

---

## 4. System architecture

### 4.1 Overview

The TM4C123GXL LaunchPad at 80 MHz runs the sensor scan, the game logic, the AI and the LED output in one polling loop, about 30 times a second.

### 4.2 IR sensor matrix

64 TCRT5000 sensors sit in an 8x8 grid under the playing surface. Eight IRLZ44N MOSFETs switch the rows of IR emitters (PB0 to PB5, PE2, PE3). The eight columns of phototransistors go to ADC inputs (PD0 to PD3, PE0, PE4, PE5, PE1), each with a 10k pull-up to 3.3 V. The scan works like a keyboard matrix: one row is lit at a time, so a change on a column can only come from the square in that row.

For each row, the firmware reads all eight columns with every emitter off, then again with the row on. The difference is the square's signal, which cancels steady room light. At power-up, with the board empty, every square records its own empty signal. Each square also has its own threshold, half of the rise it showed with a piece on it during testing (at least 150 mV). A full scan takes about 32 ms.

### 4.3 RGB LEDs

64 WS2812B LEDs are chained on one data line (PA2). The firmware times every bit with the Cortex-M4 cycle counter. The LEDs run at 4.0 V so the 3.3 V data line is high enough for them without a level shifter. Brightness is limited to 80/255 (about 31%) in firmware to keep the current down.

### 4.4 Display

An ST7735R display for the score and turn is planned. It is not built yet.

### 4.5 Signal flow

1. The microcontroller starts up and calibrates every sensor with the board empty (LEDs blue).
2. Players choose the mode by putting a piece under the "1" (vs. AI) or "2" (two players) shown on the LEDs.
3. Each player picks a color from a 3x3 grid of LED colors. In AI mode the AI takes the complementary color.
4. Players place the 4 starting pieces on the glowing center squares.
5. Each scan updates a 64-square occupancy array.
6. The game compares it with the board it remembers. A new piece counts only after its square blinks 3 times with the piece still there.
7. The game checks that the move is legal.
8. On a legal move, the board is updated and the captured discs change color one at a time.
9. In AI mode, the AI picks its move and that square blinks until a piece is placed there.
10. This repeats until neither player can move, then the winner's discs blink.

---

## 5. Circuit design

### 5.1 IR sensor circuit

Each TCRT5000 emitter has a 330 ohm series resistor. Each column of phototransistors has a 10k pull-up to 3.3 V, which keeps the ADC inputs within their 3.3 V limit. The firmware reads each column's voltage instead of a digital high/low, so every square can have its own threshold.

### 5.2 MOSFET row switching

IRLZ44N logic-level MOSFETs switch each row of emitters from the 3.3 V GPIO outputs. The outputs use 8 mA drive and pull-downs so the MOSFETs stay off at reset.

### 5.3 Power

- 4.0 V rail (LM2596 from a 12 V adapter): WS2812B LEDs and IR emitter rows
- 3.3 V rail: TM4C123 logic and the column pull-ups (from the LaunchPad regulator)
- The schematic includes an SN74AHCT125N buffer for the LED data and an AMS1117-3.3 regulator. The current build skips the buffer and runs the LEDs at 4.0 V instead.

### 5.4 Pin assignments

| Signal | TM4C123 pin | Description |
|---|---|---|
| Rows r1 to r8 | PB0 to PB5, PE2, PE3 | MOSFET gates |
| Columns c1 to c8 | PD0 to PD3, PE0, PE4, PE5, PE1 | ADC inputs AIN7, AIN6, AIN5, AIN4, AIN3, AIN9, AIN8, AIN2 |
| LED data | PA2 | WS2812B chain |
| SW1 | PF4 | Restart (hold 1 s), confirm a dead square (short press) |
| Serial | PA0, PA1 | UART0 game log, 115200 baud |
| Not used | PB6, PB7 | Tied to PD0 and PD1 on the LaunchPad |

---

## 6. AI implementation

### 6.1 Algorithm

Minimax with alpha-beta pruning and iterative deepening. The AI searches 1 move ahead, then 2, then 3, and keeps the move from the deepest search that finished within its time limit. Each search tries the best move from the previous depth first, which makes pruning more effective. A side with no legal move passes inside the search, and a finished game is scored by its real disc count.

### 6.2 Board evaluation

```
score = positional weights (AI discs - human discs)
      + 10 x (AI legal moves - human legal moves)
```

The Python prototype used a small table (corners +4, X-squares -4, C-squares -3, edges +2) with mobility x2. For the board, several tables were played against each other with the same search. A classic table (corners +100, X-squares -50, C-squares -20, edges +5 to +10) with mobility x10 won 89% of 300 games at depth 4 and 88% of 120 games at depth 6 against the prototype's table, so it became the final table. X- and C-squares next to a corner that is already taken stop counting as dangerous.

### 6.3 Alpha-beta pruning

Alpha is the best score the AI can already guarantee, and beta is the best score the human can already guarantee. When beta is less than or equal to alpha, the rest of that branch cannot change the result, so it is skipped. Moves are sorted by positional weight for both sides so pruning happens early.

### 6.4 Difficulty levels

| Level | Searches up to | Time limit |
|---|---|---|
| 1 Beginner | 1 move | 0.3 s |
| 2 Easy | 2 moves | 0.5 s |
| 3 Medium | 4 moves | 1.0 s |
| 4 Hard | 6 moves | 2.0 s |
| 5 Expert | 12 moves | 3.0 s |

### 6.5 Development process

The AI was first written and tested in Python (`constants.py`, `game.py`, `ai.py`, `gui.py`, `main.py`) with a Tkinter GUI. It was then ported to C for the TM4C123. The C rules match the Python rules on 18,727 positions, and the C search gives the same score as `ai.py` at depth 4 on 198 of 198 test positions. The port also fixed three problems in the Python version (pass handling, end-of-game scoring and move ordering for the human side) and stores the board as 64-bit bitboards for speed.

---

## 7. Software architecture

### 7.1 Firmware modules

| Module | File | Description |
|---|---|---|
| Main loop | `main.c` | Startup, calibration, scan loop, LED output, serial log, SW1 |
| Game flow | `othello_game.c/.h` | Modes, color picking, 3-blink rule, turns, passes, game over, LED colors |
| AI | `othello_ai.c/.h` | Minimax, alpha-beta, iterative deepening, difficulty levels |
| Rules | `othello_rules.c/.h` | Legal moves and flips on bitboards |
| Sensor scan | `GPIO.c/.h` | MOSFET rows, ADC columns, per-square calibration |
| LED driver | `WS2812.c/.h` | WS2812B protocol on PA2 |
| Clock | `PLL.c/.h` | 80 MHz clock, cycle counter, microsecond delay |

### 7.2 Main loop

1. Scan the matrix and update the 64-square occupancy array
2. Run one game step: check new pieces against the remembered board, apply the 3-blink rule, check legality, update the board and start the flip animation
3. On the AI's turn, run the search (blocking, up to the level's time limit)
4. Send every square's color to the LED chain

---

## 8. Mechanical design

### 8.1 Enclosure

An 11 x 11 x 4 in wooden crate holds the board. The top is a laser-cut wood plate with the 8x8 grid engraved on it.

### 8.2 3D-printed internal support

A custom FDM support designed in Onshape lines up the 64 sensor and LED positions under the grid and holds the PCB and wiring. It went through several design versions during CECS 490B.

### 8.3 Game pieces

Laser-cut frosted acrylic discs. The acrylic spreads the LED light so each disc glows evenly in its owner's color.

---

## 9. Development timeline

| Sprint | Deliverable |
|---|---|
| Sprint 1 | 2x2 IR sensor prototype with detection over UART |
| Sprint 2 | Full 8x8 sensor matrix scan |
| Sprint 3 | WS2812B LED under each detected piece |
| Sprint 4 | Per-square calibrated detection and hand filtering |
| Sprint 5 | Human vs. AI with Minimax and alpha-beta pruning |
| Sprint 6 | Game flow with modes and color picking, AI difficulty levels |

---

## 10. Testing and validation

### 10.1 Sensor matrix

All 64 squares scan through the 6.35 mm wood cover with per-square calibration. One sensor (r2c6) reads near the top of its range even when empty and does not detect pieces. It needs a hardware fix, and SW1 works around it. Sensor r2c2 still uses a default threshold.

TODO: detection accuracy results (10 placements per square).

### 10.2 LEDs

TODO: results from the real board (colors, blink timing, brightness and current draw).

### 10.3 Firmware (software tests)

- Rules match the Python prototype on 18,727 positions from 300 random games
- Alpha-beta gives the same result as plain Minimax on 200 of 200 positions
- Full games through the game flow on a simulated board (both modes, AI levels 1 to 3): 367 checks, none failed
- Every difficulty level stays within its time limit
- All firmware files compile for the Cortex-M4 without warnings
- AI thinking time measured in a Cortex-M4 emulator at 80 MHz: depth 4 about 0.1 s, depth 6 between 0.5 and 1.8 s

### 10.4 Full system

TODO: full games on the real board in both modes.

| Specification | Result |
|---|---|
| Piece detection | 63 of 64 squares detect; r2c6 needs a hardware fix. Accuracy test: TODO |
| Board scan time | About 32 ms (target 50 ms or less) |
| GPIO pins for the sensor matrix | 16 (8 rows + 8 columns), over the 12-pin target |
| LED current | TODO |
| Move validation | Passed in software tests. On-board test: TODO |
| AI response time | 0.3 to 3 s depending on level, capped by a time limit (target 3 s or less). On-board stopwatch: TODO |
| Score display | Not built yet |
| Full game on the real board | TODO |

---

## 11. Bill of materials

| Part | Description | Qty | Est. cost |
|---|---|---|---|
| EK-TM4C123GXL | ARM Cortex-M4F LaunchPad | 1 | $12.99 |
| WS2812B | Addressable RGB LEDs | 64 | ~$8.00 |
| TCRT5000 | Reflective IR sensor | 64 | ~$16.00 |
| IRLZ44N | Logic-level N-channel MOSFET | 8 | TODO |
| LM2596 | Buck converter module | 1 | TODO |
| 12 V adapter | Wall power supply | 1 | TODO |
| Resistors | 330 ohm (emitters), 10k (column pull-ups) | 72 | TODO |
| Frosted acrylic discs | Laser-cut game pieces | 64 + spares | ~$12.80 |
| Wooden crate | 11 x 11 x 4 in enclosure | 1 | ~$20.00 |
| Wood top plate | Laser-cut and engraved | 1 | TODO |
| Custom PCB | 8x8 sensor board (JLCPCB) | 1 | ~$15.00 |
| 3D-printed support | FDM filament | 1 | TODO |
| **Total** | | | TODO |

---

## 12. References

1. Texas Instruments. *TM4C123GH6PM Microcontroller Data Sheet.* 2014.
2. Worldsemi. *WS2812B Intelligent Control LED Data Sheet.* 2016.
3. Vishay. *TCRT5000 Reflective Optical Sensor Data Sheet.* 2009.
4. Infineon. *IRLZ44N N-Channel MOSFET Data Sheet.*
5. Russell, S. and Norvig, P. *Artificial Intelligence: A Modern Approach, 4th ed.* Pearson, 2020.
6. World Othello Federation. *Official Rules of Othello.* https://www.worldothello.org/about/about-othello/othello-rules/official-rules/english
