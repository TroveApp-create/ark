# Batteries and Power Banks: Battery Banks, Series and Parallel, Power Boxes, Salvaged Cells, and Charging

Solar panels, generators and wind turbines only make power while the sun shines, the fuel lasts or the wind blows. **Batteries store it** so you have light, radio, phone charging and pumps at night and on bad days. This guide covers which batteries to use, how to wire them into a bank, how to build a portable 12-volt **power box**, how to make packs from **salvaged laptop and tool cells**, and how to charge and look after them so they last for years. For solar panels, wire sizes and household wiring, see *Electricity and Off-Grid Solar Power*.

> **Warning:** Batteries hold a lot of energy. A short circuit (+ touching – through a wrench, ring, watch strap or loose wire) can weld metal, start a fire, or make a lead-acid battery explode in your face. **Take off rings and watches**, use insulated tools, cover terminals, and put a **fuse** on every positive wire. Lead-acid batteries give off **explosive hydrogen** while charging and contain **acid** — ventilate, no sparks or flames nearby, wear eye protection. Damaged lithium cells can burst into a fire that is very hard to put out.

## Battery basics: volts, amp-hours and watt-hours

- **Volts (V)** — the electrical "pressure." Devices are built for a voltage (12 V lights, 5 V USB). Wrong voltage destroys them or does nothing.
- **Amp-hours (Ah)** — how much charge a battery holds. 100 Ah could, in theory, give 5 amps for 20 hours.
- **Watt-hours (Wh)** — the real **energy**: **Wh = V × Ah**. A 12 V 100 Ah battery holds 1,200 Wh. Use watt-hours to compare batteries of different voltages.
- **Depth of discharge (DoD)** — how much of the capacity you use before recharging. Batteries last far longer if you **don't drain them flat**.
- **State of charge (SoC)** — how full it is, 0–100%.

**How long will it run?** Usable Wh ÷ device watts = hours. Example: a 12 V 100 Ah lead-acid battery used to 50% gives 600 Wh. A 10 W LED light runs about 60 hours; a 60 W laptop about 9 hours (less after inverter losses).

## Which battery to use (types of batteries)

| Type | Cell volts | Use down to | Lifetime (cycles) | Notes |
|---|---|---|---|---|
| **Flooded lead-acid** (golf cart, forklift, "deep cycle") | 2.0 | 50% | 500–1,500 | Cheapest, tough, needs topping up with distilled water and ventilation. Heavy. |
| **AGM / gel lead-acid** | 2.0 | 50% | 400–1,000 | Sealed, no water to add, can be used indoors with some ventilation. Damaged by overcharging. |
| **Car starting battery** | 2.0 | 80–90% (only light use) | 50–200 deep cycles | Made for short huge bursts. Dies fast if drained deeply, but fine for light loads in an emergency. |
| **LiFePO4** (lithium iron phosphate) | 3.2 | 10–20% | 2,000–6,000 | Best choice if you can get it: light, long life, safe chemistry. Needs a BMS. **Never charge below 0 °C.** |
| **Li-ion** (18650 cells, laptops, power tools, e-bikes) | 3.6–3.7 | about 3.0 V per cell | 300–1,000 | Very common to salvage. Needs careful handling and a BMS. Fire risk if abused. |
| **NiMH** (rechargeable AA/AAA) | 1.2 | 1.0 V per cell | 500–1,000 | For flashlights, radios, toys. Use a smart charger. |
| **Alkaline** (regular AA) | 1.5 | — | not rechargeable | Don't try to recharge: they leak and can burst. |

**Rule of thumb:** for a home bank, **LiFePO4** if you can get it, otherwise **6 V golf-cart batteries** wired in series. Use car batteries only for small, light loads, and salvaged Li-ion cells for small packs and power banks.

## Wiring batteries in series and parallel (battery bank)

![Series and parallel battery wiring](/img/battery/series-parallel.svg)

