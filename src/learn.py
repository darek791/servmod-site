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

ARTICLES += [
 dict(slug="inverter-overcurrent-fault", title="Inverter overcurrent fault: causes and what to check",
  desc="Why a frequency inverter trips on overcurrent (during acceleration, at constant speed or during deceleration) and a checklist to find the cause.",
  body="""<p class="intro">Overcurrent is the most common drive trip. The moment it happens tells you where to look first.</p>
<h2>When did it trip?</h2>
<ul><li><b>During acceleration:</b> the ramp is too short for the load, the torque boost is too high, the motor is too small, or the motor data is wrong.</li><li><b>At constant speed:</b> a sudden load change, a jam, a failing bearing, a motor or cable fault.</li><li><b>During deceleration:</b> the ramp is too short for the inertia, or a mechanical brake is closing while the drive still drives.</li><li><b>At start, instantly:</b> a short circuit or earth fault in the cable or motor, or a failed output stage.</li></ul>
<h2>Checklist</h2>
<ol><li>Isolate the drive and lock out. Disconnect the motor cable from the drive.</li><li>Measure insulation of the motor and cable to earth, and resistance between the phases. All three should be equal.</li><li>Turn the motor shaft by hand. It should move freely.</li><li>Compare the motor data in the drive with the nameplate (current, voltage, frequency, speed).</li><li>Lengthen the acceleration and deceleration ramps and see if the trip goes away.</li><li>Check the cable length. Long cables add charging current. An output reactor or a dV/dt filter may be needed.</li><li>If the drive trips with the motor disconnected, the output stage may be damaged.</li></ol>
<p>Look up the exact code of your drive in the <a href="/fault-codes/">fault code lists</a>.</p>"""),
 dict(slug="inverter-overvoltage-fault", title="Inverter overvoltage fault on deceleration: causes and fixes",
  desc="Why an inverter trips on DC bus overvoltage while slowing down a load, and how to fix it: ramp time, braking resistor, supply voltage.",
  body="""<p class="intro">When a motor slows a heavy load faster than friction does, it works as a generator and pumps energy back into the DC bus of the drive. The bus voltage rises and the drive trips.</p>
<h2>Causes</h2>
<ul><li>A deceleration ramp that is too short for the inertia of the load.</li><li>An overhauling load (a lowering hoist, a long downhill conveyor).</li><li>High mains voltage, especially at night when the load on the grid is low.</li><li>A braking resistor or brake chopper that is missing, too small, or damaged.</li></ul>
<h2>Fixes, in order</h2>
<ol><li>Lengthen the deceleration ramp.</li><li>Enable the DC bus voltage controller (often called overvoltage controller or deceleration stall prevention). The drive then stretches the ramp by itself. It cannot hold a load that keeps pushing, such as a hoist.</li><li>Check the mains voltage against the drive rating.</li><li>Fit a braking resistor and enable the brake chopper in the drive. Size the resistor and its power from the manual of the drive.</li><li>Check that the resistor and its wiring are intact. Measure its resistance with the supply isolated.</li></ol>
<p>Many drives lose the fault history when they are reset to factory settings. Save the <a href="/learn/back-up-vfd-parameters.html">parameters</a> first.</p>"""),
 dict(slug="inverter-undervoltage-and-phase-loss", title="Inverter undervoltage and mains phase loss: how to find the cause",
  desc="What an undervoltage or phase loss fault means on a frequency inverter, and how to check supply, fuses, contactors and the input rectifier.",
  body="""<p class="intro">Undervoltage and phase-loss faults point to the supply side of the drive: the mains, the fuses, the contactor or the input of the drive itself.</p>
<h2>Check in this order</h2>
<ol><li>Measure the three phase voltages at the drive input while it is trying to run, not only when idle. A weak contact drops under load.</li><li>Check the fuses and the breaker. A blown fuse often leaves one phase missing.</li><li>Check the input contactor and its contacts for burn marks.</li><li>Tighten the terminals. A loose input terminal causes intermittent faults.</li><li>Check the line reactor or filter if one is fitted.</li><li>If the supply is good and the drive still reports phase loss, the input rectifier or the DC bus capacitors may be worn. This is common on drives that are many years old.</li></ol>
<h2>Intermittent trips</h2>
<p>Short mains dips, a heavy motor starting on the same supply, or a weak transformer cause undervoltage trips that cannot be seen later. A recorded supply voltage over a few days shows it. Some drives can ride through a short dip if the setting is enabled.</p>
<p>Always isolate and wait for the DC bus to discharge before you measure inside the cabinet.</p>"""),
 dict(slug="inverter-overtemperature-fault", title="Inverter overtemperature fault: cooling checklist",
  desc="Why a drive trips on heatsink or overtemperature, and what to check: fans, filters, ambient temperature, carrier frequency and load.",
  body="""<p class="intro">Heat is the main enemy of a drive. Most overtemperature trips come from a blocked path for air, not from the drive.</p>
<ol><li><b>Fan.</b> Does the fan run? Is it noisy, slow or stopped? Fans wear out and are cheap to replace.</li><li><b>Filters and heatsink.</b> Dust in the filter mat or between the fins blocks the air. Blow it out with dry air, with the supply isolated.</li><li><b>Ambient temperature.</b> Check the cabinet temperature. Check the rated ambient in the manual, and the derating above it.</li><li><b>Clearance.</b> Leave the free space around the drive that the manual asks for. A second drive right above warms the first.</li><li><b>Carrier (switching) frequency.</b> A higher carrier frequency means more losses. Lowering it reduces heat but increases motor noise.</li><li><b>Load.</b> A motor running near or over the rated current for hours heats the drive. Compare the output current with the rating.</li><li><b>Sensor.</b> A wrong reading is rare, but a drive that trips cold with a good fan may have a failed sensor.</li></ol>
<p>Record the heatsink temperature if the drive shows it, with the load and the room temperature. A trend tells you more than a single trip.</p>"""),
 dict(slug="vfd-factory-reset-what-it-clears", title="VFD factory reset: what it clears and how to prepare",
  desc="What a factory reset does on a frequency inverter, what you lose, and a safe order of steps: backup, reset, motor data, communication, restore.",
  body="""<p class="intro">A factory reset is a useful tool, and a destructive one. It loads the default value into every parameter, so the drive forgets the motor, the control source and the communication setup.</p>
<h2>What can go missing</h2>
<ul><li>Motor data (current, voltage, speed, frequency) and any autotune result.</li><li>Ramps, limits and the control source (terminals, keypad, bus).</li><li>Communication settings. After a reset the link to a phone or PLC may go silent until you set the address, baud rate and parity again on the keypad.</li><li>On some drives the fault history.</li><li>Regional defaults. Some drives load 60 Hz and 460 V values after a reset.</li></ul>
<h2>Safe order</h2>
<ol><li>Save all parameters first (<a href="/learn/back-up-vfd-parameters.html">how</a>).</li><li>Note the motor nameplate.</li><li>Do the reset with the motor stopped, and with the drive safe to run (nothing connected that can hurt anyone if it starts).</li><li>Set the communication parameters on the keypad.</li><li>Enter the motor data, then write the saved parameters or set the application again.</li><li>Run unloaded before you couple the motor.</li></ol>"""),
 dict(slug="vfd-motor-data-and-autotune", title="VFD motor data and autotune: what to enter from the nameplate",
  desc="Which motor nameplate values a drive needs, why wrong motor data causes overcurrent and poor control, and when to use autotune.",
  body="""<p class="intro">The drive controls the motor from a model. The model is only as good as the motor data you enter.</p>
<h2>Values to enter</h2>
<ul><li><b>Rated power</b> (kW or hp), <b>voltage</b>, <b>current</b>, <b>frequency</b> and <b>speed</b> (rpm).</li><li>The <b>connection</b> (star or delta) that matches the voltage on the nameplate for your supply.</li><li>Number of poles, if the drive asks for it (it follows from the speed).</li><li>Power factor, if the drive asks for it.</li></ul>
<h2>Common mistakes</h2>
<ul><li>Entering the 400 V current for a motor wired in delta for 230 V, or the other way round.</li><li>Leaving the default motor size of a different power class.</li><li>Mixing 50 Hz and 60 Hz data.</li></ul>
<h2>Autotune</h2>
<p>Most drives have a standstill or a rotating autotune that measures stator resistance and sometimes more. Use it when the drive runs a vector mode, when the motor cable is long, or when the motor is a different make from the standard. A rotating autotune needs the motor uncoupled from the load. Follow the manual of your drive.</p>
<p>After a drive swap, motor data is the first thing to check: see the <a href="/learn/replace-inverter-checklist.html">replacement checklist</a>.</p>"""),
 dict(slug="modbus-rtu-basics-for-maintenance", title="Modbus RTU basics for maintenance engineers: registers, function codes and CRC",
  desc="A short, practical introduction to Modbus RTU for drives and instruments: slave address, holding registers, function codes 03, 06 and 16, and CRC errors.",
  body="""<p class="intro">Modbus RTU is a simple master and slave protocol. One master (a PLC, a PC or a phone) asks, and the slaves answer. A drive is a slave with an address.</p>
<h2>What a request contains</h2>
<ul><li>The slave address (1 to 247).</li><li>A function code: <b>03</b> reads holding registers, <b>06</b> writes one register, <b>16</b> (0x10) writes several.</li><li>The start address and the count.</li><li>A CRC-16 checksum.</li></ul>
<h2>Registers</h2>
<p>A register holds 16 bits. Values larger than that use two registers. Drive manuals list their registers in decimal or hexadecimal, and some number from 0 while others from 1. If you read the wrong parameter, check the offset of 1.</p>
<h2>Typical problems</h2>
<ul><li><b>No answer:</b> A and B swapped, wrong address, baud rate or parity. See <a href="/learn/rs485-modbus-wiring-for-inverters.html">the wiring checklist</a>.</li><li><b>CRC error:</b> noise, a wrong parity setting, or a response that is cut short. Slow down the baud rate and check the shield.</li><li><b>Exception reply:</b> the drive heard you and refused: an unknown register, a value out of range, or a write that is not allowed in this state (for example while running).</li><li><b>Writes do nothing:</b> some parameters only change when the drive is stopped, and some need a power cycle.</li></ul>
<p>ServMod handles the register maps of the <a href="/equipment.html">supported drives</a> for you, and shows the raw reply when something goes wrong.</p>"""),
 dict(slug="connect-android-phone-to-inverter", title="How to connect an Android phone to an inverter: OTG, USB cable or RS-485 adapter",
  desc="What you need to connect an Android phone to a frequency inverter: OTG adapter, a USB cable for drives with a USB port, or a USB-RS485 adapter or box.",
  body="""<p class="intro">There are three ways, and the drive decides which one you use.</p>
<h2>1. Drives with a USB port</h2>
<p>Some drives have a USB port on the keypad or the front (mini-USB, micro-USB or USB-B). A USB-C phone with the right cable can talk to the drive directly. If the phone cannot power the drive over USB, power the drive from the mains and use a data cable.</p>
<h2>2. USB-RS485 adapter</h2>
<p>For drives with an RS-485 port, use a USB-RS485 adapter on the phone (with an OTG adapter if the phone needs one). Use an adapter with a common chip (FTDI, CP210x, CH340 or CH343) and, if you can, an isolated one. Wire A and B to the drive terminals as in the manual.</p>
<h2>3. A gateway (ServMod Box)</h2>
<p>A box on the machine talks RS-485, USB host or CAN to the drive and links to the phone over Wi-Fi or Bluetooth. This is useful when the drive is out of reach or when the phone should not hang on a cable.</p>
<h2>Check before you start</h2>
<ul><li>A data cable, not a charge-only cable.</li><li>The USB permission prompt on the phone: accept it.</li><li>The communication settings of the drive: address, baud rate, parity.</li><li>Bench-test before you connect to a production machine.</li></ul>
<p>Wiring diagrams for each drive are on the <a href="/connect.html">Connect page</a>.</p>"""),
 dict(slug="compare-vfd-parameters", title="How to compare VFD parameters and find what changed",
  desc="How to find the difference between two parameter sets of a frequency inverter: a drive against a backup, two drives, or a drive against factory settings.",
  body="""<p class="intro">"It worked yesterday" is a common sentence. A parameter comparison turns it into a list of what changed.</p>
<h2>Three useful comparisons</h2>
<ul><li><b>Drive against its own backup.</b> Shows every change since the last good state.</li><li><b>Working drive against a replacement.</b> Shows what is missing before you start the machine.</li><li><b>Drive against factory settings.</b> Shows everything that was ever set, which is the shortest way to learn how a drive you did not commission is set up.</li></ul>
<h2>How to read the difference</h2>
<ol><li>Ignore live values and counters that change by themselves (run time, energy, temperatures).</li><li>Look first at motor data, ramps, limits and the control and reference source.</li><li>Check the communication parameters, because a changed address or format explains a dead link.</li><li>Write down the reason for every change you keep, and save a new backup.</li></ol>
<p>A phone makes this quick: read the drive, open the backup, and the app lists the differences. See <a href="/learn/back-up-vfd-parameters.html">how to back up VFD parameters</a>.</p>"""),
 dict(slug="motor-runs-backwards-after-drive-swap", title="Motor runs in the wrong direction after a drive swap: quick fixes",
  desc="Why a motor turns the wrong way after a new inverter is fitted and how to fix it safely: swap two phases or change the direction parameter.",
  body="""<p class="intro">A new drive, the same wires, and the motor turns backwards. It is annoying and it is easy to fix.</p>
<h2>Why it happens</h2>
<ul><li>The phase order at the motor terminals differs from the old setup.</li><li>The new drive has a different default for forward and reverse commands.</li><li>The control wiring uses the direction inputs the other way round.</li></ul>
<h2>Fixes</h2>
<ol><li><b>Parameter.</b> Many drives have a motor direction or phase order parameter. This is the cleanest fix, because the cabling stays as it is.</li><li><b>Two phases.</b> Isolate and lock out the drive. Swap any two of the three motor leads, at the drive or the motor.</li><li><b>Control input.</b> Check which input means forward and which reverse, and what the PLC sends.</li></ol>
<p>Check the direction with the load uncoupled where the machine allows it. A pump, a fan or a conveyor that runs backwards can be damaged, and some fans move very little air that way and give no warning.</p>
<p>See also the <a href="/learn/replace-inverter-checklist.html">drive replacement checklist</a>.</p>"""),
 dict(slug="4-20ma-speed-reference-setup", title="4-20 mA speed reference for a VFD: setup and troubleshooting",
  desc="How to set a drive to follow a 4-20 mA speed reference: analog input type, scaling, signal loss behaviour and what to measure when it does not follow.",
  body="""<p class="intro">A 4-20 mA signal is the usual way for a PLC or a controller to give a speed or a PID reference. It is robust, and it has a built-in wire break check: 4 mA is zero and anything below is a fault.</p>
<h2>Setup</h2>
<ol><li>Set the analog input to <b>current</b> (a switch or a parameter on most drives). A voltage setting on a current signal gives a wrong and unstable reading.</li><li>Set the reference source to the analog input.</li><li>Scale: 4 mA = minimum frequency (often 0 Hz), 20 mA = maximum frequency.</li><li>Decide what happens when the signal is lost (below 4 mA): stop, run at a set speed or fault.</li><li>Add a small filter if the signal is noisy.</li></ol>
<h2>If the speed does not follow</h2>
<ul><li>Measure the current in series with the loop, or the voltage across the input resistor if you know it.</li><li>Check the loop supply (24 V) and the polarity.</li><li>Check the shield and keep the cable away from the motor cable.</li><li>Check the frequency limits, and whether another reference source (keypad, bus, multi-speed input) has priority.</li></ul>"""),
]

def more(a):
    return "".join(f'<li><a href="/learn/{b["slug"]}.html">{e(b["title"])}</a></li>' for b in ARTICLES if b is not a)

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
        body = f'<div class="wrap page"><div class="prose" style="max-width:48em"><p class="hint"><a href="/learn/">Guides</a></p><h1>{e(a["title"])}</h1>{a["body"]}{cta}<h2>More guides</h2><ul>{more(a)}</ul><p class="hint">General information. Check the manual of your drive, and work on live equipment only if you are qualified.</p></div></div>'
        out[f"learn/{a['slug']}.html"] = page("manuals", a["title"], a["desc"], body, f"/learn/{a['slug']}.html", extra_head=crumbs)
    return out
