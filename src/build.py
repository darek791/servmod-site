#!/usr/bin/env python3
"""Builds the ServMod static site: python build.py  ->  ../site (or OUT env)."""
import re, sys, glob, json, os, shutil, datetime, html
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OUT", os.path.join(HERE, "..", "site"))
DOMAIN = "https://servmod.com"
APP_VERSION = "0.99.351"
PLAY_URL = "https://play.google.com/store/apps/details?id=com.servmod.app"
APP_LD = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "MobileApplication", "name": "ServMod", "operatingSystem": "Android 7.0+", "applicationCategory": "BusinessApplication", "description": "Back up, compare and write VFD and frequency inverter parameters from an Android phone, with fault codes, wiring diagrams and field tools. Works offline.", "url": "https://servmod.com/", "installUrl": PLAY_URL, "downloadUrl": PLAY_URL, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "GBP"}, "author": {"@type": "Person", "name": "Dariusz Grabowski"}}) + "</script>"
def play_badge(h=56):
    return f'<a class="playbadge" href="{PLAY_URL}" rel="noopener" data-play><img src="/assets/badges/play-en.png" width="{round(h*646/250)}" height="{h}" alt="Get it on Google Play"></a>'

TODAY = datetime.date.today().isoformat()
ICON_SVG = '<svg class="ico" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 3v12m0 0l-5-5m5 5l5-5M5 20h14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'

NAV = [("equipment", "/equipment.html", "Drives"), ("features", "/features.html", "Tools"), ("connect", "/connect.html", "Connect"),
       ("manuals", "/fault-codes/", "Fault codes"), ("pricing", "/pricing.html", "Pricing")]

def page(key, title, desc, body, path, extra_head="", noindex=False):
    nav = "".join(f'<a href="{h}"{" aria-current=page" if k == key else ""}>{t}</a>' for k, h, t in NAV)
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    full_title = title if title.startswith("ServMod") else f"{title} - ServMod"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="theme-color" content="#000000">
<link rel="canonical" href="{DOMAIN}{path}">
<link rel="icon" href="/assets/favicon.ico" sizes="48x48">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" href="/assets/icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/assets/icon-180.png">
<meta property="og:type" content="website"><meta property="og:site_name" content="ServMod">
<meta property="og:title" content="{html.escape(full_title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{DOMAIN}{path}"><meta name="p:domain_verify" content="d3d0d5627071baaf4ef495d2c081324a"><meta property="og:image" content="{DOMAIN}/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
{robots}
<link rel="preload" href="/fonts/saira-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/ibm-plex-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css">{extra_head}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
  <a class="brand" href="/" aria-label="ServMod home"><img src="/assets/logo-wide.png" srcset="/assets/logo-wide.png 1x,/assets/logo-wide@2x.png 2x" width="172" height="30" alt="ServMod"></a>
  <button class="menu" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
  <nav class="nav" id="nav" aria-label="Main">{nav}<a class="btn" data-dl href="/download.html"><svg class="ico" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 3v12m0 0l-5-5m5 5l5-5M5 20h14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg> Download</a></nav>
  <a class="acct" id="acct-link" href="/account/">Sign in</a>
</div></header>
<main id="main">
{body}
</main>
{FOOTER}
<script src="/site.js" defer></script>
</body>
</html>
"""

FOOTER = f"""<footer><div class="wrap">
  <div class="block">
    <div><img src="/assets/logo-wide.png" width="196" height="34" alt="ServMod"><p>Service toolbox for Android, made for maintenance engineers.</p></div>
    <div><h4>Product</h4><ul><li><a href="/equipment.html">Drives</a></li><li><a href="/features.html">Tools and modules</a></li><li><a href="/connect.html">Connect: cables and wiring</a></li><li><a href="/modbox.html">Build your own Box (Pro)</a></li><li><a href="/pricing.html">Pricing</a></li><li><a href="/download.html">Download</a></li><li><a href="/learn/">Guides</a></li><li><a href="/whats-new.html">What's new</a></li></ul></div>
    <div><h4>Help</h4><ul><li><a href="/support.html">Support</a></li><li><a href="/support.html#faq">FAQ</a></li><li><a href="/requests.html">Requests</a></li><li><a href="/about.html">About</a></li></ul></div>
    <div><h4>Legal</h4><ul><li><a href="/terms.html">Terms of use</a></li><li><a href="/privacy.html">Privacy</a></li><li><a href="/app-privacy.html">App privacy</a></li><li><a href="/delete-data.html">Delete data</a></li><li><a href="/refunds.html">Refunds</a></li><li><a href="/licence.html">Licence</a></li></ul></div>
  </div>
  <p class="fine">ServMod is an independent tool. It is not made, approved or supported by Hitachi, Omron, Bilwinco, ICE, Werma, Rockwell Automation, Allen-Bradley, Danfoss, Lenze, Siemens, Schneider Electric, Mitsubishi Electric, Delta, ABB, Inovance, Yaskawa, INVT, Zodiac, Honeywell or any other manufacturer. Product and company names belong to their owners. Use it at your own risk and bench-test before working on production equipment; it is not a safety function and not an emergency stop. App release {APP_VERSION}, in testing. Created by Dariusz Grabowski, United Kingdom.</p>
</div></footer>"""

HERO_SVG = """<svg viewBox="0 40 600 390" role="img" aria-label="Diagram: an Android phone connects through a USB to RS-485 adapter to the RS+ and RS- terminals of an inverter">
<g fill="none" stroke="#111" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round">
  <text x="24" y="62" fill="#111" stroke="none" font-family="IBM Plex Mono,monospace" font-size="16" font-weight="500">Phone</text>
  <rect x="24" y="76" width="118" height="250" rx="16" fill="#fff"/>
  <rect x="36" y="100" width="94" height="204" rx="4"/>
  <path d="M60 88h46"/>
  <rect x="44" y="118" width="78" height="22" rx="2" fill="#111"/>
  <rect x="44" y="150" width="78" height="22" rx="2"/><rect x="44" y="182" width="78" height="22" rx="2" stroke="#b86400" stroke-width="3"/><rect x="44" y="214" width="78" height="22" rx="2"/><rect x="44" y="246" width="78" height="22" rx="2"/>
  <path d="M83 326V372H172"/>
  <rect x="172" y="346" width="110" height="52" rx="3" fill="#fff"/>
  <text x="227" y="378" text-anchor="middle" fill="#111" stroke="none" font-family="IBM Plex Mono,monospace" font-size="14.5" font-weight="500">USB-RS485</text>
  <text x="400" y="62" fill="#111" stroke="none" font-family="IBM Plex Mono,monospace" font-size="16" font-weight="500">Inverter</text>
  <rect x="400" y="76" width="176" height="276" rx="4" fill="#fff"/>
  <rect x="420" y="98" width="136" height="54" rx="2" fill="#111"/>
  <text x="488" y="136" text-anchor="middle" fill="#f28a00" stroke="none" font-family="IBM Plex Mono,monospace" font-size="30" font-weight="500">50.00</text>
  <circle cx="440" cy="188" r="9"/><circle cx="476" cy="188" r="9"/><circle cx="512" cy="188" r="9"/><circle cx="548" cy="188" r="9" stroke-opacity="0"/>
  <path d="M420 222h136M420 238h136M420 254h136" stroke-opacity=".35"/>
  <rect x="412" y="300" width="152" height="34" rx="2"/>
  <rect x="428" y="312" width="12" height="12" fill="#111"/><rect x="468" y="312" width="12" height="12" fill="#111"/><rect x="508" y="312" width="12" height="12" stroke-opacity=".35"/><rect x="540" y="312" width="12" height="12" stroke-opacity=".35"/>
  <text x="434" y="296" text-anchor="middle" fill="#111" stroke="none" font-family="IBM Plex Mono,monospace" font-size="16" font-weight="500">RS+</text>
  <text x="474" y="296" text-anchor="middle" fill="#111" stroke="none" font-family="IBM Plex Mono,monospace" font-size="16" font-weight="500">RS-</text>
</g>
<path d="M282 362H434V336" fill="none" stroke="#f28a00" stroke-width="3.5" class="flow" stroke-linejoin="round"/>
<path d="M282 382H474V336" fill="none" stroke="#111" stroke-width="3.5" class="flow slow" stroke-linejoin="round"/>
<g font-family="IBM Plex Mono,monospace" font-size="16" fill="#111"><text x="298" y="350" fill="#b86400" font-weight="500">A (D+)</text><text x="298" y="408" font-weight="500">B (D-)</text></g>
</svg>"""

def hero():
    return f"""<section class="hero"><div class="wrap">
  <div>
    <h1>Back up and restore VFD parameters from your Android phone</h1>
    <p class="lead">Read every parameter of a frequency inverter, keep the backup on your phone, compare it with the drive and write it to the replacement in minutes. USB or RS-485, no laptop, no mobile signal, no PC software. Wiring and fault codes are in the app too.</p>
    <div class="actions">{play_badge(56)}<a class="btn ghost" data-dl href="/download.html"><svg class="ico" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 3v12m0 0l-5-5m5 5l5-5M5 20h14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg> Direct APK download</a><a class="btn ghost" href="#job">See how a job goes</a></div>
    <p class="hint" style="margin-top:10px;max-width:34em">Pick one source and stay with it: the Play version and the website APK are signed differently, so one cannot update the other.</p>
    <ul class="facts"><li>Works offline, no account needed</li><li><a href="/download.html#install">How to install</a></li><li>Android 7.0 or newer</li><li>Hitachi, Allen-Bradley, Danfoss, Lenze and more</li></ul>
  </div>
  <figure class="heroimg"><p class="herobadge"><b>One app.</b> 25 tools.</p><img src="/assets/app/hero-home.jpg" width="1600" height="1000" fetchpriority="high" alt="Three Android phones showing ServMod: the list of supported inverters, the home screen with all 25 tools and the wheel style of the home screen"></figure>
</div></section>"""

def strip():
    items = [("Hitachi", "WJ200, WL200"), ("Allen-Bradley", "PowerFlex 520, 525"), ("Danfoss", "VLT FC 280, VLT 2800"), ("Lenze", "8400 over CAN"),
                     ("And more", "Omron, Siemens, Schneider, ABB, Delta"), ("Label printers", "Honeywell PM45")]
    return '<div class="strip"><div class="wrap">' + "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in items) + "</div></div>"

def _card(k, alt, cap):
    return f'<figure class="appshot"><img src="/assets/app/card-{k}.jpg" width="900" height="1125" loading="lazy" alt="{alt}"><figcaption>{cap}</figcaption></figure>'

def _ph(src, alt, cap, w=900, h=1125):
    return f'<figure class="photo"><img src="/assets/photos/{src}" width="{w}" height="{h}" loading="lazy" alt="{alt}"><figcaption>{cap}</figcaption></figure>'

DIAGRAM = """<section id="how"><div class="wrap">
<h2>How it connects</h2>
<p class="sub">Your phone is the tool. A small adapter or the ServMod Box links it to the equipment.</p>
<div class="flow">
 <div class="fcol"><div class="fnode main"><b>Your Android phone</b><span>ServMod app</span><small>Works offline. Backups, parameters, manual control, fault codes, wiring and field tools.</small></div></div>
 <div class="farrow" aria-hidden="true"></div>
 <div class="fcol links">
  <div class="fnode"><b>USB-RS485 adapter</b><small>OTG cable to the phone, RS-485 to the equipment</small></div>
  <div class="fnode"><b>ServMod Box</b><small>RS-485, RS-232, CAN, USB host, Ethernet. Reached over Wi-Fi or Bluetooth</small></div>
  <div class="fnode"><b>USB cable</b><small>Direct to drives with a USB port, ESP32 boards and USB sticks</small></div>
  <div class="fnode"><b>Wi-Fi, Ethernet, Bluetooth</b><small>Network gear, printers, PLCs and car OBD2 adapters</small></div>
 </div>
 <div class="farrow" aria-hidden="true"></div>
 <div class="fcol targets">
  <div class="fnode"><b>Drives</b><small>Hitachi, Allen-Bradley, Danfoss, Lenze and more</small></div>
  <div class="fnode"><b>Temperature controllers</b><small>Omron E5CN</small></div>
  <div class="fnode"><b>PLCs and panels</b><small>Omron, Allen-Bradley, Siemens OP17</small></div>
  <div class="fnode"><b>Printers and networks</b><small>Honeywell PM45, Zodiac, any Wi-Fi or Ethernet link</small></div>
  <div class="fnode"><b>Cars and boards</b><small>OBD2 diagnostics, ESP32 flashing</small></div>
 </div>
</div>
<p class="hint" style="margin-top:14px">The phone's own sensors and camera also work with no connection at all: level, magnet meter, tachometer, slow motion, loupe, strobe, leak finder and more. Wiring diagrams for every drive and the cables you need are further down this page.</p>
</div></section>
"""

GALLERY = f"""<section id="app" class="tight"><div class="wrap">
  <h2>In the app</h2>
  <p class="intro">Real screens from ServMod on a phone: the drive work first, then the toolbox around it.</p>
  <h3 class="gal">Drive work</h3>
  <div class="shots appshots">
    {_card("inv", "ServMod list of supported inverters: Hitachi, Allen-Bradley, Omron, Danfoss, Lenze, Mitsubishi, Delta, INVT, ABB, Inovance", "Choose the drive")}
    {_card("backup", "ServMod backup screen with Create backup, Import CSV and a list of saved backups", "Save the settings, swap the drive")}
    {_card("lenze", "ServMod Compare and write dialog listing three differences between a backup and the inverter, each with a tick box", "Compare, then write only what you tick")}
    {_card("converter", "ServMod Drive converter: pick the old drive's backup, then the new drive brand, with a list of drives marked everything found", "Drive converter: old backup to a new drive (Draft)")}
    {_card("setup", "ServMod Setup screen with motor, drive and layout chosen, a Start/Stop plus Up/Down wiring diagram and Save file and Write to drive buttons", "Setup: pick the layout, get the wiring (Draft)")}
    {_card("nameplate", "ServMod Nameplate screen with motor values such as power, frequency, voltage, current, speed and poles filled in from a photo", "Nameplate: optional AI photo reading, always check the values")}
  </div>
  <h3 class="gal">Layout, language and OBD2</h3>
  <div class="shots appshots">
    {_card("wheel", "ServMod home screen in the optional thumb-wheel layout: Inverters, Setup, Swap and Temp control on a curved wheel, with a Search tools box", "Home screen in the optional thumb-wheel layout")}
    {_card("invwheel", "ServMod list of drives in the thumb-wheel layout: Hitachi, Allen-Bradley, Omron, Danfoss, Lenze, Mitsubishi and more", "The drive list in the same layout")}
    {_card("appearance", "ServMod Appearance settings: for each screen choose a normal layout or the wheel", "Appearance: choose icons, list or wheel for each screen")}
    {_card("wallpapers", "ServMod wallpaper picker with sliders for dimming and a grid of built-in wallpapers", "73 built-in wallpapers, dimming adjustable")}
    {_card("language", "ServMod Language screen listing Automatic, English, Polski, Francais, Portugues, Italiano and Espanol", "Interface language: seven, machine-translated and not yet reviewed")}
    {_card("obd2", "ServMod OBD2 Scanner menu with Connect, Live data, Record, Codes, Modules, Vehicle, Dashboard and Terminal", "OBD2 Scanner menu (Draft, not yet tried in a car)")}
  </div>
  <figure class="appshot" style="margin:1rem 0 0"><img src="/assets/app/wide-obd2-dashboard.jpg" width="1400" height="674" loading="lazy" alt="ServMod OBD2 virtual dashboard in landscape with three gauges and two bars, all idle because no car is connected"><figcaption>OBD2 virtual dashboard in landscape, shown idle without a car (Draft)</figcaption></figure>
  <h3 class="gal">The toolbox</h3>
  <div class="shots appshots">
    {_card("home", "ServMod home screen with a grid of tools: Inverters, Thermocontrollers, Printers, Condition, Network, Calc, Access, Notes, Parts, PLC, HMI, Manuals and more", "One app for the whole toolbox")}
    {_card("tools", "ServMod Tools grid: Level, Magnet, Tacho, Slow-mo, Loupe, Strobe, Leak, Ruler, Picture, Height, Colour, Solar, Vibration, Pipe/Cable and IR", "Phone-sensor tools, no connection needed")}
    {_card("solar", "ServMod Solar tool showing a sun path chart and the tilt and direction for aiming a solar panel", "Solar panel aiming")}
    {_card("plc", "ServMod demo packaging line emulator with simulated inputs and outputs and a note that no PLC is connected", "PLC emulator: simulated data, not tested on hardware (Draft)")}
    {_card("nfc", "ServMod NFC and Barcode screen with a QR code sticker preview and a button to print twelve stickers", "Labels: QR stickers for backups and tools (Draft)")}
    {_card("wiring", "ServMod cheat sheet showing the T568B Ethernet wiring colours and pin functions", "Wiring cheat sheet")}
    {_card("resistor", "ServMod resistor colour band calculator showing 4.7 kilohm with 5 percent tolerance", "Resistor colour codes")}
  </div>
