# Power Generation: Solar, Wind, Micro-Hydro, Generators, Pedal Power, Thermoelectric and More

Every power source has a weakness: the sun sets, the wind drops, streams dry up, fuel runs out. The most reliable off-grid systems **combine two or more sources** feeding one battery bank. This guide explains how generators work, how to judge what your site can give, and how to build or set up **wind turbines, micro-hydro, pedal and hand generators, fuel-engine generators, car-based power, thermoelectric generators and steam**, and how to tie them together. For solar panels and household wiring see *Electricity and Off-Grid Solar Power*; for storing power see *Batteries and Power Banks*; for fuels see *Making Fuel for Generators and Engines*.

> **Safety:** Generators make enough current to kill. Treat every output above 50 V (and all AC) as deadly. **Never connect a generator to house wiring without a transfer switch** — power flowing back into grid lines ("backfeeding") electrocutes repair workers. **Engine generators make carbon monoxide** — a colorless, odorless gas that kills in minutes: run them **outdoors only**, at least 6 m (20 ft) from doors and windows, never in a garage, shed or porch. Spinning blades, belts and shafts take fingers off: guard them and stop them before working. Fall protection when working on towers.

## How a generator works

![How a generator works](/img/power/generator.svg)

Moving a **magnet past a coil of wire** pushes electricity through the wire. Every generator — in a power station, a car, a bicycle light or a wind turbine — is a magnet and coils with something turning the shaft.

- **Spin faster → more volts.** Stronger magnets and more turns of wire → more volts per turn.
- **Load → harder to turn.** The more current you draw, the harder the shaft pushes back. That's why pedaling a generator gets hard when you switch on a lamp.
- **AC or DC:** most generators make AC (alternating current). Car alternators and bicycle dynamos have built-in **rectifiers** (diodes) that turn it into DC for batteries. **Permanent-magnet DC motors** run backwards make DC directly.

**Motors that work as generators** (salvage them):

| Salvaged part | What it gives | Good for |
|---|---|---|
| **Treadmill motor** (permanent magnet DC, 90–180 V rated) | About 12–24 V at a few hundred rpm | Wind turbines, pedal generators, small hydro |
| **Cordless drill / scooter / e-bike hub motor** | 12–48 V depending on speed | Pedal and wind; e-bike hub motors are excellent and sealed |
| **Car / truck alternator** | 12–14 V, 40–150 A, but needs **1,000–2,000+ rpm** and a battery to "excite" the field | Engine-driven chargers, fast hydro |
| **Washing machine direct-drive motor** (e.g. "smart drive") | Low-speed AC — rectify to DC | Wind and hydro |
| **Bicycle hub dynamo** | 6 V, 3 W | Lights, slow phone charging |
| **Stepper motors** (printers) | A few volts, a few watts | Tiny chargers |

**Rule:** a generator needs a **charge controller** (or at least a diode and voltage limit) between it and the battery, so it doesn't overcharge the battery and so the battery doesn't run the generator as a motor when it stops.

## Planning: how much power do you need?

1. **List your loads** and daily watt-hours (see *Batteries and Power Banks*, "Sizing a battery bank"). A careful small household (LED lights, radio, phones, laptop, a small efficient fridge, a water pump) can live on **1–3 kWh a day**.
2. **Cut the load first.** Every watt saved is a watt you don't have to generate: LED lighting, cooking and heating with wood or the sun instead of electricity, hand tools, running big loads only when power is plentiful.
3. **Check what your site has:** sun hours, average wind speed, a stream with a drop, fuel supply, human labor.
4. **Combine** sources so one covers when another fails — e.g. solar in summer, wind in winter storms, a generator as backup.

![Typical output of each source](/img/power/outputs.svg)

## Solar power (the easiest source)

Solar panels have no moving parts, last 25+ years, and need almost no maintenance. They are the best starting point almost everywhere. A 400 W panel gives roughly **1–2 kWh a day** in good sun (much less in winter, cloud, or shade). See *Electricity and Off-Grid Solar Power* for panels, charge controllers, wiring and sizing. **Salvage panels** from roofs, road signs, garden lights and calculators; even cracked panels often still work (seal cracks with clear silicone).

## Wind power: building a small wind turbine

![Small wind turbine siting](/img/power/wind.svg)

