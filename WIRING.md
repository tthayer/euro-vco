# Wiring — Euro VCO (discrete matched-pair core)

Point-to-point on perfboard. Net names:

| Net | Meaning |
|---|---|
| `+12H` / `−12H` | Header side of protection diodes D5/D6 |
| `+12P` / `−12P` | Protected board rails, ≈ ±11.7 V |
| `+5` / `−5` | Local 78L05/79L05 rails |
| `GND` | 0 V, one solid bus wire along the board |
| `SUM` | U1C − input summing node |
| `vc_sum` | U1C output |
| `BB` | Q1 base bus (RT1 wiper) |
| `INTN` | U1D − input / Q1 collector node |
| `INT_OUT` | U1D output |
| `EMIT` | Q1+Q2 common emitters |
| `SAWC` | Q2 collector / saw timing node |
| `dc_saw` | U1A output, ≈ +3…+8 V falling saw |
| `ABSOUT` | TRI absolute-value output (≈5.45…8 V) |
| `VTHPWM` | PWM threshold voltage (8…3 V) |
| `COMP` | Pulse comparator output |

Colours: red = `+12P`/`+5`, black = `−12P`/`−5`, yellow = signal,
blue = trimmer/test. Keep them consistent.

> **TL074 pinout warning (all of U1–U3):** TL074 DIP-14 is *not* the
> LM324 pinout. Supplies are **pin 4 = V+ (+12P)** and **pin 11 = V− (−12P)**
> (mid-package, not corners). Sections: A out1/−2/+3 · B +5/−6/out7 ·
> C out8/−9/+10 · D +12/−13/out14. Verify against your chip's datasheet
> before inserting — every section table below uses this pinout.

## 1. Layout approach

- Perfboard 15×41 holes (2.54 mm pitch, ≈38×105 mm cut) parallel to panel,
  front surface 30 mm behind panel rear face on 4× M3 nylon standoffs.
  Pots/jacks wire across the gap with slack loops; no rigid lug-to-board
  joints.
- **Use the generated layout in `perfboard/`** (regenerate with
  `perfboard/generate_perfboard.py`, stdlib only):
  - `perfboard_top.svg` — where every part goes, by (col,row) on the
    15×41 grid. JPWR top-left (pin 1 at (2,2)), U1/U2/U3 sockets down the
    left (cols 3/6), power top-right, core/output discretes right of their
    sockets. Q1/Q2 together at rows 11–13 with R6 against them.
  - `perfboard_links.md` — the underside wiring: 166 links grouped by net
    with pad IDs and (col,row) coords. "bridge OK" rows may be solder
    bridges; unmarked rows are insulated wire (a bridge never crosses a
    foreign-net pad — enforced by the generator).
  - `perfboard_underside.svg` — the same links drawn (mirrored X); use the
    .md list as the tick-off checklist.
  - `perfboard_layout.json` — machine-readable placement/nets/links.
  - `wiring_diagram.svg` — the full schematic (`generate_schematic.py`).
- GND links form one continuous ground bus: run a bare tinned wire along
  the GND link chain and land every GND pad on it.
- Keep V/OCT-in wiring away from `dc_saw`/output wiring (audible crosstalk).

## 2. Power header and rails — verify first

| JPWR pin | Connects to |
|---|---|
| 1, 2 | `−12H` |
| 3, 4, 5, 6, 7, 8 | `GND` |
| 9, 10 | `+12H` |

1. Solder JPWR; meter-check every pin against the table. Mark pin-1 end.
2. D5 1N5817: anode→`+12H`, cathode→`+12P`.
   D6 1N5817: **anode→`−12P`, cathode→`−12H`** (opposite physical direction
   to D5 — it returns −12 V load current. Double-check this one).
3. C5 10µF: `+`→`+12P`. C6 10µF: **`+`→GND**, `−`→`−12P`. C7: `+12P`→GND.
   C8: `−12P`→GND.
