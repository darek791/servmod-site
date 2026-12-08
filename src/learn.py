"""How-to articles for search traffic: /learn/<slug>.html. Plain facts that hold for most drives; brand pages carry the specifics."""
import html, json
e = html.escape

ARTICLES = [
 dict(slug="back-up-vfd-parameters", title="How to back up VFD parameters (and restore them to a new drive)",
  desc="Why a frequency inverter needs a parameter backup, when to take it, what to write down, and how to restore the settings on a replacement drive.",
  body="""<p class="intro">A drive that fails at 3 a.m. is a small problem if its settings are saved, and a long one if they are not. A parameter backup is the cheapest insurance in a maintenance job.</p>
<h2>When to take a backup</h2>
<ul><li>Right after commissioning, when the drive runs the machine the way it should.</li><li>Before any change: a new ramp, a new motor, a firmware update, a factory reset.</li><li>After every change that is a keeper, with a note of what changed and why.</li></ul>
<h2>What a good backup contains</h2>
<ul><li>All parameters of the drive, not only the ones you remember changing.</li><li>The model, the firmware version and the date.</li><li>The motor nameplate (power, voltage, current, speed, frequency), because a replacement drive may need it for motor data and autotune.</li><li>A line about the control: terminals, fieldbus, run source, reference source.</li></ul>
<h2>Three ways to take it</h2>
<ol><li><b>Keypad copy.</b> Many drives have a copy function to the keypad or a memory card. It works, but the file stays inside that keypad and is easy to lose.</li><li><b>PC software of the manufacturer.</b> Reliable, but it needs a laptop, a cable and often a licence, on the machine, in the dust.</li><li><b>A phone.</b> With a USB-RS485 adapter or a ServMod Box the phone reads every parameter and saves a file you can mail to yourself. This is what ServMod does for the <a href="/equipment.html">drives it supports</a>.</li></ol>
<h2>Restoring to a replacement drive</h2>
<ol><li>Fit the same model if you can. A different size or firmware needs a check of the parameter list: some numbers move or change meaning.</li><li>Set the communication parameters on the keypad first (address, baud rate, parity) so you can talk to the drive.</li><li>Write the saved file. Compare the drive with the file afterwards and look at every difference.</li><li>Check motor data against the nameplate, then run the motor unloaded before you couple it.</li></ol>
<p class="hint">Always isolate and lock out the supply before you open a drive or touch the wiring. Wait for the DC bus to discharge.</p>"""),
 dict(slug="rs485-modbus-wiring-for-inverters", title="RS-485 and Modbus RTU wiring for frequency inverters: A/B, termination and settings",
  desc="How to wire a USB-RS485 adapter or a gateway to an inverter: A and B, ground, shield, 120 ohm termination, and the three settings that must match.",
  body="""<p class="intro">Most "the drive does not answer" cases are one of four things: A and B swapped, a wrong setting, a missing ground reference or a missing terminator. This page is the checklist.</p>
<h2>Two wires, two names</h2>
<p>RS-485 uses a twisted pair. Manufacturers call the two lines A and B, D+ and D-, P and N, or +/-, and they do not agree on which is which. If the drive stays silent, swap the two wires. It cannot damage anything and it fixes a large share of the cases.</p>
<h2>Settings that must match</h2>
<ul><li><b>Slave address</b> (1 to 247 for Modbus).</li><li><b>Baud rate</b>, for example 9600 or 19200.</li><li><b>Data format:</b> data bits, parity and stop bits, for example 8-N-1 or 8-E-1. This is the one people forget.</li></ul>
<p>On most drives the new communication settings only apply after a power cycle.</p>
<h2>Ground, shield and termination</h2>
<ul><li>Use a twisted, shielded pair. Connect the shield at one end only.</li><li>Connect the signal ground (0 V or SG) between the adapter and the drive if the drive has such a terminal, and use an isolated adapter where you can.</li><li>Switch on the 120 ohm termination at the two ends of the line only. On a short bench cable it is often not needed, on a long cable it is.</li></ul>
<h2>Do not mix up the RJ45</h2>
<p>Some drives put RS-485 on an RJ45 socket that looks like Ethernet. Never plug an Ethernet cable into it, and check the pin numbers in the manual before you wire. Some pins carry a supply voltage.</p>
<h2>Still no answer</h2>
<ol><li>Confirm the adapter chip is supported by the phone (FTDI, CP210x, CH340 and CH343 work well) and that you used a data cable.</li><li>Check the three settings above on the drive keypad.</li><li>Swap A and B.</li><li>Check that the drive allows control over the bus, and that the local/remote setting is not blocking it.</li><li>Try another address or slow down the baud rate.</li></ol>
<p>The <a href="/connect.html">Connect page</a> has wiring diagrams per drive, and the <a href="/equipment.html">equipment list</a> shows which drives ServMod has been tested on.</p>"""),
 dict(slug="vfd-not-communicating-troubleshooting", title="VFD not communicating: troubleshooting Modbus, USS and CAN connections",
  desc="A short troubleshooting path for inverters that do not answer over RS-485, Modbus, USS or CAN: cable, A/B, settings, termination and what to check on the drive.",
  body="""<p class="intro">Go in this order. Each step takes a minute, and the cause is nearly always in the first five.</p>
<ol><li><b>Power and state.</b> Is the drive powered and not in a fault that blocks the port? Some drives need a power cycle after you change the communication parameters.</li>
<li><b>Protocol.</b> Modbus RTU, USS (Siemens), the FC protocol (Danfoss) and CAN are different. A drive set to the FC protocol does not answer Modbus, and a Siemens drive can speak USS only. Check the protocol parameter first.</li>
<li><b>Address, baud rate and parity.</b> They must be identical on both sides. 9600 8-E-1 and 9600 8-N-1 look the same and do not talk to each other.</li>
<li><b>A and B.</b> Swap them.</li>
<li><b>Cable.</b> Check continuity of both wires. Look for a corroded plug, a crushed cable or a wire in the wrong terminal.</li>
<li><b>Termination and ground.</b> Terminator at the two ends only. A common reference between adapter and drive helps on long lines.</li>
<li><b>Noise.</b> Keep the data cable away from motor cables. A shielded pair, shield connected at one end.</li>
<li><b>Adapter and phone.</b> A charge-only cable, a missing OTG adapter or a refused USB permission looks exactly like a dead drive.</li>
<li><b>Drive limits.</b> Some drives only answer a few registers per request, or only when the control source allows it. Read one parameter first.</li></ol>
<h2>CAN drives</h2>
<p>CAN needs terminators (120 ohm) at both ends, the same bit rate on every node, and CAN-High and CAN-Low in the right terminals. The node number must be unique.</p>
<p>For the connection details of your drive, open the <a href="/equipment.html">equipment page</a> of the model. If the drive is not listed, <a href="/requests.html">tell us</a>.</p>"""),
 dict(slug="replace-inverter-checklist", title="Replacing a VFD: a maintenance checklist that avoids the second breakdown",
  desc="What to note and check when you swap a frequency inverter: nameplate, parameters, wiring photos, motor data, first run and documentation.",
  body="""<p class="intro">A swap done in a hurry often causes the second stop: a wrong parameter, a swapped wire, a missed jumper. Ten minutes of preparation saves an hour of searching.</p>
<h2>Before you touch anything</h2>
<ol><li>Save the parameters of the old drive if it still talks (see <a href="/learn/back-up-vfd-parameters.html">how to back up VFD parameters</a>).</li><li>Photograph the wiring, the terminals and any jumpers or switches.</li><li>Note the nameplate of the drive and of the motor.</li><li>Check fault history: a drive that failed from an earth fault or a locked motor will fail the new one the same way.</li></ol>
<h2>Fitting</h2>
<ol><li>Isolate and lock out. Wait for the DC bus to discharge and measure it.</li><li>Fit the same model if you can. If not, compare ratings, the control terminals and the fieldbus option.</li><li>Move the wires one by one and tick them off.</li><li>Check motor insulation and cable before you power up.</li></ol>
<h2>Setting up the new drive</h2>
<ol><li>Reset to factory settings first, so no old values hide in the new unit.</li><li>Enter the motor data from the nameplate, then write the backup or set the application parameters.</li><li>Set the communication parameters and test the link.</li><li>Run unloaded, then loaded. Watch current, direction and the stop ramp.</li></ol>
<h2>Afterwards</h2>
<ul><li>Save a new backup of the working drive and file it with the date.</li><li>Write down what was different from the old drive.</li><li>Keep the old drive's fault code and cause in the maintenance record.</li></ul>
<p>Looking for the meaning of a code? See the <a href="/fault-codes/">fault codes</a> for your drive.</p>"""),
]

