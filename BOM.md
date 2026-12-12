# BOM — Euro VCO (discrete matched-pair core, 10HP)

Per module. Resistors 1/4 W metal film 1 % unless marked 0.1 % critical.
All parts are jellybean/commonly available; the only selection work is
matching Q1/Q2 and (optionally) sourcing the +3300 ppm/K tempco R6.

## Semiconductors

| Ref | Part | Qty | Notes |
|---|---|---|---|
| Q1, Q2 | 2N3904 NPN (or BC547) | 1 ea in circuit; buy ≥10 | **Hand-matched pair**, ΔVbe < 3 mV (`README.md` §9). Same maker/reel preferred |
| U1, U2, U3 | TL074CN, DIP-14 | 3 | Quad op-amps. U1 = core, U2 = SAW/TRI stages, U3 = PWM/pulse stages. Socket all three |
| U4 | 78L05 | 1 | Local +5 V (TO-92; verify pin order for your vendor) |
| U5 | 79L05 | 1 | Local −5 V (TO-92; verify pin order) |
| D1, D2 | 1N4148 | 2 | Comparator reset steering into saw node |
| D3, D4 | 1N4148 | 2 | Precision absolute-value diodes |
| D5, D6 | 1N5817 | 2 | Reverse-polarity protection, one per rail |

## Trimmers (multiturn, 3296W/TM-06 style, perfboard rear)

| Ref | Value | Qty | Function |
|---|---|---|---|
| RT1 | 2k multi | 1 | 1 V/oct scale (Haillant R8) |
| RT2 | 2k multi | 1 | HF/reset trim in series with D1/D2 |

## Resistors

| Ref | Value | Qty | Notes |
|---|---|---|---|
| R1 | 100k | 1 | **0.1 % critical** — V/OCT input to summer |
| R2 | 220k | 1 | TUNE wiper → summer |
| R3 | 2M2 | 1 | FINE wiper → summer |
| R4, R5 | 499k | 2 | **0.1 % critical** — octave up (from +5) / down (from −5) |
| R6 | 2k | 1 | Summer feedback. **+3300 ppm/K tempco preferred**, bonded to Q1/Q2; plain 1 % metal film works with warm-up drift (`README.md` §9) |
| R7 | 1M | 1 | +12 V → integrator input node |
| R8 | 10k | 1 | Common emitters → integrator output |
| R9, R10 | 10k ea | 2 | Comparator threshold divider (+6 V node) |
| R11 | 22k | 1 | Comparator positive feedback (hysteresis) |
| R12 | 1M | 1 | dc-saw → comparator − input |
| R13 | 1M | 1 | Linear FM: FM ATT wiper → common-emitter node |
| R14 | 4k7 | 1 | Sync series (with C3) |
| R15 | 10k | 1 | SAW scale input |
| R16 | 20k | 1 | SAW scale feedback (inverting gain −2) |
| R17 | 1k | 1 | SAW output series |
| R18 | 10k | 1 | PWM threshold input |
| R19 | 10k | 1 | PWM threshold feedback |
| R20 | 1M | 1 | Pulse comparator hysteresis |
| R21 | 20k | 1 | Pulse level-shift: comparator input |
| R22 | 10k | 1 | Pulse level-shift: −5 V input |
| R23 | 10k | 1 | Pulse level-shift feedback |
| R24 | 1k | 1 | PULSE output series |
| R25, R26 | 10k ea | 2 | TRI absolute-value R1/R2 (equal, ratio sets symmetry) |
| R27 | 10k | 1 | TRI absolute-value R3 (to VCEN centre ref) |
| R28 | 10k | 1 | TRI scale input |
| R29 | 40k | 1 | TRI scale feedback (inverting gain −4) |
| R30 | 1k | 1 | TRI output series |
| R31 | 22k | 1 | SAW ref divider top (+12 → node) |
| R32 | 18k | 1 | SAW ref divider bottom (node ≈ +5.4 V) |
| R33 | 12k | 1 | VCEN divider top |
| R34 | 10k | 1 | VCEN divider bottom (node ≈ +5.45 V) |
| R35 | 8k7 | 1 | TRI ref divider top |
| R36 | 10k | 1 | TRI ref divider bottom (node ≈ +6.4 V) |
| R37 | 20k | 1 | PWM ref divider top |
| R38 | 10k | 1 | PWM ref divider bottom (node = +4.0 V) |