</div></section>"""

HOME_GALLERY = f"""<section id="app"><div class="wrap">
  <h2>In the app</h2>
  <div class="shots appshots">
    {_card("inv", "ServMod list of supported inverters: Hitachi, Allen-Bradley, Omron, Danfoss, Lenze, Mitsubishi, Delta, INVT, ABB, Inovance", "Choose the drive")}
    {_card("backup", "ServMod backup screen with Create backup, Import CSV and a list of saved backups", "Save the settings, swap the drive")}
    {_card("lenze", "ServMod Compare and write dialog listing three differences between a backup and the inverter, each with a tick box", "Compare, then write only what you tick")}
  </div>
  <p class="intro" style="margin-top:18px"><a href="/features.html#app">More screens and all the tools</a></p>
</div></section>"""

JOB = """<section id="job"><div class="wrap split">
  <div>
    <h2>A job, from the cable to the checked write</h2>
    <p class="intro">The screens are the same for every supported drive, so you learn the routine once.</p>
    <ol class="steps">
      <li><h3>Connect</h3><p>Plug the USB-RS485 adapter into the phone and wire A and B to the drive. ServMod finds the adapter and asks for permission once.</p></li>
      <li><h3>Back up</h3><p>Read every parameter and save the backup on the phone. You can share it as a file or keep it as the reference for the machine.</p></li>
      <li><h3>Compare</h3><p>Set any backup against the drive, or the drive against factory settings, and see only what differs.</p></li>
      <li><h3>Write and check</h3><p>Change a value, write it, and read the drive again before you leave the machine.</p></li>
    </ol>
  </div>
  <div class="panel scroll">
    <div class="cap">Example: backup against the drive, differences only</div>
    <table class="tbl diff"><thead><tr><th>Code</th><th>Parameter</th><th class="r">Backup</th><th class="r">Drive</th></tr></thead>
    <tbody>
    <tr><td><code>F002</code></td><td>Acceleration time 1</td><td class="r">10.00 s</td><td class="r chg">15.00 s</td></tr>
    <tr><td><code>F003</code></td><td>Deceleration time 1</td><td class="r">10.00 s</td><td class="r chg">20.00 s</td></tr>
    <tr><td><code>b083</code></td><td>Carrier frequency</td><td class="r">5.0 kHz</td><td class="r chg">8.0 kHz</td></tr>
    </tbody></table>
  </div>
</div></section>"""

MODULES = [
 ("Inverters", "Back up, compare, edit, restore and run the motor manually on drives from Hitachi, Allen-Bradley, Danfoss, Lenze, Mitsubishi, Omron, Schneider, Siemens, Delta, INVT, ABB, Inovance and Yaskawa, and look up fault causes. Tested on real drives: Hitachi L200, WL200 and WJ-C1, Allen-Bradley PowerFlex 40 and 525, Danfoss FC 280, FC 302 and VLT 2800, Lenze 8400 over CAN, Mitsubishi FR-E800 and Siemens MM420 and SIMOVERT P 6SE21. Partly tested: Hitachi WJ200 and SJ200, Danfoss FC 51 and Schneider ATV320. The rest are built from the manuals and not yet tried on a drive; every drive has its own status on the Drives page.", "test", "In field testing"),
 ("Thermocontrollers", "Read and set Omron E5CN temperature controllers over RS-485: present value, setpoint, alarms and parameters. JUMO safetyM STB/STW 701150 over its USB mini-B port: read, edit single parameters, backup, compare and write the whole file. JUMO: tested, all functions of the app work on a test module. Omron E5CN: bench only, not yet tried on a controller.", "test", "Tested (JUMO); Omron E5CN draft"),
 ("OBD2 Scanner", "Car diagnostics with an ELM327 adapter (Wi-Fi or Bluetooth): trouble codes with descriptions, freeze frame, live data with CSV recording, VIN and readiness monitors, raw terminal. A virtual dashboard in landscape with gauges in several styles, your own wallpaper and saved layouts; not yet tried in a car.", "draft", "Draft, bench only"),
 ("Printers", "Check the Ethernet port and test printing on Honeywell PM45 label printers, and read the service USB port. Cable check finds a corroded plug or damaged cable by counting link drops, lost replies and slow links. Fault guide for the PM45 included.", "test", "In field testing"),
 ("Setup", "Build a drive setup from the motor nameplate: choose motor, brand and drive, pick a layout (start/stop, 4-20 mA, 3 or 7 preset speeds, PID, Modbus and more) and get a backup file with the right parameters and warnings from the manual, ready to write through Restore. Includes a drive converter that turns a backup of an old drive into a setup for another brand. Layouts for Danfoss VLT 2800 and FC 302 too, built from the manuals and not yet tried on a drive.", "draft", "Draft"),
 ("EzSQ programs", "Write, check, emulate and load the small programs inside Hitachi WL200 and WJ-C1 drives: step editor, ready-made programs, an on-phone emulator with inputs and outputs, read and clone from a drive.", "test", "In field testing"),
 ("Bilwinco boards", "Backup and restore of Bilwinco Q20 control boards (main program, PLC and product data) over a USB-RS232 adapter or the ServMod Box, with one folder per machine.", "test", "In field testing"),
 ("Tools", "Spirit level, magnet meter, tachometer, slow-motion study of fast machines, loupe, strobe, leak finder, ruler, picture measure, colour matcher, solar panel aiming and a sensor explorer, all from the phone's own sensors and camera. Also Nameplate: photograph a motor plate and an AI reads it (needs your own Google Gemini key).", "test", "In field testing"),
 ("USB Tools", "USB stick analyser: partitions, raw sectors, speed and surface scan, a check for sticks that claim more space than they have, format, repair and a file browser. Works even when Android does not mount the stick.", "test", "In field testing"),
 ("NFC & Barcode", "Scan and program NFC tags and barcodes. A tag opens a backup, a manual or any tool in ServMod. Make QR and barcode stickers and print them.", "draft", "Draft, bench only"),
 ("ICE printers (Zodiac)", "Library of ICE (Zodiac HS, Hawk) CLARiTY printer clone files sorted by machine and date, with label preview, compare and copy to a pendrive for the printer.", "draft", "Draft, bench only"),
 ("ServMod Box", "Our own ESP32-S3 interface with RS-485, RS-232, CAN, USB host and Ethernet, reached over Wi-Fi or Bluetooth. Reads Danfoss FC 280 as fast as a USB adapter, and a restore keeps running inside the Box if the phone link drops. The hardware is still a prototype.", "test", "In field testing"),
 ("Backup", "Encrypted copy of the app's own data (settings, drive backups, notes, photos, tags) to a folder you choose, such as Google Drive, with restore on a new phone and an optional daily copy.", "test", "In field testing"),
 ("Steppers", "Stepper motor test bench through the ServMod Box: run, jog, moves, speed and acceleration ladders, resonance sweep and endurance tests. A simulator is included.", "draft", "Draft, bench only"),
 ("HMI", "Remote operator panel for PLCs: live inputs, outputs, analog values, timers, counters, setpoints, trends and alarms. It runs on a built-in simulator for now; real protocols are added step by step.", "draft", "Draft, simulator only"),
 ("Siemens OP17", "Loader for Siemens OP17 operator panels: read the panel memory directly or record a ProTool / ProSave transfer, import ProSave .psr files, and write to a spare panel. Writing has worked on spare panels; experimental, for spare panels only.", "test", "In field testing, spare panels only"),
 ("PLC", "Read Omron (FINS over UDP) and Allen-Bradley (EtherNet/IP) controllers with live values and a change list. It never writes to the PLC.", "draft", "Draft, bench only"),
 ("Condition", "Vibration and sound checks with history, to compare before and after service.", "test", "In field testing"),
 ("Network", "Wi-Fi, Ethernet and Bluetooth analyser, ping, port scan and Modbus TCP read.", "test", "In field testing"),
 ("Calc", "Power, cable size (recommended and minimum), resistor colour code, wiring colours (UK) and Ethernet T568A/B.", "ready", "Ready"),
 ("Access", "Machine passwords in an encrypted vault, unlocked with the phone's screen lock.", "ready", "Ready"),
 ("Notes", "Service notes with photos and drawing on top of the photo.", "ready", "Ready"),
 ("Parts", "Search the warehouse list on the phone. Import CSV or XLSX files with automatic column matching. Find a part by taking a photo of it, matched on the phone (optionally with Google Gemini and your own key); not yet tried.", "ready", "Ready"),
 ("My Stuff", "Your manuals: PDFs you download and keep offline, opened from the phone or by an NFC tag or barcode.", "draft", "Draft, bench only"),
 ("ESP32 Loader", "Flash ESP32, ESP32-S3 and CYD boards over USB from .bin files, with checksum verification. Pro users can download the ServMod Box firmware straight into the loader.", "ready", "Ready"),
 ("Werma", "Read, edit and write the configuration of a Werma eSIGN signal tower over its USB-C port: colours, effects and brightness for each input combination. Signal Tower mode lights a fixed band for each input; Filling Level mode works as a bar graph. A built-in emulator shows what the tower would display. Checked against the vendor files, not yet tried on a tower.", "draft", "Draft"),
 ("Charger", "Phone-side charging meter: power, voltage, current, battery temperature and charge phase, a graph with CSV export, battery health and wear, and a 60 second stability test to compare saved chargers and cables. It measures on the phone, not at the charger output. Not yet tried.", "draft", "Draft"),
 ("Appearance", "Optional one-handed thumb-wheel layout for the home screen, Tools, Parts and the drive lists, and a choice of interface language (English, Polish, German, Spanish, Portuguese, French and Italian; the translations are machine-made). Also 73 built-in wallpapers for the home screen or all screens, and a home search that finds brands, models and tools inside the tiles. It runs on a phone; the translations are not reviewed.", "draft", "Draft"),
]
def status_legend():
    return '<div class="legend"><span class="st">Ready</span><span class="st test">In field testing</span><span class="st draft">Draft</span><span class="st plan">Planned</span></div>'
def module_rows(n=None):
    rows = MODULES if n is None else MODULES[:n]
    return "".join(f'<tr><td><b>{a}</b></td><td>{b}</td><td><span class="st {c}">{d}</span></td></tr>' for a, b, c, d in rows)

def tested_links():
    return "".join(f'<li><a href="/equipment/{d["slug"]}.html">{d["name"]}</a></li>' for d in DEVICES if d.get("st") == "T")

def home():
    body = hero() + f"""
<section><div class="wrap">
  <h2>Tested on real drives</h2>
  <p class="intro">These drives have been read, backed up and written on live equipment. Every other drive is listed on the <a href="/equipment.html">Drives page</a> with an honest status.</p>
  <ul class="facts" style="margin-top:22px">{tested_links()}</ul>
</div></section>
""" + JOB + HOME_GALLERY + f"""
<section><div class="wrap split">
  <div>
    <h2>What you need</h2>
    <p class="intro">An Android 7.0 or newer phone with USB host (OTG). The rest depends on the drive.</p>
  </div>
  <div class="stack">
    <ul>
      <li>Drives with RS-485: a USB-RS485 adapter (FTDI, CP210x, CH34x or CH343 chip), or the ServMod Box.</li>
      <li>Drives with a USB port, such as the Hitachi WL200 and Danfoss FC 280: a USB cable and an OTG adapter.</li>
    </ul>
    <div class="actions"><a class="btn ghost" href="/connect.html">Cables and wiring diagrams</a></div>
  </div>
</div></section>

<section><div class="wrap split">
  <div>
    <h2>Free to use, Pro to write</h2>
    <p class="intro">Free needs no account and no code: connect, read, back up, compare, fault codes, wiring and the field tools. Pro, &pound;40 once, unlocks writing, restore, manual control and resets. An optional &pound;20 a year Subscription adds modules and drive brands released after you buy.</p>
  </div>
  <div class="stack">
    <div class="actions"><a class="btn" data-dl href="/download.html">__ICON__ Download free for Android</a><a class="btn ghost" href="/pricing.html">See plans and prices</a></div>
    <p class="hint">Pay by card or PayPal. Each licence is tied to your email, so a lost phone does not cost you the licence.</p>
  </div>
</div></section>

<section><div class="wrap">
  <h2>More than drives</h2>
  <p class="intro">The same app holds {len(MODULES)} tools for the service bag: printers and labels, Wi-Fi and Ethernet checks, vibration and sound, phone-sensor tools, calculators, notes, encrypted passwords, an ESP32 loader and an OBD2 scanner. Each tool carries an honest status. <a href="/features.html">All tools with statuses</a></p>
</div></section>

<section><div class="wrap">
  <h2>Careful by design</h2>
  <div class="rules">
    <div><h3>Offline by default</h3><p>Backups, notes and passwords stay on the phone. Only two optional features go online, when you choose them: the encrypted Backup copy to your own cloud folder, and Nameplate, which sends a photo of a motor plate to Google Gemini with your own key.</p></div>
    <div><h3>The PLC module only reads</h3><p>It has no write function at all, so you can look at a running controller without risking a change.</p></div>
    <div><h3>Manual names, not nicknames</h3><p>Parameters keep the codes and names from the manufacturer's manual, so what you read on screen matches the paper.</p></div>
  </div>