4. U4 78L05: IN←`+12P`, GND, OUT→`+5`; C12/C13 in, C14/C15 out.
   U5 79L05: GND, IN←`−12P`, OUT→`−5`; C16/C17 in, C18/C19 out —
   electrolytics C16/C18 have `+` toward GND.
   TO-92 pin order varies by vendor: confirm 78L (in/gnd/out) and
   79L (gnd/in/out) against your part's datasheet before power.
5. Sockets for U1–U3 soldered, **chips not inserted**. Bench supply limited
   100 mA/rail: expect `+12P` ≈ +11.7 V, `−12P` ≈ −11.7 V, `+5` = +5.0 V,
   `−5` = −5.0 V. Fix before proceeding.

## 3. U1 core — section by section

All U1 supplies: pin 4 → `+12P`, pin 11 → `−12P`, C9 (100nF) pin4→pin11 at
the socket. Q1/Q2: 2N3904 TO-92 pin order (flat face toward you,
pins E-B-C left-to-right) — confirm for your vendor; junction-check with a
meter if in doubt. Glue Q1/Q2 bodies together; R6 tempco body against them.

### U1C summer (pins 8/9/10)

- pin 10 (+) → GND. pin 9 (−) = node `SUM`. pin 8 (out) = `vc_sum`.
- `SUM` branches (build at the SUM node near pin 9):
  - R1 100k (0.1 %) ← J1 V/OCT tip
  - R2 220k ← P1 TUNE wiper
  - R3 2M2 ← P2 FINE wiper
  - R4 499k (0.1 %): `+5` → R4 → SW1 throw A; SW1 common → `SUM`
  - R5 499k (0.1 %): `−5` → R5 → SW1 throw B; SW1 common → `SUM`
- R6 2k tempco: `SUM` ↔ `vc_sum` (feedback).
- RT1 2k multi (scale trim): track pin1 ← `vc_sum`, track pin3 → GND,
  wiper pin2 → `BB`.

### Matched pair + integrator (U1D pins 12/13/14)

- Q1: base → `BB`; collector → `INTN`; emitter → `EMIT`.
- Q2: base → GND; collector → `SAWC`; emitter → `EMIT`.
- U1D: pin 12 (+) → GND; pin 13 (−) = `INTN`; pin 14 (out) = `INT_OUT`.
- R7 1M: `+12P` → `INTN`.
- C1 1nF: `INTN` ↔ `INT_OUT` (feedback).
- R8 10k: `EMIT` → `INT_OUT`.
- R13 1M: FM ATT (P4) wiper → `EMIT` (linear FM injection).

### Saw buffer (U1A pins 1/2/3)

- pin 3 (+) ← `SAWC`; pin 2 (−) tied directly to pin 1 (out) = `dc_saw`.
- C2 2n2: `SAWC` → `+12P` (timing ramp cap, short leads).
- Test point: label the `dc_saw` pad TP-SAW for first-power checks.

### Reset comparator (U1B pins 5/6/7)

- Divider: `+12P` → R9 10k → node THR → R10 10k → GND (THR ≈ +6 V).
- R11 22k: pin 7 (out) → THR (hysteresis). pin 5 (+) ← THR.
- R12 1M: `dc_saw` → pin 6 (−).
- Reset path: pin 7 → RT2 2k multi (rheostat: wiper tied to far end) →
  D1 anode; D1 cathode → D2 anode; D2 cathode → `SAWC`.
  Set RT2 mid-scale at first power.
- Hard sync: J3 SYNC tip → R14 4k7 → C3 10nF → pin 7 node (comparator
  output). A positive sync edge fires the same reset.

## 4. Reference dividers (all from `+12P`, each node bypassed 100nF→GND)

| Node | Divider | Voltage | Goes to |
|---|---|---|---|
| VREFSAW | R31 22k (top), R32 18k (bottom), C20 | ≈ +5.4 V | U2A pin 3 |
| VCEN | R33 12k, R34 10k, C21 | ≈ +5.45 V | U3D pin 12 |
| VREFTRI | R35 8k7, R36 10k, C22 | ≈ +6.4 V | U2D pin 12 |
| PWMREF | R37 20k, R38 10k, C23 | +4.0 V | U3A pin 3 |

