# Rim-Farm Hydroponics Facility Building Tutorial

This tutorial is based on a real indoor hydroponic setup — a PVC-pipe S-shaped water circuit (total cost about 300 CNY). It follows the order "materials → construction → seedling raising → transplanting → management → harvest", covering every step of building the facility and the corresponding hydroponics workflow. Some photos have blurred windows to protect geographic privacy.

---

## 1. System Overview

Rim-Farm uses **S-shaped pipe hydroponics**: cultivation pipes are connected end-to-end in an **S (serpentine) layout** to lengthen the nutrient-solution path. **A micro water pump draws nutrient solution from the reservoir tank and injects it into one end of the pipe**; the solution flows along the pipe, supplying water and nutrients to the crop roots, and **returns from the other end through a water pipe back to the reservoir tank**, forming a closed loop. The system also has an **air pump**: connected to a porous-stone fitting that produces fine bubbles; in code the air pump runs together with the water pump so that roots along the whole pipe get oxygen and avoid rotting. The reservoir tank and the supply pipes are both **wrapped in black plastic bags to block light** and prevent algae growth.

A complete system consists of six parts:

| Subsystem | Components | Function |
|---|---|---|
| Cultivation | PVC cultivation pipes, net pots, seedling blocks | Hold plants, provide root space |
| Support | Frame assembled from PVC elbows / risers | Parallel support for the single-layer 4-row pipes |
| Circulation | Micro water pump, air pump (porous-stone fitting), supply/return pipes, elbow fittings | Pump draws from tank and injects one end, other end returns to tank; air pump oxygenates the pipe |
| Reservoir | 5L nutrient tank (wrapped in black plastic bag) | Holds and mixes nutrient solution |
| Control | Raspberry Pi + driver board + DC-DC converter board | One power adapter drives the whole system; timed on/off of pump/air pump |
| Monitoring | Timed camera + email inspection service | Records growth, remote alerts |

![System overview: single-layer 4-row cultivation pipes, pump and wiring in the green tray, black-wrapped reservoir](images/01-system-overview.jpg)

*Fig. 1: System overview. Single-layer 4-row cultivation pipes arranged parallel by the window; the mesh bag holds the water pump and air pump, the plastic bag on the left covers the circuit components (kept away from water), and the black bag on the right shades the reservoir.*

---

## 2. Materials and Tools

| Category | Material | Specs / quantity |
|---|---|---|
| Cultivation pipe | PVC pipe | **63mm diameter, 80cm long** |
| Support / circulation pipe | PVC pipe + elbows (frame and loop piping) | **25mm diameter**; frame stock 8×100cm + 4×50cm |
| Adapters | Several 63mm↔25mm adapters | See materials photo, Fig. 2 |
| Fittings | 90° elbows, tees, 4-ways, couplings / reducers | Both ends of each pipe joined with elbows |
| Planting containers | **No. 32 net pot** (45mm high, 31.5mm inner diameter), planting cotton | Cotton 3cm square; pot bottom just touches the liquid surface |
| Circulation | Micro water pump, air pump (with porous-stone fitting), supply/return pipes, elbow fittings, suction filter head | Filter head: funnel-style intake strainer (mini funnel, perforated divider at the wide end, sponge filter media inside) |
| Control | Raspberry Pi, driver board, DC-DC converter board, power adapter | Off-the-shelf parts keep cost low; single adapter drives the whole system |
| Reservoir | Food-grade 5L bucket (ask the seller for "one that can hold liquor") | Wrapped in black plastic bag; the bigger the better (heavy consumption later) |
| Seedling | Seedling tray (lid + mesh tray + bottom tray) | For cotton-block germination and seedling-stage humidity |
| Tools | Utility knife, steel rule, pencil, pipe cutter, cable ties | Pipe cutter only for 25mm pipe; have the seller drill the large pipes |

![Materials: drilled cultivation pipe, scattered fittings, steel rule and utility knife](images/02-materials.jpg)

*Fig. 2: Materials stage. Drilled cultivation pipe, various fittings, ruler and cutting tools.*

---

## 3. Facility Construction

### 3.1 Cutting and Drilling

