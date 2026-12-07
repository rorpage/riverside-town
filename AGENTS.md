# AGENTS.md

Rules and lessons for AI coding agents. Read this before making changes. README.md covers setup and settings for people.

## Project summary

Riverside Town is a Roku screensaver in BrightScript with SceneGraph: a town beside a river with mountains behind it, five parallax scenery layers, up to eight cars in two lanes, and a panel with the time and the weather from Open-Meteo. The town comes from `town.json`. The scene has day, dusk, and night palettes from the real sunrise and sunset, and four seasons from the date.

## Writing rules

These apply to code, comments, commit messages, README.md, and this file.

- Plain ASCII only. No em dashes and no Unicode ellipsis. Write non-ASCII letters for images as escapes in the generator (`"Luke\u2019s"`). Exception: font license files in `tools/fonts` are copied as they are; do not edit them.
- Plain, literal language. No idioms, figures of speech, or clever phrasing.
- Keep README.md accurate when behavior, settings, or file layout change.

## Roku code

- `components/MainScene.brs` has `init()`, `loadTownConfig()`, and helpers. The rest is in `components/scene/`, one file for each part: `scenery.brs` (layers, time of day, season, `applyScene()`), `christmas.brs`, `weather.brs`, `airplane.brs`, `panel.brs`, `cars.brs`, `sidewalk.brs` (animals, bikes, street lamps), `external.brs`, `messages.brs`, `banner.brs`, and `marquee.brs`. All run in the MainScene scope through `<script>` tags in `MainScene.xml`, so they share `m`. A new file needs a `<script>` tag. Function names must be unique across all files.
- Do not define `Main()` in `source/main.brs`; screensavers use only `RunScreenSaver()`, or Roku does not list the app as a screensaver. Keep `screensaver_title` and `screensaver_private=0` in the manifest.
- Never use a negative scale. Rotating children (car wheels) draw wrong inside it. A left-facing car uses `car_<name>_left.png`, wheels at `w - x`, and reversed spin.
- Network requests run in Task nodes (`WeatherTask.brs`, `ExternalConfigTask.brs`) with `roUrlTransfer` and `common:/certs/ca-bundle.crt`.
- Animations created in code are appended to the scene root, and interpolators find nodes by id (`sedan_car.translation`). Keep node ids unique.
- A `for each` loop variable must be untyped; do not reuse a parameter declared with `as`. The Roku compiler rejects it and `bsc` does not catch it.
- Labels cut off text that is too wide. Check the longest value fits (for example, "10:42 PM" and "23:59").
- Roku does not give apps a ZIP code. The generator looks up the location from `town.json` and writes the coordinates as strings to `components/town_config.json`, because ParseJson reads decimals as single-precision floats.
- `loadTownConfig()` reads `pkg:/components/town_config.json` and has a default for every value. A setting added to `runtime_config()` in `tools/generate_images.py` needs a default there. ParseJson keeps the case of keys, so compare keys with `LCase()`.
- Network settings file (`external_config_url` in `town.json`, `externalConfigUrl` in `town_config.json`): `ExternalConfigTask.brs` downloads it and `external.brs` applies it. `applyExternal()` always starts from a copy of `m.baseConfig` (the zip settings), so a removed field goes back to its zip value; never apply it on top of `m.config`. `externalSettings()` lists and checks the only settings it can change; settings that change images stay out. Read its keys in lower case with brackets (`data["extras"]`). The task keeps the last good file in the registry (`external_config` section) for up to `m.externalKeepDays`; a 404 or 410 deletes it. A new setting needs an entry in `externalSettings()`, a scene update in `applyExternal()`, and a line in "Network settings file" in README.md. `check_external_url()` in `config.py` allows `http` only on the home network. `tools/riverside/external.schema.json` refers to parts of `town.schema.json` (`units`, `cars`, `special_cars`, `birthdays`, `messages`). `tools/check_external_config.py` must work with only `jsonschema` installed, so do not import image packages into `riverside.messages`. `companion/` has the owner's nginx setup.
- `birthdays` and `messages`: `currentMessages()` in `messages.brs` returns today's texts for `"banner"` or `"marquee"`. Length limits (30 for a name, 60 for a text) are in the schema and in `checkedBirthday()` and `checkedMessage()` in `external.brs`. Date checks such as `02-30` are in `tools/riverside/messages.py`.

