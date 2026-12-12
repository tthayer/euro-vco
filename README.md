# Euro VCO — 3U Eurorack Analog VCO (discrete matched-pair core)

Status: **Rev B specification. Not bench-verified.** Core adapted from David
Haillant's open-source "Simple VCO" (matched-transistor exponential converter
+ integrator + comparator reset), with output stages added for this panel.
See §10 for sources. Build one, calibrate (§8), measure before claiming
tracking accuracy.

No rare ICs: the oscillator is two hand-matched 2N3904s, three TL074 quad
op-amps, 1N4148s, and TL-style regulators — parts obtainable almost anywhere.

## 1. What this is

Single analog oscillator module, 3U / 10HP, built point-to-point on a
perfboard behind a 3D-printed panel. No PCB supplied; `WIRING.md` is the
construction drawing.

HP is panel width only. It does not imply oscillator count. Single-oscillator
modules at 10 HP are common (this width fits an octave switch, an FM
attenuator, and legible 3.5 mm jack spacing). A dual version would need
roughly 16–18 HP and a second matched pair + trims; out of scope here.

## 2. Electrical specification

| Item | Specification |
|---|---|
| Power | +12 V / 0 V / −12 V only. No +5 V or bus CV/gate used |
| Power connector | 10-pin (2×5, 2.54 mm) shrouded IDC header, Eurorack standard (§4) |
| Current draw | Design estimate +12 V ≤ 50 mA, −12 V ≤ 50 mA (3× TL074 + regulators). Measure on first power-up |
| Reverse polarity | Series 1N5817 in each rail (≈0.3 V drop; board rails ≈ ±11.7 V) |
| Oscillator core | Matched NPN pair Q1/Q2 (2N3904 or BC547, hand-matched, §9) + TL074 summer/integrator/comparator |
| Pitch CV | 1 V/octave, calibrated 0…+5 V span = 5 octaves (§8) |
| Coarse tune | Pot across ±12 V via 220k: very wide range (several octaves each way from centre) |
| Fine tune | Pot across ±12 V via 2M2: ±≈0.5 octave |
| Octave switch | 3-position: −1 − 0 − +1 octave (up = +1), via 499k 0.1 % to local ±5 V rails |
| FM input | Linear FM into the common-emitter node, panel attenuator (100k pot + 1M) |
| Sync input | Hard sync into the comparator reset path, AC-coupled, needs a sharp positive edge |
| PWM | Panel pot (0…5 V threshold), duty ≈ 5–95 % usable; no PWM CV jack. Clockwise = narrower pulse |
| Outputs (all buffered, 1k series) | SAW, TRI, PULSE — §2.1 |
| Warm-up drift | Allow 10 min; drift continues if the tempco resistor (R6) is a plain 2k (§9) |

### 2.1 Outputs — the 0–10 V convention

Outputs are **unipolar, 0 V to positive** (not the ±5 V bipolar Eurorack
audio convention):

| Output | Derivation | Nominal level |
|---|---|---|
| SAW | Core "dc-saw" (≈+3…+8 V falling) through ×−2 offset amp | 0…≈+10 V, rising saw |
| TRI | Precision absolute value of (dc-saw − 5.5 V), ×−4 offset amp | 0…≈+10 V triangle (small glitch at peaks, inaudible) |
| PULSE | Op-amp comparator: dc-saw vs PWM threshold, level-shifted | 0…≈+10 V, duty from PWM pot |

Levels are approximate: they are set by fixed resistor ratios and an
assumed dc-saw swing of ≈5 Vpp on a ≈+5.5 V mean. Measure yours; if the
swing differs, adjust the divider resistors noted in `WIRING.md` §6.
Downstream AC-coupled inputs will see the DC offset (half the peak level) —
normal for this output convention.

### 2.2 Patching limits

- Inputs tolerate ordinary Eurorack signals (±12 V max at FM/sync,
  0…+10 V preferred at V/OCT). Do not exceed ±15 V at any jack.