1. Cut cultivation pipes into **80cm** sections with clean ends; **the pipe cutter is only for 25mm pipe**;
2. Hole layout: **leave a 5cm margin at both ends**, measure along the pipe with a steel rule, **holes evenly spaced 10cm apart**, hole diameter **32mm**;
3. **Have the seller drill the large pipes** (drilled to spec while cutting — more precise and less work); if drilling yourself, use a 32mm hole saw or hand drill and deburr.

> Rationale: 63mm cultivation pipe (25mm inlet/outlet pipes) + 32mm holes + No. 32 net pot (45mm high, 31.5mm inner diameter) — the inserted pot's lower part **just touches the flowing nutrient solution**, balancing water uptake and root aeration.

![Cultivation pipe cross-section: 63mm pipe, 32mm hole, No. 32 net pot and liquid surface](images/00-section-diagram.png)

*Fig. 3: Pipe cross-section — the net pot bottom just touches the nutrient solution; roots grow through the pot bottom into the solution.*

### 3.2 Support Frame and Pipe Layout

First assemble the **support frame** from 25mm PVC pipe and elbows: frame stock **8×100cm + 4×50cm**, two rectangular layers joined by elbows with vertical corner posts, forming a table-like stand; the cultivation pipes then rest parallel on the frame. **Use tees on the lower layer and 4-ways on the upper layer** to keep the pipes from slipping. The frame is slip/socket-fit — no bolts — so it is easy to assemble, take apart and adjust.

![Support frame assembly: two-layer rectangular PVC frame joined by elbows](images/04-support-frame.jpg)

*Fig. 4: Support frame assembled (indoor warm light, slightly dim). Two-layer frame + posts, base for the cultivation pipes.*

Pipe layout notes:

- **Single layer, 4 rows in parallel**, leaving room between rows for hands and light;
- The whole row sits by the window, using natural light (the sample uses no supplemental light and grows fine).

![Completed pipe assembly (night photo): single-layer 4-row layout, end elbows visible](images/05-pipe-assembly.jpg)

*Fig. 5: Structure complete, awaiting seedlings.*

### 3.3 Ends and Circulation Piping

Water circuit of the cultivation pipes:

1. Cultivation pipes are connected end-to-end in an **S (serpentine) layout** to lengthen the nutrient path;
2. **Inlet end**: the micro pump draws nutrient solution from the reservoir and injects it into one end of the pipe through a water hose;
3. **Return end**: the other end of the pipe returns to the reservoir through a water pipe, forming a closed loop;
4. The supply pipe is **wrapped in a black plastic bag to block light** to prevent algae (negative example, see Fig. 23); the return pipe runs straight into the tank opening, so it needs no shading.

Pipe joints are slip/sleeve connections reinforced with cable ties — ties threaded in a cross pattern secure the frame pipe and the cultivation pipe separately.

![Cable-tie fixing detail (night photo): slip joints, tees, cable ties, wiring](images/06-cable-ties.jpg)

*Fig. 6: Cable-tie fixing detail (night photo, dim).*

![Pipe layout: 4 rows of cultivation pipes, end elbows and risers forming the return structure](images/07-pipe-layout.jpg)

*Fig. 7: Pipe layout in the early transplanting stage.*

### 3.4 Water Pump, Air Pump and Control Box

- The micro pump draws nutrient solution from the reservoir and feeds the cultivation pipe through the supply hose; joints must be sealed;
- **Fit a filter head on the pump's suction side** (funnel-style intake strainer: mini funnel shape, perforated divider at the wide end, sponge inside as filter media) to catch debris and root fragments and prevent clogging;
- **Air pump with a porous-stone fitting**: the fitting splits the airflow into fine bubbles to raise dissolved oxygen; **in code the air pump runs together with the water pump** so roots along the whole pipe get oxygen and avoid rotting;
- Control: **Raspberry Pi + driver board + DC-DC converter board** (off-the-shelf parts, lower cost); **one power adapter drives the whole system** — the converter steps down to each component's working voltage, and the Pi switches the pump/air pump via the driver board.

![Control box assembly: driver board, two micro pumps and silicone tubing in a clear box](images/08-control-box.jpg)

*Fig. 8: Control assembly stage; a plastic bag covers and protects the circuit components.*

The pump schedule is set by the project software (see `config/config_example.json` and the README at the repo root): the Pi switches the pump on a set cycle and resyncs pump state within 30 seconds after a service restart.