## Configuration (town.json)

- The sample `town.json` is generic: no real businesses, people, or references, and `special_cars` stays empty. Exception: `birthdays` uses Back to the Future characters on movie dates, as the owner asked. Its one message has no dates, so the banner flies every day. Keep it the same as the one in rorpage/riverside-town-sample, except that this one uses lat and lon instead of a ZIP code.
- `tools/riverside/town.schema.json` describes every field; `tools/riverside/config.py` checks against it, fills defaults, and raises `ConfigError` naming the field. A new field or option needs the schema, the defaults in `config.py`, and the town.json reference in README.md.
- Shop presets are `PRESETS` in `config.py`; `town.json` options replace preset options. Window drawings are `WINDOWS` in `buildings.py`; a new one also goes in the schema `window` list and README.md. Window and sign icons (including `pizza_slice()`) are one color with details cut out in the color behind; not full color.
- Building types are `TYPES` in `buildings.py`: a width function and a draw function `(spec, x, p, season)`, with `x` the left edge in its section. Some types are drawn at their original position and moved with `shift()` from `ORIGIN`. A new type needs `TYPES`, `DEFAULTS` in `config.py`, and the schema.
- `layout.py` places buildings in 1920 pixel sections with 16 pixel margins; no building crosses a section edge. At most 5 sections (about 4 MB of texture memory each). Spaces are at least `WIDE_GAP` (28), or `GAP` (12) when 28 would add a section. Leftover room, up to `MAX_SPREAD` per space, is shared between spaces.
- `tools/build_town.py` (run by the Docker image) copies `manifest`, `source`, and `components` to a temporary folder, generates the town, and writes `out/riverside-town.zip`, `out/roku` (same files, not zipped), and `out/previews`. The template's "Build my town" workflow uploads `out/roku`, because GitHub zips downloads itself, and deletes older downloads. A new top-level Roku folder goes in `PACKAGE` there, `build.sh`, the `COPY` lines in `Dockerfile`, `.dockerignore`, and the zip command in README.md.
- The image `ghcr.io/rorpage/riverside-town-roku-generator` is published by `.github/workflows/riverside-town-roku-generator.yml` on a tag such as `v1.2.0`. `action.yml` runs `:1`.

## Artwork

- All images in `images/` come from `tools/generate_images.py`. Never edit the PNG files. Run `python3 tools/generate_images.py --docs docs` from the repository root; it also writes the committed README previews in `docs/`. Run it after any art change.
- Palettes for day, dusk, and night are `P` in `art.py`.
- No people anywhere, as the owner asked. Bikes are always empty and parked.
- Do not use the E-gineering design system colors or fonts unless the owner asks: #304C5F, #4F7D9B, #F5653D, #E9EFF6.
- Tiles and seams: every scrolling tile is 1920 wide and its two edges must match (same y and, for curves, the same slope at x=0 and x=1920), so tiles join in any order. Each tile costs about 4 MB of texture memory.
  - Town: one tile per section (`town_a` to `town_e`). `buildTown()` in `scenery.brs` adds each section, then section A again; the strip slides sections x 1920 (`town` in `m.layerWidths`). Anything placed in section A (parked car, animals, bikes, lamps, marquee, blink posters) needs a second copy for the repeat at the end of the strip.
  - Far and near mountains: tiles A and B (`far`, `far_b`, `near`, `near_b`), strip A, B, A, sliding 3840. Edge heights are 470 for far and 560 for near.
  - Hills: tiles `hills`, `hills_b`, `hills_c`, strip A, B, C, A, sliding 5760. Every hill outline starts and ends like `FAR_HILL` and `NEAR_HILL`. Only tile A has the river, the kayaks, and the radio station. `hills_b` has tile A's outlines with `TREES_B` and `ROUND_TREES_B`; `hills_c` has `FAR_HILL_C`, `NEAR_HILL_C`, `PINES_C`, and `ROUND_TREES_C`.
  - The street (`street()` in `scenery.py`) is shared by all town tiles. Repeating patterns on it must use a spacing that divides 1920 (the dashes repeat every 96).
  - The previews show far and near tile A or B and hills tile A, B, or C by section number.