</div></section>""".replace("__ICON__", ICON_SVG)
    return page("home", "ServMod - VFD and frequency inverter backup, parameters and fault codes on Android",
        "Back up, compare and write the parameters of VFDs, frequency inverters and AC drives from an Android phone (USB-RS485, USB, CAN). Hitachi, Allen-Bradley, Danfoss, Lenze, Omron, plus fault codes, wiring diagrams and 25+ service tools. Works offline.", body, "/", extra_head=APP_LD)

def features():
    cards = [
     ("Inverters", "Tested on real drives: Hitachi L200, WL200 and WJ-C1, Allen-Bradley PowerFlex 40 and 525 (also through the ServMod Box), Danfoss FC 280, FC 302 and VLT 2800, Lenze 8400 StateLine C, Mitsubishi FR-E800, Siemens MM420 and SIMOVERT P 6SE21. Partly tested: Hitachi WJ200 and SJ200, Danfoss FC 51, Schneider ATV320. Built from the manuals and not yet tried on a drive: Omron MX2 and JX, Mitsubishi FR-D700 and FR-E700, Siemens V20, Delta MS300, INVT GD200A, ABB ACS355, Inovance MD500, Yaskawa GA500, Danfoss iC2-Micro, Lenze 8400 BaseLine C, HighLine and TopLine.", [
        "Read all parameters and keep the backup on the phone", "Restore a backup to the drive", "Compare a backup with the drive, or the drive with factory settings",
        "Edit a single parameter", "Run the motor manually from the Control screen; the original control source is put back when you leave it", "Faults screen with causes and reset notes from the manual", "The model can be left on Auto or chosen by hand; the PDF report marks values that depend on the drive size", "A Terminals button on a saved backup draws a wiring sketch of the old drive (Hitachi, Omron MX2, Mitsubishi, Danfoss, PowerFlex 525); not yet checked on every drive"]),
     ("Setup and drive converter", "A guided way to set up a drive from the motor nameplate. Draft: not yet used on a production drive.", [
        "Motor, brand, drive and layout in four steps; sizes and currents are checked against the nameplate", "Layouts for start/stop, preset speeds, 4-20 mA, second ramp, PID, Modbus and more, with notes from the manual highlighted", "Result is a backup file you write with Restore, or keep as your own saved setup", "Drive converter: replace a drive with another brand from the old drive's backup and see which parameters have no equivalent", "Nameplate (in Tools): photo of the motor plate read by AI with your own Gemini key"]),
     ("EzSQ programs on Hitachi drives", "The small built-in programs of Hitachi WL200 and WJ-C1.", [
        "Edit a program as a list of steps, with a check while you edit", "Ready-made programs: mixers, counters, sequences, sensors and more", "Emulator on the phone with input switches, output lights and timers before you load anything", "Read a program from a drive, clone it to another, write it back and set the drive up to run it", "Checked on WL200 and WJ-C1; some ready-made programs are not yet tried on a machine"]),
     ("Bilwinco boards and Siemens OP17", "Backup and restore of machine controllers and operator panels.", [
        "Bilwinco Q20: main program, PLC and product data to a folder per machine, restore, import of zip files", "Works through a USB-RS232 adapter or the ServMod Box over Wi-Fi or Bluetooth", "Siemens OP17: read the panel memory directly, import ProSave files, restore to a spare panel", "Written to spare panels and boards; use on production machines at your own risk"]),
     ("Printers", "Honeywell PM45 thermal label printers over a USB-Ethernet adapter.", [
        "Test the Ethernet port and test-print", "Cable check: counts link drops, lost replies, delay and speed to show a corroded plug or a damaged cable", "Keep your own printer list and test one or all", "PM45 fault guide: error alerts, front panel LEDs, print, network and RFID problems"]),
     ("Tools", "The phone's sensors and camera as service instruments.", [
        "Spirit level, magnet meter for motor and coil fields, ruler and picture measure, height from an angle", "Tachometer from the camera, magnet, vibration, light sensor or a slow-motion video",
        "Slow-motion study: step through a video frame by frame, put two spots on a cylinder and a parcel, and read the delay between them in milliseconds",
        "Stroboscope, loupe with light and freeze, colour matcher with RAL names, leak finder using the microphone", "Sensor explorer: live values of every sensor in the phone"]),
     ("USB Tools", "A USB stick analyser and repair kit that works even when Android does not mount the stick.", [
        "Partitions, raw sectors, speed test and surface scan", "Fake size check: finds sticks whose real flash is much smaller than the capacity they report", "Recover tab: undelete on FAT, carve files by signature and find lost partitions (not yet tried on many sticks)", "Format and repair FAT sticks, save and restore disk images", "Browse, copy, rename and delete files on the stick", "Writing is locked behind a confirmation, with an automatic backup before destructive steps"]),
     ("NFC & Barcode", "Tags and stickers that open the right thing on the phone.", [
        "Scan and program NFC tags and barcodes", "A tag opens a backup with its drive program, a manual or any tool in ServMod", "Make QR, Code 128, Code 39 and EAN-13 stickers in standard sizes and print them", "Draft: not yet tried on many phones"]),
     ("ICE printers (Zodiac)", "ICE (Zodiac HS, Hawk) printer clone files organised on the phone.", [
        "Library sorted by machine and date, with the jobs inside", "Label preview and compare of two clones", "Copy clones to a pendrive for the printer", "Draft: bench only"]),
     ("ServMod Box and Steppers", "Our own ESP32-S3 interface and a stepper motor test bench built on it.", [
        "RS-485, RS-232, CAN, USB host and Ethernet, reached over Wi-Fi or Bluetooth", "Hitachi WJ200 and WJ-C1 over RS-485 through the Box, Danfoss FC 280 read as fast as with a USB adapter", "Backup restore runs inside the Box, so a lost phone link does not stop it", "Ethernet port and cable checks for label printers through the Box", "Steppers: run, jog, moves, speed and acceleration ladders, resonance sweep, endurance and stress programs, with a simulator", "Box and Ethernet checked on the bench; CAN and Steppers are still draft; the hardware is a prototype"]),
     ("Thermocontrollers and OBD2", "Two newer modules, both drafts.", [
        "Thermocontrollers: Omron E5CN over RS-485, with present value, setpoint, alarms and parameters", "OBD2 Scanner: ELM327 adapter over Wi-Fi or Bluetooth, trouble codes with descriptions, freeze frame, live data with CSV recording, VIN and readiness monitors", "JUMO safetyM STB/STW 701150 over USB: read, edit, backup, compare and write, all functions work on a test module", "OBD2 virtual dashboard in landscape with several gauge styles and your own wallpaper", "Draft: OBD2 and the Omron controller are not yet tried on a car or a controller"]),
     ("Backup", "Your app data copied to your own cloud folder, encrypted.", [
        "Choose any folder through the Android picker (Google Drive or another provider)", "Settings, drive backups with notes, photos, tags, notes, parts and manuals are included; The licence is not included, and Access passwords are an optional section, off by default and encrypted inside the file", "Restore on a new phone, adding what is missing or replacing", "Optional daily copy and a share-by-email copy", "The key comes from your e-mail address, so the real protection is your own cloud account"]),
     ("PLC, read only", "Omron over FINS/UDP (port 9600) and Allen-Bradley Logix or Micro800 over EtherNet/IP (port 44818).", [
        "Per-machine list of items with live reading every second", "List of value changes you can copy", "No write function, by design", "Draft: tested on a simulator, not yet on a real PLC"]),
     ("Calc, Access, Notes, Parts", "Four small tools for the daily routine.", [
        "Calc: power, cable size, resistor colours, UK wiring colours, Ethernet pinouts", "Access: encrypted machine passwords", "Notes: service notes with annotated photos", "Parts: warehouse search with CSV and XLSX import"]),
     ("ESP32 Loader", "Flash ESP32, ESP32-S3 and CYD boards straight from the phone.", [
        "USB loader for .bin files with offsets", "MD5 verification and chip check", "Checked on a real ESP32 CYD board"]),
     ("Condition, Network and My Stuff", "Vibration and sound checks with history, Wi-Fi, Ethernet and Bluetooth analysis with ping, port scan and Modbus TCP read, and your own manuals kept offline.", ["In field testing"]),
    ]
    sec = "".join(f'<section class="tight"><div class="wrap split"><div><h2 style="font-size:1.8rem">{t}</h2><p class="intro">{d}</p></div><ul class="rules" style="display:block;border:0;margin:0;padding:0;list-style:none">' + "".join(f'<li style="padding:12px 0;border-bottom:1px solid var(--line)">{x}</li>' for x in items) + "</ul></div></section>" for t, d, items in cards)
    body = f'<div class="wrap page" style="padding-bottom:0"><h1>Tools and modules</h1><p class="intro">What each part of ServMod does today ({len(MODULES)} tools). Status labels are honest: release {APP_VERSION} is in testing, and modules marked draft have not been tried on live equipment yet.</p><div style="margin-top:26px">{status_legend()}</div><div class="scroll" style="margin-top:22px"><table class="tbl mods"><thead><tr><th>Module</th><th>What it does</th><th>Status</th></tr></thead><tbody>{module_rows()}</tbody></table></div></div>' + GALLERY + sec
    return page("features", "Tools and modules", "Everything ServMod does: inverters, printers, phone-sensor tools, USB stick tools, NFC and barcode labels, read-only PLC, calculators, encrypted passwords, notes, parts search and an ESP32 loader.", body, "/features.html")

def equipment():
    T, N = "Tested on a drive", "Not yet tried on a drive"
    drives = [("Hitachi L200", "RS-485 through the ServMod Box, RJ45 port under the rubber cover (pin 5 A+, pin 6 B-), 4800 8N1", T),
              ("Hitachi WL200", "USB cable (mini-USB) or USB-RS485 adapter", T),
              ("Hitachi WJ-C1", "USB cable straight to the phone (OTG), USB-RS485 adapter on terminals SP and SN, or the ServMod Box", T),
              ("Hitachi WJ200", "USB-RS485 adapter on terminals SP and SN, the mini-USB port, or the ServMod Box. Same parameter list as the WJ-C1.", "Partly tested"),
              ("Hitachi SJ200", "RS-485: USB-RS485 adapter or the ServMod Box. Same protocol as the L200, which is tested; no separate test on an SJ200.", "Partly tested"),
              ("Allen-Bradley PowerFlex 520 / 525", "USB-RS485 adapter on the DSI port, or the ServMod Box", T + " (525)"),
              ("Allen-Bradley PowerFlex 40", "USB-RS485 adapter or the ServMod Box on the DSI port (node 100 by default). All 150 parameters read, control and auto-detection checked on a drive.", T),
              ("Danfoss VLT FC 280", "USB cable, or USB-RS485 adapter on terminals 68 and 69", T),
              ("Danfoss VLT FC 302", "USB cable, USB-RS485 adapter, or the ServMod Box (its USB host port). Read, edit, backup, restore, compare, factory reset, start/stop and Setup checked on a drive, over USB, RS-485 and the Box. Safe Stop needs 24 V on terminal 37.", T),
              ("Danfoss VLT Micro Drive FC 51", "USB-RS485 adapter on terminals 68 and 69 (RS-485 only). Read, backup, compare and write checked on a drive; start/stop, Setup and the ServMod Box not yet.", "Partly tested"),
              ("Danfoss VLT 2800", "USB-RS485 adapter on terminals 68 and 69 or on the front DB9 (pins 8 and 9), also through the ServMod Box", T),
              ("Lenze 8400 StateLine C", "CAN through the ServMod Box or a USB-CAN adapter", T),
              ("Lenze 8400 BaseLine C / HighLine / TopLine", "Same CAN connection as the StateLine. The app picks the factory table by model (Auto, or choose by hand). BaseLine C is from the manual only.", N),
              ("Omron 3G3MX2 (MX2-V2)", "USB-RS485 adapter", N),
              ("Omron 3G3JX", "RS-485 through a USB-RS485 adapter. Profile built from the manual.", N),
              ("Mitsubishi FR-D700 / FR-E700", "RS-485 adapter. The FR-E700 uses the same profile.", N),
              ("Mitsubishi FR-E800", "PU port RJ45 through an RS-485 adapter or the ServMod Box", T),
              ("Schneider ATV320", "RS-485 adapter, Modbus RTU. Read and run, stop, speed and fault reset checked on a bench drive; full backup and restore not yet.", "Partly tested"),
              ("Siemens SINAMICS V20", "RS-485 adapter on terminals P+ and N- (6 and 7)", N),
              ("Siemens MICROMASTER 420 (MM420)", "USB-RS485 adapter or the ServMod Box, USS protocol. 466 parameters, backup, compare, restore, control and factory reset checked on a drive.", T),
              ("Siemens SIMOVERT P 6SE21", "RS-485 adapter, USS protocol (simple protocol, P20 = 000 or 001). Read, write, control and factory reset checked on a drive.", T),
              ("Danfoss iC2-Micro", "RS-485 adapter, Modbus RTU. 377 parameters from the Application Guide.", N),
              ("Delta MS300, INVT GD200A, ABB ACS355, Inovance MD500, Yaskawa GA500", "RS-485 adapter, Modbus RTU", N)]
    rows = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in drives)
    from devices import DEVICES as _D
    dev_list = "".join(f'<li><a href="/equipment/{x["slug"]}.html">{x["name"]}</a></li>' for x in _D)
    body = f"""<div class="wrap page">
