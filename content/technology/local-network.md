# Local Networks and Intranets Without the Internet: Routers, Wi-Fi, Cables, Linking Buildings, Sharing Files and Running Ark for Everyone

The internet is a network of networks — but your own **local network** (LAN) works perfectly well with no internet connection at all. With an old home router, some cable and a few antennas you can connect every phone, tablet and computer in a home, a street or a small village: to read Ark's library, share files, print, chat, play games together, and pass messages. This guide covers how local networks work, setting one up, wiring Ethernet, extending Wi-Fi across buildings and kilometers, what you can run on it, and keeping it working on low power. For radio communication beyond Wi-Fi range see *Radios*.

## How a local network works

- **Devices** (phones, laptops, Ark) each get an **IP address** — like a house number — such as `192.168.1.23` or `10.42.0.15`.
- A **router** hands out those addresses automatically (this is called **DHCP**) and usually also makes the **Wi-Fi**. Without an internet connection, the router still does all its local jobs.
- A **switch** is a box of extra Ethernet ports; it connects more wired devices.
- An **access point (AP)** adds Wi-Fi in another place, connected back to the router by cable or by a wireless link.
- **Ethernet cable** is faster and more reliable than Wi-Fi; use cable for anything that doesn't move.
- Devices on the same network reach each other by address: e.g. type `http://192.168.1.50:8000` in a browser to reach a web page served from that computer.

**Address ranges** for local networks (never used on the internet): `192.168.x.x`, `10.x.x.x`, and `172.16–31.x.x`.

## Connecting to Ark's own Wi-Fi (the easiest network)

Ark on a Raspberry Pi **is already a network**: it makes a Wi-Fi network called **"Ark Library"**. Any phone, tablet or laptop that joins it is sent to the library automatically, or can open **http://10.42.0.1**. No router, no internet, no app.

- **How many people?** The Pi's built-in Wi-Fi handles about **10–20 devices** comfortably, within about 20–30 m (indoors, through a wall or two).
- **More people or more range:** connect the Pi by **Ethernet** to a router or access point's LAN port (see below), and let the router's Wi-Fi serve everyone. Look up the Pi's address in the router's list of connected devices and use `http://<that address>`.
- **Ark on a laptop or PC:** run Ark, connect the computer to any Wi-Fi or router, and others on the same network open `http://<the computer's address>:8000`. (On Windows find the address with `ipconfig`; on Mac/Linux with `ip addr` or in network settings. Allow Ark through the firewall when asked.) The **Windows and Mac desktop apps** only answer on the computer itself by default, for privacy: to share them, set the environment variable `ARK_HOST` to `0.0.0.0` before starting the app (or run Ark from `start.bat` / `start.sh`, which share on the network already).
- **Games and leaderboards:** Ark's multiplayer games run inside the browser and talk only to the Ark server on your network — everyone connected to the same Ark plays together, with no internet.

## Setting up a router with no internet

![A local network](/img/network/lan.svg)

Almost any home Wi-Fi router works. Old ones are everywhere.

1. **Power it** from its adapter, or directly from a 12 V battery: many routers run on **12 V DC** (check the label on the adapter — 5 V, 9 V and 12 V are common; use a buck converter to get the exact voltage, and get the polarity right).
2. **Reset it** if you don't know its password: hold the tiny reset button for 10–30 seconds with a paperclip while it's on.
3. **Connect** a computer by cable or to its default Wi-Fi (the name and password are usually on a sticker).
4. **Log in** to its settings page in a browser — usually `http://192.168.0.1`, `192.168.1.1` or `10.0.0.1` (also on the sticker).
5. **Change:** the **admin password**; the **Wi-Fi name** (SSID); set **WPA2** or **WPA3** security with a long passphrase (or leave it open on purpose for a public library network); make sure **DHCP is on**.
6. Ignore warnings about "no internet". Phones may say "connected, no internet" — tap **"stay connected"** or "use this network anyway", and turn off "switch to mobile data" if needed.

**Give servers a fixed address:** in the router's DHCP settings, "reserve" an address for Ark and any shared computers so their address never changes. Write it on a sign.

**Without a router:** most laptops and phones can make a **hotspot** for a few other devices. Linux computers can run a full hotspot like Ark's (`nmcli device wifi hotspot`).

## Ethernet cables: making and running them

![Ethernet T568B wiring](/img/network/t568b.svg)

- Use **Cat5e or Cat6** cable. Each run can be up to **100 m (328 ft)**. Put a switch in the middle to go further.
- **Making a cable:** strip the jacket, put the eight wires in **T568B** order (white/orange, orange, white/green, blue, white/blue, green, white/brown, brown), trim them even, push them fully into an RJ45 plug, and crimp. Use the same order on both ends.
- **Salvage** cable from offices and schools; also save switches, routers and patch cables — they're more useful than they look.
- **Outdoors:** use UV-resistant outdoor cable, or run indoor cable inside conduit (garden hose works); bury it at least 30 cm or string it high on a support wire. Lightning can travel along long outdoor cables and destroy devices: ground the shield where it enters a building, use surge protectors, and unplug during storms.
- **Power over Ethernet (PoE):** many access points and antennas take power through the same cable from a PoE injector or switch — very handy on roofs and poles.

## Extending Wi-Fi: more rooms, more buildings, more distance