- `CROPS` in the generator must match the `translation` and `height` of each strip in `MainScene.xml`. The town starts at y=550 (the church cross and clock tower must fit). The hills start at y=420 with height 490, and the radio tower top must stay below y=420.
- Layers must overlap: each layer reaches below the top edge of the layer in front of it at every x. The top of the river starts below the top edge of the hills.
- The sky is an 8 pixel wide gradient stretched to 1920.
- Table Mountain (`extras.table_mountain`, far tile A only) follows the owner's silhouette reference of Cape Town: Devil's Peak, the flat top, a dip, and Lion's Head. All `TABLE_TOP` points share one y, and `far()` draws a flat snow band there in winter. `snow_caps()` skips peaks that rise less than `min_rise` (30) above a neighbor.
- Clouds: one image per level in `CLOUD_LEVELS` (`few`, `scattered`, `broken`, `overcast`), `clouds_<level>_<period>.png`. `cloudLevel()` in `weather.brs` picks it from `cloud_cover`, with the weather code setting the lowest level. Overcast uses `sky_overcast_<period>.png` (`skyGray`, `horizonGray`), has no separate clouds, and hides the stars, sun, and moon; `preview()` copies this with `clouds`. Clouds crossing a tile edge are drawn with `wrap()`. "few" is used before the first weather result.
- Sign text is drawn as shapes by `text()` in `art.py` from fonts in `tools/fonts`; never SVG `<text>`. A new font needs its `.ttf` and license in `tools/fonts`, an entry in `FONTS`, and the README font list, and must have a license such as the SIL OFL. `check_text()` reports letters a font cannot draw; `config.py` uses it.
- `CARS` in `previews.py` must match `allCars` in `MainScene.brs` (`w`, `h`, `wheels`, `r`, `bottom`); update both when a car changes in `sprites.py`. Car images have no wheels; wheels are separate so they spin. The preview panel copies the `info` group in `MainScene.xml`.
- The parked car at the gas station is not in the town image. `gas_parking()` (with `GAS_PARKING`) writes `parkedCarX`; `parkCar()` in `cars.brs` adds it.
- Shadows: `shadow()` in `art.py`, black at low opacity, falling down and to the right (sun top-left), lighter at dusk and night (`shadow_opacity()`). See `awning_shadow()` and `sidewalk_shadows()` (drawn after the street, for walls in `SOLID`).
- Wall colors in `town.json` are day colors; `wall()` darkens them like `houseA`. Default colors come from `HOUSE_PALETTE`, `SHOP_PALETTE`, and `SCHOOL_PALETTE` in `config.py`. The columned hall and gas station canopy use palette colors.
- All car windows use `CAR_GLASS` (black). The Jeep's windows are inside its frame; the buggy's are under its arch with a green post between. KITT and the Mustang have no body outline.
- Pine trees: `pine()` in `art.py`, triangles 52 tall and 32 wide, with notches from `PINE_SHAPES` picked by position (`pine_shape()`), so a tree keeps its shape in every image.
- The gazebo has no shaded background inside, and is drawn at `GAZEBO_SCALE` (0.8), with its layout width scaled the same.

## Seasons

