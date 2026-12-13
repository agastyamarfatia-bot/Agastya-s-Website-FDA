# Food Safety Watch

One page that collects food recalls, allergy alerts and consumer-protection news from
**government and United Nations sources only**.

## Use it

### In the browser (no installation)
1. Get the latest data:
   ```
   python3 fetch_feeds.py
   ```
2. Open `index.html` in a browser. No web server is needed.

Run step 1 again whenever you want fresh data. Opening `index.html` directly works, but serving it is closer to a real website:
```
python3 -m http.server 8000
```
then visit http://localhost:8000.

To keep data fresh automatically, run the updater in the background:
```
npm run auto        # or: python3 auto_update.py          # every 60 minutes
python3 auto_update.py --once   # single update cycle
```

### Desktop app (Windows)
Download the installer from the **Download app** page or from GitHub Releases:
https://github.com/agastyamarfatia-bot/Agastya-s-Website-FDA/releases/latest

The desktop app:
- Runs the full site in a native window (no browser needed)
- Runs `auto_update.py` in the background (~hourly) so recall/alert data stays fresh
- Checks GitHub for new app versions and notifies you when an update is ready
- Includes the 4D globe, webcam hologram, spatial audio, haptics, and motion sensors
- No sign-up, no tracking, no payments, no transactions

To refresh every morning at 7am (browser usage), add this with `crontab -e`:
```
0 7 * * * cd "/Users/aaravmarfatia/Documents/Agastya's Website FDA" && /opt/homebrew/bin/python3 fetch_feeds.py
```

## Files

| File | What it does |
|---|---|
| `fetch_feeds.py` | Downloads the official feeds and writes `data/feed.js`. Also holds the list of sources and the domain allowlist. |
| `data/feed.js` | The collected data. Created by the script, so don't edit it by hand. |
| `build_countries.py` | Checks a national food safety / health / consumer authority for each of the 194 WHO member states and writes `data/countries.js`. Every country also gets its WHO country page. Links that don't respond or show an error or maintenance page are dropped. Run it occasionally (it takes a couple of minutes). |
| `data/countries.js` | The country list. Created by `build_countries.py`. |
| `index.html`, `styles.css`, `app.js` | The website: live feed, search and filters, trusted-source directory, About page. |
| `explore.js` | The 3D globe (every country is a pin), the 60-day timeline with play button, and 3D card tilt. |
| `countries-ui.js` | Country search, "surprise me", the slide-in country panel and the "Every country" directory. |
| `cursor.js` | Mouse effects: cursor follower, spotlight, magnetic buttons, parallax. |
| `device-check.html`, `.css`, `.js` | Device check page: tests 3D sound, vibration, webcam face tracking, tilt and graphics on the visitor's own device, then copies a summary to send. Uses the 4D globe's real modules. |
| `fourd/` | The 4D globe: `main.js` (orchestrator), `globe.js`, `lattice.js`, `crises.js`, `hud.js`, `tour.js`, `sensors.js`, `audio.js`, `haptics.js`, `gpu.js` (device tiers), `launch.js`, `util.js`. |
| `scripts/` | `serve.mjs` (local server), `vendor-libs.mjs` (copies libraries into `vendor/lib`), `build-world.mjs` (country borders). |

## Sources

**Pulled in automatically:** FDA (recalls, allergy alerts, press releases, openFDA enforcement
reports), CDC food safety, CPSC recalls, UK Food Standards Agency alerts, CFIA and Health Canada
recalls, EFSA news, WHO news and FAO news (WHO and FAO are filtered to food-related stories).

**Direct links only:** FSSAI, BIS, NHS, India's Department of Consumer Affairs, PIB, USDA FSIS,
FoodSafety.gov, FTC, Food Standards Scotland, EU RASFF, FSANZ, NZ MPI, Singapore Food Agency,
Codex Alimentarius and UNCTAD. These sites either have no public feed or block automated reading.

## The trust rule

`TRUSTED_SUFFIXES` in `fetch_feeds.py` lists the allowed domains (`.gov`, `.gov.uk`, `.nhs.uk`,
`.gov.in`, `canada.ca`, `europa.eu`, `who.int`, `fao.org`, `un.org` and others). Any item whose link
is outside that list is dropped. The script also refuses to run if a configured source isn't on it.

To add a source, add an entry to `LIVE_SOURCES` (for a feed) or `DIRECTORY` (for a link) and run the
script again.

## 4D globe

Click **4D globe** in the top menu, or open `http://localhost:8000/?4d`. It needs the local server and a browser with WebGL 2.

**Setup (once):**
```
npm install                     # three, gsap, topojson-client, world-atlas, @mediapipe/tasks-vision
node scripts/build-world.mjs    # data/world-50m.json: country borders tagged with ISO3 codes
python3 fetch_crises.py         # data/crises.json: food-safety issues per country
npm run serve                   # local server on http://localhost:8000
```
Use `npm run serve` rather than `python3 -m http.server`: Python's server only queues 5 connections and drops some of the ~60 files the 4D globe loads at once. There's no build step: `npm run vendor` copies just the library files the 4D globe uses from `node_modules` into `vendor/lib/` (committed), and the import maps in `index.html` and `device-check.html` point there. So any static host, GitHub Pages included, works without `node_modules`.

