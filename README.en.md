<h1 align="center">SSLift</h1>
<p align="center"><b>An autonomous mobile robot that slides under a pallet on the floor and lifts it.</b><br>Saydam Robotics · <a href="README.md">Türkçe</a></p>

<p align="center"><a href="docs/SSLift-film-en.mp4"><img src="docs/film.webp" width="860" alt="SSLift carrying a pallet through a factory, computer rendering"></a></p>
<p align="center"><b><a href="docs/SSLift-film-en.mp4">Watch the factory film</a></b> (85 seconds). The robot's route is a simulation recording, the factory is a computer rendering.</p>

<p align="center"><img src="docs/kosu.webp" width="760" alt="SSLift finds the pallet, slides under it, lifts it, drives a path with a turn and sets it down in the yellow frame"></p>
<p align="center">Recording of one simulation run: 1,320 kg load, sped up.</p>

> **This is a design and simulation study. No physical robot has been built yet.** Every value is a calculation, a simulation result or a manufacturer data sheet value.

## Robot

| Size | Load target | Forks | Lift | Top speed | Battery |
|---|---|---|---|---|---|
| 2050 × 800 × 322 mm (2055 × 837 × 323 with buttons), 368 kg | 1,500 kg including the pallet | 160 mm wide, 85 mm lowered | 115 mm in 4.4 s | 1.2 m/s | 51.2 V 105 Ah, about 12 hours |

One low body and two flat forks. The forks fit the 100 mm opening of an EPAL pallet. The load wheels sit in the fork tips and swing down while the forks rise.

| ![Front](robot/SSLift-on.png) | ![With pallet](robot/SSLift-paletli.png) |
|---|---|
| ![Rear](robot/SSLift-arka.png) | ![Inside](robot/SSLift-ic.png) |

## Simulation results

Pallet position, load, centre of gravity, floor and camera error are random in every job. The robot finds the pallet with its own camera.

| Test | Result |
|---|---|
| Find, pick up, carry, set down | 100 of 100 successful |
| Same job, poor camera, slippery floor with more slope | 40 of 40 successful |
| Contact with the pallet or its neighbours while entering | none |
| Placement error | 11 mm on average, 28 mm at most (37 mm in the hard jobs) |
| Wrong order (no pallet, pallet turned, carton, wrong place) | gave up without contact in 24 of 24 |
| Person standing in the way or stepping in from the side | no contact in 72 tests |
| Person who keeps walking into the robot | contact in all 36 tests, robot at 0.5 m/s or less at that moment |

## Real products inside

The robot contains 51 different products. Their sizes and connectors were drawn from manufacturer documents, and their compatibility was checked.

| Work | Result |
|---|---|
| Cables and hoses | 114 cables (238 wires) and the oil line, 68 m in total, every route is in the model |
| Both ends of every wire | terminal, colour and size are defined; voltage, wire size and fuse were checked on paper. 7 cables still have a question for the manufacturer |
| Assembly | 26 steps, a tool reaches all 190 bolts |
| Load-carrying bolted joints | 9 joints, all pass the required margin |

| ![Both ends of every cable](robot/SSLift-kablo.jpg) | ![Assembly steps](robot/SSLift-montaj.jpg) |
|---|---|
| Both ends of every cable | Assembly, with the names of the arriving parts |

Lists (Turkish): [products and electrics](robot/data/elektrik.md), [cable guide](robot/data/kablo-rehberi.md), [assembly and faults found](robot/faz6.md).

## Strength

![Stress](robot/SSLift-dayanim.png)

Forks, lift frame, levers and pull bars were solved as solid models. The highest stress in the forks and the frame is 282 MPa, the steel yields at 355 MPa. This analysis found two weak spots in the first design and both were corrected. Details are in the [simulation report](robot/faz5.md) and the [parts and assembly report](robot/faz6.md) (both in Turkish).

## Open points

- With a pallet on the forks, the safety scanners cannot see the fork side. The distance sensors in the fork tips are not safety sensors. Speed in that direction is limited to 0.3 m/s.
- The texts of ISO 3691-4 and ISO 13849-1 have not been read yet. No safety level was calculated and nothing is certified.
- The wiring was checked on paper only. The points found in the review were solved in the drawing, 4 are left for the manufacturers, a bench test and a safety expert. The list is in the [electrical report](robot/data/elektrik.md) (Turkish).
- The short-time force of the drive motor and its match with the motor controller have to be confirmed by the manufacturers.
- A few cable bends are still tight, and the safety controller has about 30 mm of free space above it instead of 50 mm.
- The robot cannot enter from the long side, or pallets whose bottom board blocks the forks.

The full list is at the end of the [latest report](robot/faz6.md).

## Open the 3D model

Turn the robot, take its covers off, step through the products, the cables with their terminals and the assembly, and watch the recorded simulation run:

```bash
git clone https://github.com/salih12s/SSLift.git
cd SSLift/robot
python3 -m http.server 8000
```

Then open `http://localhost:8000` in a browser. The page loads three.js from the internet.

## Run it again

Commands and file list are in the [Turkish README](README.md#yeniden-hesapla). Code comments are in English.

Product names belong to their manufacturers. The Manrope typeface comes under the [SIL Open Font License](robot/font/OFL.txt).
