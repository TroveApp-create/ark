# Radio Control: RC Cars, Boats, Planes, and Remote Switches

Radio control lets you drive, steer, or switch things from a distance with no wires: a scout car to look down a road, a boat to carry a line across a river, a pump switched on from the house, a gate opened from the porch. It's also a great way to teach kids electronics. This guide explains **how RC systems work**, **every part and how to wire it**, **battery safety**, **building and repairing** an RC vehicle, **building your own transmitter and receiver** with Arduinos, and **wireless switches**. How radio waves themselves work is in *Radios*.

## How an RC system works

![The parts of an RC car and how they connect](/img/rc/rc-system.svg)

1. The **transmitter** (the handheld controller) reads your sticks or wheel and sends their positions many times a second over radio, today almost always at **2.4 GHz**.
2. The **receiver** in the vehicle decodes them into separate **channels** — one per control (steering, throttle, and more on planes and boats).
3. Each channel drives an **actuator**: a **servo** (moves to a position — steering, rudders) or an **ESC** (electronic speed controller — runs a motor at the speed you ask).
4. A **battery** powers everything. The ESC usually has a **BEC** (battery eliminator circuit) that supplies 5–6 V to the receiver and servos through the receiver's plugs.

**Binding:** a 2.4 GHz transmitter and receiver must be **paired** once so they only listen to each other. Usually: power the receiver with its bind plug inserted (or button held) until its light flashes, then turn on the transmitter while holding its bind button. The manual for each brand differs; most cheap systems follow this pattern.

**Failsafe:** set what happens if the signal is lost — for cars and boats, **throttle to neutral (stop)**. Set it by holding the controls where you want them and pressing the bind/failsafe button (per the manual). Always test it by switching the transmitter off with the wheels off the ground.

## The signal: how a servo knows where to go

![Servo pulse widths and positions](/img/rc/servo-signal.svg)

Every standard servo and ESC understands the same simple signal: a pulse every 20 milliseconds, between **1.0 ms (one end)** and **2.0 ms (the other end)**, with **1.5 ms = center / stop**. That's why parts from different brands mix and match, and why an Arduino can control them directly.

![Servo wire colors](/img/rc/servo-wires.svg)

## The parts

### Servos

- **Size and torque** are listed in kg·cm (or oz·in): a 1:10 scale car needs about 10 kg·cm; a small plane 1.5–3 kg·cm.
- **Metal gears** survive crashes; plastic gears strip.
- **Testing:** plug into the steering channel and move the stick — it should move smoothly without buzzing. A servo that jitters or buzzes at rest may be strained (adjust the linkage) or worn out.
- **Continuous-rotation servos** spin like a motor instead of moving to a position — useful for small robots and winches.

### Motors

- **Brushed motors:** two wires, simple, cheap; reverse the wires to reverse direction. Brushes wear out after many hours.
- **Brushless motors:** three wires, much more powerful and efficient, almost no wear. Need a brushless ESC. Swap any two of the three wires to reverse direction.
- **kV rating** (brushless) = rpm per volt with no load. High kV = fast, less torque (racing); low kV = slower, more torque (crawlers, big props).

### ESCs (speed controllers)

- Match the ESC to the motor type (brushed or brushless) and its current rating to the motor (buy higher, not lower).
- **Calibrate** a new ESC so it knows your transmitter's range: typically turn on the transmitter, hold full throttle, turn on the ESC, wait for beeps, go to full brake/reverse, wait, then neutral. (Follow its manual.)
- Many car ESCs have **LiPo cutoff** — turn it on if using LiPo batteries.

### Batteries

- **NiMH** packs (6–7 cells, 7.2–8.4 V): tough, safe, heavier.
- **LiPo** packs: light and powerful, but **dangerous if misused**:

![Safe LiPo voltages](/img/rc/lipo-voltages.svg)

- Never puncture, crush, or short a LiPo. Never charge one unattended or on anything flammable; a LiPo charging bag or a metal box with sand is wise.
- **Storage:** about 3.8 V per cell (most chargers have a "storage" mode), cool and dry.
- **Connectors:** match battery and ESC plugs (Deans/T-plug, XT60, Traxxas, Tamiya). Solder a new plug on with heat-shrink tubing if needed (see *Soldering*). **Never let the red and black wires touch.**

## Building an RC car from parts

You can build a working RC car from a toy car body, scrap wood or plastic, and salvaged parts.

1. **Chassis:** a flat, stiff base (plywood, plastic sheet, aluminum) about 30 × 15 cm for a starter.
2. **Rear drive:** a motor driving the rear axle through gears or a belt. Salvage a gearbox from a toy, a cordless drill (good torque!), or a windshield wiper motor for a heavy, slow utility cart. Gear it **down** (small gear on the motor, big gear on the axle) for torque.
3. **Front steering:** two pivoting front wheels joined by tie rods to a servo:

![Steering linkage from servo to wheels](/img/rc/steering.svg)

4. **Electronics:** mount the receiver high and away from the motor (reduces interference), run its antenna wire straight up in a plastic tube — **never cut or coil the antenna**. Secure the battery with a strap.
5. **Wire:** battery → ESC → motor; ESC and steering servo plug into receiver channels (usually ch2 throttle, ch1 steering).
6. **Test with the wheels off the ground:** check steering direction (use the transmitter's **reverse** switch if backwards), throttle direction, and failsafe.

**Tracks for rough ground:** a tank-style chassis with two motors (one per side) steers by running them at different speeds; use a **mixing** setting ("tank mix" or "elevon") on the transmitter, or a dual ESC.

### Useful utility builds

- **Scout car with a camera:** a small action camera or old phone recording video on the car, to look down roads or under structures safely.
- **Bait boat / line carrier:** a small boat to run a light line across a river or pond, then pull a heavier rope across.
- **Garden cart:** a wiper-motor or wheelchair-motor cart carrying firewood or water cans over flat ground.

## Repairing RC vehicles

| Problem | Check |
|---|---|
| Nothing works | Battery charged? Switch on? Transmitter batteries? Re-bind receiver |
| Steering works, no throttle | ESC switch, ESC plugged into the right channel, ESC calibration, motor wires, burnt motor smell |
| Glitches, loses control | Antenna damaged or near metal/carbon; low transmitter battery; receiver too near the motor; add a capacitor across brushed motor terminals (0.1 µF) |
| Servo buzzes, gets hot | Linkage binding or at full lock — adjust end points; stripped gears |
| Motor runs but car slow | Gear mesh too tight or loose; stripped spur gear; dragging wheel bearings |
| Short run time | Battery worn or wrong type; drag in the drivetrain |

Keep spares of spur and pinion gears, servo horns, wheel nuts, bearings, and a spare servo.

## Building your own transmitter and receiver

When no commercial RC gear is available, two **Arduino** boards (or any small microcontrollers) and two cheap **nRF24L01** radio modules make a complete system with ranges of 100 m to over 1 km (with the antenna versions).

![DIY remote control with two Arduinos](/img/rc/diy-link.svg)

**Transmitter side:** read the joystick's two potentiometers with `analogRead()` (0–1023), pack the values into a small message, and send it 20–50 times per second with the RF24 library.

**Receiver side:** listen for messages; convert each value to a pulse with the **Servo** library — `servo.writeMicroseconds(map(value, 0, 1023, 1000, 2000))` — on a pin connected to the servo signal wire and another to the ESC. **If no message arrives for half a second, set the throttle to 1500 µs (stop): that's your failsafe.**

Wiring the nRF24L01: VCC to **3.3 V** (not 5 V!), GND, CE and CSN to two digital pins (e.g. 9 and 10), and SCK/MOSI/MISO to the SPI pins (13/11/12 on an Arduino Uno). Example programs come with the RF24 library; the Library (Wikibooks, Stack Exchange Electronics) has more.

**ESP32 boards** can do the same over Wi-Fi with their built-in radio ("ESP-NOW"), no extra module needed — and a phone can be the controller.

## Remote switches (pumps, lights, gates)

- **433 MHz relay kits** (a key-fob remote and a receiver board with a relay) switch anything on and off from 30–100 m — water pumps, lights, an electric gate, a doorbell or alarm. The relay's contacts are rated for a maximum current and voltage — stay well under it; for mains power, use a properly enclosed relay box and have it wired safely (see *Electricity*).
- **Range:** the receiver's antenna should be 17 cm (a quarter wavelength at 433 MHz), straight, and high; metal boxes block signals.
- **Long-range LoRa** modules (like Meshtastic radios, see *Local Network*) can switch things or report sensors over several kilometers.

## Safety and good practice

- Never drive RC vehicles on roads with traffic or fly aircraft near people, power lines, or airports.
- Keep fingers clear of spinning propellers and gears — disconnect the battery before working on a vehicle.
- Turn the **transmitter on first and off last**, so the receiver never runs without control.
- Store LiPo batteries at storage voltage in a fire-safe container.

## Practice: check what you learned

1. What pulse width centers a servo?
2. Which wire on a servo plug is in the middle?
3. What's the full and the storage voltage of one LiPo cell?
4. What should the failsafe do on a car or boat?
5. How do you reverse a brushless motor?
6. What voltage does an nRF24L01 module need?
7. Which do you turn on first, the transmitter or the vehicle?

:::answers
1. 1.5 milliseconds.
2. Red (positive power).
3. 4.2 V full, about 3.8 V for storage.
4. Return the throttle to neutral (stop).
5. Swap any two of its three wires.
6. 3.3 V.
7. The transmitter (and turn it off last).
:::