- **Series** (+ of one to – of the next): **volts add**, amp-hours stay the same. Two 12 V 100 Ah → 24 V 100 Ah. Two 6 V golf-cart batteries → 12 V. Four LiFePO4 cells (3.2 V) → 12.8 V.
- **Parallel** (+ to +, – to –): **amp-hours add**, volts stay the same. Two 12 V 100 Ah → 12 V 200 Ah.
- **Series-parallel:** make series strings of the right voltage, then join the strings in parallel. Four 6 V batteries → two 12 V strings → 12 V bank with double the Ah.

**Rules for a healthy bank:**

1. Use batteries of the **same type, size, brand and age**. One weak battery drags the whole bank down and gets overcharged or overdrained.
2. **Charge each battery fully on its own** before joining them, so they start equal.
3. In parallel, take the **+ output from the first battery and the – output from the last** (diagonal wiring), so every battery carries the same share. Use the **same length and size** of cable for each link.
4. Keep parallel strings to **three or fewer** if possible; more strings are harder to keep balanced.
5. Use thick, short cables with crimped lugs, tighten terminals well, and coat them with petroleum jelly or grease against corrosion.
6. Put a **fuse** on the main positive cable, as close to the battery as possible (within about 18 cm / 7 in).

**Choosing bank voltage:** 12 V for small systems (under about 1,500 W of inverter), **24 V** for medium, **48 V** for large. Higher voltage means lower current, thinner cables and less loss.

## Sizing a battery bank

1. **Add up daily use** in watt-hours: each device's watts × hours per day. Example: lights 40 W × 5 h = 200 Wh, radio 10 W × 4 h = 40 Wh, phones 4 × 10 Wh = 40 Wh, fridge 300 Wh → **580 Wh/day**.
2. **Days without sun** you want to cover (autonomy): 2 days → 1,160 Wh.
3. **Divide by usable fraction:** lead-acid 0.5, LiFePO4 0.8. Lead-acid: 1,160 ÷ 0.5 = **2,320 Wh**. LiFePO4: 1,160 ÷ 0.8 = **1,450 Wh**.
4. **Divide by bank voltage** to get amp-hours: 2,320 ÷ 12 = **about 195 Ah lead-acid** (e.g. two 6 V 200 Ah golf-cart batteries in series, or two 12 V 100 Ah batteries in parallel). LiFePO4: 1,450 ÷ 12.8 = **about 115–120 Ah**.
5. Add 10–20% for inverter losses and cold weather.

## How to build a 12-volt power box

![12-volt power box layout](/img/battery/power-box.svg)

A power box is a portable battery with outlets — a home-made "solar generator." It runs lights, radios, fans, phone chargers and small tools, and charges from solar, a car or a generator.

**Parts:**

- **Battery:** 12 V LiFePO4 (20–100 Ah) is ideal; an AGM or deep-cycle battery works but is heavy.
- **Box:** a sturdy plastic tool box, ammo can (line it with plastic so nothing touches metal), or a wooden box. Drill air holes. For flooded lead-acid, use a vented battery box outdoors or vented to the outside.
- **Main fuse** at the battery positive: about 1.25 × the biggest total current the box will draw (e.g. 40 A for a box running a 300 W inverter plus lights).
- **Main switch** (battery disconnect switch).
- **Fuse block** (blade fuses) for the small outlets.
- **Outlets:** 12 V car-style sockets, USB charger modules (12 V → 5 V), screw terminals or Anderson connectors for heavy loads.
- **Charge controller** (PWM or MPPT) for a solar panel input, set to your battery type.
- **Battery meter:** a cheap voltmeter at least; a shunt-type meter that counts amp-hours in and out is much better.
- **Inverter** (optional) for AC devices: pure sine wave if possible. Keep it small — 150–300 W for a small box.
- Wire: red for +, black for –, sized for the current (see the wire table in *Electricity and Off-Grid Solar Power*). Crimp lugs, heat-shrink, cable ties.

**Steps:**

