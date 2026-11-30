# Radios: How They Work, How to Build One, How to Use Them

When phones and the internet are down, radio is how news, warnings, and help travel. This guide explains **how radio works**, how to **build a radio from scrap that needs no batteries**, how to **build antennas** that greatly increase range, and how to **use** walkie-talkies, CB, ham radio, and weather radio to talk with others and get information.

## How radio works

![Frequency and wavelength of radio waves](/img/radio/waves.svg)

- A **radio wave** is energy moving through the air (and through space) at the speed of light, made by electric current rushing back and forth in an antenna — the same kind of wave as light, just invisible.
- **Frequency** is how many times per second the wave wiggles, measured in hertz: kHz (thousands), MHz (millions). **Wavelength** is the length of one wiggle. They go together: **wavelength in meters = 300 ÷ frequency in MHz**.
- A **transmitter** makes a strong wave at one frequency (the "carrier") and changes it to carry sound or data. That's **modulation**:
  - **AM** (amplitude modulation): the wave's strength rises and falls with the sound. Simple to receive (a crystal radio does it).
  - **FM** (frequency modulation): the wave's frequency shifts slightly with the sound. Clearer, less static.
  - **SSB** (single sideband): an efficient form of AM used for long-distance voice on shortwave.
  - **CW** (Morse code): the carrier switched on and off. Gets through when voice can't.
- A **receiver** picks one frequency out of all the waves in the air (**tuning**), separates the sound from the carrier (**detection**), and makes it loud enough to hear (**amplification**).
- An **antenna** turns electric current into radio waves and back. An antenna works best when its length matches the wavelength — usually half or a quarter of it.

### Which waves go how far

| Band | Frequencies | Used for | How far |
|---|---|---|---|
| **AM broadcast (MW)** | 530–1700 kHz | News, emergency broadcasts | 100 km by day; **1,000+ km at night** (bounces off the sky) |
| **Shortwave (HF)** | 3–30 MHz | International broadcasts, ham radio | **Around the world**, bouncing between the ionosphere and the ground |
| **CB** | 27 MHz | Truckers, local talk | 5–30 km (more when conditions are good) |
| **FM broadcast** | 88–108 MHz | Local stations | 50–100 km, line of sight |
| **VHF** (incl. ham 2 m, marine, weather) | 30–300 MHz | Walkie-talkies, repeaters, NOAA weather | Line of sight: 5–80 km depending on height |
| **UHF** (incl. FRS/GMRS, ham 70 cm) | 300 MHz–3 GHz | Walkie-talkies, Wi-Fi | Line of sight; goes through buildings better |

**Line of sight** means the antennas must "see" each other over the curve of the Earth. Getting an antenna **higher** is the single best way to talk farther: from a hilltop a handheld radio can reach 50 km or more.

## Build a crystal radio (no batteries, ever)

A crystal radio is powered entirely by the radio waves it catches. It receives **AM broadcast** stations (and with a smaller coil, shortwave). Every part can be scavenged.

![Crystal radio circuit](/img/radio/crystal-radio-schematic.svg)

**Parts:**

| Part | What to use | Where to find it |
|---|---|---|
| **Antenna** | 15–30 m (50–100 ft) of any wire, as high and straight as possible | Fence wire, extension cord, speaker wire |
| **Ground** | A wire to a metal water pipe, or a metal stake driven into damp soil | Pipes, rebar |
| **Coil** | 60–100 turns of thin insulated (enamelled) wire on a tube 5–8 cm across | Motor/transformer windings; a toilet-paper tube or PVC pipe |
| **Tuning capacitor** | Variable capacitor ~365 pF | Old radios; or tune with a slider on the coil instead |
| **Detector** | Germanium diode (1N34A), or the foxhole detector below | Old electronics, toys |
| **Earphone** | High-impedance "crystal" earphone (or an old telephone earpiece) | Old phones; normal headphones are too weak |

![Building the crystal radio on a board](/img/radio/crystal-radio-build.svg)

