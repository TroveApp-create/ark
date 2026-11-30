# Soldering: Joining Wires and Repairing Electronics

Soldering joins metal parts with a melted alloy (solder) to make a strong, **electrically conductive** connection. It's how you repair radios, chargers, solar wiring, battery packs, lights, and tools; join wires that won't come loose; and build new circuits. It takes an hour to learn and a few evenings to get good.

> **Warning:** The iron tip is about 350 °C (660 °F) — always put it back in its stand, and grab it only by the handle. Wear eye protection (solder can spit). Work with ventilation and don't breathe the flux smoke. **Lead solder:** wash your hands after use, don't eat while soldering, keep it away from children. **Never solder anything plugged into the mains.**

## Tools and supplies

| Item | What to get | Notes |
|---|---|---|
| **Soldering iron** | 40–60 W, temperature-controlled if possible | A cheap 30 W pencil iron works for small jobs |
| **Tips** | Chisel (2–3 mm) for most work, fine conical for tiny parts | Tips wear out; keep spares |
| **Solder** | **Rosin-core**, 0.6–1 mm; 60/40 or 63/37 tin-lead (easiest) or lead-free | **Never acid-core** plumbing solder for electronics — it corrodes |
| **Flux** | Rosin flux pen or paste | Makes solder flow; fixes most bad joints |
| **Cleaning** | Damp sponge or brass wool | Wipe the tip often |
| **Desoldering** | Copper braid ("wick") and/or a solder pump | To fix mistakes and remove parts |
| **Helping hands** | Clips on a stand, or a vise | Holds work steady |
| **Wire strippers, flush cutters, tweezers** | | |
| **Heat-shrink tubing** and a lighter or heat gun | | Insulates joints |
| **Multimeter** | | Test continuity and voltage (see *Electricity*) |

**Solder temperatures:** leaded solder melts at about 183 °C — set the iron to 320–350 °C. Lead-free melts at about 217 °C — set 350–380 °C.

## Preparing the iron: tinning

1. Heat the iron fully (1–2 minutes).
2. Wipe the tip on the damp sponge or brass wool.
3. Melt a little solder onto the tip so it's coated and **shiny** ("tinning"). A shiny tip transfers heat; a black, oxidized one doesn't.
4. Re-tin before putting the iron down and after every few joints. A tip that won't take solder: rub it on brass wool with flux, or a tip-tinning paste.

## How to solder: the basic joint

![Soldering a through-hole joint step by step](/img/solder/joint-steps.svg)

**The key idea: heat the parts, not the solder.** The solder should melt because the wire and pad are hot, so it flows into the joint. Melting solder onto the iron and dripping it on makes cold, weak joints.

1. Clean the surfaces (shiny metal; scrape or sand corrosion; flux helps).
2. Hold the tip so it touches **both** the pad and the lead (or both wires) at once. A tiny bit of solder on the tip helps heat flow.
3. After 1–2 seconds, feed solder into the **junction** on the opposite side from the iron. It should flow smoothly around the joint.
4. Remove the solder, then the iron. **Don't move the parts** for a few seconds while it hardens.
5. Total time: 2–5 seconds. Longer can lift pads off circuit boards and damage parts.

![Good and bad joints](/img/solder/good-bad-joints.svg)

**Most problems are fixed by adding flux and reheating the joint.**

## Soldering wires

![Splicing two wires](/img/solder/wire-splice.svg)

- **Strip** 1–2 cm (more for thick wire) without nicking the copper strands.
- **Twist** the strands tight, then **tin** each wire: heat it and flow a little solder in until it's silvery.
- **Join:** twist the wires together (inline splice above), or hook them together, heat, and flow solder through.
- **Insulate** with heat-shrink (slid on **before** joining!) or electrical tape.
- **Thick wires** (battery cables, solar wiring): need a big iron or torch and lots of heat. For high current, a **crimped lug soldered** and heat-shrunk is best. Don't rely on solder alone where wires vibrate — clamp or crimp first.

**Connectors:** to solder a plug pin (e.g. a battery connector), tin the wire and tin the pin's cup, then hold them together and reheat. Slide heat-shrink over each. **Never let red and black wires of a battery touch while working** — keep one taped off.

## Circuit boards

- **Through-hole parts:** push the leads through the holes, bend them slightly outward on the back so the part stays put, solder, then trim the leads close with flush cutters.
- **Orientation matters** for: diodes and LEDs (stripe / short leg = negative), electrolytic capacitors (stripe = negative), chips (notch or dot = pin 1), transistors (check the pinout).
- **Surface-mount parts** (tiny, no leads): flux the pads, tin one pad, hold the part with tweezers and reheat that pad to tack it, then solder the other side(s). Drag-solder fine-pitch chips with lots of flux and then remove bridges with wick.
- **Repairing a broken track** on a board: scrape the green coating off 3 mm each side of the break, tin both ends, and solder a short piece of thin wire across.

## Fixing mistakes: desoldering with wick or a pump

![Using wick and a solder pump](/img/solder/desolder.svg)

- **Wick:** lay the braid on the joint, press the iron on top; molten solder soaks into the braid. Cut off the used part.
- **Pump:** cock it, melt the joint, quickly put the nozzle on it and press the release.
- **Removing a part with many pins:** desolder each pin, then wiggle it out. Or cut the part off and remove the leads one at a time.
- **Salvaging parts** from dead electronics is a great source of components: switches, motors, capacitors, transistors, LEDs, wire, connectors, speakers, magnets.

## Repairing common things

| Item | Usual fault | Fix |
|---|---|---|
| Charger, power cable | Broken wire where the cable bends at the plug | Cut out the bad section, splice, heat-shrink |
| Headphones, speaker | Broken wire at the plug or driver | Resolder; enamelled thin wires need their coating burned off with a hot blob of solder |
| Radio, electronics that cut out | Cracked joints on big parts (connectors, transformers, power jacks) | Reflow with flux and fresh solder |
| Flashlight, battery pack | Corroded contacts, broken tab | Clean; resolder; **never solder directly to a cell** — use spot-welded tabs or a holder (heat damages and can ignite lithium cells) |
| Swollen capacitor | Bulging top, leaking | Replace with the same capacitance (µF), equal or higher voltage, correct polarity |

## No electricity? Heat the iron in a fire

Before electric irons, people soldered with a **copper "soldering bolt"** — a lump of copper on a steel rod with a wooden handle — heated in a fire or charcoal stove until hot enough to melt solder easily (green flame tint on the copper means too hot). Clean and tin it, solder until it cools, and reheat. A **butane torch** or a **12 V iron** from a car battery or solar battery bank also works off-grid. Large joints (gutters, pipes) use a torch directly with plumbing solder and flux.

## Practice: check what you learned

1. Do you melt the solder on the iron and drip it on, or heat the joint and feed solder in?
2. What does a dull, grainy joint mean, and how do you fix it?
3. Why is acid-core solder wrong for electronics?
4. What do you slide onto a wire before splicing it?
5. Which side of an LED is negative?
6. How long should a typical joint take?

:::answers
1. Heat the joint (pad and lead together) and feed the solder into it.
2. A cold joint — reheat it with a little flux (and fresh solder if needed).
3. The acid corrodes the wires and circuit boards.
4. Heat-shrink tubing.
5. The short leg / the flat side of the rim.
6. About 2–5 seconds.
:::