- Outputs are op-amp buffers behind 1k series resistors.
- Hard sync expects a fast positive edge (another VCO's saw/pulse/square).

## 3. Panel specification (3D-printed)

| Item | Value |
|---|---|
| Format | 3U, 10 HP |
| Panel size | 50.50 × 128.50 mm (nominal 50.80 mm less 0.3 mm clearance) |
| Thickness | 2.0 mm printed — taken from the templates in `~/Downloads` ("12 hp panel with holes.stl" is a flat 2.0 mm slab; the blank-panel templates are ≈2 mm faces with rear stiffening ribs, omitted here because ribs would foul pot bodies/perfboard) |
| Mounting holes | Slotted 3.2 × 7.45 mm (long axis across the panel width), centres 7.62 mm from each side edge and 3.0 mm from top/bottom edges — measured from the same templates |
| Mounting screws | M3 × 8 mm pan head, ≤7 mm head Ø. Do not over-torque printed holes |
| Depth | ≤58 mm behind panel rear face incl. perfboard/header (check case) |

Full hole table: `panel/holes.json` (from `panel/generate_panel.py`).

| Control | x (mm) | y from top (mm) | Hole Ø (mm) | Part |
|---|---|---|---|---|
| TUNE (coarse) | 25.25 | 24 | 7.2 | Panel pot 10k lin |
| FINE | 25.25 | 46 | 7.2 | Panel pot 10k lin |
| OCTAVE switch | 25.25 | 64 | 6.6 | SPDT on-off-on toggle |
| PWM | 13.0 | 82 | 7.2 | Panel pot 10k lin |
| FM ATT | 37.5 | 82 | 7.2 | Panel pot 100k lin |
| V/OCT in | 13.0 | 105 | 6.2 | 3.5 mm TS panel jack |
| FM in | 25.25 | 105 | 6.2 | 3.5 mm TS panel jack |
| SYNC in | 37.5 | 105 | 6.2 | 3.5 mm TS panel jack |
| SAW out | 13.0 | 119 | 6.2 | 3.5 mm TS panel jack |
| TRI out | 25.25 | 119 | 6.2 | 3.5 mm TS panel jack |
| PULSE out | 37.5 | 119 | 6.2 | 3.5 mm TS panel jack |

Labels are recessed 0.4 mm into the front face in the STL (§5).

## 4. Power connector pinout (10-pin)

Eurorack 10-pin header, pin 1 at the **−12 V end** (ribbon stripe → −12 V):

| Pins | Signal |
|---|---|
| 1, 2 | −12 V |
| 3–8 | 0 V (GND) |
| 9, 10 | +12 V |

1. Use a shrouded (keyed) header; mark the pin-1 / −12 V end on the board.
2. **Never trust keying/stripe alone** — verify with a meter (`WIRING.md` §2).
3. Power off to connect/disconnect. Series diodes protect the module end
   against a reversed ribbon; reversed cabling is still not a supported mode.

## 5. Printing the panel

- File: `panel/vco_10hp_panel.stl` (regenerate: `panel/generate_panel.py`).
- Printer: Prusa Mini+ (180 × 180 mm bed). The 50.5 × 128.5 mm footprint
  fits flat with no rotation; front face up. No supports (all holes vertical).
- Material: PETG or ASA preferred. PLA is brittle around jack nuts.
- 0.2 mm layers (2.0 mm plate = 10 layers), ≥4 perimeters, ≥40 % gyroid
  infill. Label recesses are 0.4 mm (2 layers) — they survive 0.2 mm
  layering; do not use a larger layer height for this plate.
- Pot/jack holes are oversized 0.2 mm vs. metal bushings for print
  tolerance. Ream to fit; do not force nuts.
- Mounting slots and plate thickness are copied from the templates in
  `~/Downloads` (measured in §3), not from the generic Eurorack numbers:
  if you reprint, keep the slot centres (7.62 mm from side edges,
  3.0 mm from ends) matched to those templates.

## 6. Circuit summary

Core (U1, TL074), after Haillant "Simple VCO":

- **Summer (U1C):** + input grounded. − node sums: V/OCT via 100k 0.1 %,
  TUNE wiper via 220k, FINE wiper via 2M2, octave branches via 499k 0.1 %
  to local +5/−5 V. Feedback R6 = 2k (tempco +3300 ppm/K preferred,
  §9). Output `vc_sum` is scaled ≈ −20 mV per volt of CV.
- **Scale trimmer RT1** (2k multi): `vc_sum` → RT1 track → GND, wiper →
  Q1 base bus. Sets mV/V to ≈18 mV/V (Vt·ln2) for 1 V/octave; this is the
  main tracking trim.
- **Matched pair:** Q1 base = RT1 wiper, Q1 collector = integrator input
  node, Q2 base = GND, Q2 collector = saw node, emitters common → 10k →
  integrator output. Q1/Q2 cemented together (+ R6 against them) so they
  track temperature.
- **Integrator (U1D):** + grounded, − = Q1 collector node, 1 nF feedback
  cap, 1M from +12 V into the − node. Output drives the common emitters
  through the 10k.
- **Saw buffer (U1A):** follower on Q2 collector → `dc-saw`
  (≈+3…+8 V falling saw, 5 Vpp).
- **Reset comparator (U1B):** + = +6 V divider with 22k positive feedback,
  − = `dc-saw` via 1M. Output pulses through RT2 (2k HF trimmer, rheostat)
  and two 1N4148s into the saw node, resetting it each cycle.
  C4 = 2n2 film from saw node to +12 V sets the ramp.
- **Linear FM:** FM ATT wiper → 1M → common-emitter node.
- **Hard sync:** SYNC jack → 4k7 → 10nF → comparator output node
  (fires the same reset path).

Output stages (U2/U3, TL074 ×2): SAW ×−2 offset amp (ref +5.4 V at the
+ terminal); TRI two-op-amp precision absolute-value of `dc-saw` about a
+5.5 V centre (after TI SBOA217, reference shifted to the centre voltage),
then ×−4 offset amp (ref +6.4 V); PWM threshold inverter (ref +4.0 V,
Vth = 8 − Vpwm); pulse comparator (`dc-saw` vs Vth, 1M hysteresis) into an
inverting level-shift summer using the −5 V rail (COMP ±10.5 V → 0…10 V).
Spare U3D buffers the +5.5 V centre divider.

Local ±5 V rails: 78L05/79L05 from the protected ±12 V board rails.

## 7. First power-up (summary — details in `WIRING.md` §8)

Bench-check rails with IC sockets empty → insert ICs/transistors oriented
→ current-limited first power (100 mA/rail) → `dc-saw` should be a falling
ramp a few volts peak-to-peak at U1A output. No ramp → `WIRING.md` §9.

## 8. Calibration

Need: frequency counter/tuner, stable 0.000 V source for V/OCT (any
grounded output), ≥10 min warm-up. Trimmers are on the perfboard rear —
calibrate on the bench.

1. **Scale (RT1), iterative** (Haillant procedure):
   - OCTAVE centre, PWM centre. Apply 0 V to V/OCT.
   - Set TUNE/FINE until SAW = 100.0 Hz.
   - Apply +1.000 V to V/OCT. Frequency must be 200.0 Hz.
     - Too low → adjust RT1 to raise the octave ratio; too high → lower it.
       (Direction per Haillant: if the doubled note is flat, turn RT1 to
       make the ratio *larger*; confirm on your build and note it.)
   - Remove CV, reset to 100.0 Hz with TUNE/FINE, repeat until each +1 V
     exactly doubles. Two or three passes normally converge.
2. **HF trim (RT2, optional):** at +5 V CV (≈3.2 kHz from a 100 Hz base),
   if notes run flat, adjust RT2 a little at a time for closest tune;
   recheck step 1 once after.
3. **Outputs:** scope/meter SAW (0…≈10 V), TRI (0…≈10 V), PULSE duty vs
   PWM pot. If SAW/TRI/PULSE ranges are offset, adjust the +terminal
   divider of that stage (`WIRING.md` §6) — do not touch RT1 for levels.
4. **Octave switch check:** centre vs up/down should differ by one octave
   (trim with TUNE). Large errors → recheck R4/R5 are 0.1 % and ±5 V rails
   measure ±5.0 V.

## 9. Matched pair and tempco resistor (the two fussy parts)

- **Q1/Q2:** buy ≥10× 2N3904 (any major maker) or BC547. Match two with
  ΔVbe < 3 mV at equal current: diode-connect each transistor
  (base-to-collector), put each in series with a 100k resistor across
  +5 V (≈45 µA), measure the voltage across each on the mV range, pick the
  closest pair. Mount them touching (epoxy or a tight heatshrink sleeve
  over both bodies) so they share temperature.
- **R6 (2k summer feedback):** a +3300 ppm/K tempco resistor bonded to
  Q1/Q2 compensates the pair's Vt drift. If you cannot source one, fit a
  plain 1 % metal-film 2k: the module still tracks 1 V/octave after
  calibration but will drift with temperature/warm-up — retune FINE as it
  warms up and accept it. Do not leave R6 unbonded if it is a tempco type;
  thermal contact with the pair is the whole point.

## 10. Sources / provenance

- Core topology and values (summer, scale trim, integrator, comparator
  reset, component values R9/R10/R11-class networks): David Haillant,
  *Simple VCO* (v1.1 schematic, 2026) — adapted here with panel controls
  and output stages; Haillant's version outputs AC-coupled saw only.
- Precision absolute-value stage: TI SBOA217 (Saito), reference shifted to
  the saw centre voltage.
- General discrete-VCO practice (tempco resistor, matched pair, HF trim):
  R. Wilson (MFOS) *Voltage Controlled Oscillator (Excellent 1V/Octave
  Tracking)*.
- Panel/power standards: Doepfer A-100 panel dimensions (128.5 mm, M3,
  122.5 mm hole span) and the Eurorack 10-pin power pinout (§4 table).

## 11. Safety

- ±12 V DC from an external PSU. Limit bench supplies to 100 mA on first
  tests. Power off for ribbon-cable changes.
- Printed panel is not a chassis. Keep the perfboard on its standoffs,
  clear of panel screws and case rails.

## 12. Files

| File | Contents |
|---|---|
| `README.md` | This specification |
| `BOM.md` | Bill of materials |
| `WIRING.md` | Point-to-point wiring and build order |
| `perfboard/perfboard_top.svg` | Perfboard top-view placement (15×41 grid) |
| `perfboard/perfboard_underside.svg` | Perfboard underside link drawing (mirrored) |
| `perfboard/perfboard_links.md` | Underside links checklist by net (166 links) |
| `perfboard/perfboard_layout.json` | Machine-readable placement/nets/links |
| `perfboard/generate_perfboard.py` | Layout generator (stdlib only) |
| `perfboard/wiring_diagram.svg` | Full schematic |
| `perfboard/generate_schematic.py` | Schematic generator |
| `perfboard/perfboard_top_Letter_1-1.pdf` / `perfboard_underside_Letter_1-1.pdf` | Print-ready US Letter sheets at true 1:1 (print 100%, verify 50mm bar) |
| `perfboard/perfboard_links_Letter.pdf` | Underside links checklist, US Letter |
| `perfboard/wiring_diagram_Letter.pdf` | Schematic, US Letter landscape fit-to-page |
| `perfboard/export_pdfs.py` | PDF exporter (rsvg-convert + PyMuPDF) |
| `Euro_VCO_Build_Manual.pdf` | **Combined build-order manual (24 pp., US Letter)** — spec, BOM, panel, 1:1 perfboard pages, schematic, underside links, calibration |
| `perfboard/export_combined_pdf.py` | Combined-manual builder |
| `panel/generate_panel.py` | Parametric panel generator (source of truth for holes) |
| `panel/holes.json` | Hole/label table emitted by the generator |
| `panel/vco_10hp_panel.stl` | Printable panel |