### 3.5 Reservoir and Mixing

- **The bigger the reservoir, the better**: seedlings consume little, but vigorous growth consumes a lot; a large tank reduces concentration swings and refills;
- **Wrap the reservoir in a black plastic bag** to block light and prevent algae; the sample uses a **5L** translucent bucket, fully bagged after filling;
- Buy a **food-grade** bucket — tell the seller you need "one that can hold liquor";
- **Buy concentrate online and dilute it yourself**: leafy-vegetable and fruit types differ; mix at the seller's recommended strength, **preferably a bit weaker to avoid burning seedlings**;
- **Refill steps** (plan the amounts first): pour a few bottles of tap water in first, then the last bottle of concentrate — shake well and pour it in; easy and well mixed; when the level drops, top up with nutrient solution at the proper ratio to about 70% capacity;
- **Wrap the supply pipes in black plastic bags too** — light on transparent pipe sections is the main cause of algae inside the pipe (see Fig. 23).

![Translucent reservoir bucket: level about 70%, easy to observe and refill](images/09-reservoir.jpg)

*Fig. 9: The 5L reservoir in use. In practice the bucket is wrapped in a black plastic bag to block light.*

---

## 4. Seedling Raising

Leafy-vegetable seedlings take about 3–4 weeks in total, in four steps:

### 4.1 Soaking and Sowing

- **Pre-soaking**: soak seeds in clean water for a few hours before sowing (a clear cup makes it easy to observe), softening the seed coat and improving germination;
- **Sowing container**: a lidded takeout box lined with a sturdy paper towel (**not flimsy non-woven wipes**), place one seed per spot and keep the surface moist;
- **Transplant timing**: as soon as the seed **shows white** (radicle breaks the seed coat, see Fig. 12), move it to the planting cotton; waiting until fuzzy root hairs appear is already too late — moving then damages the roots and the seedling won't survive.

![Seed soaking: seeds in clean water in a clear cup before sowing](images/10-seed-soaking.jpg)

*Fig. 10: Pre-soaking. A clear cup makes it easy to see the seeds taking up water.*

![Takeout-box germination: wet germination in a lidded takeout box](images/11-box-germination.jpg)

*Fig. 11: Takeout-box germination — wet germination in a lidded box, the container method of §4.1.*

![Seed showing white: radicle breaking through the seed coat](images/12-seed-germination.jpg)

*Fig. 12: Seed showing white — move to the planting cotton as soon as the radicle breaks the seed coat.*

### 4.2 Seedling-Block Germination

- **Soak the cotton block first, then insert the seed**: soak the pre-drilled planting cotton until swollen, then place one pre-germinated seed (at the showing-white stage) per block — squeeze the cotton to open a slit and insert the seed with tweezers;
- Use **very dilute nutrient solution or plain water** during germination to avoid burning the sprout.

![Cotton block soaking: blocks soaking in a shallow tray, center dimple for sowing](images/13-cotton-soaking.jpg)

*Fig. 13: Soaking. Planting cotton blocks are soaked to swell first, then sown.*

![Sponge-block germination: 24 seedling sponges on a mesh board, hypocotyls just emerging](images/14-sponge-germination.jpg)

*Fig. 14: Germination stage. Seeds have sprouted tender shoots.*

### 4.3 Seedling-Stage Care

- Use a **seedling tray**: it has three parts — **lid, mesh tray, and bottom tray**;
- Pour some water into the tray for humidity and **mist the cotton blocks daily with a spray bottle**;
- After the cotyledons open, provide **even natural light** to prevent leggy growth (thin stems, long internodes).

![Early seedlings: foam blocks + grid tray, cotyledons just opened](images/15-early-seedling.jpg)

*Fig. 15: Leafy seedlings three to five days after emergence.*

### 4.4 Judging Transplant Timing

- **Transplant as soon as roots emerge** (through the mesh tray) — the earlier the better;
- If delayed, the roots grow long and tangle on the mesh tray; transplanting then damages the roots and the seedling won't survive (see figure below).

![Transplant timing: leafy seedling on a planting cotton block, cotyledons open, first true leaves](images/16-transplant-timing.jpg)

*Fig. 16: Planting-cotton block seedling with first true leaves.*