**Steps:**

1. **Wind the coil:** scrape 3 cm of insulation off the start of the wire, tape it to the tube, and wind **tight, side-by-side turns** (about 80 for AM). Tape the end. For a slider instead of a capacitor, sand a strip of insulation off along the top of the coil so a sliding wire can touch each turn.
2. **Mount** everything on a wooden board with screws or nails as terminals.
3. **Wire it** as in the diagram: antenna to the top of the coil and the capacitor; bottom of the coil and capacitor to ground; diode from the top of the coil to one earphone wire; the other earphone wire to ground.
4. **Put up the antenna**: as long and high as you can, away from metal roofs, insulated at the ends (plastic or glass). **Never near power lines.** Disconnect it during thunderstorms.
5. **Listen:** turn the capacitor (or move the slider) slowly. Strong stations come in first; at night many more appear from far away.

**How it works:** the coil and capacitor **resonate** at one frequency (like a swing pushed in rhythm), picking that station out. The diode lets current through in only one direction, which pulls the sound out of the AM wave; the earphone turns that weak current into sound.

### The foxhole radio (no diode)

![Razor blade and pencil-lead detector](/img/radio/foxhole-detector.svg)

No diode? Replace it with a **blued razor blade** and a **pencil lead** held by a safety pin, just touching the blade. The oxide layer acts as a crude detector. Move the point around for the clearest sound. A rusty bit of metal and a sharp wire point can also work — patience finds the "sweet spot".

### Making it louder

A crystal radio is quiet. To drive a speaker, add an amplifier: an **LM386** chip module (common in old toys and kits) running from a 9 V battery, with its input across the earphone connections and a small speaker on its output. Any old amplified computer speaker plugged in the same way also works.

### Shortwave and better receivers

Salvaged battery radios are far better than anything you can build quickly. **Keep a hand-crank or battery AM/FM/shortwave radio** (with weather band) in every home — and spares in a metal box (see *Protecting electronics*). A one-transistor **regenerative receiver** (plans in Wikibooks and the Library) picks up shortwave from around the world with a 9 V battery.

## Antennas you can build

A good antenna matters more than a good radio. These work for transmitting and receiving.

![Half-wave dipole antenna](/img/radio/dipole.svg)

![Quarter-wave ground-plane antenna](/img/radio/ground-plane.svg)

- **Long wire** (receiving): any long wire, as high as possible. Simplest antenna for AM and shortwave listening.
- **Dipole:** two equal wires fed in the middle with coax. Cut slightly long, then trim both ends equally until the radio's SWR meter shows the lowest reading (if you have one).
- **Ground-plane:** turns a handheld into a base station. Mount it on a pole on the roof or in a tree.
- **Coax:** keep it short and good quality; most signal is lost in long, cheap cable. Seal outdoor connectors with tape against water.
- **Height** beats almost everything: doubling an antenna's height can double its range on VHF/UHF.

## Using radios in an emergency

### Who to listen to

- **AM and FM broadcast:** official emergency information.
- **NOAA Weather Radio** (US): **162.400–162.550 MHz**, 24-hour weather and hazard alerts. Many cheap radios include it.
- **Shortwave:** international news broadcasts reach almost anywhere, especially at night.
- **Ham radio nets:** amateur operators run emergency networks; listen on local **repeaters** and on **146.520 MHz** (2 m calling frequency) and **446.000 MHz** (70 cm).

### Talking to others

| Radio | License (US) | Range | Notes |
|---|---|---|---|
| **FRS walkie-talkies** | None | 1–3 km (more from hills) | Cheap; 22 channels |
| **GMRS** | Simple license, no test | 3–8 km; 50+ km via repeaters | Same channels as FRS, more power |
| **CB radio** | None | 5–30 km | **Channel 9 = emergencies; 19 = truckers/highway** |
| **MURS** | None | 3–10 km | 5 VHF channels, 151–154 MHz |
| **Ham (amateur) radio** | Exam required | Across town to around the world | The most capable; huge emergency network |
| **Meshtastic (LoRa)** | None | 2–10+ km per hop, relays through each other | Text messages from phones with no network; see *Local Network* guide |