**Is it worth it?** Wind power rises with the **cube** of wind speed — twice the wind gives eight times the power. Small turbines only make useful power where the **average** wind speed is at least **4–5 m/s (9–11 mph)**: coasts, open plains, hilltops and ridges. Signs of a good site: trees permanently bent by wind ("flagging"), steady breezes most days. In sheltered valleys and forests, wind is usually not worth the effort; use solar.

**Siting:** the turbine must be in **clean, smooth wind**: the bottom of the blades at least **9 m (30 ft) above anything within 150 m (500 ft)** — trees, buildings, hills. Turbines on rooftops or short poles get turbulent air and make little power and much noise.

**Building a small turbine (300–600 W):**

1. **Generator:** a permanent-magnet motor that gives your battery voltage at **low speed** (a few hundred rpm): treadmill motor, e-bike hub motor, washing-machine motor, or a homemade axial-flux alternator (coils of copper wire cast in resin between two steel disks of strong neodymium magnets — there are many free plans).
2. **Blades:** three blades. A simple method: cut a length of **200 mm (8 in) PVC pipe** lengthwise into curved strips and shape them into tapered blades (wide and steeply angled near the hub, narrow and flatter at the tip); or carve them from straight-grained wood (cedar, spruce), sealed with paint. Blade length 0.6–1.5 m for small turbines. **Balance** the rotor carefully (it must stay still in any position on a level axle) — an unbalanced rotor shakes itself apart.
3. **Hub:** a steel plate bolted to the generator shaft, blades bolted on with two bolts each.
4. **Tail and yaw:** the turbine mounts on a pipe that can **turn** on the tower top (a bearing or a greased pipe inside a larger pipe), with a **tail vane** to point it into the wind. Bring wires down through the pipe — and allow for twisting (slip rings, or untwist them now and then).
5. **Protection from high winds:** a **furling tail** (hinged at an angle so strong wind swings the rotor sideways out of the wind), and a **brake switch** that short-circuits the generator's output (this stops a permanent-magnet turbine).
6. **Charge controller with a dump load:** unlike solar, you **can't just disconnect** a wind turbine when the battery is full — unloaded, it overspeeds and can destroy itself. A **diversion controller** sends extra power to a **dump load** (a water-heater element or big resistor) instead.
7. **Rectifier:** if the generator makes AC, a bridge rectifier (rated for the current, on a heat sink) turns it into DC.

**Vertical-axis "Savonius" turbine:** two halves of a steel drum, offset and mounted on a vertical shaft. Easy to build, works in any wind direction, very tough — but low output. Good for pumping water or a trickle charge.

**Towers:** a **tilt-up tower** (steel pipe hinged at the base, held by guy wires to anchors at 3–4 directions) lets you lower the turbine to the ground for repairs — never climb a homemade tower. Anchors set deep in concrete or screwed earth anchors; guy wires with turnbuckles and clamps. Stay well clear of the fall zone when raising or lowering.

**Water pumping:** a windmill can drive a piston pump directly with no electricity — the classic farm windmill.

## Micro-hydro (water power)

![Micro-hydro system](/img/power/hydro.svg)

Water power runs **24 hours a day**, so a small hydro system often gives **more energy than a much bigger solar or wind system**. You need **head** (vertical drop) and **flow** (water volume).

**Power (watts) ≈ 5 × head (m) × flow (liters per second)** (this already allows for about 50% overall efficiency).
Example: 10 m head and 5 L/s → about 250 W, all day and night → **6 kWh a day**.

**Measure the head:** with a long clear hose filled with water — hold one end at the intake water surface and walk downhill; when water starts to flow out of the low end, measure how far below the high end it is; repeat in steps. Or use a level and measuring pole in steps down the slope. Or a pressure gauge on a pipe full of water: 1 bar (14.5 psi) = 10 m of head.