![True-leaf stage tray: 24 blocks each with 2–4 true leaves](images/17-true-leaf-tray.jpg)

*Fig. 17: Seedling-tray seedlings entering the true-leaf stage.*

![Roots to solution: seedling roots through the perforated cover into the green tray's solution](images/18-roots-to-solution.jpg)

*Fig. 18: Roots have passed through the mesh tray/cover — the transplant signal; wait too long and they tangle on the tray.*

---

## 5. Transplanting

### 5.1 Container Prep and Moving Seedlings

- Ready-made net pots snap straight into the pipe holes: the **No. 32 net pot** (45mm high, 31.5mm inner diameter) fits the 32mm holes of the 63mm pipe, its bottom just touching the liquid surface;
- DIY option: cut vertical slits in a clear plastic cup for roots to reach out and for drainage; **cup diameter matches the hole diameter** (32mm here); line with sponge or clay pebbles to hold the seedling;
- Hold the seedling base (seedling block) gently with tweezers, **avoiding root damage**; put it into the pipe hole right away so roots don't dry out.

![Transplanting: tweezers holding the seedling block, white roots already through the block bottom](images/19-transplanting.jpg)

*Fig. 19: Transplanting technique.*

![DIY net pot: clear cup with vertical slits, sponge inside, seedling rooted](images/20-diy-basket.jpg)

*Fig. 20: DIY net pot detail. Side slits let roots out to contact the nutrient solution.*

### 5.2 Inserting into Pipes and Establishment

- Snap the No. 32 net pot into the 32mm hole; the pot bottom just touches the liquid surface;
- Align holes within each row; plant spacing equals hole spacing, 10cm.

![Transplanting done: leafy seedlings in the pipes, single-layer 4-row layout by the window](images/21-transplant-done.jpg)

*Fig. 21: Transplanting complete. The mesh bag at lower right holds the water pump and air pump (simply tied in place).*

![Transplant close-up: seedling fixed in the net pot, inserted into the pipe hole](images/22-transplant-closeup.jpg)

*Fig. 22: Transplant close-up: seedling fixed in the net pot, inserted into the pipe hole.*

---

## 6. Nutrient Management and Daily Operation

- **Circulation schedule**: the sample runs the pump on a timed schedule — **10–15 minutes every hour** (starting at the 30th minute of each hour, e.g. 00:30–00:40, 06:30–06:45; see `config/config_example.json`); the air pump runs together with the pump (linked in code), supplying oxygen to roots along the whole pipe;
- **Concentration management**: refills and top-ups both mean adding nutrient solution at the mixing ratio (follow the §3.5 steps: tap water first, concentrate as the last bottle, shaken and poured in) to avoid concentration swings;
- **Liquid level**: the solution inside the pipe should flow continuously whenever the pump is running; if circulation stops, check the pump, pipes and joints;
- **Algae prevention**: **wrap the reservoir and the supply pipe in black plastic bags** (the return pipe feeds straight into the tank opening, so it needs no shading); green algae grows on the inner walls of transparent sections exposed to light (Fig. 23) — besides shading, clean regularly;
- **Cleaning**: after each harvest, clean the slippery film inside the pipes, change the solution, disinfect the reservoir, and rinse the sponge in the suction filter head;
- **Monitoring**: the timed camera takes photos on a set schedule (see the project's `cam/` directory and the email inspection service), so growth and faults can be checked remotely.

![Green algae in pipes: algae grows on the inner wall of transparent pipe sections](images/23-green-algae.jpg)

*Fig. 23: Negative example. Green algae/biofilm on the inner wall of a light-exposed transparent pipe — hence supply pipes and reservoir must be wrapped in black plastic bags and cleaned regularly.*

![Vigorous growth: canopy fully spread before rows close](images/24-vigorous-growth.jpg)

*Fig. 24: Vigorous growth about 3 weeks after transplanting; canopy fully spread under strong natural light.*

---

## 7. Growth Results

![Before harvest: some plants wilted after the nutrient solution ran out](images/25-before-harvest.jpg)

*Fig. 25: The nutrient solution ran out during a trip, wilting some plants — a larger reservoir is recommended.*

**Harvest**: leafy greens can be harvested whole or by picking outer leaves while leaving the heart to regrow; melons/cucumbers need trellising and pollination management.