# Exact parts, ownership and budget

All prices are USD listing observations on 2026-10-08, before delivery/tax unless a listing explicitly includes them. No money was spent. Stock and prices may change; a listing is not a delivered quotation. Component substitutions require electrical/footprint review.

## Ownership evidence

| Item | Evidence | Reuse decision |
|---|---|---|
| FlySky FS-GT2B, FS-GR3E, Das87 AFHDS receiver | User-reported ownership; physical units/spec revision not independently inspected | Retain for the RC car. Three GT2B channels cannot supply four conventional quad controls plus arm/mode switches; AFHDS is different from the selected AFHDS 2A system. No airborne reliance. |
| DasMikro 1S 3 A brushed ESC, coreless brushed motor, 1S 3.7 V LiPo | User-reported | Unsuitable for selected three-phase brushless propulsion/4S power. Not counted toward flight hardware. |
| Steering hardware, LEDs, wiring/connectors | User-reported; exact types/gauges/rating/quantity UNKNOWN | Reuse wires/connectors only after confirming gauge, polarity, rating and matching connector family. No speculative budget credit. Steering not used. |
| Pimoroni Tiny2040 | User-reported; physical 2 MB/8 MB variant and availability UNKNOWN | Candidate RP2040 CMSIS-DAP SWD probe, see firmware instructions. Physical verification needed. |
| Custom PCB | User explicitly says it does not exist yet | Entire PCB/BOM/manufacturing/assembly expense included as purchases/allowances. |
| Brushless motors, ESC, 4S battery, GPS/compass, two-stick radio, charger, bench instruments | No ownership confirmed | Treat flight parts as purchases. Borrow instruments/probe if available; no invented ownership or zero-cost equipment claim. |

## Selected core purchases