1. Mount the battery so it can't slide (straps or blocks). Cover the terminals while you work.
2. Fit the **main fuse** on the positive terminal, then the main switch.
3. Run positive and negative to a pair of **bus bars** (or terminal posts). Everything else connects there.
4. Connect the **charge controller**: battery side first, then the panel side (always this order; disconnect in reverse).
5. Connect the fuse block and wire each outlet through its own fuse sized for its wire (5–15 A for sockets and USB).
6. Connect the inverter with **short, thick cables** and its own fuse (a 300 W inverter draws about 30 A at 12 V; a 1,000 W one draws about 100 A).
7. Mount the meter where you can see it. Label everything.
8. Test: check voltage at each outlet with a multimeter, run a small load, and feel cables and fuses after 30 minutes — anything warm needs thicker wire or a better connection.

**Charging the box:** from a solar panel through the charge controller; from a car with a **DC-DC charger** (best) or a 12 V socket and a small charge controller; or from mains/generator with a proper battery charger for your battery type.

## Making a battery pack from salvaged 18650 cells

![3S3P pack from salvaged 18650 cells](/img/battery/salvaged-pack.svg)

Old laptop batteries, power tool packs, e-bike packs, power banks and vape pens hold **18650** (18 mm × 65 mm) and similar lithium-ion cells. Often only one cell in a pack is bad; the rest are usable.

> **Lithium cell safety:** Work on a metal tray or stone, away from anything that burns, with a bucket of sand nearby. Never puncture, crush, or short a cell. A cell that is **swollen, dented, leaking, hot, or smells sweet** goes outside in sand or salt water and is disposed of. Never leave lithium cells charging unattended or overnight in the house until you trust the pack.

**1. Take the pack apart.** Cut the plastic case carefully along the seams with snips — never stab into it. Cut the nickel strips between cells with flush cutters, **one cut at a time**, so you never short a group. Peel off the strips with pliers.

**2. Check each cell's voltage.**

- **Above 3.0 V:** good to test.
- **2.0–3.0 V:** may be OK. Recover it slowly at a low current (0.1 A or less) up to 3.0 V, then charge normally. Watch it: if it gets warm, discard it.
- **Below 2.0 V** (or 0 V) after sitting a long time: **discard**. Internal damage makes these cells likely to short and catch fire later.

**3. Charge and test capacity.** Use a lithium charger that measures capacity (a hobby/"smart" charger), or charge to 4.2 V and discharge through a known load while timing it. Write the capacity in mAh on each cell with a marker. Good laptop cells are often 1,800–3,000 mAh; discard cells under about 60–70% of their original rating.

**4. Self-discharge test.** Charge to 4.2 V and leave for **two weeks**. Cells that drop below about 4.1 V have internal leakage: **discard them**. They are the ones that cause fires.

**5. Plan the pack.**

- **Series (S)** sets the voltage: each cell is 3.7 V nominal, 4.2 V full, 3.0 V empty.

| Series cells | Nominal | Full | Empty | Good for |
|---|---|---|---|---|
| 1S | 3.7 V | 4.2 V | 3.0 V | USB power bank (with a boost board) |
| 3S | 11.1 V | 12.6 V | 9.0 V | "12 V" lights, radios, fans |
| 4S | 14.8 V | 16.8 V | 12.0 V | 12 V devices that tolerate 16.8 V, tools |
| 7S | 25.9 V | 29.4 V | 21 V | 24 V systems, e-bikes |
| 10S / 13S | 36 / 48 V | 42 / 54.6 V | 30 / 39 V | e-bikes, inverters |

- **Parallel (P)** sets capacity and current: more cells per group = more mAh and more amps. Aim for every **parallel group to have the same total capacity** (mix and match cells so each group adds up within about 1–2%).

**6. Join the cells.** First bring **all cells to the same voltage** (within 0.05 V) before connecting them in parallel. The best method is a **spot welder** with nickel strip. Soldering directly to cells can damage them; if you must, scuff the end, use flux, a **hot** iron (60 W+) and touch for 2–3 seconds only. Plastic **cell holders** with screws are a good no-weld option for small packs.

**7. Add a BMS (battery management system).** A small protection board matched to your series count (e.g. "3S 20A"). It stops overcharge, over-discharge and short circuits, and balances the groups. Connect **B–** to the pack negative, the balance wires to the joint between each group in order, and B+ to the pack positive. Never use a lithium pack without one.