## 5. U2 — SAW and TRI output stages

Supplies/C9–C11 pattern: U2 pin 4 → `+12P`, pin 11 → `−12P`, C10 across.

**U2A SAW scale (inverting ×−2 offset amp):**
pin 3 (+) ← VREFSAW. R15 10k: `dc_saw` → pin 2 (−) node.
R16 20k: pin 1 (out) → pin 2. pin 1 → R17 1k → J4 SAW tip.
Vout = 3·VREFSAW − 2·`dc_saw` ≈ 16.2 − 2·`dc_saw` → ≈0…10 V rising saw.

**U2B/U2C TRI absolute value** (TI SBOA217 topology, references shifted to
VCEN; input is `dc_saw` directly, centre ≈ VCEN):
- U2B: pin 5 (+) ← `dc_saw`. pin 6 (−) ← `ABSOUT` node (wire). pin 7 (out) = node X.
- D3 1N4148: anode → `ABSOUT`, cathode → X. C4 47pF: X ↔ `ABSOUT`.
- D4 1N4148: anode → X, cathode → U2C pin 10 (+) node.
- R27 10k: U2C pin 10 node → `VCEN_BUF` (U3D output, §6).
- U2C: pin 9 (−) node ABSIN: R25 10k from `ABSOUT` → pin 9; R26 10k
  pin 8 (out) → pin 9. pin 8 = `ABSOUT`.
- Expected `ABSOUT` ≈ VCEN + |`dc_saw` − VCEN| ≈ 5.45…8 V triangle-ish peaks.

**U2D TRI scale (inverting ×−4 offset amp):**
pin 12 (+) ← VREFTRI. R28 10k: `ABSOUT` → pin 13 (−).
R29 40k: pin 14 (out) → pin 13. pin 14 → R30 1k → J5 TRI tip.
Vout = 5·VREFTRI − 4·`ABSOUT` ≈ 32 − 4·`ABSOUT` → ≈0…10 V triangle
(phase-inverted; small glitch at peaks is normal).

## 6. U3 — PWM threshold and PULSE output

U3 pin 4 → `+12P`, pin 11 → `−12P`, C11 across.

- **U3A threshold inverter:** pin 3 (+) ← PWMREF. R18 10k: P3 PWM wiper →
  pin 2 (−). R19 10k: pin 1 (out) → pin 2. pin 1 = `VTHPWM`.
  VTHPWM = 2·4.0 − Vpwm = 8 − Vpwm (Vpwm 0…5 V → Vth 8…3 V).
  P3 wiring: one end → `+5`, other end → GND, wiper → R18.
  Fully CW (Vpwm = 5 V, Vth = 3 V) gives the narrowest jack pulse (§2.2 of
  README — the level-shift stage inverts, so jack duty falls as Vpwm rises).
- **U3B pulse comparator:** pin 5 (+) ← `dc_saw`. pin 6 (−) ← `VTHPWM`
  (wire from U3A pin 1). R20 1M: pin 7 (out) → pin 6. pin 7 = `COMP`.
- **U3C level shift:** pin 10 (+) → GND. R21 20k: `COMP` → pin 9 (−).
  R22 10k: `−5` → pin 9. R23 10k: pin 8 (out) → pin 9.
  pin 8 → R24 1k → J6 PULSE tip.
  Vout = −0.5·COMP + 5 ≈ 0…10 V (COMP saturates ≈ ±10.5 V).
- **U3D VCEN buffer:** pin 12 (+) ← VCEN divider node. pin 13 (−) tied to
  pin 14 (out). pin 14 = `VCEN_BUF` → R27 (in `ABSOUT` stage, §5).

## 7. Panel wiring