**What's in it:**

| Feature | How it works |
|---|---|
| Earth | Country borders (Natural Earth via world-atlas) drawn into a land texture and a country-ID texture. Sunlight comes from the real sub-solar point for the selected UTC time. Also: Rayleigh-tinted atmosphere, procedural clouds, ocean glint. |
| Hover / click | Hovering raises the country with a glowing edge. Clicking flies the camera into low orbit and sends a shockwave across the globe and the spacetime grid. A panel lists the country's food-safety issues (recalls, contamination, foodborne and waterborne outbreaks) and its official food-safety sources. Arcs connect it to countries sharing the same outbreak. |
| 4D lattice | A tesseract rotated in the XW/YW/ZW planes and projected from 4D to 3D, plus a spacetime grid bent by the globe's "mass", the cursor and shockwaves. A post-processing pass adds gravitational lensing, chromatic aberration, bloom and depth of field. |
| W-axis slider (right; also Shift+scroll, `[` / `]`) | Changes the 4D projection and switches data layers: borders & food-safety sources → recall & alert density → foodborne outbreak density. |
| Time scrubber (bottom; Space, `L` for live) | Past issues → live present → trend projection. Scrubbing spins the Earth, moves the sunlight, rotates the tesseract through W and updates the beacons. |
| Hologram (webcam) | Optional. Uses MediaPipe face detection in the browser to shift the camera view as your head moves, so the screen behaves like a window. Video never leaves the device, and the camera turns off when you switch it off or exit. |
| Motion | On phones and tablets: tilting shifts the view, and shaking sends a shockwave. On iOS, the browser asks for permission first. |
| Haptics | Vibration patterns on supported phones: a tick on hover, a heartbeat on selecting a country, a rumble with the shockwave. iOS Safari doesn't support vibration. |
| 4D audio | Off until you turn it on. Generated drones and pings use HRTF 3D sound, so they move around your head as the globe turns. |
| Performance | The resolution adjusts automatically to aim for 60 fps (or choose High/Low). Exiting releases everything: WebGL, webcam, audio and event listeners. |

**Data: food-safety issues only, from official sources.** Natural disasters, conflicts, hunger/food security and non-food diseases are left out.
- **U.S. FDA (openFDA food enforcement reports):** food recalls, including recalls by firms in 30+ other countries. U.S. recalls are placed by state. Recalls for lead, other chemicals or adulteration count as contamination.
- **WHO Disease Outbreak News:** outbreaks of foodborne and waterborne diseases (cholera, typhoid, hepatitis A/E, botulism, Salmonella, Listeria, E. coli…), plus contamination events such as methanol or melamine.
- **ReliefWeb (UN OCHA):** foodborne and waterborne epidemics.
- **The site's national feeds:** FDA, CDC, UK Food Standards Agency and CFIA recalls and alerts. WHO/FAO news is used only when it names a food-safety hazard.

The browser refreshes openFDA and WHO live, and uses `data/crises.json` if they can't be reached. Nothing is invented: a country with no records says so.

The "future" part of the timeline is a straight-line trend of each country's yearly food-safety record counts. It is labelled as such and is not a forecast. ReliefWeb's history is kept in `data/cache/` (git-ignored). Its JSON API needs an approved app name (https://apidoc.reliefweb.int/#appname), so missing countries are fetched from its public RSS one at a time, with pauses.

### Experience & performance details

- **Guided tour** (`T`, or the Tour button): a GSAP timeline linked to scrolling, swiping and the arrow keys. It has momentum and snaps to chapters: overview → the countries with the most active issues → the two W-axis layers → five years back.
- **Cursor physics:** pointer speed deepens the spacetime well, strengthens the lens, makes the stars drift (depth parallax) and spins the tesseract faster. The effects decay like momentum.
- **Staged loading:** a progress bar tracks the border download, texture drawing and shader compiling. The globe appears first, then the food-safety data streams in. The sound system is prepared on the click that opens 4D but stays silent until you turn audio on.
- **Device tiers** (`fourd/gpu.js`): software renderers and weak GPUs get fewer polygons and stars, no depth of field and a lower resolution. Resolution is never higher than 2×.
- **Frame budget:** add `?debug` to the URL, or press the backtick key, to show fps, frame time, draw calls and the tier. The scene uses about 25–50 draw calls. The loop stops while the tab is hidden, and the 2D page's animations pause while 4D is open.
- **Accessibility:** "Find a country" (`/`) gives keyboard and screen-reader access to every country. Selections are announced, and first-visit hints explain the controls. Reduced-motion users get no camera flights, shockwave flashes, lens wobble or cursor effects. Devices without WebGL 2 get an explanation and keep the 2D site.
- **Not applicable:** there are no imported 3D models or image textures, so PBR/HDRI, Draco/Meshopt `.glb` and KTX2 compression don't apply. Every surface is a custom shader drawn from generated data.