## Capacitors

| Ref | Value | Qty | Notes |
|---|---|---|---|
| C1 | 1nF | 1 | Integrator feedback. Film or C0G/NP0 ceramic preferred |
| C2 | 2n2 | 1 | Saw-node timing cap to +12 V. Film or C0G preferred (frequency-determining) |
| C3 | 10nF 50 V | 1 | Sync coupling |
| C4 | 47pF ceramic | 1 | Absolute-value compensation (TI SBOA217 C1) |
| C5, C6 | 10µF 25 V el. | 2 | Rail bulkheads. C5 `+`→+12P; **C6 `+`→GND** (−12 side) |
| C7, C8 | 100nF | 2 | Rail bypass |
| C9, C10, C11 | 100nF | 3 | One per TL074 |
| C12, C13 | 10µF / 100nF | 2 | U4 (78L05) input |
| C14, C15 | 10µF / 100nF | 2 | U4 output (+5 V) |
| C16, C17 | 10µF / 100nF | 2 | U5 (79L05) input — **C16 `+`→GND** |
| C18, C19 | 10µF / 100nF | 2 | U5 output (−5 V) — **C18 `+`→GND** |
| C20, C21, C22, C23 | 100nF | 4 | Divider-node decoupling (SAW ref, VCEN, TRI ref, PWM ref) |

100nF total: 13. 10µF total: 6.

## Panel controls

| Ref | Part | Qty | Notes |
|---|---|---|---|
| P1 | Panel pot 10k lin (Alpha RV16 type) | 1 | TUNE, wired across ±12 V |
| P2 | Panel pot 10k lin | 1 | FINE, wired across ±12 V |
| P3 | Panel pot 10k lin | 1 | PWM, wired across +5/GND |
| P4 | Panel pot 100k lin | 1 | FM ATT |
| SW1 | SPDT toggle on-off-on | 1 | OCTAVE (centre = off) |
| K1 | Knob Ø20 mm 6 mm shaft | 1 | TUNE |
| K2–K4 | Knob Ø15 mm 6 mm shaft | 3 | FINE, PWM, FM ATT |

## Jacks and power

| Ref | Part | Qty | Notes |
|---|---|---|---|
| J1–J6 | 3.5 mm TS panel jack (Cliff S1213 / PJ-301M type) | 6 | J1 V/OCT, J2 FM, J3 SYNC in; J4 SAW, J5 TRI, J6 PULSE out |
| JPWR | 10-pin shrouded header 2×5, 2.54 mm | 1 | Pin 1 = −12 V end; mark on board |
| — | 10-pin Eurorack power ribbon cable | 1 | Verify pinout before use (`WIRING.md` §2) |

## Construction hardware / consumables

| Item | Qty | Notes |
|---|---|---|
| Perfboard, 15×41 holes (~38×105 mm cut) | 1 | Plain (isolated holes); layout in `perfboard/` |
| IC socket DIP-14 | 3 | U1–U3 |
| Transistor sockets or solder direct | — | Solder Q1/Q2 with legs bent so bodies touch |
| Nylon M3 standoffs 30 mm + screws/nuts | 4 sets | Perfboard support |
| M3 × 8 mm pan-head panel screws | 4 | Head ≤7 mm |
| Hook-up wire 22–24 AWG (red/black/yellow/blue) | ≈5 m | Colour convention in `WIRING.md` |
| Thermal epoxy/grease + heatshrink | — | Bond Q1/Q2 together and R6 tempco against them |
| Solder, cable ties | — | — |
| Printed panel 2.0 mm PETG/ASA | 1 | `panel/vco_10hp_panel.stl` (Prusa Mini+; slots/thickness per `~/Downloads` templates, `README.md` §3/§5) |

## Substitutions to avoid

- Unmatched Q1/Q2 random pair (expect poor HF tracking/drift), or matched
  pair mounted apart thermally.
- 1 % resistors for R1/R4/R5 (octave accuracy).
- X7R/ceramic for C1/C2 timing parts where film/C0G is available — use
  good dielectric or accept pitch instability.
- LM324/LM358 in place of TL074 in the core: input bias/offset and slew
  will degrade tracking. TL072 is acceptable in U2/U3 output stages only
  if TL074 is unavailable (U1 core keeps TL074 preferred).