<h1>Supported equipment</h1>
<p class="intro">Every drive uses the same screens: Backup, Parameters, Control, Settings and Faults. Reading, backup and compare are free. Writing, restore and manual control are part of the Pro plan.</p>
<p class="hint"><b>Tested on a drive:</b> read, written and restored on live equipment. <b>Partly tested:</b> some functions checked on a drive, the rest not yet. <b>Not yet tried on a drive:</b> built from the manufacturer's manual only.</p>
<h2 style="margin-top:48px;font-size:1.6rem">Inverters</h2>
<div class="scroll" style="margin-top:16px"><table class="tbl"><thead><tr><th>Drive</th><th>Connection</th><th>Status</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="intro" style="margin-top:16px">More models and brands will follow. Tell us which drive you need on the <a href="/requests.html">requests page</a>.</p>
<h2 style="margin-top:56px;font-size:1.6rem">PLCs, read only</h2>
<div class="scroll" style="margin-top:16px"><table class="tbl"><thead><tr><th>Controller</th><th>Protocol</th><th>Notes</th></tr></thead><tbody>
<tr><td>Omron</td><td>FINS over UDP, port 9600</td><td>DM, CIO, W, H and A areas. Types WORD, INT, DWORD, DINT, REAL, BOOL.</td></tr>
<tr><td>Allen-Bradley Logix and Micro800</td><td>EtherNet/IP, port 44818</td><td>Read a tag by name. Optional CPU slot for Logix.</td></tr>
<tr><td>Mitsubishi</td><td>MC protocol</td><td>Planned. Usually needs a port opened in GX Works.</td></tr>
</tbody></table></div>
<p class="intro" style="margin-top:16px">Siemens is not supported: it needs the PUT/GET function unlocked in the controller. The PLC module is a draft and has been tested on a simulator only.</p>
<h2 style="margin-top:56px;font-size:1.6rem">Control boards and panels</h2>
<div class="scroll" style="margin-top:16px"><table class="tbl"><thead><tr><th>Device</th><th>Connection</th><th>Status</th></tr></thead><tbody>
<tr><td>Bilwinco Q20 control board</td><td>USB-RS232 adapter or the ServMod Box (Wi-Fi or Bluetooth)</td><td>Backup and restore checked on a board</td></tr>
<tr><td>JUMO safetyM STB/STW 701150 temperature limiter</td><td>USB mini-B cable to the phone (OTG)</td><td>Tested: all functions of the app work on a test module. Do not test on a module that protects a machine.</td></tr>
<tr><td>Siemens OP17 operator panel</td><td>USB-RS232 adapter on the phone or in the ServMod Box</td><td>Write checked on spare panels</td></tr>
</tbody></table></div>
<h2 style="margin-top:56px;font-size:1.6rem">Printers</h2>
<p class="intro" style="margin-top:12px">Honeywell PM45 industrial thermal label printers, over Ethernet through a USB-C Ethernet adapter. The Cable check can also test the cable between the phone and any other network device.</p>
<h2 style="margin-top:56px;font-size:1.6rem">Adapters</h2>
<div class="prose"><ul>
<li><b>RS-485:</b> a USB-RS485 adapter with an FTDI, CP210x, CH34x or CH343 chip.</li>
<li><b>Ethernet:</b> any USB-C Ethernet adapter. Android handles it natively.</li>
<li><b>One USB-C port:</b> a phone has only one, so for Ethernet and RS-485 together use a powered USB-C hub.</li>
<li><b>CAN:</b> through the ServMod Box. Lenze 8400 is tested this way.</li></ul></div>
<h2 style="margin-top:56px;font-size:1.6rem">Device pages</h2>
<div class="prose"><ul>{dev_list}</ul></div>
<p class="intro" style="margin-top:20px">Wiring for each drive and the cables you need are on the <a href="/connect.html">Connect page</a>.</p>
</div>"""
    return page("equipment", "Supported equipment", "Inverters, PLCs and printers ServMod works with, plus the USB-RS485 and Ethernet adapters you need.", body, "/equipment.html")

HITACHI_PH = _ph("wl200-usb-port.jpg", "Close-up of the mini-USB port and RJ45 socket on the front of a Hitachi WL200 inverter", "WL200: mini-USB port above the RJ45", 900, 1125) + _ph("wl200-terminals.jpg", "Close-up of the control terminals of a Hitachi WL200 inverter", "WL200 control terminals", 900, 1125)
DANFOSS_PH = _ph("danfoss-terminals-68-69.jpg", "Two wires connected to terminals 68 and 69 of a Danfoss VLT FC 280", "FC 280: wires on terminals 68 (P) and 69 (N)", 900, 1125) + _ph("rs485-adapter.jpg", "A USB-RS485 adapter plugged into the phone, with two wires on its screw terminal", "USB-RS485 adapter with two wires", 900, 1125)

CABLES = '''<div class="photos adapters"><figure class="photo"><img src="/assets/adapters/otg-usbc-usba.jpg" width="900" height="675" loading="lazy" alt="A white USB-C OTG adapter with a USB-C plug and a USB-A socket"><figcaption><b>USB-C OTG adapter</b><br>USB-C plug on the phone, USB-A socket for the cable or adapter. Most connections start here.</figcaption></figure><figure class="photo"><img src="/assets/adapters/cable-usba-mini.jpg" width="900" height="675" loading="lazy" alt="A black USB-A to mini-USB cable"><figcaption><b>USB-A to mini-USB cable</b><br>For drives with a mini-B service port, such as the Hitachi WL200 keypad port.</figcaption></figure><figure class="photo"><img src="/assets/adapters/cable-usba-micro.jpg" width="900" height="675" loading="lazy" alt="A black USB-A to micro-USB cable"><figcaption><b>USB-A to micro-USB cable</b><br>For drives with a micro-USB service port.</figcaption></figure><figure class="photo"><img src="/assets/adapters/cable-usbc-usbb.jpg" width="900" height="675" loading="lazy" alt="A braided USB-C to USB-B cable"><figcaption><b>USB-C to USB-B cable</b><br>Square USB-B port, for example the Danfoss VLT FC 280. Goes straight into a USB-C phone.</figcaption></figure><figure class="photo"><img src="/assets/adapters/usb-rs232.jpg" width="900" height="675" loading="lazy" alt="A USB to RS-232 adapter with a USB-A plug and a 9-pin D-sub plug"><figcaption><b>USB to RS-232 adapter</b><br>USB-A plug, 9-pin D-sub plug. Used with an OTG adapter.</figcaption></figure></div>'''

def pricing():
    body = """<div class="wrap page"><div class="split"><div>
<h1>Pricing</h1>
<p class="intro">Use ServMod free as long as you like. Pro is a one-time purchase that unlocks writing to a drive. Pay by card or PayPal, here or in the app.</p>
<div class="actions" style="margin-top:28px"><a class="btn" data-dl href="/download.html"><svg class="ico" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 3v12m0 0l-5-5m5 5l5-5M5 20h14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg> Download free</a><a class="btn ghost" href="/support.html">Ask before you buy</a></div>
<table class="plans"><thead><tr><th></th><th>Free</th><th>Pro<br><small>&pound;40 once</small></th></tr></thead><tbody><tr><th scope="row">Connect, read and monitor drives</th><td class="y">&#10003;</td><td class="y">&#10003;</td></tr><tr><th scope="row">Fault history</th><td class="y">&#10003;</td><td class="y">&#10003;</td></tr><tr><th scope="row">Backup to a file and compare</th><td class="y">&#10003;</td><td class="y">&#10003;</td></tr><tr><th scope="row">Cable, wiring and fault-code cheat sheets, field tools</th><td class="y">&#10003;</td><td class="y">&#10003;</td></tr><tr><th scope="row">Write parameters to a drive</th><td class="n">&ndash;</td><td class="y">&#10003;</td></tr><tr><th scope="row">Restore a backup to a drive</th><td class="n">&ndash;</td><td class="y">&#10003;</td></tr><tr><th scope="row">Manual control (run the motor)</th><td class="n">&ndash;</td><td class="y">&#10003;</td></tr><tr><th scope="row">Fault reset and factory reset</th><td class="n">&ndash;</td><td class="y">&#10003;</td></tr><tr><th scope="row">Unlock writes on the ServMod Box</th><td class="n">&ndash;</td><td class="y">&#10003;</td></tr><tr><th scope="row">Wiring drawings and firmware to <a href="/modbox.html">build your own Box</a></th><td class="n">&ndash;</td><td class="y">&#10003;</td></tr></tbody></table>
<p class="hint"><b>Subscription, &pound;20 a year (optional).</b> An add-on for Pro owners: modules and drive brands released after you buy, and updated parameter lists and profiles. It cannot be bought without Pro. Pro stays with the version you own, and Free needs no code.</p>
</div><div class="prose">
<h2 style="margin-top:0">How a licence works</h2>
<ol>
<li>Buy Pro in the app (Settings, Subscription, Buy) or on this page. The optional Subscription is offered once you own Pro.</li>
<li>Pay by card or PayPal on the payment provider's secure page.</li>
<li>If you paid in the app, go back to it: it activates by itself in a few seconds. If you paid on this page, enter your Device ID (app: Settings, Subscription) and the activation code is emailed at once and shown on your account page.</li>
<li>A receipt arrives by email. If you lose or replace your phone, sign in with that email and move the licence to the new Device ID.</li></ol>
<p>The code is checked inside the app, so ServMod keeps working with no internet connection.</p>
<p>Stop always works, in every plan. Prices include all taxes; we are not VAT registered.</p>
<div id="shop" hidden></div>
<h2>What stays the same</h2>
<ul><li>The app has no ads and no tracking.</li><li>Update checks only download a small version file.</li><li>You can try the Free plan before you buy. Read the <a href="/refunds.html">refunds</a> and <a href="/licence.html">licence</a> terms.</li></ul>
</div></div></div>"""
    return page("pricing", "Pricing", "ServMod plans and prices: Free, Pro (one-time) and yearly Subscription. How licences, activation codes and accounts work.", body, "/pricing.html")

FAQ = [
 ("Do I need internet to use ServMod?", "No. Drive work, backups, wiring and fault codes all work offline. The app goes online only when you choose it: Check for updates, the optional cloud Backup folder, or Nameplate (Read with AI)."),
 ("Which phone do I need?", "An Android 7.0 or newer phone or tablet with USB host (OTG). Most phones from the last several years have it."),
 ("Which cable or adapter do I need?", "For drives, a USB-RS485 adapter with an FTDI, CP210x, CH34x or CH343 chip. For printers, a USB-C Ethernet adapter. See Connect: cables and wiring."),
 ("Can it damage my equipment?", "Writing parameters or running a motor can make machinery move or stop unexpectedly. Back up first, check every written value and test on the bench before a production machine. Read the terms of use."),
 ("Does it work on iPhone?", "No. ServMod is Android only."),
 ("Will it support my drive or PLC?", "More models are planned. Tell us what you need through the support form. Tell us the exact model and the protocol, if you know it."),
 ("What if I lose my phone?", "Each licence will be tied to your account email. Sign in, enter the Device ID of the new phone and get a new activation code."),
]
def about():
    body = """<div class="wrap page"><div class="prose">
<h1>About</h1>
<p class="intro">Author: Dariusz Grabowski. Maintenance engineer, United Kingdom.</p>
<p>Experience: about 30 years in maintenance. Industries: injection moulding, petrochemicals and refineries, robotics, car systems, food production with fast packing lines, solar panels.</p>
<p>Every module in ServMod exists because a job needed it. Each one is tested on real equipment before it is called ready.</p>
<h2>How the status labels work</h2>
<p>Every drive and every tool carries a label that says how far it has been checked. <b>Tested on a drive</b> means read, written and restored on live equipment. <b>Partly tested</b> means some functions were checked on a drive and the rest not yet. <b>Not yet tried on a drive</b> and <b>Draft</b> mean it was built from the manufacturer's manual or tested on a bench only. <b>In field testing</b> and <b>Ready</b> describe the tools of the app. If a label here ever looks wrong, tell us.</p>
<h2>Contact</h2>
<p>Write to <a href="mailto:support@servmod.com">support@servmod.com</a> or use the <a href="/support.html">support page</a>. A drive or protocol you would like supported goes on the <a href="/requests.html">requests page</a>.</p>
</div></div>"""
    return page("about", "About", "Who builds ServMod: a maintenance engineer with about 30 years of experience across industry.", body, "/about.html")

def support():
    faq = "".join(f'<details><summary>{q}</summary><div class="a"><p>{a}</p></div></details>' for q, a in FAQ)
    body = f"""<div class="wrap page"><div class="split rev"><div>
<h1>Support</h1>
<p class="intro">Tell us what you were doing, which drive or printer it was and what the screen said. A short answer from you saves a long exchange. Want a drive or feature added? Use the <a href="/requests.html">requests page</a>.</p>
<form class="f" id="support-form" data-endpoint="/api/support" novalidate style="margin-top:30px">
  <div class="row"><div><label for="name">Name</label><input id="name" name="name" autocomplete="name" required></div>
  <div><label for="email">Email</label><input id="email" name="email" type="email" autocomplete="email" required></div></div>
  <div><label for="topic">What is it about?</label><select id="topic" name="topic"><option>A question before buying</option><option>Problem connecting to a drive</option><option>Problem with a printer or PLC</option><option>Activation code or licence</option><option>A drive or device you want supported</option><option>Something else</option></select></div>
  <div><label for="info">Drive or device and app version</label><input id="info" name="info" placeholder="For example: Omron MX2, app 0.26"><div class="hint">Optional, but it helps.</div></div>
  <div><label for="message">Message</label><textarea id="message" name="message" required></textarea></div>
  <div class="hp" aria-hidden="true"><label>Leave empty<input name="website" tabindex="-1" autocomplete="off"></label></div>
  <div><button class="btn" type="submit">Send message</button></div>
  <div class="msg" id="form-msg" role="status"></div>
</form>
</div><div id="faq">
<h2 style="font-size:1.6rem;margin-bottom:18px">Common questions</h2>
{faq}
</div></div></div>"""
    return page("support", "Support", "Contact ServMod support and read answers to common questions about phones, adapters, drives and licences.", body, "/support.html")

def requests_page():
    body = """<div class="wrap page"><div class="split rev"><div>
<h1>Requests</h1>
<p class="intro">Tell us which drive, protocol or feature you need. We read the requests and use them to decide what ServMod learns next. A request is not a promise that a model will be added.</p>
<form class="f" id="request-form" novalidate style="margin-top:30px">
  <div><label for="r-kind">What are you asking for?</label><select id="r-kind" name="kind"><option value="device">A drive or device to support</option><option value="protocol">A communication protocol</option><option value="feature">A new feature</option><option value="other">Something else</option></select></div>
  <div><label for="r-device">Drive, device or feature</label><input id="r-device" name="device" maxlength="120" placeholder="For example: Siemens G120, Schneider ATV320" required></div>
  <div class="row"><div><label for="r-protocol">Protocol</label><input id="r-protocol" name="protocol" maxlength="120" placeholder="Modbus RTU, CAN, USS"><div class="hint">If you know it.</div></div>
  <div><label for="r-conn">How it connects</label><input id="r-conn" name="connection" maxlength="120" placeholder="RS-485, USB, RJ45, Bluetooth..."><div class="hint">If you know it.</div></div></div>
  <div><label for="r-details">What would you do with it?</label><textarea id="r-details" name="details" maxlength="3000" placeholder="For example: back up and compare parameters on 20 drives in a plant"></textarea></div>
  <div><label for="r-email">Email (optional)</label><input id="r-email" name="email" type="email" autocomplete="email"><div class="hint">Only if you want a reply or to hear when it is added. We do not add you to any list.</div></div>
  <div class="hp" aria-hidden="true"><label>Leave empty<input name="website" tabindex="-1" autocomplete="off"></label></div>
  <div><button class="btn" type="submit">Send request</button></div>
  <div class="msg" id="form-msg" role="status"></div>
</form>
</div><div>
<h2 style="font-size:1.6rem;margin-bottom:18px">Helpful to include</h2>
<ul>
<li>The exact model and series, for example VLT FC 280 rather than only Danfoss.</li>
<li>The port you use: RS-485 terminals, RJ45, USB, CAN.</li>
<li>A link to the communication manual, if you have one.</li>
<li>Whether you need to read parameters, write them, run the drive or read faults.</li>
</ul>
<p>Need help with a drive that is already supported? Use the <a href="/support.html">support page</a> instead.</p>
</div></div></div>"""
    return page("requests", "Requests", "Tell ServMod which drives, protocols and features you need next.", body, "/requests.html")

def download():
    body = """<div class="wrap page"><div class="split"><div>
<h1>Download ServMod</h1>
<p class="intro">The free version for Android 7.0 or newer. It needs no account and no code, and it works without a mobile signal.</p>
<div class="dlcard" id="dl-card">
  <p class="hint" style="margin:0 0 6px"><b>Recommended</b></p>
  <p style="margin:0 0 6px">__PLAY__</p>
  <p class="hint" style="margin:0 0 18px">Updates come from the store.</p>
  <p class="hint" style="margin:0 0 10px"><b>Direct APK download</b> (beta and the latest fixes)</p>
  <p id="dl-status" class="hint">Checking the latest version...</p>
  <p id="dl-main" hidden><a class="btn" id="dl-btn" href="/servmod/latest.apk">__ICON__ Direct APK download</a></p>
  <p id="dl-meta" class="hint" hidden></p>
  <p class="hint">Chrome will warn that the file "might be harmful": tap <b>Download anyway</b>. <a href="#install">How to install</a></p>
  <p class="hint">Pick one source and stay with it: the Play version and the website APK are signed differently, so one cannot update the other. To switch, make a backup in the app first, uninstall, then install the other one.</p>
  <p class="hint" style="font-size:.78rem">Google Play and the Google Play logo are trademarks of Google LLC.</p>
  <div id="dl-none" hidden><p>The download is not available right now. Please try again later or write to <a href="mailto:support@servmod.com">support@servmod.com</a>.</p></div>