**8. Finish.** Fish paper or cardboard insulating rings on the + ends, wrap in Kapton tape, then heat-shrink or a sturdy box. Add a main fuse. Charge with a charger set for the right full voltage (4.2 V × series cells).

## How to charge batteries properly

![Charging stages: bulk, absorption, float](/img/battery/charging.svg)

A good charger or solar charge controller charges in stages:

1. **Bulk:** full current until the voltage reaches the absorption voltage.
2. **Absorption:** holds that voltage while the current slowly drops; the battery fills the last 20%.
3. **Float:** a lower voltage that keeps a lead-acid battery full without boiling it.

**Charging voltages for a 12 V battery (at 25 °C):**

| Battery | Absorption | Float | Notes |
|---|---|---|---|
| Flooded lead-acid | 14.4–14.8 V | 13.5–13.8 V | Equalize at about 15.5 V for 2–3 h once a month |
| AGM | 14.2–14.6 V | 13.4–13.6 V | Never equalize unless the maker says so |
| Gel | 14.0–14.2 V | 13.5–13.8 V | Damaged by high voltage |
| LiFePO4 | 14.2–14.6 V | 13.4–13.6 V or none | Don't charge below 0 °C |
| Li-ion 3S / 4S | 12.6 / 16.8 V | none | Stop when the current drops to about 1/20 of capacity |

- **Charge current:** lead-acid about 10–20% of the Ah rating (10–20 A for 100 Ah). LiFePO4 up to 50%. Salvaged Li-ion cells about 0.5 A per cell, gently.
- **In cold weather** lead-acid needs about 0.3 V more (per 12 V battery) for every 10 °C below 25 °C; most controllers do this with a temperature sensor.
- **Lead-acid must be fully charged often** (at least weekly). Leaving it half-charged causes **sulfation**, which slowly kills it.

**Other ways to charge with no grid:**