- `currentSeason()` in `scenery.brs`: spring from March 20, summer June 21, fall September 22, winter December 21. Swapped in the southern hemisphere. Always summer with `seasons` off. `m.seasonOverride` forces one.
- The end of fall, December 1 to 20 (June 1 to 20 in the south), uses a fifth set of ground images, `latefall`, as the owner asked: fall colors, bare round trees (`round_tree()`), no sidewalk leaves (`street()`), no pumpkins, and no fall decorations on the gazebo. `latefall` is in `SEASONS` and `SEASON_COLORS` in `art.py`, but `currentSeason()` still returns `"fall"`; `groundSeason()` in `scenery.brs` returns `"latefall"` for the images. `m.seasonOverride = "latefall"` shows it.
- While snow falls, the ground uses winter images in any season (`groundSeason()`).
- `SEASON_COLORS` in `art.py` holds day colors only; `season_palette()` darkens them. Keys not in `P` must be in `SEASON_BASE_KEY`.
- `SEASONAL` in `generate_images.py` and `m.seasonalLayers` in `MainScene.brs` must list the same layers and seasons. Town sections and hills have every entry in `SEASONS`; `init()` adds the town sections from the section count.
- Every scenery layer function takes `(p, season)`. Seasonal helpers (`snow_flat()`, `snow_ridge()`, `pumpkins()`, `flower_box()`) return "" in other seasons.
- There is one river, on hills tile A, as the owner asked. The kayaks (`extras.kayaks`, `kayaks()`, `KAYAKS`) are featured because the owner's family likes kayaking. They sit on the grass, smaller farther up the river, only in spring and summer. If the river changes, check they are still on grass.
- Falling effects: nothing falls in spring, as the owner asked. Leaves fall only in October and November (April and May in the south), from `leafMonths()`, and `onLeafTimer()` fades them out and in at random times (`m.leafOnMin` and the other leaf settings) while the animation keeps running. Leaves and fireflies are hidden during rain or snow.
- Christmas (`extras.christmas`, on by default) is all of December in both hemispheres, as the owner asked, and only on the town layer and the street lamps: roof lights, a wreath on each lamp, and garland on the gazebo, town sign, and columned hall. No decorations on the radio station or the scenery behind the town, as the owner asked. Drawings check `is_christmas(p)` (`christmas_palette()` adds the key). Helpers: `christmas_lights()`, `garland()`, `wreath()`, `bow()`, `swags()`, `scallops()`. Lights glow when `is_dark(p)`. Lights never hang over a sign (on shops they hang from the top of the roof edge). No pumpkins in December; the gazebo's Christmas decorations replace its seasonal ones.
  - Files: `town_<letter>_christmas_<season>_<period>.png` for each season in `christmas_seasons()` (the seasons December falls in, plus winter for snow; `latefall` replaces `fall` in the north) and `street_lamp_christmas[_winter]_<period>.png`. The list is `christmasSeasons` in `town_config.json`. `christmasTime()` and `townUri()` use a Christmas image only when the ground season is in that list. `m.christmasOverride` forces them on or off.
  - Light styles: `LIGHT_STYLES` (`rainbow`, `white`, `red_white`), assigned by `light_styles()` from `extras.christmas_lights` to buildings in `LIT`.
  - Blinking: only about one building in four blinks, as the owner asked (`blinking()`, `BLINK_SHARE`); the others have every bulb lit. `bulb_group()` puts each bulb in group 0 (always on), 1, or 2. The Christmas town images draw groups 1 and 2 off. `write_blink()` writes the changed pixels for each group as `blink_<n>_<group>_<season>_<period>.png` (dusk and night) with rectangles in `christmasBlink`. `buildBlink()` adds two posters per building after the town posters; `onBlinkTick()` toggles about one in four every 0.45 seconds; `updateBlink()` shows them only in December at dusk and night. Previews draw every group lit.
- In winter the sidewalk is a plain snow-colored rectangle.

## Scene behavior