**In a true life-threatening emergency**, the law in most countries allows anyone to use any radio and frequency to call for help.

**Get licensed now** (ham Technician exam in the US is about 35 multiple-choice questions; study guides are free) — practice before you need it. The **Library** contains Wikipedia and Wikibooks pages on amateur radio.

### A communication plan

Agree on this **before** an emergency and write it on a card for each person:

1. **Primary and backup channels** (e.g. GMRS channel 15, backup CB 9, then ham 146.520).
2. **Check-in times** (e.g. on the hour for 5 minutes, 8 am to 8 pm) — saves batteries.
3. **Code words** for "all safe", "need help", "moving to the meeting point".
4. **Meeting points** if radios fail.
5. **Call signs or names** for each person.

**Radio manners:** listen first; keep it short; say who you're calling and who you are ("Base, this is Sam"); say "over" when you finish a turn and "out" at the end; spell names with the phonetic alphabet (Alfa, Bravo, Charlie, Delta, Echo, Foxtrot, Golf, Hotel, India, Juliett, Kilo, Lima, Mike, November, Oscar, Papa, Quebec, Romeo, Sierra, Tango, Uniform, Victor, Whiskey, X-ray, Yankee, Zulu).

## Morse code

![Morse code chart](/img/radio/morse.svg)

Morse gets through static, weak signals, and tiny transmitters that voice can't — and it can be sent with a flashlight, a whistle, a mirror, or tapping on a pipe. Learn **SOS** first. Learn letters by their **sound** ("di-dah" for A), not by counting dots.

## Powering radios

- Keep **rechargeable AA/AAA** batteries and a **solar charger**; rotate them.
- Many radios run on **12 V**: a car battery or a small solar battery bank (see *Electricity and Off-Grid Solar Power*).
- **Hand-crank radios:** about a minute of cranking gives several minutes of listening.
- Transmitting uses far more power than listening: talk briefly, listen a lot.

## Protecting electronics (lightning, EMP)

- **Disconnect antennas** during thunderstorms and ground antenna masts.
- Spare radios stored in a **metal box** (a steel ammo can, a galvanized trash can with a tight lid, or a metal cabinet), wrapped in cardboard or cloth so they don't touch the metal, are shielded from surges — a "Faraday cage".

## Basic radio repair

1. **No power:** check batteries and the battery contacts (clean corrosion with vinegar on a cotton swab, then dry). Check the fuse in the power cord.
2. **Power but no sound:** turn the volume up; try headphones (if they work, the speaker is bad); check the speaker wires.
3. **Weak reception:** check the antenna and its connection; extend it or add a wire; move near a window or outside.
4. **Crackling when you move a knob:** spray contact cleaner (or a little alcohol) into the control and turn it back and forth.
5. **Inside:** look for broken wires, swollen capacitors (bulging tops), and cracked or dull, grainy solder joints — reflow them with a soldering iron (see *Soldering* in the queue of guides).

## Practice: check what you learned

1. What is the wavelength of a 146 MHz signal?
2. Why can you hear distant AM stations at night?
3. Name the four main parts of a crystal radio besides the antenna and ground.
4. How long is each side of a dipole for 7.1 MHz?
5. What's the CB channel for emergencies?
6. What's the single best way to make a handheld radio reach farther?
7. Send SOS in Morse.

:::answers
1. About 2 meters (300 ÷ 146).
2. AM waves bounce off the ionosphere much better at night.
3. Coil, tuning capacitor, detector (diode), and high-impedance earphone.
4. About 10 meters (71 ÷ 7.1), 33 feet.
5. Channel 9.
6. Get the antenna higher (and use a better antenna than the stock one).
7. ··· ——— ··· (three short, three long, three short).
:::