| Quantity | Exact selection / purchase link | Listed total | Compatibility and receiving checks |
|---:|---|---:|---|
| 1 four-motor pack | [Happymodel EX1404 **2750KV**, 1.5 mm shaft](https://speedyfpv.com/products/4x-happymodel-ex1404-3-4s-brushless-motor-1-5mm-shaft-2750kv-3500-4800kv) | $38.99 | Select 2750KV variant, 4S. Frame is 9 mm opposing M2; obtain exact motor mounting drawing/confirmation before purchase. Verify safe screw penetration. |
| 1 | [JHEMCU EM40A 40 A 4-in-1, 2–6S, 20 mm](https://speedyfpv.com/products/jhemcu-em-40a-40a-4-in-1-brushless-esc-2-6s-20x20mm) | $31.99 | No BEC. Use separate buck. Verify physical M2/M3 revision, labeled signal pads, firmware target/version and actual DShot300 support. Supplied capacitor value/rating must be checked. |
| 1 set of 8 | [Gemfan Hurricane 4024, two-blade, **1.5 mm shaft**](https://www.getfpv.com/gemfan-hurricane-4024-durable-2-blade-propeller-1-5mm-shaft-set-of-8.html) | $5.49 | Four CW/four CCW; four installed and four spare. Match actual shaft fit, motor rotation and measured thrust. |
| 1 | [Flywoo GOKU GM10 Nano V3 **with compass**, FW19001888](https://flywoo.net/products/goku-gm10-nano-v3-gps-w-compass) | $20.99 | 5 V supply, UBLOX 115200 initial UART; I²C compass actual ID/pull-up voltage must be checked. Do not buy the no-compass four-wire variant. |
| 1 bundle | [FlySky FS-i6 + FS-iA6B AFHDS 2A, six channels](https://www.getfpv.com/flysky-fs-i6-afhds-6ch-transmitter-and-6ch-fs-ia6b-receiver.html) | $70.49 | Two sticks; four controls, arm and three-position mode. Use iBUS **servo output**, not sensor port. Verify transmitter-off behavior on the actual receiver. Four AA cells additional. |
| 1, XT60 variant | [RDQ 4S 850 mAh 75C, RDQ850-14.8-75-XT60](https://www.racedayquads.com/products/rdq-series-850mah-4s-75c-fpv-drone-battery-xt30-or-xt60) | $26.49 | 14.8 V nominal / 16.8 V full. 106.8 g listing; conservative 32 × 61 × 31 mm envelope. Verify connector variant, balance plug, actual dimensions and sag. |
| 1 | [Pololu D24V5F5, item 2843, regulated 5 V / 500 mA](https://www.pololu.com/product/2843) | $8.95 | 5.1–36 V input; actual continuous capacity depends on voltage/temperature. Input from 4S; output feeds FC/GPS/RX. No reverse-polarity protection. |
| 1, XT60 | [ToolkitRC M4AC AC balance charger, XT60](https://www.getfpv.com/toolkitrc-m4ac-30w-2-5a-compact-ac-balance-charger-xt60.html) | $38.99 | No charger ownership confirmed. AC powered, 1–4S; normal LiPo mode, 4.20 V/cell, about 0.85 A for 1C. Verify included AC cable and balance connector before use. |
| | **Observed core subtotal** | **$242.38** | **$142.38 above the $100 budget before PCB/accessories/delivery.** |

Motor/ESC/GPS/propellers alone total $97.46. This is not a complete $100 aircraft: radio, battery, charging and the custom PCB are still required. Preserving the current aircraft scope and all-new custom controller cannot be responsibly represented as budget-compliant with these verified prices.

Primary technical references: [Happymodel](https://www.happymodel.cn/index.php/2021/01/07/happymodel-ex1404-kv2750-kv3500-kv4800-brushless-motor/), [Flywoo 2026 GM10 guide](https://www.flywoo.net/blogs/blog/flywoo-goku-gm10-gps-buyer%27s-guide-2026), [FlySky iA6B](https://www.flysky-cn.com/ia6b-canshu), [ToolkitRC M4AC](https://www.toolkitrc.com/m4ac/), and [Pololu regulator](https://www.pololu.com/product/2843). Conflicting seller/model data is explicitly recorded rather than treated as confirmed.

## Controller component purchases

All 47 placements have exact MPNs in `manufacturing/BOM_components.csv`; its supplier links are either direct observed listings or clearly identified sourcing search links. Six IC listing prices were recovered:

| MPN | LCSC listing | Unit | MOQ | Minimum purchase cost |
|---|---|---:|---:|---:|
| STM32F405RGT6 | [C15742](https://www.lcsc.com/product-detail/C15742.html) | $6.0076 | 1 | $6.0076 |
| ICM-20602 | [C97633](https://www.lcsc.com/product-detail/C97633.html) | $6.0219 | 1 | $6.0219 |
| TPS7A2033PDBVR | [C2862740](https://www.lcsc.com/product-detail/C2862740.html) | $0.2174 | 5 | $1.0870 |
| USBLC6-2SC6 | [C7519](https://www.lcsc.com/product-detail/C7519.html) | $0.1786 | 5 | $0.8930 |
| BME280 | [C92489](https://www.lcsc.com/product-detail/C92489.html) | $7.7078 | 1 | $7.7078 |
| SN74LVC1G17DBVR | [C7836](https://www.lcsc.com/product-detail/C7836.html) | $0.1695 | 5 | $0.8475 |
| | **Verified IC/MOQ subtotal** | | | **$22.5648** |

Remaining connector/crystal/passive/switch/LED prices are **NOT QUOTED**; they are not zero. The $45 complete board-component allowance below includes this $22.5648 subtotal, required MOQs and those missing prices. It is not a supplier cart total. The 47-component BOM, local footprints, assembly file and CPL are sufficient inputs for an actual assembly quotation.

## Essential accessories and specification

| Required quantity | Exact specification / sourcing link | Cost handling |
|---:|---|---|
| 1 aircraft pigtail | XT60 mating battery connector, 16 AWG or thicker, short leads. [Black XT60 16 AWG five-pack](https://www.getfpv.com/black-xt60-lipo-pigtail-16awg-5pcs.html) | Observed category listing $9.49/pack; confirm actual polarity and stock on the product page. Included in $30 allowance, not added twice. |
| 1 M1–M4/GND harness | [SparkFun CAB-18078, five-pin JST-GH 1.25 mm, 28 AWG](https://www.sparkfun.com/breadboard-to-jst-ghr-05v-cable-5-pin-x-1-25mm-pitch.html) | $1.50 observed; remove breadboard ends for soldered, insulated ESC connections. Match pin truth, not color. Included in allowance. |
| 3 four-pin housings | JST GHR-04V-S for GPS, receiver and compass: [DigiKey](https://www.digikey.com/en/products/detail/jst-sales-america-inc/GHR-04V-S/807816) | $0.10 each observed; contacts/leads extra. |
| 1 three-pin housing | JST GHR-03V-S for combined 5 V/GND/raw sense; matching GH crimp terminals SSHL-002T-P0.2, 26–30 AWG | NOT QUOTED; supplier sourcing search / matching-precrimp harness quote required. Optional J5 two-pin GHR-02V-S for bench supply. |
| At least 14 leads plus spares | Compatible JST GH precrimped 28 AWG leads, ≥150 mm, or qualified crimp tool/terminals. [JST GH family](https://www.jst.com/products/crimp-style-connectors-wire-to-board-type/gh-connector/) | NOT QUOTED. Count: J6 three, J4 four, J8 three used, J9 three used; add spares. J8.4 and J9.1 unused. |
| Four each | M2 × 40 bolts, 8 mm and 15 mm insulating round spacers (OD≤4, bore≥2.2), M2 nuts/washers. [Exact M2×40 dimensional product](https://3fparts.com/shop/m2-40mm-socket-head-allen-bolt-cap-screw-din-912-stainless-steel-304-a2-70) | USD delivered price NOT QUOTED; linked supplier is overseas. Prefer local equivalent meeting the envelope. Do not substitute a larger spacer body without checking nearby parts. |
| Eight sets | M3 × 20 button-head bolts, nyloc nuts and 7 mm OD / 0.5 mm washers for unchanged arm/body joints | NOT QUOTED; confirm original CAD grip and received hardware. |
| 16 candidates | M2 × 7 motor screws through 5 mm mount | Purchase only after motor's maximum thread penetration and pattern are confirmed; length is provisional. |
| Four sets | ESC 3 mm insulating spacers/grommets and correctly sized M2/M3 bolts for actual revision | NOT QUOTED; do not assume retail kit includes all mounting hardware. |
| As needed | 20 AWG flexible motor phase extensions, 16 AWG main power, 26–28 AWG low-current/signal wire, heat shrink, two battery straps, 3 mm foam pad, four AA cells, Micro-USB data cable | Reuse only verified owned equivalents; all included in $30 allowance pending actual quotes. Straps must fit the assembled center/battery, not a guessed loop. |
| 1 if included cap unsuitable | Low-ESR capacitor ≥25 V, typically 470–680 µF, across ESC battery pads with correct polarity | Verify supplied capacitor first; exact substitute NOT QUOTED. No assumed ownership. |

Bench instruments—current-limited supply, meter, scope/logic analyzer, SWD probe and thrust fixture—are required for physical acceptance. Ownership is unknown. Borrowing is possible; their purchase cost is not silently included in a $30 aircraft accessory allowance and would increase the total.

## Complete planning estimate

| Expense | Amount | Basis |
|---|---:|---|
| Eight core purchases | $242.38 | Observed listings above |
| All FC components and MOQs | $45.00 | Allowance including $22.5648 observed IC/MOQ subtotal; remaining parts unquoted |
| Four-layer PCB batch | $15.00 | Unquoted fabrication allowance; nominal five-board minimum batch |
| PCB assembly/stencil | $60.00 | Unquoted allowance for assembly of one usable board; one-board service availability and setup fees UNKNOWN |
| Flight fasteners/harnesses/AA/straps/accessories | $30.00 | Unquoted allowance includes the observed accessory examples |
| Filament consumed | $3.00 | Allowance; spool ownership/price unknown, a whole-spool purchase would cost more |
| Merchandise/production subtotal | $395.38 | Arithmetic total |
| Combined shipping | $40.00 | Allowance across several suppliers; actual address/rates unknown |
| Tax / tariff reserve | $39.54 | Rounded 10% merchandise allowance, not a tax calculation for a known jurisdiction |
| **Planning total** | **$474.92** | **$374.92 over $100**; not a delivered quote |

Already-owned verified usable parts or borrowed assembly equipment can reduce actual spending, but no such savings are assumed. No purchase has been made. The budget cannot be closed to an exact final delivered amount without physical receiving specifications and supplier/shipping/assembly quotes. The supplied files make those quotes concrete and reviewable.