</div>
<h2 style="font-size:1.4rem;margin-top:34px">What the free version does</h2>
<p>Reads and saves drive parameters, compares a backup with a drive, shows faults, and has the cable and wiring cheat sheets. Writing parameters back, restore and manual control are in Pro, which you buy inside the app. <a href="/pricing.html">Plans and prices</a>.</p>
</div><div class="prose">
<h2 id="install" style="margin-top:0">How to install</h2>
<p class="hint">These steps are for the direct APK download. Android shows a few warnings for every app installed from outside the store. If you want none of them, install from Google Play instead. In every screenshot below, the orange frame marks what to tap.</p>
<ol class="isteps">
<li class="istep"><span class="inum" aria-hidden="true">1</span><div><h3>Download the file</h3><p>Tap <b>Direct APK download</b> and wait for the file. Chrome says the file might be harmful, as it does for every APK. Tap <b>Download anyway</b>. If you downloaded it before, Chrome asks "Download file again?": tap <b>Download again</b>.</p><div class="ishots"><figure class="instshot"><img src="/assets/install/s1-chrome.jpg" width="560" height="1213" loading="lazy" alt="Chrome: tap Download anyway"><figcaption>Chrome: tap Download anyway</figcaption></figure></div></div></li>
<li class="istep"><span class="inum" aria-hidden="true">2</span><div><h3>Open the file</h3><p>When the download finishes, tap <b>Open</b> on the "File downloaded" message. You can also open the file from your Downloads folder. If Android asks, allow your browser or Files app to install apps from this source.</p><div class="ishots"><figure class="instshot"><img src="/assets/install/s2-open.jpg" width="560" height="1213" loading="lazy" alt="Tap Open"><figcaption>Tap Open</figcaption></figure></div></div></li>
<li class="istep"><span class="inum" aria-hidden="true">3</span><div><h3>Tap Install</h3><p>Android asks "Do you want to install this app?". Tap <b>Install</b>.</p><div class="ishots"><figure class="instshot"><img src="/assets/install/s3-install.jpg" width="560" height="487" loading="lazy" alt="Android: tap Install"><figcaption>Android: tap Install</figcaption></figure></div></div></li>
<li class="istep"><span class="inum" aria-hidden="true">4</span><div><h3>Play Protect: continue the installation</h3><p>Google Play Protect has not seen the app before, so it asks about a security check. Your phone shows one of these two screens. On the first, tap <b>Don't send</b>: nothing is uploaded and the installation continues. (<b>Send this time</b> uploads only the ServMod app file to Google for a check; it is up to you.) On the second, tap <b>More details</b>, then <b>Install without scanning</b>. Do not tap <b>Don't install app</b>.</p><div class="ishots"><figure class="instshot"><img src="/assets/install/s4a-playprotect.jpg" width="560" height="1213" loading="lazy" alt="Screen A: tap Don't send"><figcaption>Screen A: tap Don't send</figcaption></figure><figure class="instshot"><img src="/assets/install/s4b-details.jpg" width="560" height="1213" loading="lazy" alt="Screen B: tap More details"><figcaption>Screen B: tap More details</figcaption></figure><figure class="instshot"><img src="/assets/install/s4c-without-scan.jpg" width="560" height="1213" loading="lazy" alt="Screen B: tap Install without scanning"><figcaption>Screen B: tap Install without scanning</figcaption></figure></div></div></li>
<li class="istep"><span class="inum" aria-hidden="true">5</span><div><h3>Open ServMod and accept the terms</h3><p>Tap <b>Open</b> when the installation is done. Read the terms, tick the box and tap <b>Accept and continue</b>.</p><div class="ishots"><figure class="instshot"><img src="/assets/install/s5-terms.jpg" width="560" height="1213" loading="lazy" alt="Terms: tick the box, then tap Accept and continue"><figcaption>Terms: tick the box, then tap Accept and continue</figcaption></figure></div></div></li>
<li class="istep"><span class="inum" aria-hidden="true">6</span><div><h3>Start using it</h3><p>You land on the home screen with all the tools. The <b>FREE</b> label shows that no code is needed. Plug in your OTG adapter and cable when you reach a drive.</p><div class="ishots"><figure class="instshot"><img src="/assets/install/s6-home.jpg" width="560" height="1213" loading="lazy" alt="ServMod home screen"><figcaption>ServMod home screen</figcaption></figure></div></div></li>
</ol>
<h3>If Play Protect blocks the installation</h3>
<p>When you install the APK, Play Protect may ask to scan the file or may block the installation, for example on a company network. Then install over mobile data or another network, or switch off Play Protect scanning while you install.</p>
<h2>Updates</h2>
<p>See <a href="/whats-new.html">what is new</a> in each version. The app checks this site for a new version and tells you. It downloads only a small version file. Nothing else is sent.</p>
<h2>Check the file</h2>
<p class="hint">SHA-256 of the current file, to compare after the download:</p><p id="dl-sha" class="mono" style="word-break:break-all;font-size:.85rem"></p>
<p>Questions? See <a href="/connect.html">Connect: cables and wiring</a> or <a href="/support.html">support</a>.</p>
</div></div></div>""".replace("__ICON__", ICON_SVG).replace("__PLAY__", play_badge(64))
    return page("", "Download", "Download the free version of ServMod for Android: parameter backup and compare for inverters, with cable and wiring cheat sheets.", body, "/download.html")

def manuals():
    body = """<div class="wrap page"><h1>Fault codes and parameters</h1>
<p class="intro">Look up a fault code or a parameter for the drives ServMod works with. The answers are short summaries written by us. Each one points to the page of the manufacturer's manual it comes from, so you can read the original.</p>
<div class="f" style="margin-top:26px"><div class="row"><div><label for="mq">Search</label><input id="mq" type="search" placeholder="E04, F013, P-12, acceleration time" autocomplete="off"></div>
<div><label for="mm">Drive</label><select id="mm"><option value="">All drives</option></select></div></div></div>
<div id="mres" style="margin-top:24px"></div>
<p class="chips"><a href="/fault-codes/wj200/">Hitachi WJ200 fault codes</a><a href="/fault-codes/pf520/">PowerFlex 520 fault codes</a><a href="/fault-codes/mx2/">Omron MX2 fault codes</a><a href="/fault-codes/fc280/">Danfoss FC 280 fault codes</a></p>
<p class="hint" style="margin-top:30px">These summaries are a quick aid and can contain mistakes or be out of date. Always check the manufacturer's current manual before changing settings on a machine. ServMod is not affiliated with Hitachi, Rockwell Automation, Allen-Bradley, Omron or Danfoss; product names belong to their owners.</p></div>"""
    return page("manuals", "Fault codes and parameters", "Quick look-up of drive fault codes and parameters for Hitachi WJ200, PowerFlex 520, Omron MX2 and Danfoss FC 280, with links to the manufacturer manuals.", body, "/manuals/", extra_head='<script src="/manuals.js" defer></script>')

def account():
    body = """<div class="wrap page" id="acct"><h1>Your account</h1>
<noscript><p>This page needs JavaScript.</p></noscript>
<div id="a-msg" class="msg" role="status"></div>
<section id="a-login" hidden>
  <p class="intro">Sign in with your e-mail address. We send you a one-time link and a 6-digit code. There is no password to remember.</p>
  <form class="f" id="a-form1" style="margin-top:24px;max-width:460px" novalidate>
    <div><label for="a-email">E-mail</label><input id="a-email" type="email" autocomplete="email" required></div>
    <div><button class="btn" type="submit">Send sign-in link</button></div>
  </form>
  <form class="f" id="a-form2" style="margin-top:24px;max-width:460px" hidden novalidate>
    <p>Check your inbox. Click the link, or enter the code here. It is valid for 15 minutes.</p>
    <div><label for="a-code">6-digit code</label><input id="a-code" inputmode="numeric" autocomplete="one-time-code" maxlength="6" pattern="[0-9]*"></div>
    <div><button class="btn" type="submit">Sign in</button></div>
  </form>
</section>
<section id="a-main" hidden>
  <p class="intro">Signed in as <b id="a-who"></b>. <a href="#" id="a-out">Sign out</a></p>
  <h2 style="font-size:1.5rem;margin:30px 0 10px">Your licence</h2>
  <div id="a-ents"></div>
  <h2 style="font-size:1.5rem;margin:30px 0 10px">Activate a phone</h2>
  <p class="hint">Open ServMod on the phone, go to the licence screen and copy the Device ID. Paste it here to get the activation code. If you change phones, release the old one first.</p>
  <form class="f" id="a-dev" style="margin-top:14px;max-width:560px" novalidate>
    <div class="row"><div><label for="a-did">Device ID</label><input id="a-did" autocomplete="off" autocapitalize="characters" spellcheck="false"></div>
    <div><label for="a-lab">Name (optional)</label><input id="a-lab" maxlength="60" placeholder="e.g. Work phone"></div></div>
    <div><button class="btn" type="submit">Get activation code</button></div>
  </form>
  <div id="a-code-out" style="margin-top:16px"></div>
  <h2 style="font-size:1.5rem;margin:30px 0 10px">Your phones</h2>
  <div id="a-devs"></div>
  <h2 style="font-size:1.5rem;margin:30px 0 10px">Your data</h2>
  <p><a class="btn ghost" href="/api/me/export" download="servmod-account.json">Download my data</a> <button class="btn ghost" id="a-del" type="button">Delete my account</button></p>
</section>
<section id="a-admin" hidden>
  <h2 style="font-size:1.5rem;margin:40px 0 10px">Admin</h2>
  <div class="adchips" style="margin:0 0 14px"><button type="button" class="chip on" data-tab="lic">Licences</button> <button type="button" class="chip" data-tab="req">Requests</button> <button type="button" class="chip" data-tab="sup">Support</button> <button type="button" class="chip" data-tab="vis">Visits</button> <button type="button" class="chip" data-tab="grant">Give licence</button> <button type="button" class="chip" data-tab="lo">Line Order</button></div>
  <div id="ad-p-lic">
    <label for="ad-q" class="hint">Search by e-mail, Device ID, Google Play id (play-...), order id or licence number</label>
    <input id="ad-q" type="search" placeholder="e.g. john@, play-7d8b, ABCD-1234, #12" autocomplete="off" style="width:100%;max-width:560px">
    <div id="ad-lf" class="adchips" style="margin:12px 0"></div>
    <div id="ad-lr"></div>
    <p class="hint" style="margin-top:14px"><b>Disable licence</b> = use after a refund: no new codes and no Box firmware, nothing is deleted, phones with a code keep working. <b>Delete permanently</b> = only for disabled licences and accounts without a licence: clears the list, orders stay.</p>
    <p><button class="btn ghost" id="ad-lm" type="button" style="display:none">Show more</button></p>
  </div>
  <div id="ad-p-req" hidden><div id="ad-r"></div></div>
  <div id="ad-p-sup" hidden><div id="ad-t"></div></div>
  <div id="ad-p-vis" hidden><div id="ad-v"></div></div>
  <div id="ad-p-lo" hidden>
  <form class="f" id="a-lo" style="max-width:560px" novalidate>
  <p class="hint">Service licence for the Line Order System service app (local technicians). The technician opens the app, copies the Device ID from the Licence screen and sends it to you. The code works only on that phone, only for the plants given here, until the end date.</p>
  <div class="row"><div><label for="lo-name">Technician name</label><input id="lo-name" maxlength="40" placeholder="e.g. J. Smith, Maintenance"></div>
  <div><label for="lo-dev">Device ID</label><input id="lo-dev" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="XXXX-XXXX-XXXX-XXXX"></div></div>
  <div><label for="lo-sys">System codes (plants), comma separated</label><input id="lo-sys" autocomplete="off" inputmode="numeric" placeholder="1234-5678-9012"></div>
  <div><label><input id="lo-all" type="checkbox"> All plants (only for people you fully trust)</label></div>
  <div class="row"><div><label for="lo-months">Valid for</label><select id="lo-months"><option value="1">1 month</option><option value="3">3 months</option><option value="6">6 months</option><option value="12" selected>1 year</option><option value="24">2 years</option><option value="0">No end date</option></select></div>
  <div><label for="lo-note">Note (optional)</label><input id="lo-note" maxlength="120" placeholder="e.g. company, phone"></div></div>
  <div><button class="btn" type="submit">Make licence code</button></div></form>
  <div id="lo-out" style="margin-top:16px"></div>
  <h3 style="margin:24px 0 8px">Issued</h3><div id="lo-list"></div>
  <details style="margin-top:14px"><summary class="hint">Public key (must match the one in the firmware and apps)</summary><pre id="lo-pub" style="font-size:.75rem;white-space:pre-wrap"></pre></details>
  </div>
  <div id="ad-p-grant" hidden>
  <form class="f" id="a-grant" style="max-width:560px" novalidate>
  <p class="hint">Gives a free licence to this e-mail straight away, no payment. Nothing is sent to the customer unless the box below is ticked.</p>
  <div><label for="g-email">Customer e-mail</label><input id="g-email" type="email"></div>
  <div class="row"><div><label for="g-plan">What they get</label><select id="g-plan"><option value="all">Everything (Pro + Subscription, no end date)</option><option value="pro">Pro only (no end date)</option><option value="pro_sub">Pro + Subscription for a period</option><option value="sub">Subscription only, for a period</option></select></div>
  <div><label for="g-years">Subscription period</label><select id="g-years"><option value="1">1 year</option><option value="2">2 years</option><option value="3">3 years</option></select></div></div>
  <div class="row"><div><label for="g-seats">Phones</label><input id="g-seats" type="number" min="1" max="20" value="1"></div></div>
  <div><label><input id="g-notify" type="checkbox" checked> E-mail the customer how to activate it</label></div>
  <div><button class="btn" type="submit">Give licence</button></div></form>
  <form class="f" id="a-act" style="max-width:560px;margin-top:26px" novalidate>
  <h3>Activate a phone by Device ID</h3>
  <p class="hint">No e-mail, no login. The app on that phone collects the code itself (Settings &gt; Subscription, or at start-up). Disable it later under Licences &gt; Given free.</p>
  <div><label for="x-dev">Device ID</label><input id="x-dev" placeholder="XXXX-XXXX-XXXX-XXXX" autocapitalize="characters" autocomplete="off"></div>
  <div><label for="x-name">Name (optional)</label><input id="x-name" maxlength="60"></div>
  <div><label for="x-plan">What it gets</label><select id="x-plan"><option value="all">Everything (Pro + Subscription, no end date)</option><option value="pro">Pro only</option><option value="pro_sub">Pro + Subscription for 1 year</option></select></div>
  <div><button class="btn" type="submit">Activate device</button></div></form>
  </div>
</section></div>"""
    return page("", "Your account", "Sign in to ServMod to manage your licence and activation codes.", body, "/account/", extra_head='<script src="/account.js" defer></script>', noindex=True)

def doc(key, title, desc, path, inner, draft=True):
    note = '<div class="draft-note">Draft. This page will be completed and reviewed before ordering opens.</div>' if draft else ""
    body = f'<div class="wrap page"><div class="prose"><h1>{title}</h1>{note}{inner}</div></div>'
    return page(key, title, desc, body, path)

