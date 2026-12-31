# Parcelwing

A sparrow, a satchel and a ferry to catch. Fly twelve postal routes across an Egyptian harbor from sunrise to the last light on the pier.

[Play in a browser](https://omar-motion.itch.io/parcelwing) · [See how the flight model works](docs/flight.md) · [Get the HTML5 build](dist/Parcelwing.zip)

[Download the gameplay clip](https://raw.githubusercontent.com/OmarElsiry/parcelwing/main/docs/Parcelwing-gameplay.mp4)

![A wind-assisted delivery above a canal](docs/canal.png)

### First flight

Tap or press Space when the trail reaches a gold hoop or the red mailbox. Hold to slow the moving trail, drag vertically to fine-tune it, then release. An illuminated check means the flight has a safe landing. An arrow column lifts you, a storm sends you back, and a hoop lets you aim again. Collect three postage stamps without missing a landing for a gold seal. Each delivered letter opens a note.

All routes are available from the start. A device with local storage remembers the best result on each route. The game still plays if storage is blocked. A landscape view works best on phones.

| Control | Action |
| --- | --- |
| Click, tap, Space or Enter | Choose, hold to slow aim, release to launch |
| Up and Down | Nudge and hold the aim steady |
| S | Switch between normal and gentle speed |
| H, L | Open help or the route book |
| Arrow keys and Enter | Pick a flight in the book |
| P or Escape | Pause or return |
| R, M | Restart a route or toggle sound |

### Build and run locally

Use Python 3.10 or newer. The release build uses the Python standard library and the assets included here. It needs no download, server-side processing or API key.

```sh
python3 src/build.py
python3 -m http.server --bind 127.0.0.1 --directory dist 8020
```

Open [the local game](http://127.0.0.1:8020/) in a WebGL-capable browser. The game reads its packed assets over HTTP. Opening the HTML file from disk directly may block that request.

The build script joins five MiniScript files in order. [main.ms](src/main.ms) configures Soda and drawing helpers. [routes.ms](src/routes.ms) contains all twelve routes. [flight.ms](src/flight.ms) plans and executes each arc. [paint.ms](src/paint.ms) draws the world, the menus and the HUD. [loop.ms](src/loop.ms) handles transitions and controls. The [browser bridge](src/bridge.js) provides buffered input and local scores. [sound.js](src/sound.js) synthesizes the three original arrangements and sound effects on the device. No microphone, analytics or external game service is involved.

### Drawing the artwork again

The checked-in PNG files are ready to use. Rebuilding the illustrated assets needs Python with Pycairo, PyGObject, the librsvg bindings, Pillow and fontTools.

```sh
python3 src/actors.py
python3 src/harbor.py
python3 src/lettering.py
python3 src/cover.py --out docs/cover.png
python3 src/build.py
```

### Credits and licenses

Created by **Omar Motion** for the Sparrow theme of [Ultimate AI-Powered Game Jam #10](https://itch.io/jam/ultimate-ai-powered-game-jam-10). OpenAI Codex was used extensively for game design, MiniScript and JavaScript, vector drawing programs, procedural music and sounds, text, and testing. The game uses [MiniScript](https://miniscript.org/), [Soda](https://github.com/JoeStrout/soda), [raylib-miniscript](https://github.com/JoeStrout/raylib-miniscript) and raylib.

Original code is under [MIT](LICENSE). Original illustrations, game screenshots and sound are under [CC BY 4.0](LICENSE-CC-BY-4.0). Please credit **Omar Motion — Parcelwing**, link to [this repository](https://github.com/OmarElsiry/parcelwing) and [the license](https://creativecommons.org/licenses/by/4.0/), and note changes. Fonts and runtime components keep their [own licenses](THIRD_PARTY_NOTICES.md). The playable archive contains a mix of those components.

### Gameplay recording

The video shows edited gameplay from five routes captured locally with Playwright. The original game audio was rendered again with the same Web Audio engine and synchronized to the cuts. OpenAI Codex assisted with capture, editing and review. The clip is available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) with attribution to Omar Motion.