- **Car or truck:** a **DC-DC charger** or a battery isolator from the starter battery while the engine runs; or jumper cables for a short top-up (engine running, at fast idle).
- **Generator:** a mains battery charger, or the generator's 12 V output (often weak and unregulated — watch the voltage).
- **Bicycle, wind or water power:** a DC motor or alternator through a charge controller (see the *Power generation* guide when it's added).
- **Hand-crank and small USB solar** panels for phones and power banks.

## Checking state of charge (how full is it?)

Measure **resting voltage**: the battery with nothing charging or using it for at least 2–4 hours (or overnight).

| State of charge | 12 V lead-acid | 12 V LiFePO4 | One Li-ion cell |
|---|---|---|---|
| 100% | 12.7 V+ | 13.4–13.6 V | 4.2 V |
| 75% | 12.4 V | 13.3 V | 3.95 V |
| 50% | 12.2 V | 13.2 V | 3.75 V |
| 25% | 12.0 V | 13.0 V | 3.6 V |
| Empty | 11.8 V or less | 12.0 V or less | 3.0 V |

LiFePO4 voltage stays almost flat between 20% and 90%, so voltage only tells you "nearly full" or "nearly empty" — a **shunt meter** that counts amp-hours is much more accurate.

**Hydrometer (flooded lead-acid only):** draw electrolyte from each cell. Specific gravity 1.265 = full, 1.225 = 75%, 1.190 = 50%, 1.155 = 25%, 1.120 = empty. A cell that reads 0.050 lower than the others is failing.

## Battery care, storage and reviving old batteries

**Lead-acid:**

- Keep them **fully charged**. Recharge after every use if you can.
- Check flooded batteries' water monthly; top up with **distilled or clean rain water only** (never tap water, never acid) after charging, to about 6 mm (¼ in) above the plates.
- Clean terminals with **baking soda and water**; rinse; dry; grease.
- In storage, charge every 1–3 months. A **charged battery won't freeze until about –50 °C**; a flat one freezes around –7 °C and cracks.
- **Reviving a sulfated battery:** charge slowly at a low current (2–5% of Ah) for 24–48 hours, then equalize (flooded only) at 15.5 V for a few hours while watching the temperature (stop if above 50 °C). A desulfating "pulse" charger can help. If it still won't hold a charge, its plates are worn out — save it for recycling the lead.

**Lithium (LiFePO4 and Li-ion):**

- Store at **40–60% charge** (Li-ion about 3.7–3.8 V per cell), in a cool place, in a metal box or on stone.
- Don't charge below 0 °C or above about 45 °C.
- Avoid keeping Li-ion at 4.2 V for long periods; charging to 4.0–4.1 V doubles its life.
- Check stored packs every few months; recharge any cell group below 3.3 V (Li-ion) or 3.0 V (LiFePO4).

**NiMH:** charge with a smart charger. Store charged. "Low self-discharge" (LSD) types hold charge for a year.

## Battery fires, acid spills and dead batteries

- **Acid on skin or eyes:** flush with lots of clean water for 15+ minutes. **Spills:** cover with baking soda until it stops fizzing, then clean up.
- **A lead-acid battery that hisses, bulges or smells of rotten eggs** while charging is overcharging: turn off the charger, ventilate, keep sparks away.
- **Lithium fire:** get people away — the smoke is toxic. If you can do it safely, throw the pack outside or into a metal bucket of sand. **Large amounts of water** cool the cells and stop the fire spreading (water is OK on lithium-ion batteries); smothering with sand works for small packs. It may reignite hours later: leave it outside in water or sand for a day.
- **Dead batteries:** lead-acid batteries are almost all lead and acid — keep them for recycling, casting (see the bullet-casting guide for safe lead handling) or trade; never bury or burn them. Tape the terminals of dead lithium cells and store them in sand.

## Making a power bank for phones (USB power from batteries)

- **Simplest:** a car USB charger plugged into the power box's 12 V socket, or a "12 V to 5 V USB" buck converter module wired through a fuse.
- **Pocket power bank from salvaged cells:** 1S (all cells in parallel, matched and at equal voltage), a **TP4056-type charging board with protection** (or a "power bank board" that charges and boosts to 5 V), in a box. 4 good 18650 cells (about 10,000 mAh at 3.7 V) charge a typical phone 2–3 times.
- **Repairing a power bank:** most die from one bad cell or a broken USB socket. Open it, test cells as above, replace with matched cells.

## Practice: check what you learned

1. What do you get if you wire two 12 V 100 Ah batteries in series? In parallel?
2. How many watt-hours does a 12 V 100 Ah lead-acid battery hold, and how many should you actually use?
3. Why should the main fuse be close to the battery?
4. A salvaged 18650 cell reads 1.4 V after sitting in a drawer for two years. What do you do with it?
5. What is the self-discharge test, and why does it matter?
6. What resting voltage means a 12 V lead-acid battery is half full?
7. Why must you never charge a LiFePO4 battery below 0 °C?
8. How do you neutralize spilled battery acid?
9. You need about 600 Wh per day for 2 days with LiFePO4 at 12.8 V. Roughly what size bank?

:::answers
1. Series: 24 V 100 Ah. Parallel: 12 V 200 Ah. Both store 2,400 Wh.
2. 1,200 Wh total; use only about half (600 Wh) to keep it healthy.
3. So that a short anywhere in the cable is protected — an unfused cable can carry enough current to start a fire.
4. Discard it safely (below 2.0 V after long storage is likely damaged and a fire risk).
5. Charge to 4.2 V and wait two weeks; cells that fall below about 4.1 V leak internally and can overheat. Throw them out.
6. About 12.2 V (after resting for a few hours with nothing connected).
7. Charging below freezing plates lithium metal inside the cells, which permanently damages them and can cause internal shorts.
8. Cover it with baking soda until it stops fizzing, then clean up and rinse.
9. 600 × 2 = 1,200 Wh; ÷ 0.8 = 1,500 Wh; ÷ 12.8 V ≈ 117 Ah — about a 120 Ah battery.
:::