TERMS = """<p>ServMod is professional diagnostic and programming software for use by qualified, experienced technicians. It can change parameters of connected equipment, such as inverters, start and stop motors, and read from controllers. By using this application you confirm and agree that:</p>
<ol>
<li>You are a competent person who understands variable frequency drives, the connected machinery and the manufacturer's documentation, and you will follow the applicable safety rules and regulations at your site.</li>
<li>Starting a motor or changing parameters can cause machinery to move unexpectedly, damage equipment, stop production or injure people. You must make sure that the machine, the area around it and the people near it are safe before you do either.</li>
<li>You will make and check a backup of the equipment parameters before writing anything. You are responsible for verifying every written value on the drive.</li>
<li>You use this software entirely at your own risk. It is provided "as is" with no warranty of any kind, express or implied, including fitness for a particular purpose and accuracy of parameter data.</li>
<li>To the maximum extent permitted by law, the author (Dariusz Grabowski) accepts no liability for any damage, loss, injury, downtime, data loss or warranty claims arising from the use or misuse of this software. Nothing here limits liability that cannot be limited by law.</li>
<li>This is an independent tool. It is not made, approved or supported by Hitachi, Omron, Rockwell Automation or any other manufacturer. Product and company names belong to their owners. Using it may affect your equipment's manufacturer warranty.</li>
<li>This software and its data may not be copied, redistributed or reverse engineered without the author's written permission.</li>
</ol>
<p>ServMod is not a safety function and must never be used as an emergency stop.</p>
<h2>Buying a licence</h2><p>Pro and Subscription are digital licences sold by the author (Dariusz Grabowski, United Kingdom) through servmod.com and the app, paid by card or PayPal. Prices are shown before you pay and include all taxes. The licence terms are on the <a href="/licence.html">licence page</a> and refunds are covered on the <a href="/refunds.html">refunds page</a>. The Free plan never expires. These terms are governed by the laws of the United Kingdom, and nothing in them takes away your statutory consumer rights.</p>"""
PRIVACY = """<p>Last updated 20 November 2026. This page covers this website and the version of the app that you download from servmod.com. The version installed from Google Play has its own short page: <a href="/app-privacy.html">App privacy (Google Play version)</a>. To ask for your data to be deleted, see <a href="/delete-data.html">Delete data</a>.</p>
<h2>Website assistant</h2><p>When the "Ask ServMod" assistant is shown on the site, the text you type is sent to our own server and answered by an AI model that runs on our own computer. It is not sent to any other AI company. We do not store the conversation; we only keep a short-lived counter of requests per visitor to stop abuse. Please do not type personal or confidential data into it. Its answers can be wrong, so always check the manufacturer manual.</p>
<h2>The app</h2><p>ServMod has no accounts, no advertising, no analytics and no crash reporting. It never sends your parameter backups, printer lists, notes, passwords or logs to us. Everything stays on your phone unless you choose to share a file yourself. The app uses the internet only for the following:</p>
<ul>
<li><strong>Updates</strong> (version from servmod.com only): it downloads a small version file, and the update file itself when you choose to install it. The request carries the app version number but no personal identifier.</li>
<li><strong>Buying and activation</strong>: only when you open the purchase or activation screen, the app sends the product, your Device ID and a one-time token to servmod.com. Payment itself is handled by Stripe or PayPal.</li>
<li><strong>ServMod Box firmware</strong> (licence holders): when you download firmware for the Box, the app sends your licence key to servmod.com so that we can check it.</li>
<li><strong>Nameplate, Drive ID, Easy AI, Setup photo and Parts photo search</strong> (optional): when you tap "Read with AI" (or use the optional online photo search in Parts) and have accepted the notice, the photo you took goes from your phone straight to the Google Gemini API with your own API key, which is stored only on your phone. It does not pass through us.</li>
<li><strong>Local network tools</strong>: connections to an address that you type in (for example a PLC, an OBD adapter or the Box) stay on your local network.</li>
</ul>
<p>Text and barcode recognition run on the phone through Google Play services, which may download its own recognition model; that is done by Google, not by ServMod. The Backup module writes an encrypted copy to a folder you pick, for example in your own Google Drive, and that provider then holds the file under your account.</p>
<p>The Device ID shown in the app is a code derived from your phone. It is sent to us only when you buy or activate, to create your activation code.</p>
<h2>This website</h2><p>The site uses no advertising cookies and no third-party analytics. To see whether anyone visits, our own server counts page views and download clicks: it stores the page, the date and a one-way hash of your IP address and browser that changes every day, so a visitor cannot be followed from one day to the next, and it never stores the IP address itself. Fonts are served from this site, not from a third party. Cloudflare delivers the site and may process technical request data such as IP address to protect and speed it up.</p>
<h2>Requests</h2><p>If you send a request for a drive, protocol or feature we store what you wrote, the time, and your email address only if you gave one. We use it to decide what to build and to reply if you asked for a reply. We do not add you to any list and we do not share requests.</p><h2>Waiting list</h2><p>If you join the waiting list we store your email address, the time you joined and whether you confirmed it, only to tell you when a new version of ServMod is released. We ask you to confirm the address first, every message from us has an unsubscribe link, and unsubscribing deletes the entry. We do not share the list with anyone except the email service that delivers our messages.</p>
<h2>Support messages</h2><p>If you write to support, we keep your name, email address and message to answer you and to help with later questions.</p>
<h2>Ordering and licences</h2><p>When you buy, we store your email address, the Device ID you give us, the activation code we issue and a record of the order (what you bought, when and for how much). We use them only to issue and re-issue your code, to send you receipts and to answer support. Card and PayPal payments are handled by our payment providers, Stripe and PayPal, and we never see your card details; they keep their own records under their own privacy policies.</p>
<p>We keep order records for as long as accounting rules require. You can sign in and delete your account at any time, which removes your login, licences and activation codes, or write to support to ask us to delete the rest.</p>
<h2>What we do not keep</h2><p>We do not store your parameter backups, photos, notes, printer lists, passwords or any other files from the app. They stay on your phone or in the cloud folder you choose yourself. Beyond your email address and the items above, we hold no customer data.</p>
<h2>Contact</h2><p>The controller of the data is Dariusz Grabowski, United Kingdom. Contact: <a href="mailto:support@servmod.com">support@servmod.com</a>.</p>"""
APP_PRIVACY = """<p>Last updated 20 November 2026. This page describes the ServMod app when it is installed from Google Play. The controller of the data is Dariusz Grabowski, United Kingdom. Contact: <a href="mailto:support@servmod.com">support@servmod.com</a>.</p>
<h2>In short</h2><p>The app has no accounts, no advertising, no analytics and no crash reporting. We do not sell or share your data. Your parameter backups, printer lists, notes, settings, measurements and logs stay on your phone.</p>
<h2>What the app sends over the internet</h2><ul>
<li><strong>ServMod Box firmware</strong> (only if you own a licence): when you choose to download firmware for the ServMod Box, the app sends your licence key to servmod.com to check it. We keep a short record of that download (time and the licence it belongs to) to protect the service.</li>
<li><strong>Google Gemini</strong> (optional): when you tap "Read with AI" in Nameplate, Drive ID, Easy AI or Setup, or choose the online photo search in Parts, and have accepted the notice, the photo you took is sent from your phone to the Google Gemini API with your own API key, which is stored only on your phone. It does not pass through our server. Google processes it under its own terms.</li>
<li><strong>Local network</strong>: connections to an address that you type in (for example a PLC, an OBD adapter or the ServMod Box) stay on your local network.</li>
</ul>
<p>This version of the app does not check for updates itself, because Google Play updates it. Text and barcode recognition run on the phone through Google Play services, which may download its own recognition model; that is done by Google, not by ServMod.</p>
<h2>Permissions and why</h2><ul>
<li><strong>Camera</strong>: photographing a motor plate or drive label, scanning barcodes, and the measuring tools. Photos are not stored by us.</li>
<li><strong>Microphone</strong>: the leak finder listens to the sound and analyses it on the phone. Audio is not recorded or sent anywhere.</li>
<li><strong>Location, Bluetooth and Wi-Fi scanning</strong>: finding a nearby ServMod Box or device, and the position used by the Solar tool to calculate the sun's path. The position stays on the phone and is not used for tracking.</li>
<li><strong>NFC</strong>: reading and writing NFC tags you scan.</li>
<li><strong>USB</strong>: connecting adapters, drives, printers and the ServMod Box.</li>
<li><strong>Files you choose</strong>: the Backup module writes an encrypted copy to a folder you pick, for example in your own Google Drive, and that provider then holds the file under your account.</li>
</ul>
<h2>Google Play</h2><p>Google installs and updates the app and may collect data under its own privacy policy. We do not receive that data.</p>
<h2>Children</h2><p>The app is made for professional maintenance technicians and is not directed at children.</p>
<h2>Your rights and deleting data</h2><p>We hold almost no data about users of this version. If you want anything deleted or want to know what we hold, see <a href="/delete-data.html">Delete data</a> or write to <a href="mailto:support@servmod.com">support@servmod.com</a>. Under UK GDPR you can also ask for a copy of your data and complain to the Information Commissioner's Office. We will update this page when the app changes what it sends.</p>"""
DELETE_DATA = """<p>Last updated 20 November 2026. This page explains how to delete data connected with ServMod. Contact: <a href="mailto:support@servmod.com">support@servmod.com</a>.</p>
<h2>The app</h2><p>The app has no accounts. Your backups, notes, settings and logs are stored on your phone only, so you delete them yourself: open Android Settings, then Apps, then ServMod, then Storage, and choose Clear data, or uninstall the app. Files you saved to a folder you picked, for example the encrypted Backup copy in your own Google Drive, are held by that provider and you delete them there.</p>
<p>If you downloaded ServMod Box firmware, we kept a short record of the download (time and licence). Write to us to have it deleted.</p>
<h2>The website and your orders</h2><ul>
<li><strong>Account</strong>: sign in at <a href="/account/">your account page</a> and delete the account. This removes your login, licences and activation codes.</li>
<li><strong>Support messages, requests and anything else</strong>: write to <a href="mailto:support@servmod.com">support@servmod.com</a> from the address you used and say what to delete. We reply within one month.</li>
<li><strong>Website assistant</strong>: we do not store the conversations.</li>
</ul>
<h2>What we may have to keep</h2><p>Order records are kept for as long as accounting and tax rules require. Payment providers (Stripe, PayPal) keep their own records under their own policies. Everything else is deleted on request.</p>"""
REFUNDS = """<p>Last updated 26 October 2026. These terms do not affect your statutory rights.</p>
<h2>Try before you buy</h2><p>The Free plan needs no code and no payment. Please try it with your equipment before you buy Pro or Subscription.</p>
<h2>Digital delivery and the 14-day right to cancel</h2><p>ServMod licences are digital content. The activation code is issued straight after payment. UK consumers can normally cancel a digital purchase within 14 days, but when you buy you ask us to start delivery at once and you accept that you lose the right to cancel once the code has been issued. We show this wording at checkout.</p>
<h2>If it does not work for you</h2><p>If the app does not work with your equipment, write to <a href="mailto:support@servmod.com">support@servmod.com</a> within 30 days of purchase and describe the problem. We will try to fix it. If we cannot, we will refund the licence in full.</p>
<h2>How refunds are paid</h2><p>Refunds go back to the card or PayPal account you paid with, normally within 5 working days of us agreeing the refund. When a refund is paid, the licence for that purchase is withdrawn.</p>
<h2>Subscription</h2><p>Subscription is a one-year add-on for Pro owners and is sold only to them. It is a one-year pass. It does not renew by itself and we never charge you again without you buying again.</p>
<h2>Lost or replaced phone</h2><p>This is not a refund case. Move your licence to the new Device ID from your account page.</p>"""
LICENCE = """<p>Last updated 26 October 2026.</p>
<h2>Plans</h2><p><b>Free</b> needs no code. <b>Pro</b> is a one-time purchase that unlocks writing parameters, restore, manual control, fault and factory reset, and keeps working for the version you own. <b>Subscription</b> is an optional yearly add-on for Pro owners and covers modules and drive brands released after you buy, and updates of the parameter lists and profiles. Prices are shown on the <a href="/pricing.html">pricing page</a>.</p>
<h2>What you get</h2><p>A personal, non-transferable licence to use ServMod on one Android device at a time. The licence belongs to your account email, not to one phone.</p>
<h2>Activation</h2><p>An activation code is created from your Device ID and signed. The app checks the signature offline. You can move the licence to a new Device ID from your account page if the old phone is lost, broken or replaced; a few moves per year are included.</p>
<h2>Not allowed</h2><p>Copying, redistributing, sharing activation codes or reverse engineering the app. See also the <a href="/terms.html">terms of use</a>.</p>"""
def not_found():
    body = '<div class="wrap page"><div class="prose"><h1>Page not found</h1><p class="intro">That page does not exist. Try the <a href="/">home page</a>, the <a href="/features.html">modules</a> or the <a href="/support.html">support page</a>.</p></div></div>'
    return page("", "Page not found", "This page does not exist.", body, "/404.html", noindex=True)