def make(page, DOMAIN, ICON_SVG):
    out = {}
    cta = f'<p class="actions"><a class="btn" data-dl href="/download.html">{ICON_SVG} Download free for Android</a></p>'
    lis = "".join(f'<li><a href="/learn/{a["slug"]}.html"><strong>{e(a["title"])}</strong></a><br><span class="hint">{e(a["desc"])}</span></li>' for a in ARTICLES)
    out["learn/index.html"] = page("manuals", "Inverter guides for maintenance engineers", "Short practical guides: VFD parameter backup, RS-485 and Modbus wiring, communication troubleshooting and a drive replacement checklist.",
        f'<div class="wrap page"><div class="prose" style="max-width:none"><h1>Guides for maintenance engineers</h1><p class="intro">Short, practical pages written by a maintenance engineer.</p><ul>{lis}</ul>{cta}</div></div>', "/learn/")
    for a in ARTICLES:
        crumbs = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "ServMod", "item": DOMAIN + "/"}, {"@type": "ListItem", "position": 2, "name": "Guides", "item": DOMAIN + "/learn/"},
            {"@type": "ListItem", "position": 3, "name": a["title"], "item": f"{DOMAIN}/learn/{a['slug']}.html"}]}) + "</script>"
        body = f'<div class="wrap page"><div class="prose" style="max-width:48em"><p class="hint"><a href="/learn/">Guides</a></p><h1>{e(a["title"])}</h1>{a["body"]}{cta}<p class="hint">General information. Check the manual of your drive, and work on live equipment only if you are qualified.</p></div></div>'
        out[f"learn/{a['slug']}.html"] = page("manuals", a["title"], a["desc"], body, f"/learn/{a['slug']}.html", extra_head=crumbs)
    return out