- `m.cameraSpeed` equals `town` in `m.layerSpeeds`. A car's screen speed is its `ground` speed minus the camera speed moving right, plus it moving left.
- `drive_on` (`driveOn`): `"right"` (default) means the near lane moves right and the far lane left; `"left"` reverses it. `spawnCar()` and `preview()` follow it.
- `m.carDefs` holds only the cars that are on; the schema requires at least 2.
- Car ground speeds, fastest to slowest, keep this order unless the owner asks: sports car (by a clear amount), Lightning McQueen, KITT, Mustang, DeLorean, Aston Martin, sedan, Herbie, VW buggy, Ecto-1, van and Jeep, old truck.
- One car per lane at a time. After a car leaves, the lane stays empty for 1 to 10 seconds (`m.laneGapMin`, `m.laneGapMax`, milliseconds, measured with `m.clock`).
- Special cars (`special_cars`; `SPECIAL_CARS` in `config.py`; `specialCars`): `aston` (DB5, Goldfinger), `herbie`, `kitt`, `ecto1`, `delorean` (first Back to the Future), `mcqueen`, `mustang` (1969 Mach 1, John Wick). None on by default; not in the README previews. Drawn in `movie_cars.py` at 6 times size, scaled by `SPECS`; `placed()` gives the `allCars` and `CARS` values (`special: true`). Each has `wheel_<name>.png` (`WHEELS`, `wheelUri()`). They wait longer between trips (`m.specialFirstMin` and others) and never park at the gas station. Herbie, the Ecto-1, and McQueen have left images drawn again so 53, the logo, and 95 do not read backward; the others are mirrored in SVG. Car names must not contain an underscore (`carNameFromId()`).
- Animals: `placeAnimals()` in `sidewalk.brs` puts them at random x positions at start. Images are saved at the size shown (`save_pet()`, `PET_SCALE` 0.55, `<name>_small.png` at `SMALL_PET` 0.65); `pet_size()` reads the size. Keep animals smaller than bikes (a cat is about half a bike's height). An optional `<name>_night.png` (the gray cat has one) is swapped in at night by `updateAnimals()`. A new dog breed needs `DOGS` in `sprites.py`, `PETS` in `config.py`, and the schema.
- Bikes: `bicycle()` and `bike_frame()` draw an empty bike in a 60x46 box, at `BIKE_SCALE` (1.25) on the sidewalk and `RADIO_BIKE_SCALE` (0.7) on the hills. As the owner asked, bikes are only in each `bike_rack` and beside the radio station; nowhere else. They are separate images: `bike_rack_<n>.png` (`write_bikes()`, `rack_bikes()`, `BIKE_BOX`, `rack_spots()`, positions in `bikes`) and `radio_bikes_<period>.png` (`RADIO_BIKES`, `radio_bikes()`, `radio_bikes_box()`, `radioBikes`, on `near_hill_y()`). Empty racks are drawn by `sidewalk_racks()` after the street, with no snow. `buildBikes()` adds rack bikes before the animals; `buildRadioBikes()` adds both copies of hills tile A.
- As the owner asked, animals and bikes hide during rain, snow, and thunderstorms (`m.precipKind` not empty), and bikes also hide when `m.ground` is `"winter"`. Animals are out in every season. `updateOutside()` does this (`m.outsidePosters`, `m.bikePosters`, `bikesOut()`). The previews leave bikes out in winter.
- Radio station (`radio_station`): `radio_scene()` on hills tile A at `RADIO_SCALE` and `RADIO_X`, ground line at the lowest hill point under its base (`near_hill_y()`). The round tree at x=420 moves to x=130 when it is there. `tower_svg()` stands `TOWER_DX` right of center; both legs (`TOWER_BASE_W` x `RADIO_SCALE` apart) reach the ground behind the building, and the near hill covers their bottoms. The red light is `tower_light.png` at `radioLight` (`radio_light()`), added by `buildTowerLight()` with a dusk and night blink animation.
- Street lights (`extras.street_lights`): `street_lamp[_winter]_<period>.png` (`street_lamp()`, `LAMP_BOX`, `write_lamps()`), x positions in `lamps`. `buildLamps()` adds them after the parked car and animals; `updateLamps()` sets the image. They start at `LAMP_X`, 480 apart. `lamp_spots()` moves a lamp up to `LAMP_MOVE` off a house number plaque (`house_plaque()`; update it if the house changes). `gazebo_lights()` draws the gazebo bulbs. `is_dark()` tells drawings when lights are on.
- Two-story houses get a second row of windows; house height comes from its number.
- Airplane: flies at far mountain distance, 56x22, screen speed `m.planeSpeed` minus or plus `m.layerSpeeds.far`. `m.planeSpeed` is about 4 times the sedan speed times 5/55; recompute if layer or sedan speeds change. `y` between 236 and 286. Drawn between the far and near mountains. No flights in rain, snow, fog, or thunderstorms, or with `airplane` off. `plane_left_<period>.png` is drawn again, not flipped: the left wingtip light is red and the right is green, so flying right shows green and flying left shows red.
- Banner plane (`banner.brs`): the same Cessna at `BANNER_PLANE_SCALE` (3), `plane_big[_left]_<period>.png` (168x66) and `plane_strobe_big[_night].png`. It flies at near mountain distance (`bannerPlane` group between the near mountains and the hills, speed `m.bannerSpeed` minus or plus `m.layerSpeeds.near`), `y` between 262 and 300. The banner is two `Rectangle` nodes and a `Label`, centered level with the tail, sized by `layoutBanner()` with `measureText()`. The rope is `banner_rope()` (84x64); if the plane or rope changes, update `layoutBanner()` and `updateBannerImage()`. Colors: `BANNER`, `banner_colors()`, `bannerColors`. It flies even with `extras.airplane` off, with the same weather rules.
- Theater marquee: `theater_draw()`; `marquee_area()` gives the text area, written with the theater's `text` to `marquees`. `buildMarquee()` adds a label after the parked car and before the animals and lamps. Capital letters. `setMarqueeText()` and `marquee_lines()` must use the same sizes and line split. The board stays above y=780 so lamp lanterns do not cover it.
- Banner and marquee font: `ROKU_FONT` (Oswald 700). `write_font()` writes a static copy with its license to `components/fonts/Oswald-Bold.ttf`, because the Roku cannot choose a weight in a variable font. `ROKU_LINE` (1.5) is the line spacing. `config.py` checks the font can draw theater texts, birthdays, and messages.
- The clock panel stays top-right and the sun and moon top-left, as the owner asked. The panel moves between `m.infoSpots` with `infoMoveAnim` (fade out, move, fade in) to prevent burn-in; never set `m.info.translation` directly. Keep every spot fully on screen for the 580x150 panel and away from the sun and moon positions in `applyScene()`. `preview()` copies the spots.

## Packaging

- `./build.sh --zip-only` builds the sample town zip (without the flag it also uploads to `ROKU_DEV_TARGET`). Keep it similar to `build.sh` in rorpage/pages-watch-mcu-screensaver. The manifest must be at the top level of the zip.
- Do not commit zip files, `out/`, `build/`, or `.vscode/` (it can hold the Roku developer password).

## License

- The Unlicense (public domain); fonts in `tools/fonts` keep the SIL OFL. Only add fonts, code, or art that can be shared under these terms. Real business names in a town are for personal use (README "Business names").

## Releases

README.md "Adding features and releasing" has the full steps.

- Work on a `feature/<short-name>` branch (not `claude/`) and merge to `main` with a pull request. Other towns get changes only when a version tag is pushed.
- Test a change before release with `python3 tools/build_town.py --config <town.json> --out out`; the Action runs the published image, not branch code.
- The owner pushes tags; this sandbox refuses tag pushes. Name the needed tag in the pull request: patch (`v1.0.1`) for a fix that changes nothing for users, minor (`v1.1.0`) for a feature existing `town.json` files do not need, major (`v2.0.0`) for a change that breaks existing `town.json` files. Avoid major versions: add a field with a default instead of renaming or removing one. A major version also changes `:1` in `action.yml`.
- When a feature adds `town.json` settings, update the sample `town.json` here and in rorpage/riverside-town-sample (with a ZIP code there).
- The owner's family town is rorpage/riverside-town-page-family. Its details stay only in that private repository. A `town.json` change in a town repository that uses a new feature fails until the feature is released, so commit it but do not push. After the owner pushes the tag: wait for the publish run to pass and the `v1` tag to move to the same commit, push the waiting commits to `main`, and check that each "Build my town" run passed with both downloads (`riverside-town-roku`, `riverside-town-previews`).

## Testing

The owner tests every change on a Roku. Do not test on a Roku, and do not mention Roku testing in replies or commit messages. If the generator changed, run it and check the previews in `build/` before committing. Also build a town with other settings (for example, one section, `table_mountain` on, and the gas station in section A) with `tools/build_town.py`.
