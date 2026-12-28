# Gravity Breaker

[Play in your browser](https://dyooooou.github.io/Gravity-Breaker/) · [C / Raylib](https://dyooooou.github.io/Gravity-Breaker/play.html?engine=c) · [Python / Pygame](https://dyooooou.github.io/Gravity-Breaker/play.html?engine=py)

Gravity Breaker is a 2D arena roguelike. Pilot a ship through three sectors, pull enemies into a gravity well, and detonate it before they surround you.

**Your first run** — Choose **Play C** or **Play Python** and press Enter twice to launch with Vega and the Pulse cannon. Press F to fire automatically while you dodge. When enemies group up, hold the right mouse button just ahead of them. The well stays where you placed it, so you can aim elsewhere. Release to detonate.

Both versions share permanent unlocks in the same browser. Selecting **Versions** ends the current run. The Python build loads Pyodide and pygame-ce from jsDelivr and requires an internet connection on first launch.

![A charged gravity well bending bullets in Aruna Orbit](arena.png)

| Control | Action |
|---|---|
| WASD, Space | Move and dash. If stationary, dash toward the cursor or your current target. |
| Left mouse button, F | Fire toward the cursor or toggle auto-fire at the nearest enemy. Manual aim takes priority. |
| Hold and release the right mouse button | Pull in smaller enemies and bend bullets from both sides. The well detonates automatically at full charge. |
| 1, 2, 3 or mouse click | Select a pilot or card. Use the left and right arrows to change weapons. |
| R during buff selection | Reroll the cards for 35 credits. Each additional reroll of that offer costs 25 more. |
| C, then A or D | Open the Codex and browse buffs. The last page shows evolution recipes. |
| N | Pause the simulation and open or close the Lab. |
| Esc, P | Press Esc to pause, go back, or exit from the main menu. P also pauses combat. |
| M, F11 | Toggle sound or fullscreen. Use **Full screen** on the website if your browser intercepts F11. |

## 1. Buff selection

Defeated enemies award EXP and credits automatically. Each level offers three cards. Choose one. Some buffs stack, so taking Kinetic Force six times adds 90% bullet damage. Cards that bring you closer to an evolution get more weight.

| Rarity | Color | Base weight per card | Example |
|---|---|---:|---|
| Common | White | 13 | Kinetic Force |
| Uncommon | Green | 10 | Temporal Boost |
| Rare | Blue | 7 | Binary Star |
| Epic | Purple | 4 | Event Horizon |
| Legendary | Gold | 2 | Supernova |
| Cursed | Red | 4 | Unstable Core |

Weights are relative. The game excludes locked cards and buffs at their stack limit. Med Kit appears only if you are missing more than 10 HP.

## 2. All 50 buffs

Offense affects weapons and rewards. Defense protects HP and shields. Mobility changes movement and dashes. Gravity affects wells and satellites. Numerics covers simulation upgrades and bonus EXP. Curses trade power for a penalty that lasts until the run ends.

| Buff | Category | Rarity | Stack limit | Effect per pick |
|---|---|---|---:|---|
| Kinetic Force | Offense | Common | 6 | +15% bullet damage |
| Temporal Boost | Mobility | Uncommon | 4 | -15% well and dash cooldowns |
| Binary Star | Gravity | Rare | 1 | Create two gravity wells |
| Event Horizon | Gravity | Epic | 1 | Turn enemy bullets into ammo |
| Supernova | Gravity | Legendary | 1 | Add a second blast to each well |
| Unstable Core | Curse | Cursed | 1 | Double damage, -40% max HP |
| Extra Dash | Mobility | Uncommon | 2 | +1 dash charge |
| Electrical Trail | Mobility | Rare | 3 | Shock enemies along your dash |
| Orbital Bullets | Gravity | Rare | 3 | +3 orbiting bullets |
| Multishot | Offense | Rare | 3 | +1 bullet per shot |
| Precision Core | Numerics | Uncommon | 1 | Enable RK4 and pierce 1 more target |
| Critical Overload | Offense | Uncommon | 5 | +15% critical hit chance |
| Blood Pact | Curse | Cursed | 1 | +60% damage, lose 0.5 HP per kill |
| Piercing Rounds | Offense | Common | 4 | Pierce 1 more target |
| Rapid Cycle | Offense | Common | 5 | +18% fire rate |
| Seeker | Offense | Epic | 1 | Bullets home in on enemies |
| Shrapnel | Offense | Epic | 1 | Enemies fire 4 shards on death |
| Execution | Offense | Rare | 1 | Double damage below 30% enemy HP |
| Titan Plating | Defense | Common | 6 | +25 current and max HP |
| Repair Drone | Defense | Uncommon | 4 | Restore 0.6 HP per second |
| Aegis | Defense | Rare | 4 | +20 regenerating shield points |
| Vampire | Defense | Epic | 2 | Restore 0.8 HP per kill |
| Med Kit | Defense | Common | 99 | Restore 45 HP now |
| Ion Engine | Mobility | Common | 5 | +12% movement speed |
| Blink Drive | Mobility | Uncommon | 3 | +25% dash distance |
| Phase Shift | Mobility | Rare | 3 | +0.35 s of immunity after dashing |
| Dense Matter | Gravity | Common | 4 | +30% pull strength |
| Wide Lens | Gravity | Uncommon | 4 | +25 px well radius |
| Polarity | Gravity | Rare | 1 | Reflect bullets when wells burst |
| Flux Cell | Gravity | Common | 5 | +40% blast damage |
| Adaptive Clock | Numerics | Rare | 1 | Halve the time step inside wells |
| Integral Reactor | Numerics | Rare | 1 | Enable Simpson, +2 damage per J |
| Fine Mesh | Numerics | Uncommon | 3 | Double intervals, +15 px radius |
| Fast Charge | Gravity | Uncommon | 3 | +25% well charge speed |
| Salvager | Offense | Uncommon | 1 | Double credits per kill |
| Scholar | Numerics | Uncommon | 3 | +25% EXP |
| Cryo Shot | Offense | Rare | 1 | Shots slow enemies |
| Chain Arc | Offense | Epic | 1 | Critical hits strike another enemy |
| Redline | Curse | Cursed | 1 | Double fire rate, -25% speed |
| Void Crown | Curse | Cursed | 1 | +90 px radius, take double damage |
| Lead Computer | Numerics | Rare | 1 | Predict moving targets during auto-fire |
| Longshot | Offense | Uncommon | 1 | Up to +50% bullet damage at 500 px |
| Bank Shot | Offense | Epic | 1 | Bounce friendly shots off a wall once |
| Spline Armor | Defense | Rare | 1 | Reduce incoming damage by up to 35% as HP falls |
| Recovery Loop | Defense | Uncommon | 2 | Recover about 2% of missing HP per second per stack |
| Integral Guard | Defense | Rare | 1 | +16 shield capacity and 1 shield point per 2 J released |
| Flux Shards | Gravity | Epic | 1 | Each well fires one shard per 2 J released |
| Core Pressure | Gravity | Uncommon | 1 | Up to +60% damage at the center of a blast |
| Drag Field | Gravity | Rare | 1 | Slow enemy bullets in gravity wells |
| Richardson Coil | Numerics | Rare | 1 | Reduce well cooldown by up to 35% based on charge |

## 3. Numerical methods

[Open the Method Lab](https://dyooooou.github.io/Gravity-Breaker/compare.html) to compare 15 mechanics across 100 matched presets. Pyodide runs the original Python combat functions alongside a simplified version with the same inputs and seed. The lab uses a separate game state and leaves your save untouched.

Press **Play** to watch both sides in sync. [Gravity Well](https://dyooooou.github.io/Gravity-Breaker/compare.html?method=trapezoid&preset=3) shows the initial blast, the Ram’s remaining HP, the shield award and the launch direction of each shard. [Richardson Coil](https://dyooooou.github.io/Gravity-Breaker/compare.html?method=richardson&preset=3) continues until both wells are ready. Armor, healing, hit and wall-bounce replays show how the selected method changes combat. Switch to **Graph** where available to see the underlying measurements.

In [Bullet motion](https://dyooooou.github.io/Gravity-Breaker/compare.html?method=rk4&preset=1), switch between **Flight** and **Graph** without losing your place. The arrow shows bullet velocity and the distance marker tracks the gap to Vega. Playback starts at half speed. Euler, RK4 and Drag Field all support both views.

Both versions use the same models for gameplay, Lab comparisons, and tests. See [the C implementation](c/numeric.h) or [the Python implementation](py/numeric.py). Press **N** to open the Lab. The defaults are Simpson’s 1/3 rule with four intervals and RK4 with a 1/60 s time step.

![Lab showing energy, trajectory error and solver timing](lab.png)

### Module 5 — Gravity well energy and blast damage

During a charge of duration T from 0 to 2 seconds, power is P(t) = 8 + 6t² watts. The `energy` function integrates samples spaced h = T/n apart. The trapezoidal rule weights the endpoints by 1 and the interior samples by 2, then multiplies the sum by h/2. Simpson’s 1/3 rule weights the endpoints by 1 and alternates interior weights of 4 and 2, then multiplies by h/3. The result is E joules. Each core deals 3E base damage to each enemy in range.

**Try it** — Before taking any buffs, press T in the Lab to select Trapezoid. Press I to set n = 2. Return to combat, hold the right mouse button for two seconds, then reopen the Lab to inspect the last blast. Repeat with n = 4, keeping the method fixed. Try Simpson at both settings. The exact integral is E = 8T + 2T³.

| Method | n | Energy at T = 2 s | Absolute error | Base damage |
|---|---:|---:|---:|---:|
| Trapezoidal | 2 | 34 J | 2 J | 102 |
| Trapezoidal | 4 | 32.5 J | 0.5 J | 97.5 |
| Simpson’s 1/3 | 2 or 4 | 32 J | 0 J | 96 |

The trapezoidal rule overestimates energy because the power curve is convex. Simpson’s rule is exact for this quadratic. Integral Reactor locks in Simpson and increases damage to 5E. Each Fine Mesh stack doubles n. Fast Charge speeds up the charge clock. The Lab reports damage per core before additional blasts.

### Module 7 — Bullet position and velocity

Inside a single well, the state y = (r, v) has derivative f(y) = (v, k(c − r)). Position r and center c are in pixels, velocity v is in pixels per second, and the default pull coefficient is k = 16 s⁻². Outside the well, ordinary bullets move at constant velocity. Overlapping wells add their accelerations. The game updates position and velocity before testing for collisions.

- Explicit Euler uses the initial slope. RK4 averages four slopes with weights 1, 2, 2, 1 divided by 6.
- In the Lab, press R to switch solvers and H to change the step. Precision Core locks in RK4. Adaptive Clock halves the step when a bullet experiences gravitational pull.
- Compare the Euler rows for x₀ = 50 px, v₀ = 0, c = 0 and a final time of 1 s. With x(t) = 50 cos(4t) as the reference, the position error drops from about 4.9053 px at 60 steps to 2.3116 px at 120 steps.
- The `us/run` column shows the mean time in microseconds for one trajectory over 256 runs. It updates every second and depends on your computer. The tables use fixed inputs without buffs. The buttons below them change combat settings.

### How cards 41–50 use numerical methods

Press **C** and select **41–50** to see the method behind each card. All ten can appear in level-up choices and the orbital shop from the first sector.

| Card | Calculation and effect |
|---|---|
| Lead Computer | A backward difference estimates enemy velocity from two positions. Four fixed-point iterations update the flight time and predicted target. The estimate assumes straight flight and caps target speed at 460 px/s. Manual aim takes priority. |
| Longshot | Linear interpolation scales the bullet damage bonus from 0% at point-blank range to 50% at 500 px. The distance is measured from pilot to target at impact. |
| Bank Shot | The first wall crossing mirrors the overshoot and reverses the perpendicular velocity component. A corner reflects both components. |
| Spline Armor | For missing health fraction u, cubic interpolation reduces incoming damage by 0.35(3u² − 2u³). Half HP gives 17.5% protection before shields. |
| Recovery Loop and Drag Field | Implicit Euler steps the decay equation y′ = −ky using y_next = y/(1 + kh). Recovery applies this to missing HP with k = 0.02 per stack. Drag applies it to enemy bullet velocity after each gravity step with k = 4. |
| Integral Guard and Flux Shards | The selected energy integral restores E/2 shield points once per release. Each well fires floor(E/2) shards. With Simpson and Binary Star, a full charge restores up to 16 shield points and fires 32 shards. |
| Richardson Coil | Richardson extrapolation combines trapezoid estimates at two resolutions as (4T₂ₙ − Tₙ)/3. The result controls the cooldown discount independently of the blast solver. A two-second charge gives 32 J and reduces the base cooldown from 3.6 s to 2.34 s. |
| Core Pressure | A blast gains 60% × max(0, 1 − (d/r)²) damage at distance d from its center. The bonus falls to zero at radius r. |

### How the midbosses use numerical methods

Each sector has a midboss after wave two. The [C](c/game.h) and [Python](py/game.py) combat loops use the same attack rules.

| Sector and boss | Calculation | How to dodge |
|---|---|---|
| Aruna Orbit · Kepler | Euler or RK4 integrates 14 shots with acceleration 1.44(c − r), where c is their launch point. Without interference, they turn back after about 1.31 seconds. Your gravity well takes priority while it pulls a shot. | Slip between the orange markers. Watch for the same shots returning to where Kepler fired them. |
| Nadir Belt · Vesper | Bisection solves distance to the predicted target = 460t for flight time t. Twelve iterations narrow the 0–4 second bracket to under 1 ms. The prediction includes a 0.65 second warning, limits player speed to 360 px/s, and respects arena walls. | Change direction after the crosshair locks. The seven-shot fan stays aimed at the marked point. |
| Umbra Core · Pulsar | The Lab's trapezoidal or Simpson settings integrate a 2 s or 1.5 s charge. Wall speed is 130 + 10E px/s. Simpson gives 450 px/s across the arena and 317.5 px/s vertically. Player energy buffs do not affect Pulsar. | A one-second warning marks the incoming wall in red. Move between the cyan lines or dash through the wall. |

## 4. Synergies and evolutions

Collect all three components during one run to activate an evolution automatically. In the Codex, cyan marks equipped components and gold marks evolutions you have discovered.

| Evolution | Three components | Effect |
|---|---|---|
| Singularity Collapse | Binary Star + Event Horizon + Supernova | Two cores merge for a triple-damage blast |
| Lightning Phantom | Extra Dash + Temporal Boost + Electrical Trail | Dash to explode. Kills refill all dashes. |
| Planetary System | Orbital Bullets + Multishot + Precision Core | 24 satellites fire together |
| Death Star | Unstable Core + Critical Overload + Blood Pact | Low HP boosts damage and makes shots explode |
| Ion Storm | Critical Overload + Chain Arc + Rapid Cycle | Every shot chains lightning to another target |
| Iron Citadel | Titan Plating + Aegis + Repair Drone | Regenerate 12 shield points per second |
| Time Lock | Dense Matter + Cryo Shot + Adaptive Clock | Gravity wells freeze enemies in place |
| Solar Flare | Integral Reactor + Flux Cell + Fast Charge | Each blast fires 32 bullets |

For a gravity build, collect Binary Star, Event Horizon, and Supernova. Place the twin cores in a stream of enemy fire. They move together and absorb bullets as they charge. Release to trigger individual blasts, a combined explosion, and a burst of captured ammunition.

## 5. Run progression and permanent unlocks

Each sector has four 75-second waves. Survive until the timer expires to clear the arena. Boss fights have no time limit.

Reinforcements arrive four seconds into each wave and every 12 seconds after that. Each squad has a leader and two Drone escorts in Aruna Orbit, three in Nadir Belt, or four in Umbra Core. Squads stop during boss fights.

| Leader | How to spot it | What to watch for |
|---|---|---|
| Flanker | Pink chevron | Curves around you, then rushes straight in at close range. |
| Salvo | Three gold dots | Fires a fan of three shots. Dodge sideways across the spread. |
| Splitter | Twin blue cores | Releases two more Drones when destroyed. Leave room to escape. |
| Medic | Green cross | Restores up to 12 HP to nearby wounded enemies. Take it out first. |

1. Finish the first wave for an extra buff choice.
2. An elite Bastion appears 32 seconds into wave two. Defeat the midboss after the wave to open the orbital shop. Buy one card or press Esc to skip it.
3. After wave three, use the emergency pod to restore 45 HP, trade 20 HP for a buff choice, or take 50 credits.
4. Defeat the guardian after wave four. Entering the next sector restores up to 45 HP and grants another buff choice. Defeat the third guardian to win.

| Sector | Guardian and attack pattern | Permanent unlocks |
|---|---|---|
| Aruna Orbit | Argus fires rings and aimed shots | Atlas, Lance, Chain Arc, Void Crown |
| Nadir Belt | Helix fires fast rotating volleys | Vortex, Redline, Seeker |
| Umbra Core | Eclipse combines dense volleys, aimed fire, and drones | Nyx, Nova |

Running out of HP or closing the game ends your run. Levels, credits, and buffs reset when a new run starts. Desktop builds store your best sector, total kills, discovered buffs, and evolutions in `gravity.sav` beside the program. Your best sector determines which pilots, weapons, and cards are available.

## 6. Game content and testing

- **3 pilots.** Vega has 110 HP and two dashes. Atlas has 160 HP and 30 shield points. Nyx has 90 HP and a 35% fire rate bonus.
- **5 weapons.** Pulse fires continuously, Scatter fires five bullets per shot, Lance pierces targets, Vortex homes in, and Nova deals area damage.
- **12 regular enemies.** Alongside the four squad leaders, Drone pursues, Gunner keeps its distance, Ram charges, Bastion fires in a ring, Weaver zigzags, Mine explodes at close range, Sniper marks its line of fire, and Wisp gives chase at high speed.
- **6 bosses, 50 buffs, and 8 evolutions.** Each sector has one midboss and one guardian. A successful run targets 15–20 minutes of active play, excluding pauses and card selection.

## Run locally

Run the following PowerShell commands from the repository root.

### Python and Pygame

The desktop build was tested with Python 3.14 and pygame-ce 2.5.8. Python handles simulation, input, graphics, and audio. Complex numbers represent positions and velocities, with x as the real part and y as the imaginary part.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r py/requirements.txt
.\.venv\Scripts\python.exe py/test_game.py -v
.\.venv\Scripts\python.exe py/main.py
```

### C and Raylib

Use GCC and Make with the Raylib 5.5 headers and libraries on the compiler search path.

```powershell
make -C c
make -C c test
.\c\GravityBreaker.exe
```

### Web

The `docs/` folder contains the static GitHub Pages site. Start the server below and open [the local site](http://127.0.0.1:8792/).

```powershell
python -m http.server 8792 --bind 127.0.0.1 --directory docs
```

After changing Python sources, run `.\web\build.ps1 -PythonOnly` to refresh the archive. To rebuild both versions, run `.\web\build.ps1 -RaylibRoot C:\raylib` with Raylib 5.5, `libraylib.web.a`, and Emscripten 3.1.71. The script compiles C to WebAssembly and packages the Python code and assets. The browser runs Python through Pyodide 0.29.3 with pygame-ce 2.5.6.dev2. Publish the source and updated files in `docs/` together.

### Verification and layout

The numerical tests compare the solvers against hand calculations and analytical results. Gameplay tests cover returning shots, intercept timing, wall speeds and gaps, boss progression, bullet and energy settings, card selection, evolutions, shops, defeat, and full campaigns with seeds 143–145. The bot uses Vega and Pulse. C uses single precision for motion and Python uses double precision, so runs can diverge.

| Component | C | Python |
|---|---|---|
| Game loop, input, audio, saves | `c/main.c` | `py/main.py` |
| Combat and progression | `c/game.h` | `py/game.py` |
| Cards and recipes | `c/content.h` | `py/content.py` |
| Graphics and menus | `c/art.h`, `c/ui.h` | `py/art.py`, `py/ui.py` |
| Tests | `c/test_numeric.c`, `c/test_game.c` | `py/test_game.py` |

The project uses [Raylib 5.5](c/raylib-license.txt) by Ramon Santamaria and [Anonymous Pro](py/font-license.txt) by Mark Simonson. The Python and web backgrounds come from the `backdrop` function in `c/art.h`.