**Measure the flow** (in the dry season — that's your minimum):
- **Bucket method** (small streams): block the stream with a board or sandbags so it all pours through a pipe; time how long it takes to fill a bucket of known size. 20 L in 4 seconds = 5 L/s.
- **Float method** (larger streams): find a straight, even stretch; measure the average width and depth (cross-section area in m²); time a floating stick over 10 m to get speed in m/s. Flow (m³/s) = area × speed × 0.8. ×1,000 for L/s.
- **Use only part of the stream** — leave enough water for fish, animals and people downstream. Respect others' water rights.

**Parts of the system:**

1. **Intake:** a small dam or a pipe set into the stream, with a **screen** (mesh) to keep out leaves, sand and fish, and ideally a settling basin to let sand drop out before the pipe.
2. **Penstock:** the pipe carrying water down to the turbine. Use the **biggest pipe you can afford** — friction in a small pipe wastes head. Keep water speed in the pipe under about 2–3 m/s. PVC or HDPE (polyethylene) pipe, buried or supported against movement, with an air vent at the top.
3. **Turbine:**
   - **Pelton wheel** (cups hit by a jet from a nozzle): for **high head (over 10–15 m), low flow** — the most common micro-hydro turbine. Small ones can be made from cut spoons or cast/3D-printed cups on a disk, or bought cheaply.
   - **Turgo:** similar, handles more flow.
   - **Crossflow (Banki):** a drum of curved blades; medium head (5–50 m), larger flow; can be built in a home workshop from steel pipe sections.
   - **Propeller / Kaplan:** very low head (2–5 m), large flow.
   - **Waterwheel:** overshot (water poured on top) for 2–10 m head; slow and powerful — good for driving machines (grinding, sawing, pumping) directly; needs gearing for electricity.
4. **Generator:** a permanent-magnet alternator matched to the turbine speed, or a car alternator with belt gearing.
5. **Controller:** like wind, use a **load diversion** controller with a dump load (a water or air heater) so the turbine always has a load.
6. **Long distance to the house:** send power at a higher voltage (48 V+ or AC) and use thick wire — low-voltage DC loses a lot over long runs.

**Without much head:** an **undershot waterwheel** or a submerged "stream engine" in a fast current can still give tens of watts.

## Pedal power: bicycle generator and hand crank

A fit person can produce about **75–100 W** for an hour, and 200–300 W for a few minutes. That's enough to charge phones, radios and lights, run a small fan, and top up a power box — but not to run a house. Pedal power is best used **directly for mechanical work**: grinding grain, pumping water, washing clothes, sharpening tools.

**Bicycle generator:**

1. Put a bicycle on a **trainer stand** (or build a stand that lifts the back wheel).
2. Drive a **permanent-magnet DC motor** (treadmill, scooter or e-bike motor) from the tire with a **friction roller**, or better, take off the tire and run a **belt** from the rim to a pulley on the motor.
3. Wire: motor → **diode** (so the battery can't drive the motor) → charge controller → 12 V battery. A cheap **voltmeter and ammeter** let you see the output.
4. Charge the **battery**, then run devices from the battery — pedal output is too uneven for electronics.

**Hand crank:** car alternators and small DC motors with a crank and gears; small crank radios and flashlights are worth keeping.

## Engine generators

Gasoline, diesel and propane generators give **lots of power on demand** — the best backup for cloudy, windless weeks and heavy loads (welders, power tools, deep well pumps). Their weaknesses: fuel supply, noise, maintenance, and carbon monoxide.

**Choosing and sizing:**

- **Inverter generators** (1–3 kW) are quiet, use much less fuel at light load, and give clean power for electronics. Best for charging batteries and household loads.
- **Conventional generators** (3–10 kW) for heavy tools and motors.
- **Motors need 2–3 times their running watts to start** (fridges, pumps, compressors) — size for the biggest starting load.
- **Diesel** engines last much longer and use less fuel, and can run on biodiesel or filtered vegetable oil blends (see *Making Fuel*). **Propane/natural gas** stores for years without going stale; conversion kits exist for gasoline generators. **Wood gas** and **biogas** can run converted gasoline generators.

**Using a generator efficiently:** the best way is to **charge your battery bank** with a big battery charger while the generator runs near its full rated load — then switch it off and run everything from the batteries. A generator idling for hours at light load wastes fuel and builds carbon.

**Fuel use (rough):** a 2 kW inverter generator uses about 0.5–1.2 L/hour; a 5 kW conventional generator about 1.5–2.5 L/hour at half load.

**Maintenance:**
- Change the **oil** after the first 5–10 hours (break-in), then every **50–100 hours**.
- Clean or replace the **air filter**; check the **spark plug**.
- **Stabilize stored gasoline**, or drain the carburetor before storage (stale fuel gums it up).
- **Run it monthly** under load for 20–30 minutes.
- Keep spare spark plugs, oil, filters, and a recoil starter rope.

**Connecting to a house:** **only through a transfer switch or interlock** that disconnects the house from the grid first. Otherwise use heavy extension cords to individual appliances.

## Car and truck power

- **Inverter on the car battery:** a 150–300 W inverter plugged into the 12 V socket, or a larger one wired directly to the battery with thick cables and a fuse. **Run the engine** while using more than about 100 W, or the battery will be too flat to start the car.
- An idling car uses about **0.5–1 L of fuel per hour** and its alternator gives about 500–1,500 W — an expensive generator, but useful in an emergency.
- **Never idle a car in a garage** or enclosed space (carbon monoxide); in snow, keep the exhaust pipe clear.
- **Small engine + car alternator battery charger:** a lawnmower or go-kart engine (3–6 hp) driving a car alternator by a belt, geared so the alternator turns 2–3 times faster than the engine, makes a 40–100 A, 12 V charger that uses little fuel. Wire the alternator's sense/ignition wire to the battery through a switch to excite it.

## Thermoelectric generators (stove power)

**Thermoelectric (Peltier/TEG) modules** make electricity from a difference in temperature: one side hot, the other cool. On a woodstove a module with a heat sink gives **5–15 W** — enough for an LED light, a phone or a stove-top fan, with no moving parts.

- Clamp the module between the stove top (or a metal plate) and a **heat sink with a fan** or a **water-cooled block** — the bigger the temperature difference, the more power.
- Use modules rated for high temperature (bismuth telluride TEG modules up to about 250–300 °C on the hot side).
- Output goes through a DC-DC converter to give steady 5 V for USB.

## Steam, Stirling and other engines

- **Steam engines** can run on any fuel (wood, crop waste) and drive generators or machines. But **boilers explode** with deadly force if built badly or run without water or a working safety valve. Only use proper pressure-rated boilers, with a safety valve, water gauge and pressure gauge — never a sealed tank.
- **Stirling engines** run from any outside heat with no explosion risk, are quiet, but give little power for their size (small ones a few watts to hundreds of watts).
- **Biogas** from manure and food waste can run a converted generator or cook — see *Making Fuel*.

## Combining power sources (hybrid systems)

The most reliable system connects every source to **one battery bank**, each through **its own charge controller**:

- Solar → MPPT solar charge controller → battery
- Wind or hydro → diversion (dump load) controller → battery
- Generator → battery charger → battery
- Pedal → diode + small controller → battery

All the loads run from the battery (DC loads through a fuse block, AC loads through one inverter). Set the controllers so they don't fight: the free sources (sun, wind, water) charge first; the generator only starts when the battery falls low (some inverter-chargers can start it automatically).

**DC or AC?** Small systems (under about 1 kW) are simplest with **12 V or 24 V DC** and an inverter for the few AC devices. Bigger systems and long distances work better at **48 V** or with AC.

## Practice: check what you learned

1. What happens to wind power when the wind speed doubles?
2. How high should a wind turbine's blades be?
3. Why must a wind or hydro turbine have a dump load instead of just being disconnected when the battery is full?
4. Estimate the power from a stream with 20 m of head and 3 L/s of flow.
5. Which turbine suits high head and low flow?
6. How much power can one person produce by pedaling for an hour?
7. Why must a generator never be plugged into house wiring without a transfer switch?
8. What is the most fuel-efficient way to use an engine generator in an off-grid system?
9. Why do motors need a bigger generator than their running watts suggest?

:::answers
1. It rises eight times (power goes with the cube of wind speed).
2. At least 9 m (30 ft) above anything within 150 m (500 ft).
3. Without a load the turbine overspeeds and can destroy itself; the dump load keeps it loaded.
4. 5 × 20 × 3 = about 300 W (about 7 kWh a day).
5. A Pelton wheel (or Turgo).
6. About 75–100 W.
7. Power can flow back into the grid lines and electrocute line workers (and damage the generator).
8. Run it near full load charging the battery bank, then switch it off and run loads from the batteries.
9. Motors draw 2–3 times their running power for a moment when starting.
:::