- **Range basics:** Wi-Fi on **2.4 GHz** reaches farther and passes walls better; **5 GHz** is faster but shorter-range. Walls, metal, water (people, tanks) and leaves block signals. Put routers and APs **high** and central.
- **More rooms:** add **access points** connected by cable to the router (best), or mesh units, or a "repeater" (easy but halves the speed).
- **Antennas:** routers with screw-on antennas can take larger ones. A metal reflector (curved aluminum foil or a tin can behind the antenna) pushes signal in one direction — more range one way, less the other.

### Connecting two buildings with Wi-Fi (point-to-point bridge)

![Point-to-point Wi-Fi bridge](/img/network/p2p.svg)

Two **directional outdoor Wi-Fi units** (panel or dish antennas made for this, often 5 GHz with PoE) can link buildings **1–15 km apart** at high speed if they can "see" each other.

1. **Line of sight:** from one antenna you should be able to see the other — no hills, buildings or trees in between. Get them **high** (roofs, masts, towers, tall trees).
2. Mount them firmly (wind moves them out of alignment) and **aim** them at each other: point one roughly, then slowly turn the other while watching the signal strength in its settings page; then fine-tune the first.
3. Set one as **access point / bridge**, the other as **station / client**, same channel and password.
4. Plug the far end into a **switch or access point** to give Wi-Fi to that building.

**Village network:** with a few of these links between rooftops you can build a **mesh** of buildings around a central Ark server. Number each node, map them, and keep a spare unit.

## What you can run on a local network: Ark, file sharing, printing, chat

- **Ark:** the whole library, guides, maps, Noah, games — for everyone at once.
- **File sharing:** turn on file sharing in Windows (network folder) or Mac, or run Samba on Linux, so everyone can open a shared folder of documents, photos and music. **Keep a backup copy** on a separate disk.
- **Printing:** share a printer from one computer, or plug a network printer into the switch.
- **Messages and notice board:** a shared folder of text files works as a simple notice board; local chat apps and self-hosted chat or forum software (installed while you still have the internet) let neighbors talk.
- **Video and music:** stream from a shared folder or a media server.
- **Offline encyclopedias** (Kiwix), offline maps, and learning software for schools — Ark includes them.
- **Phones talking directly:** many messaging apps can send over local Wi-Fi or Bluetooth without the internet; install and test them before you need them.

## Long range without Wi-Fi: mesh radios and sneakernet

- **LoRa mesh radios** (cheap, low-power text-messaging radios that relay through each other, paired with a phone app) carry short text messages for **several kilometers** between nodes, with no infrastructure — good for neighborhood and search-team messages. See *Radios*.
- **Ham radio** can move messages and even email-like traffic across hundreds or thousands of kilometers with a license. See *Radios*.
- **Sneakernet:** USB sticks, SD cards and hard drives carried by hand. For big files (maps, libraries, videos) this is often the fastest network of all. Ark's updates and library can be copied this way.

## Power, maintenance and troubleshooting

- **Run network gear on 12 V DC** straight from the battery bank (through a fuse and voltage converter) instead of through an inverter — it saves a lot of power. A router uses about 5–10 W, a switch 2–5 W, an outdoor bridge 5–8 W, a Raspberry Pi 3–7 W.
- **Keep spares:** a spare router, switch, power supplies, cables and plugs.
- **Write down** every device's address, password and location, and keep a copy offline.

**When something can't connect:**

1. Is it on the right Wi-Fi network, with the right password?
2. Does it have an address? (Windows: `ipconfig`; Mac/Linux: `ip addr` or network settings.) An address starting `169.254` means the router's DHCP didn't answer — restart the router, check cables.
3. Can it reach the server? Use `ping 10.42.0.1` (or the server's address) from a terminal.
4. **Turn it off and on again**: router, then switch, then the device.
5. Check cable lights: a lit, blinking port light means the cable is working.
6. Phones: forget the network and rejoin; turn off mobile data; accept "no internet".

## Network security

- Use **WPA2 or WPA3** with a long passphrase on private networks; change default router passwords.
- **Public library networks** (like an open Ark hotspot) are fine for reading, but don't share private files on them.
- Don't keep private documents in a shared folder that everyone can reach.
- Keep sensitive things (stock lists, maps of supplies, people's details) off networked computers or protected with passwords.

## Practice: check what you learned

1. Does a home router still work with no internet connection? What does it do?
2. What address do you open to reach Ark on its own Wi-Fi?
3. What is the maximum length of one Ethernet cable run?
4. What color order does a T568B plug use?
5. Which Wi-Fi band reaches farther through walls, 2.4 or 5 GHz?
6. What do two buildings need to be linked with directional Wi-Fi antennas?
7. Your laptop's address is 169.254.12.40. What does that tell you?
8. Why run network equipment on 12 V DC rather than through an inverter?

:::answers
1. Yes — it gives out addresses (DHCP), makes the Wi-Fi, and connects all local devices to each other.
2. http://10.42.0.1 (or join "Ark Library" and any page opens it).
3. 100 m (328 ft).
4. White/orange, orange, white/green, blue, white/blue, green, white/brown, brown.
5. 2.4 GHz.
6. A clear line of sight between the antennas, mounted high, aimed at each other.
7. It didn't get an address from the router (DHCP failed) — check the router and cables, restart it.
8. Converting to AC and back wastes a lot of power; DC directly is far more efficient.
:::
