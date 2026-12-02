# Open wired revision — connections and limits

The CAD contains44 routed leads, including12 motor phases, battery/ESC power,
dedicated flight/camera buck branches, FC–ESC signal harness, receiver iBUS,
GPS UART/compass and representative antenna leads. `wire_routes.json` records
each centerline, diameter, length, bend radius and logical connection.

Red means intended positive supply; black means ground or motor phase. Other
colors distinguish signals. These colors are not any commercial harness order.
FC connector identities and pins come from corrected RevB netlist. Match pad1,
view the correct mating side, verify commercial pad labels and continuity-test.
Endpoints on unreceived commercial units are allocated routing regions.

Camera:4S battery branches to separate RUSH6–30V→5V/2A BEC. Its5V output goes
to the anode of a1A/40V SS14 diode; cathode stripe goes to XIAO5V pad. Ground
is common. Do not put raw4S on XIAO5V/BAT pads. Do not load the flight500 mA
Pololu buck with camera current. Seeed external 5 V diode guidance:
https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/

The XIAO is a combined camera/MCU, not a Linux computer. It supports capture,
WiFi streaming and small embedded inference. It has no invented FC command
protocol or navigation data link in this mechanical model. GPS missions remain
the FC's task. Camera streaming/host vision integration needs its own software.

The ESC capacitor model is a reserved can, not an identified capacitance/rating.
Read the supplied part and ESC instructions. The selected ESC listing includes
a capacitor and cable set; reuse them only after verifying rating/pin order.

Wire OD and bend radii are allocated mechanical values. Small signal bends are
appropriate for flexible stranded wire; actual insulation/cable specifications
and solder-joint strain relief must be verified. Antenna paths are illustrative:
keep the supplied coax length and exposed active ends intact. Ground-test GPS,
compass and2.4GHz camera/RC coexistence; no RF or thermal result is claimed.

Nominal solid checks exclude4mm at lead endpoints because mating commercial
plug/pad geometry is unverified. The positive wire intentionally meets its
insulated SS14 allocation. Wire-to-wire contact and flexible tightening are
illustrative, not a production harness qualification. Props-off bench tests
are required; CAD and slicing do not establish flight safety.
