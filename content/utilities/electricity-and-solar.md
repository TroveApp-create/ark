# Electricity and Off-Grid Solar Power

> **Warning:** Household AC (110–240 volts) can kill. Big batteries can deliver hundreds of amps — enough to weld a wrench, start fires, and burn you badly even at 12 volts. Always disconnect power before working, never work on live wires, remove rings and watches, and fuse every circuit.

## The four numbers you need

| Quantity | Unit | Like water in a pipe |
|---|---|---|
| Voltage (V) | volts | Pressure |
| Current (I) | amps (A) | Flow rate |
| Resistance (R) | ohms (Ω) | How narrow the pipe is |
| Power (P) | watts (W) | How much work it does |

- **Ohm's law:** V = I × R
- **Power:** P = V × I (watts = volts × amps)
- **Energy:** watt-hours (Wh) = watts × hours. A 10 W light for 5 hours uses 50 Wh.

Example: a 60 W device on a 12 V battery draws 60 ÷ 12 = **5 amps**. On 120 V AC it draws only 0.5 A. Low voltage means high current, which needs thicker wire.

## A basic solar power system

**Solar panel → charge controller → battery → (fuse) → DC loads, and/or inverter → AC loads.**

1. **Solar panels** make DC power when in sunlight. Point them toward the equator (south in the Northern Hemisphere), tilted at roughly your latitude, with no shade — even a small shadow cuts output a lot.
2. **Charge controller** stops the battery overcharging. MPPT controllers get 10–30% more power than PWM ones. **Connect the battery to the controller first, then the panels** (and disconnect panels first) unless the manual says otherwise.
3. **Battery** stores energy. Lithium iron phosphate (LiFePO4) lasts thousands of cycles and can use ~80–100% of its capacity. Lead-acid is cheaper but should not be drained below about 50%, or it dies quickly; it also gives off hydrogen when charging, so keep it ventilated and away from sparks.
4. **Inverter** turns 12/24/48 V DC into household AC. Size it above your biggest load. "Pure sine wave" inverters are safe for all devices.
5. **Fuses or breakers** go on the **positive wire, as close to the battery as possible** (within about 18 cm / 7 in), sized to protect the wire.

## Sizing a system (worked example)

1. **List your daily use:**
   - LED lights: 5 × 5 W × 5 h = 125 Wh
   - Phone/radio charging: 30 Wh
   - Small fridge: ~400 Wh
   - Laptop / this Ark server: 10 W × 24 h = 240 Wh
   - **Total ≈ 800 Wh per day**
2. **Battery:** cover 2 cloudy days → 1,600 Wh. LiFePO4 at 12 V: 1,600 ÷ 12 ≈ **135 Ah** (round up to 150 Ah). Lead-acid would need about double.
3. **Panels:** divide daily use by the sun hours for your location in the worst season (often 2–5 "peak sun hours"), then add ~30% for losses. 800 ÷ 3 × 1.3 ≈ **350 W** of panels.

## Wire size

Thicker wire = less heat and less voltage loss. For 12 V systems keep the voltage drop under 3%. Rough guide for **12 V copper, about 3 m (10 ft) one-way**:

| Current | Wire size |
|---|---|
| up to 10 A | 14 AWG (2.5 mm²) |
| up to 20 A | 10 AWG (6 mm²) |
| up to 40 A | 8 AWG (10 mm²) |
| up to 60 A | 6 AWG (16 mm²) |
| battery ↔ inverter (1,000–2,000 W) | 2–2/0 AWG (35–70 mm²) |

Double the distance → go up a size or two. Use 24 V or 48 V for bigger systems: same power, half or a quarter of the current.

## Household AC safety basics

- Black/brown (or red) = hot; white/blue = neutral; green/bare/yellow-green = ground (US / EU colors).
- **Never backfeed** a house panel from a generator through an outlet ("suicide cord"). It can kill utility workers and you. Use a proper transfer switch or plug appliances directly into the generator.
- Run generators **outdoors, far from windows** — carbon monoxide kills.
- Test that a wire is dead with a tester **before** touching it, and test the tester on a known live circuit first.

For battery types, wiring battery banks in series and parallel, building a 12 V power box, packs from salvaged cells, and charging, see *Batteries and Power Banks*.

## Other power sources

- **Car:** an idling car charges its 12 V battery (60–100 A alternator). Use a 12 V inverter on the battery for small loads; run the engine periodically. Never run it in a closed garage.
- **Small wind and micro-hydro:** hydro gives power day and night if you have a stream with a drop; even a small flow and a few meters of drop can run lights.
- **Bicycle generator:** a fit person produces about 50–100 W — enough to charge phones and batteries, not to run a house.

For building wind turbines, micro-hydro, pedal generators and using engine generators safely, see *Power Generation*.

## Saving power

LED bulbs (5–10 W instead of 60), unplug "phantom" loads, use the sun for cooking (solar cooker) and hot water (black hose or tank in the sun), and run heavy loads at midday when the panels produce the most.