WIRING = [
 ("hitachi-wl200", "Hitachi WL200", "T", ["hitachi_wl200_1_usb_direct", "hitachi_wl200_2_box_usb", "hitachi_wl200_3_adapter_rs485", "hitachi_wl200_4_box_rs485"]),
 ("hitachi-wjc1", "Hitachi WJ C1", "T", ["hitachi_wjc1_1_box_usb", "hitachi_wjc1_2_adapter_rs485", "hitachi_wjc1_3_box_rs485", "hitachi_wjc1_4_usb_direct"]),
 ("hitachi-wj200", "Hitachi WJ200", "P", ["hitachi_wj200_1_usb_direct", "hitachi_wj200_2_box_usb", "hitachi_wj200_3_adapter_rs485", "hitachi_wj200_4_box_rs485"]),
 ("pf525", "Allen-Bradley PowerFlex 525", "T", ["pf525_1_adapter_rs485", "pf525_2_box_rs485"]),
 ("danfoss-fc280", "Danfoss VLT FC 280", "T", ["danfoss_fc280_1_usb_direct", "danfoss_fc280_2_adapter_rs485", "danfoss_fc280_3_box_rs485"]),
 ("danfoss-2800", "Danfoss VLT 2800", "T", ["danfoss_vlt2800_1_adapter_rs485", "danfoss_vlt2800_2_box_rs485", "danfoss_vlt2800_3_adapter_db9", "danfoss_vlt2800_4_box_db9"]),
 ("danfoss-fc51", "Danfoss VLT Micro Drive FC 51", "P", ["danfoss_fc51_1_adapter_rs485", "danfoss_fc51_2_box_rs485"]),
 ("lenze8400", "Lenze 8400 (CAN)", "T", ["lenze8400_1_box_can"]),
 ("omron-mx2", "Omron MX2", "N", ["omron_mx2_1_adapter_rs485", "omron_mx2_2_box_rs485"]),
 ("mitsubishi", "Mitsubishi FR-D700", "N", ["mitsubishi_frd700_1_adapter_rs485", "mitsubishi_frd700_2_box_rs485"]),
 ("atv320", "Schneider ATV320", "P", ["atv320_1_adapter_rs485", "atv320_2_box_rs485"]),
 ("v20", "Siemens SINAMICS V20", "N", ["siemens_v20_1_adapter_rs485", "siemens_v20_2_box_rs485"]),
 ("delta", "Delta MS300", "N", ["delta_ms300_1_adapter_rs485", "delta_ms300_2_box_rs485"]),
 ("invt", "INVT GD200A", "N", ["invt_gd200a_1_adapter_rs485", "invt_gd200a_2_box_rs485"]),
 ("pf40", "Allen-Bradley PowerFlex 40", "T", ["pf40_1_adapter_rs485", "pf40_2_box_rs485"]),
 ("mm420", "Siemens MICROMASTER 420", "T", ["mm420_1_adapter_rs485", "mm420_2_box_rs485"]),
 ("p6se21", "Siemens SIMOVERT P 6SE21", "T", ["p6se21_1_adapter_rs485", "p6se21_2_box_rs485"]),
 ("ic2", "Danfoss iC2-Micro", "N", ["danfoss_ic2_1_adapter_rs485", "danfoss_ic2_2_box_rs485"]),
 ("jumo", "JUMO safetyM STB/STW 701150", "T", ["jumo_usb"]),
 ("abb", "ABB ACS355", "N", ["abb355_1_adapter_rs485", "abb355_2_box_rs485"]),
 ("inovance", "Inovance MD500", "N", ["inovance_md500_1_adapter_rs485", "inovance_md500_2_box_rs485"]),
 ("yaskawa", "Yaskawa GA500", "N", ["yaskawa_ga500_1_adapter_rs485", "yaskawa_ga500_2_box_rs485"]),
 ("e5cn", "Omron E5CN temperature controller", "N", ["omron_e5cn_1_adapter_rs485", "omron_e5cn_2_box_rs485"]),
 ("smartstep", "Omron SMARTSTEP A servo", "N", ["smartstep_1_adapter_rs232", "smartstep_2_box_ftdi_rs232"]),
 ("cj1m", "Omron CJ1M PLC", "N", ["omron_cj1m_1_adapter_rs232", "omron_cj1m_2_box_ftdi_rs232"]),
 ("op17", "Siemens OP17 operator panel", "D", ["op17_1_adapter_rs232", "op17_2_box_ftdi_rs232"]),
]
PBADGE = {"F": '<span class="st test">In field testing</span>', "T": '<span class="st test">Tested on a drive</span>', "P": '<span class="st test">Partly tested</span>', "N": '<span class="st draft">Not yet tried on a drive</span>', "D": '<span class="st draft">Draft, spare panels only</span>'}
CONNECT_EXTRA = {
 "hitachi-wl200": '<div class="photos">' + HITACHI_PH + '</div><dl class="kv"><dt>WL200</dt><dd>USB cable (mini-USB) from the drive, or a USB-RS485 adapter on the RS-485 terminals</dd><dt>WJ200</dt><dd>USB-RS485 adapter on the RS-485 terminals, or the mini-USB port. If the phone cannot power the drive over USB, use the ServMod Box USB host or RS-485.</dd><dt>Defaults</dt><dd>Slave 1, 9600 baud, 8-N-1</dd></dl>',
 "danfoss-fc280": '<div class="photos">' + DANFOSS_PH + '</div><dl class="kv"><dt>Adapter A (D+)</dt><dd>to terminal 68 (P)</dd><dt>Adapter B (D-)</dt><dd>to terminal 69 (N)</dd><dt>Defaults</dt><dd>Address 1, 9600 baud, 8 data bits, even parity, 1 stop bit (8-E-1)</dd></dl><p>Use an isolated adapter if you can, and check the drive\'s bus parameters (group 8) if it does not answer.</p>',
 "omron-mx2": '<dl class="kv"><dt>Adapter A (D+)</dt><dd>to RS+ on the control terminals</dd><dt>Adapter B (D-)</dt><dd>to RS- on the control terminals</dd><dt>Defaults</dt><dd>Slave 1, 9600 baud, 8-N-1</dd><dt>Termination</dt><dd>Switch on the 120 ohm termination on the last drive</dd></dl><p>The RJ45 is for the remote operator only, not for ServMod. Changes to C071 to C075 apply after a power cycle.</p>',
 "pf525": '<dl class="kv"><dt>Connection</dt><dd>USB-RS485 adapter on the DSI RJ45, pins 4 (TxRxD+) and 5 (TxRxD-)</dd><dt>Defaults</dt><dd>Node 100, 9600 baud, 8-N-1</dd></dl><p>The left RJ45 is EtherNet/IP and the right one is DSI.</p>',
}
def connect_page():
    chips = "".join(f'<a href="#{k}">{n}</a>' for k, n, _, _ in WIRING)
    secs = ""
    for k, n, st, fs in WIRING:
        figs = ""
        for f in fs:
            w, h = Image.open(os.path.join(OUT, "assets", "wiring", f + ".webp")).size
            figs += f'<a class="wd" href="/assets/wiring/{f}.webp" target="_blank" rel="noopener"><img src="/assets/wiring/{f}.webp" width="{w}" height="{h}" loading="lazy" alt="Wiring diagram: {n}, {f.split("_",2)[-1].replace("_", " ")}"></a>'
        dev = next((x["slug"] for x in DEVICES if x["wiring"] == k), None)
        more = f' <a class="btn ghost" style="font-size:.85rem;padding:6px 12px" href="/equipment/{dev}.html">Device page</a>' if dev else ""
        secs += f'<section id="{k}" class="wsec"><h2>{n} {PBADGE[st]}{more}</h2>{CONNECT_EXTRA.get(k, "")}<div class="wgrid">{figs}</div></section>\n'
    body = f"""<div class="wrap page"><div class="prose" style="max-width:48em">
<h1>Connect: cables and wiring</h1>
<p class="intro">Your phone is the tool. A USB-RS485 adapter, a USB cable or the ServMod Box links it to the drive. Bench-test before you touch a production machine.</p>
<p><a class="btn" href="#cables">Cables and adapters</a> <a class="btn ghost" href="#diagrams">Wiring diagram for your drive</a> <a class="btn ghost" href="/modbox.html">Build your own Box (Pro)</a></p>
</div></div>
{DIAGRAM}
<div class="wrap page" style="padding-top:0"><div class="prose" style="max-width:none">
<h2 id="cables">Cables and adapters</h2>
<p>What the connections below are made of. Most phones need the OTG adapter first, then the cable or adapter for the drive.</p>
{CABLES}
<h2 id="diagrams" style="margin-top:44px">Wiring diagrams</h2>
<p class="intro">The same diagrams that are inside the app. Every drive has one diagram per way of connecting: a USB-RS485 adapter on the phone, the ServMod Box (wireless to the phone), or a direct USB cable where the drive has a USB port. Tap a diagram to open it full size.</p>
<p>Terminal names differ between production batches, so check the names printed on your unit before you wire anything. Do not work on a production machine before you have tried it on a bench.</p>
<p class="chips">{chips}</p>
{secs}
<h2>If the phone does not see the adapter</h2>
<ul><li>Use a data cable, not a charge-only cable, and an adapter with an FTDI, CP210x, CH34x or CH343 chip.</li>
<li>Confirm the USB permission prompt when it appears.</li>
<li>Check that slave number, baud rate and format in ServMod match the drive. A mismatch looks like no answer.</li>
<li>Swap A and B if the drive still does not answer. Labelling differs between adapters.</li></ul>
<p>Still stuck? Send the drive model and what the screen says through the <a href="/support.html">support form</a>. Missing your drive? <a href="/requests.html">Tell us what you need</a>.</p>
</div></div>"""
    return page("connect", "Connect: cables and wiring diagrams", "How to connect Hitachi, Danfoss, Allen-Bradley, Lenze, Omron, Siemens and other drives, PLCs and panels to the ServMod app: cables, USB-RS485 adapters, the ServMod Box and wiring diagrams.", body, "/connect.html")

from devices import DEVICES
import faults as FAULTS
import learn as LEARN
def device_pages():
    out = {}
    badge = {**PBADGE, "D": '<span class="st draft">Draft</span>'}
    kindword = {"drive": "drive", "thermo": "controller", "limiter": "module", "panel": "panel"}
    for d in DEVICES:
        n, kw = d["name"], kindword[d["kind"]]
        path = f"/equipment/{d['slug']}.html"
        figs = ""
        for f in d["files"]:
            w, h = Image.open(os.path.join(OUT, "assets", "wiring", f + ".webp")).size
            figs += f'<a class="wd" href="/assets/wiring/{f}.webp" target="_blank" rel="noopener"><img src="/assets/wiring/{f}.webp" width="{w}" height="{h}" loading="lazy" alt="Wiring diagram: {n}, {f.split("_",2)[-1].replace("_", " ")}"></a>'
        ways = "".join(f"<li>{x}</li>" for x in d["ways"])
        facts = "".join(f"<li>{x}</li>" for x in d["facts"])
        if d["kind"] == "limiter":
            title = f"{n}: backup and write from an Android phone"
            do, intro = d["do"], d["intro"]
        elif d["kind"] == "drive":
            title = f"{n} parameter backup and restore from an Android phone"
            do = "<li>Read all parameters and save them as a backup file on the phone. Free.</li><li>Compare a backup with a drive and see every difference. Free.</li><li>Watch live values and fault history, and look up fault causes. Free.</li><li>Edit parameters, restore a backup to a new drive, run the motor manually and reset faults. Part of the Pro plan.</li>"
            intro = f"Back up the settings of a {n} on your phone, then restore them to a replacement drive in minutes. No laptop, no mobile signal and no software to install on a PC."
        elif d["kind"] == "thermo":
            title = f"{n}: read and set parameters from an Android phone"
            do = "<li>Read the present value, setpoint, alarms and parameters. Free.</li><li>Save the parameters as a backup file.</li><li>Change the setpoint and parameters. Part of the Pro plan.</li>"
            intro = f"Read and set an {n} over RS-485 with your phone, without the Omron PC software."
        else:
            title = f"{n}: backup and write from an Android phone"
            do = "<li>Record a ProTool or ProSave transfer into a backup file on the phone.</li><li>Write the file to a spare panel. Part of the Pro plan.</li>"
            intro = f"Copy the project and system of a {n} to a backup file and write it to a spare panel, with a phone and a USB-RS232 adapter."
        flink = (f'<p>Fault codes: <a href="{FAULTS.FAULT_LINK[d["slug"]]}">all {n} fault codes with meaning and checks</a>.</p>' if d["slug"] in FAULTS.FAULT_LINK else "")
        same = [x for x in DEVICES if x["brand"] == d["brand"] and x is not d]
        rel = ("<p>Same brand: " + ", ".join(f'<a href="/equipment/{x["slug"]}.html">{x["name"]}</a>' for x in same) + ".</p>") if same else ""
        body = f"""<div class="wrap page"><div class="prose" style="max-width:none">
<p class="hint"><a href="/equipment.html">Supported equipment</a> / {n}</p>
<h1>{title}</h1>
<p class="intro">{intro}</p>
<p>{badge[d["st"]]} {d["note"]}</p>
<p class="actions"><a class="btn" data-dl href="/download.html">{ICON_SVG} Download free for Android</a><a class="btn ghost" href="/connect.html#{d["wiring"]}">All wiring diagrams</a></p>
<h2>How to connect it</h2>
<ul>{ways}</ul>
<p class="hint">Terminal names differ between production batches. Check the names printed on your unit before you wire anything, and bench-test before you touch a production machine.</p>
<div class="wgrid">{figs}</div>
<h2>What you can do with it in ServMod</h2>
<ul>{do}</ul>
<h2>Good to know</h2>
<ul>{facts}<li>ServMod is an independent tool. It is not made, approved or supported by {d["brand"]}.</li></ul>
{rel}{flink}
<p>Using a different {kw}? <a href="/requests.html">Tell us which one you need</a>. See also the <a href="/connect.html#cables">cables and adapters</a> you need.</p>
</div></div>"""
        ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "ServMod", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": "Supported equipment", "item": DOMAIN + "/equipment.html"},
            {"@type": "ListItem", "position": 3, "name": n, "item": DOMAIN + path}]}) + "</script>"
        desc = f"{n}: how to connect it to an Android phone (wiring, adapter, terminals) and back up, compare and restore its parameters with the ServMod app. {d['note']}"[:300]
        out[f"equipment/{d['slug']}.html"] = page("equipment", title, desc, body, path, extra_head=ld)
    return out

def whatsnew():
    body = """<div class="wrap page"><div class="prose" style="max-width:48em">
<h1>What's new</h1>
<p class="intro">What changed in the latest version of ServMod. <a href="/download.html">Download it</a>.</p>
<div id="rel"><p>The notes of the latest version load here. If nothing appears, see the <a href="/download.html">Download page</a>.</p><noscript><p>Turn on JavaScript to see the notes.</p></noscript></div>
<p class="hint">Something missing? <a href="/requests.html">Tell us</a>.</p>
</div></div>"""
    return page("", "What's new", "What changed in the latest version of the ServMod Android app.", body, "/whats-new.html")

def modbox():
    body = """<div class="wrap page" id="mb"><h1>Build your own ServMod Box</h1>
<p class="intro">The ServMod Box is a small ESP32-S3 unit that links your phone to a drive, PLC or CAN bus wirelessly. For ServMod Pro owners we publish the wiring drawings and the ready-to-flash firmware, so you can build one yourself.</p>
<p class="hint">Source code is not published, only the compiled firmware. You build the hardware, flash it from your phone with the ESP32 Loader inside the ServMod app, and the Box then talks to the app over Wi-Fi or Bluetooth LE. Firmware is not updated over the air: you flash a new file with a cable.</p>
<div id="mb-msg" class="msg" role="status"></div>
<section id="mb-lock" hidden>
  <h2 style="font-size:1.5rem;margin:30px 0 10px">Pro only</h2>
  <p id="mb-lock-txt"></p>
  <p><a class="btn" id="mb-lock-btn" href="/account/">Sign in</a></p>
</section>
<section id="mb-open" hidden>
  <h2 style="font-size:1.5rem;margin:30px 0 10px">1. Wiring drawings</h2>
  <p class="hint">All signals are 3.3 V logic. Check the notes at the bottom of each drawing. Tap a drawing to open it full size.</p>
  <div id="mb-doc"></div>
  <h2 style="font-size:1.5rem;margin:34px 0 10px">2. Firmware <small id="mb-ver" style="font-weight:400;opacity:.75"></small></h2>
  <p class="hint">For a first install or any update, take the <b>full image</b> for your board. The <b>application only</b> file is for updating a board that already runs a 0.9.x Box. Flashing replaces the settings stored in the Box.</p>
  <div id="mb-fw"></div>
  <h2 style="font-size:1.5rem;margin:34px 0 10px">3. Flash it from your phone</h2>
  <ol class="steps">
    <li>Download the <code>.bin</code> file to the phone (it lands in Downloads).</li>
    <li>Connect the board to the phone with a USB cable and an OTG adapter. DevKit: use the board's COM port. Mini: the USB-C port.</li>
    <li>Open <b>ServMod &gt; ESP32 Loader</b> and choose chip <b>ESP32-S3</b>. Flash size: 16 MB for the DevKit, 4 MB for the mini.</li>
    <li>Tap <b>+ ADD</b>, pick the file, and set the offset: <code>0x0</code> for the full image, <code>0x10000</code> for application only.</li>
    <li>Tap <b>FLASH</b>. The board restarts by itself when it is done.</li>
  </ol>
  <p class="hint">If the board does not enter download mode by itself, hold BOOT, tap RESET, release BOOT, and then connect. After flashing, open ServMod and connect to the Box: the app shows its firmware version.</p>
  <h2 style="font-size:1.5rem;margin:34px 0 10px">Updating later</h2>
  <p>When a new firmware is published, this page shows the new version. Repeat the flashing steps above with the new file. Compare the SHA-256 shown next to each file if you want to check the download.</p>
</section>
<p class="hint" style="margin-top:34px">Honest status: the DevKit Box and the mini both run firmware 0.9.2 on the author's own boards. The version of the files offered above is shown at the top of the download block. Building and using hardware is at your own risk, see the <a href="/terms.html">terms</a>.</p>
</div>"""
    return page("", "Build your own ServMod Box", "Pro users: wiring drawings and ready-to-flash firmware for the ServMod Box (ESP32-S3), with step-by-step flashing from your phone.", body, "/modbox.html", extra_head='<script src="/modbox.js" defer></script>')