Identify pot/jack lugs by meter before wiring (pot: CCW end = lug continuous
with wiper at full CCW; jack: plug a lead in, find tip/sleeve lugs).
SW1: common = terminal continuous with throw A up / throw B down / neither
at centre (verify by meter).

| Control | Wiring |
|---|---|
| P1 TUNE 10k | End A → `+12P`, end B → `−12P`, wiper → R2. (End A = lug reached at full CW, so CW = highest pitch; confirm and swap ends if reversed) |
| P2 FINE 10k | Same as P1: end A → `+12P`, end B → `−12P`, wiper → R3 |
| P3 PWM 10k | End → `+5`, other end → GND, wiper → R18 |
| P4 FM ATT 100k | J2 tip → one end lug; other end → GND; wiper → R13 |
| SW1 OCTAVE | Common → `SUM`; throw A ← R4 (to `+5`); throw B ← R5 (to `−5`); lever up = A (+1 oct) |
| J1 V/OCT in | Tip → R1; sleeve → GND |
| J2 FM in | Tip → P4 end; sleeve → GND |
| J3 SYNC in | Tip → R14; sleeve → GND |
| J4 SAW out | Tip ← R17; sleeve → GND |
| J5 TRI out | Tip ← R30 ← U2D pin 14; sleeve → GND |
| J6 PULSE out | Tip ← R24; sleeve → GND |

## 8. Build order and first power-up

1. Power section + rails check (§2).
2. U1 core (§3) with Q1/Q2 matched/glued, R6 bonded. Sockets empty.
3. Dividers (§4), U2/U3 stages (§§5–6). Buzz all nets against §§3–7.
4. Panel hardware mounted, wired (§7). Knobs off.
5. Power off. Insert U1–U3 by pin-1/notch (TL074 pin 1 = OUT1; notch end).
   Insert Q1/Q2 if socketed — orientation E-B-C per vendor datasheet.
6. Bench supply, 100 mA/rail limit, nothing patched. Power on:
   - Draw: a few tens of mA/rail. Near-limit = off, hunt solder bridges.
   - Dividers: VREFSAW ≈5.4, VCEN_BUF ≈5.45, VREFTRI ≈6.4, PWMREF 4.0 V.
     `VTHPWM` ≈ 8−Vpwm as you turn P3 (3…8 V).
   - **TP-SAW (`dc_saw`, U1 pin 1):** falling ramp ≈ +3…+8 V, repeating.
     Frequency moves with P1/P2 and with V/OCT voltage at J1.
     No ramp → §9. Ramp present but wrong swing → output-stage ref
     dividers (§4) may need the §5/§6 adjustments after calibration.
7. Patch up, calibrate per `README.md` §8.

## 9. Fault quick-checks

| Symptom | First suspects |
|---|---|
| Rails wrong/missing | D6 backwards (§2), JPWR pin-1 swap, U4/U5 pin order |
| Rails OK, `dc_saw` flat | Q1/Q2 orientation (E/B/C swapped), `INTN`/`EMIT` cross-wired, U1D feedback C1 open, RT1 wiper not on Q1 base |
| Oscillates, no V/OCT response | R1 to wrong node (must be `SUM`/U1 pin 9); J1 tip lug misidentified |
| Tracks but octaves wrong | RT1 trim (calibrate §8 step 1); R6 value wrong (must be 2k); pair badly matched |
| SAW at jack wrong range | `dc_saw` swing ≠ assumed 3…8 V → adjust VREFSAW divider R31/R32 |
| TRI flat/railed | U2B− (pin 6) not tied to `ABSOUT`; D3 reversed; VREFTRI divider wrong |
| PULSE stuck high/low | COMPARATOR inputs swapped (U3B pin5 must be `dc_saw`, pin6 `VTHPWM`); P3 ends swapped |
| Pitch drifts after warm-up | R6 is plain metal film (expected, §9 of README) or R6/Q1/Q2 not thermally bonded |
| Hum on pitch | GND bus break; V/OCT wire against `dc_saw` wiring |