PAGES = {
 "index.html": home(), "features.html": features(), "equipment.html": equipment(), "connect.html": connect_page(), "whats-new.html": whatsnew(), **device_pages(),
 "pricing.html": pricing(), "support.html": support(), "requests.html": requests_page(), "about.html": about(),
 "terms.html": doc("", "Terms of use", "Terms of use and safety disclaimer for ServMod.", "/terms.html", TERMS, draft=False),
 "modbox.html": modbox(), "download.html": download(),
 "privacy.html": doc("", "Privacy", "What ServMod and servmod.com do and do not collect.", "/privacy.html", PRIVACY, draft=False),
 "app-privacy.html": doc("", "App privacy (Google Play version)", "What the ServMod app installed from Google Play collects and sends.", "/app-privacy.html", APP_PRIVACY, draft=False),
 "delete-data.html": doc("", "Delete data", "How to delete data connected with ServMod: the app, your account and orders.", "/delete-data.html", DELETE_DATA, draft=False),
 "refunds.html": doc("", "Refunds", "How refunds for ServMod licences work.", "/refunds.html", REFUNDS, draft=False),
 "licence.html": doc("", "Licence", "How the ServMod licence and activation work.", "/licence.html", LICENCE, draft=False),
 "manuals/index.html": manuals(),
 **FAULTS.make(page, DOMAIN, ICON_SVG, HERE),
 **LEARN.make(page, DOMAIN, ICON_SVG),
 "account/index.html": account(),
 "404.html": not_found(),
}

FLAG = {"en": "gb", "pl": "pl", "de": "de", "es": "es", "pt": "br", "fr": "fr", "it": "it"}
FLAG_SVG = {
    "gb": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 30"><clipPath id="s"><path d="M0,0v30h60V0z"/></clipPath><clipPath id="t"><path d="M30,15h30v15zv15h-30zh-30v-15zv-15h30z"/></clipPath><g clip-path="url(#s)"><path d="M0,0v30h60V0z" fill="#012169"/><path d="M0,0L60,30M60,0L0,30" stroke="#fff" stroke-width="6"/><path d="M0,0L60,30M60,0L0,30" clip-path="url(#t)" stroke="#C8102E" stroke-width="4"/><path d="M30,0v30M0,15h60" stroke="#fff" stroke-width="10"/><path d="M30,0v30M0,15h60" stroke="#C8102E" stroke-width="6"/></g></svg>',
    "pl": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 20"><rect width="30" height="10" fill="#fff"/><rect y="10" width="30" height="10" fill="#dc143c"/></svg>',
    "de": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 20"><rect width="30" height="7" fill="#000"/><rect y="7" width="30" height="6.5" fill="#dd0000"/><rect y="13.5" width="30" height="6.5" fill="#ffce00"/></svg>',
    "es": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 20"><rect width="30" height="20" fill="#aa151b"/><rect y="5" width="30" height="10" fill="#f1bf00"/></svg>',
    "br": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 20"><rect width="30" height="20" fill="#009739"/><path d="M15 2L27.5 10L15 18L2.5 10z" fill="#fedd00"/><circle cx="15" cy="10" r="4.4" fill="#012169"/><path d="M10.8 9.2Q15 8 19.2 11.2" stroke="#fff" stroke-width=".9" fill="none"/></svg>',
    "fr": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 20"><rect width="10" height="20" fill="#0055a4"/><rect x="10" width="10" height="20" fill="#fff"/><rect x="20" width="10" height="20" fill="#ef4135"/></svg>',
    "it": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 20"><rect width="10" height="20" fill="#009246"/><rect x="10" width="10" height="20" fill="#fff"/><rect x="20" width="10" height="20" fill="#ce2b37"/></svg>',
}

LANG_NAME = {"en": "English", "pl": "Polski", "de": "Deutsch", "es": "Español", "pt": "Português (Brasil)", "fr": "Français", "it": "Italiano"}
LANG_WORD = {"en": "Language", "pl": "Język", "de": "Sprache", "es": "Idioma", "pt": "Idioma", "fr": "Langue", "it": "Lingua"}


def _build_i18n(bust):
    """Writes /<lang>/... copies of the translatable pages from the caches in i18n/ and returns the extra sitemap entries."""
    cdir = os.path.join(HERE, "..", "i18n")
    if not os.path.isdir(cdir): return []
    os.makedirs(os.path.join(OUT, "assets", "flags"), exist_ok=True)
    for k, v in FLAG_SVG.items(): open(os.path.join(OUT, "assets", "flags", k + ".svg"), "w", encoding="utf-8").write(v)
    sys.path.insert(0, os.path.join(HERE, "..", "tools"))
    import translate_site as T
    def urlpath(n): return "/" + ("" if n == "index.html" else n[:-10] if n.endswith("/index.html") else n)
    pages = {}
    for n, c in PAGES.items():
        up = urlpath(n)
        if not n.endswith(".html") or any(x in up for x in T.NEVER) or any(b in up for b in T.BIG): continue
        pages[up] = bust(c)
    paths = set(pages)
    langs = [l for l in T.LANGS if os.path.exists(os.path.join(cdir, l + ".json"))]
    def switcher(path, cur):
        links = []
        for l in ["en"] + langs:
            href = path if l == "en" else "/" + l + (path if path != "/" else "/")
            links.append("<strong>%s</strong>" % LANG_NAME[l] if l == cur else '<a href="%s" hreflang="%s" lang="%s">%s</a>' % (href, l, l, LANG_NAME[l]))
        return '<p class="fine langs" style="text-align:center">%s: %s</p>' % (LANG_WORD[cur], " · ".join(links))
    def langmenu(path, cur):
        items = []
        for l in ["en"] + langs:
            href = path if l == "en" else "/" + l + (path if path != "/" else "/")
            img = '<img src="/assets/flags/%s.svg" width="22" height="15" alt="">' % FLAG[l]
            items.append("<strong>%s%s</strong>" % (img, LANG_NAME[l]) if l == cur else '<a href="%s" hreflang="%s" lang="%s">%s%s</a>' % (href, l, l, img, LANG_NAME[l]))
        return '<details class="lang"><summary aria-label="%s"><img src="/assets/flags/%s.svg" width="22" height="15" alt=""></summary><div>%s</div></details>' % (LANG_WORD[cur], FLAG[cur], "".join(items))
    def add_menu(html_, path, cur):
        return re.sub(r'(<a class="acct" id="acct-link"[^>]*>.*?</a>)', lambda m: m.group(1) + langmenu(path, cur), html_, count=1, flags=re.S)
    def alts(path):
        a = "".join('<link rel="alternate" hreflang="%s" href="%s/%s%s">' % (l, DOMAIN, l, path if path != "/" else "/") for l in langs)
        return a + '<link rel="alternate" hreflang="en" href="%s%s"><link rel="alternate" hreflang="x-default" href="%s%s">' % (DOMAIN, path, DOMAIN, path)
    # English pages: hreflang + language links
    for up, h in pages.items():
        h2 = add_menu(h.replace("</head>", alts(up) + "</head>", 1), up, "en")
        h2 = h2.replace("</footer>", switcher(up, "en") + "</footer>", 1) if "</footer>" in h2 else h2
        f = T.out_file(OUT, "", up)
        open(f, "w", encoding="utf-8").write(h2)
    urls = []
    for lang in langs:
        cache = json.load(open(os.path.join(cdir, lang + ".json"), encoding="utf-8"))
        shutil.rmtree(os.path.join(OUT, lang), ignore_errors=True)
        miss = [0]
        def tr_of(t, cache=cache, miss=miss):
            e = cache.get(T.key_of(t))
            o = T.D.OVERRIDES.get(t, {}).get(lang)
            if o: return o                    # hand corrections win over the cache
            if e and e.get("rule") != 1: return T.clean(t, e["tr"], lang)
            r = T.rule(t, lang)               # hand corrections and templates win, and cover new text without a model run
            if r: return T.clean(t, r, lang)
            if not e: miss[0] += 1; return None
            return T.clean(t, e["tr"], lang)
        for up, h in pages.items():
            res = add_menu(T.localize(h, up, lang, paths, tr_of), up, lang).replace("/assets/badges/play-en.png", "/assets/badges/play-%s.png" % lang)
            res = res.replace("</footer>", switcher(up, lang) + "</footer>", 1) if "</footer>" in res else res
            f = T.out_file(OUT, lang, up); os.makedirs(os.path.dirname(f), exist_ok=True)
            open(f, "w", encoding="utf-8").write(res)
            urls.append(("/" + lang + (up if up != "/" else "/"), "0.5"))
        print("  i18n %s: %d pages, %d segments missing (stay English)" % (lang, len(pages), miss[0]))
    return urls


def main():
    # build into OUT, keep the update feed dir untouched (server side)
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        p = os.path.join(OUT, f)
        if f == "servmod": continue
        if f in ("fonts", "assets"): continue
        if os.path.isfile(p): os.remove(p)
    import hashlib, re
    def _ver(f): return hashlib.sha1(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:8]
    VERS = {f: _ver(f) for f in ("style.css", "site.js", "account.js", "manuals.js", "modbox.js", "chat.js")}
    VERS["site.js"] = hashlib.sha1((_ver("site.js") + _ver("chat.js")).encode()).hexdigest()[:8]
    def _bust(html):
        return re.sub(r'(["\'])/(style\.css|site\.js|account\.js|manuals\.js)\1', lambda m: f'{m.group(1)}/{m.group(2)}?v={VERS[m.group(2)]}{m.group(1)}', html)
    for name, content in PAGES.items():
        content = _bust(content)
        os.makedirs(os.path.dirname(os.path.join(OUT, name)), exist_ok=True)
        open(os.path.join(OUT, name), "w", encoding="utf-8").write(content)
    shutil.copy(os.path.join(HERE, "style.css"), os.path.join(OUT, "style.css"))
    # installable web app (Chrome "Install app"): manifest plus a no-op service worker, nothing is cached
    json.dump({"name": "ServMod", "short_name": "ServMod", "description": "Service toolbox for maintenance engineers", "start_url": "/account/?source=pwa", "scope": "/", "display": "standalone", "background_color": "#000000", "theme_color": "#000000",
        "icons": [{"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png"}]},
        open(os.path.join(OUT, "manifest.webmanifest"), "w"))
    open(os.path.join(OUT, "sw.js"), "w").write("self.addEventListener('fetch',function(){});\n")
    ms = []
    for f in sorted(glob.glob(os.path.join(HERE, "..", "manuals_src", "data", "*.json"))):
        ms.append(json.load(open(f, encoding="utf-8")))
    os.makedirs(os.path.join(OUT, "manuals"), exist_ok=True)
    json.dump({"manuals": ms}, open(os.path.join(OUT, "manuals", "data.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    # knowledge for the chat assistant (backend/servmod_api/knowledge.json)
    def _txt(h, n):
        h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S); h = re.sub(r"<[^>]+>", " ", h)
        return " ".join(html.unescape(h).split())[:n]
    import devices as _dv
    _st = {"T": "tested on a real drive", "P": "partly tested on a real drive", "N": "not yet tried on a real drive", "D": "draft"}
    parts = ["TOOLS IN THE APP (status in brackets):"]
    for m in MODULES: parts.append(f"- {m[0]} [{m[3]}]: {m[1][:230]}")
    parts.append("DEVICES AND HOW THEY CONNECT:")
    for d in _dv.DEVICES: parts.append(f"- {d['name']} ({_st.get(d['st'], d['st'])}): " + " | ".join(w[:150] for w in d["ways"][:3]))
    parts.append("FAQ:")
    for q, a in FAQ: parts.append(f"Q: {q} A: {a}")
    for nm, lim in (("pricing.html", 2800), ("refunds.html", 1800), ("licence.html", 1800), ("download.html", 900)):
        if nm in PAGES: parts.append(f"PAGE /{nm}: " + _txt(PAGES[nm].split("<main", 1)[-1], lim))
    parts.append(f"Current app version: {APP_VERSION}. Site pages: /features.html (tools and modules), /equipment.html (drives), /connect.html (cables and wiring diagrams), /fault-codes/, /support.html, /download.html, /pricing.html.")
    flt = {}
    for md in ms:
        flt[md["id"]] = [dict(drive=md["title"], code=str(f["code"]), name=f["name"], meaning=f["meaning"], checks=f.get("checks", []), page=f.get("page")) for f in md["faults"]]
    json.dump({"facts": "\n".join(parts), "faults": flt}, open(os.path.join(HERE, "..", "backend", "servmod_api", "knowledge.json"), "w", encoding="utf-8"), ensure_ascii=False)
    shutil.copy(os.path.join(HERE, "account.js"), os.path.join(OUT, "account.js"))
    shutil.copy(os.path.join(HERE, "chat.js"), os.path.join(OUT, "chat.js"))
    shutil.copy(os.path.join(HERE, "modbox.js"), os.path.join(OUT, "modbox.js"))
    shutil.copy(os.path.join(HERE, "manuals.js"), os.path.join(OUT, "manuals.js"))
    open(os.path.join(OUT, "site.js"), "w", encoding="utf-8").write(open(os.path.join(HERE, "site.js"), encoding="utf-8").read().replace("__CHATV__", VERS["chat.js"]))
    # ---- translated copies of the pages (machine translation made on the owner's PC, cache in i18n/<lang>.json)
    i18n_urls = _build_i18n(_bust)
    urls = [("/", "1.0")] + [(f"/{n}".replace("index.html", ""), "0.7") for n in PAGES if n not in ("index.html", "404.html", "account/index.html")]
    # lastmod = the day the page text last changed (hash of the built file without cache-busting versions), not the build day
    sp = os.path.join(HERE, "..", "lastmod.json")
    state = json.load(open(sp)) if os.path.exists(sp) else {}
    def _file(u): return os.path.join(OUT, u.lstrip("/"), "index.html") if u.endswith("/") else os.path.join(OUT, u.lstrip("/"))
    def _lastmod(u):
        try: h = hashlib.sha1(re.sub(r"\?v=\w+", "", open(_file(u), encoding="utf-8").read()).encode()).hexdigest()[:12]
        except OSError: return TODAY
        if state.get(u, {}).get("h") != h: state[u] = {"h": h, "d": TODAY}
        return state[u]["d"]
    langs_ = sorted({u.split("/")[1] for u, _ in i18n_urls})
    alt = {}
    for u, _ in i18n_urls:
        l = u.split("/")[1]; en = u[len(l) + 1:] or "/"
        alt.setdefault(en, {})[l] = u
    def _entry(u, p):
        a = ""
        if u in alt:
            a = f'<xhtml:link rel="alternate" hreflang="en" href="{DOMAIN}{u}"/>' + "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{DOMAIN}{alt[u][l]}"/>' for l in langs_ if l in alt[u]) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{DOMAIN}{u}"/>'
        else:
            for l in langs_:
                if u.startswith("/" + l + "/") or u == "/" + l + "/":
                    en = u[len(l) + 1:] or "/"
                    if en in alt:
                        a = f'<xhtml:link rel="alternate" hreflang="en" href="{DOMAIN}{en}"/>' + "".join(f'<xhtml:link rel="alternate" hreflang="{k}" href="{DOMAIN}{alt[en][k]}"/>' for k in langs_ if k in alt[en]) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{DOMAIN}{en}"/>'
                    break
        return f"<url><loc>{DOMAIN}{u}</loc><lastmod>{_lastmod(u)}</lastmod>{a}</url>\n"
    body = "".join(_entry(u, p) for u, p in urls + i18n_urls)
    json.dump(state, open(sp, "w"), indent=0, sort_keys=True)
    open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + body + "</urlset>\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nDisallow: /servmod/\nDisallow: /account/\nDisallow: /api/\nSitemap: {DOMAIN}/sitemap.xml\n")
    print("built", len(PAGES), "pages ->", OUT)
main()
