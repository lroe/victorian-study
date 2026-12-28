"""Build all pixel-art layers, character animation sheets, and standalone animated index.html."""

import base64
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image
from palette import PixelCanvas, W, H, hex_rgb
from room_bg import (
    draw_walls_and_paneling,
    draw_bookcase,
    draw_pedestal_and_urn,
    draw_curtain,
    draw_mantel_and_fireplace,
)
from room_right import (
    draw_floorboards,
    draw_persian_rug,
    draw_credenza,
    draw_crt_tv,
)
from room_left import draw_chandelier, draw_armchair
from char_rig import build_sprite_sheets

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, 'assets')
SCRATCH_DIR = '/home/jeevankumar/.gemini/antigravity/brain/75e7f950-a3be-4851-a413-710a2cd81d9e/scratch'


def to_b64_png(pil_img):
    buf = io.BytesIO()
    pil_img.save(buf, format='PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode('ascii')


def make_static_fire_preview(canvas: PixelCanvas):
    import math
    from palette import hash2
    cx, base_y = 191, 209
    for y in range(162, 211):
        t = (base_y - y) / 48.0
        for x in range(172, 211):
            dx = (x - cx) / max(3.0, 17.5 * (1.0 - t * 0.72))
            wave = math.sin(y * 0.28 + x * 0.14) * 0.24 + math.sin(y * 0.55 - x * 0.3) * 0.14
            v = 1.0 - (dx * dx) - t * 0.78 + wave * (0.4 + t * 0.6)
            if v <= 0.08:
                continue
            if v > 0.85: col = hex_rgb('#fff4b8')
            elif v > 0.68: col = hex_rgb('#ffd052')
            elif v > 0.50: col = hex_rgb('#ff8e24')
            elif v > 0.32: col = hex_rgb('#e34d14')
            elif v > 0.18: col = hex_rgb('#9e240e')
            else: col = hex_rgb('#571109')
            if y >= 203 and hash2(x, y, 77) > 0.55:
                continue
            canvas.px(x, y, col)


def generate_html(layers_b64, manifest, ref_b64):
    manifest_json = json.dumps(manifest, indent=2)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Victorian Study — Animated Pixel Art Room &amp; Gentleman Character</title>
<style>
  :root {{
    --bg: #0f0b09;
    --panel: #19130f;
    --panel-border: #3a2b20;
    --accent: #e89b3c;
    --accent-dim: #9e6122;
    --text: #ede2d3;
    --muted: #a69381;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: radial-gradient(circle at 50% 0%, #241913 0%, var(--bg) 65%);
    color: var(--text);
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
  }}
  header {{
    width: 100%;
    max-width: 1380px;
    padding: 12px 20px 9px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    border-bottom: 1px solid var(--panel-border);
  }}
  .title {{ display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; }}
  h1 {{ margin: 0; font-size: 16px; letter-spacing: 0.06em; color: var(--accent); text-transform: uppercase; }}
  .badge {{
    font-size: 11px; padding: 2px 7px; border: 1px solid var(--panel-border);
    border-radius: 3px; color: var(--muted); background: #140e0b;
  }}
  .tabs {{ display: flex; gap: 6px; }}
  button {{
    font-family: inherit; font-size: 12px; color: var(--text);
    background: #221914; border: 1px solid var(--panel-border);
    border-radius: 4px; padding: 5px 10px; cursor: pointer;
    transition: border-color .15s, background .15s, color .15s;
  }}
  button:hover {{ border-color: var(--accent-dim); background: #2c2019; }}
  button.active {{ border-color: var(--accent); background: #3b2615; color: #ffd996; }}
  button.primary {{ border-color: var(--accent); background: #4a2a11; color: #ffe2a8; font-weight: bold; }}
  button.primary:hover {{ background: #633816; }}
  input[type="text"] {{
    font-family: inherit; font-size: 12px; background: #120d0a; color: var(--text);
    border: 1px solid var(--panel-border); border-radius: 4px; padding: 5px 8px;
    width: 240px; max-width: 100%;
  }}
  input[type="text"]:focus {{ outline: none; border-color: var(--accent); }}
  main {{
    width: 100%; max-width: 1380px; padding: 12px 20px 26px;
    display: flex; flex-direction: column; gap: 10px; align-items: center;
  }}
  .stage-wrap {{
    width: 100%; display: flex; justify-content: center; align-items: center;
    background: #0a0706; border: 1px solid var(--panel-border); border-radius: 6px;
    padding: 12px; overflow: auto;
    box-shadow: 0 18px 48px rgba(0,0,0,0.72), inset 0 0 60px rgba(0,0,0,0.65);
  }}
  canvas.pixel {{
    image-rendering: -moz-crisp-edges;
    image-rendering: pixelated;
    image-rendering: crisp-edges;
    display: block;
    box-shadow: 0 0 0 1px #2a1e16, 0 12px 32px rgba(0,0,0,0.8);
    background: #000;
  }}
  .controls {{
    width: 100%; display: flex; flex-wrap: wrap; gap: 8px 14px;
    align-items: center; justify-content: space-between;
    background: var(--panel); border: 1px solid var(--panel-border);
    border-radius: 6px; padding: 8px 12px; font-size: 12px;
  }}
  .anim-bar {{
    background: linear-gradient(90deg, #1e1510 0%, #241911 50%, #1e1510 100%);
    border-color: #4f3622;
  }}
  .ctrl-group {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; }}
  .state-pill {{
    font-size: 11px; padding: 2px 8px; border-radius: 10px;
    background: #120d0a; border: 1px solid #4a3524; color: #f0bc72;
    min-width: 118px; text-align: center;
  }}
  label.chk {{ display: inline-flex; align-items: center; gap: 5px; cursor: pointer; user-select: none; }}
  input[type="checkbox"] {{ accent-color: var(--accent); cursor: pointer; }}
  input[type="range"] {{ accent-color: var(--accent); width: 80px; vertical-align: middle; }}
  .view {{ display: none; width: 100%; }}
  .view.active {{ display: flex; flex-direction: column; gap: 10px; align-items: center; }}

  /* Compare view */
  .compare-box {{
    position: relative; width: 960px; max-width: 100%; aspect-ratio: 16 / 9;
    border: 1px solid var(--panel-border); overflow: hidden; user-select: none; background: #000;
  }}
  .compare-box img, .compare-box canvas {{
    position: absolute; inset: 0; width: 100%; height: 100%; object-fit: fill; image-rendering: pixelated;
  }}
  .compare-ref-wrap {{
    position: absolute; inset: 0; overflow: hidden; border-right: 2px solid var(--accent); pointer-events: none;
  }}
  .compare-ref-wrap img {{ width: 960px; max-width: none; }}
  .compare-label {{
    position: absolute; top: 8px; padding: 3px 8px; font-size: 11px;
    background: rgba(12,8,6,0.82); border: 1px solid var(--panel-border); border-radius: 3px;
    pointer-events: none; color: var(--accent);
  }}
  .compare-side {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; width: 100%; }}
  .compare-side .card {{ background: var(--panel); border: 1px solid var(--panel-border); border-radius: 6px; padding: 8px; }}
  .compare-side .card img, .compare-side .card canvas {{ width: 100%; height: auto; display: block; image-rendering: pixelated; }}
  .card-cap {{ font-size: 11px; color: var(--muted); margin-bottom: 6px; text-transform: uppercase; letter-spacing: 0.05em; }}

  /* Assets inspector */
  .asset-grid {{
    width: 100%; display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 14px;
  }}
  .asset-card {{
    background: var(--panel); border: 1px solid var(--panel-border); border-radius: 6px;
    padding: 12px; display: flex; flex-direction: column; gap: 10px;
  }}
  .asset-card.wide {{ grid-column: span 2; }}
  @media (max-width: 720px) {{ .asset-card.wide {{ grid-column: span 1; }} }}
  .checker {{
    background-image:
      linear-gradient(45deg, #25201d 25%, transparent 25%),
      linear-gradient(-45deg, #25201d 25%, transparent 25%),
      linear-gradient(45deg, transparent 75%, #25201d 75%),
      linear-gradient(-45deg, transparent 75%, #25201d 75%);
    background-size: 16px 16px;
    background-position: 0 0, 0 8px, 8px -8px, -8px 0;
    background-color: #1a1614; border: 1px solid #2e241d; border-radius: 4px;
    min-height: 150px; display: flex; align-items: center; justify-content: center;
    padding: 10px; overflow: auto;
  }}
  .checker img {{ image-rendering: pixelated; display: block; max-width: 100%; }}
  .asset-meta {{ font-size: 11px; color: var(--muted); display: flex; justify-content: space-between; }}
  .manifest-pre {{
    width: 100%; background: #120d0a; border: 1px solid var(--panel-border);
    border-radius: 6px; padding: 12px; font-size: 11px; color: #cfc0ad; overflow-x: auto; margin: 0;
  }}
</style>
</head>
<body>
<header>
  <div class="title">
    <h1>Victorian Study</h1>
    <span class="badge">480 &times; 270 Pixel Art</span>
    <span class="badge">Walk In &bull; Sit Down &bull; Procedural Talking</span>
  </div>
  <div class="tabs">
    <button id="tab-room" class="active">Live Room</button>
    <button id="tab-compare">Compare vs Ref</button>
    <button id="tab-assets">Sprites &amp; Assets</button>
  </div>
</header>

<main>
  <!-- VIEW 1: LIVE ROOM -->
  <section id="view-room" class="view active">
    <!-- Character Animation Choreography Controls -->
    <div class="controls anim-bar">
      <div class="ctrl-group">
        <button id="btn-walk-sit" class="primary">&#9654; Walk In &amp; Sit</button>
        <button id="btn-sit-idle">Sit &amp; Relax</button>
        <button id="btn-talk">Talk (Relaxed)</button>
        <button id="btn-puff">Take Puff</button>
        <button id="btn-walk-loop">Walk Loop</button>
        <span class="state-pill" id="state-pill">STATE: SITTING</span>
      </div>
      <div class="ctrl-group">
        <input type="text" id="inp-line" value="Ah, nothing beats a warm hearth and a good story." placeholder="Type dialog line..." />
        <button id="btn-speak">Speak Line</button>
        <label class="chk"><input type="checkbox" id="chk-bubble" checked> Bubble</label>
      </div>
    </div>

    <!-- Room & Layer Controls -->
    <div class="controls">
      <div class="ctrl-group">
        <label class="chk"><input type="checkbox" id="chk-char" checked> Character</label>
        <label class="chk"><input type="checkbox" id="chk-fire" checked> Fire</label>
        <label class="chk"><input type="checkbox" id="chk-glow" checked> Firelight</label>
        <label class="chk"><input type="checkbox" id="chk-smoke" checked> Pipe Smoke</label>
        <label class="chk"><input type="checkbox" id="chk-lamp" checked> Chandelier</label>
        <label class="chk"><input type="checkbox" id="chk-grid"> Grid</label>
      </div>
      <div class="ctrl-group">
        <span>TV:</span><button id="btn-tv">Off</button>
        <span>Fire:</span><input type="range" id="rng-fire" min="0.4" max="1.6" step="0.05" value="1.0">
        <label class="chk"><input type="checkbox" id="chk-retro" checked> 15fps Step</label>
      </div>
      <div class="ctrl-group">
        <button data-zoom="fit" class="zoom-btn active">Fit</button>
        <button data-zoom="1" class="zoom-btn">1&times;</button>
        <button data-zoom="2" class="zoom-btn">2&times;</button>
        <button data-zoom="3" class="zoom-btn">3&times;</button>
        <button id="btn-snap">Save PNG</button>
      </div>
    </div>

    <div class="stage-wrap">
      <canvas id="stage" class="pixel" width="480" height="270"></canvas>
    </div>
  </section>

  <!-- VIEW 2: COMPARE VS REF -->
  <section id="view-compare" class="view">
    <div class="controls">
      <div class="ctrl-group">
        <button id="cmp-split-btn" class="active">Split Slider</button>
        <button id="cmp-side-btn">Side by Side</button>
      </div>
      <div class="ctrl-group" style="color:var(--muted);">
        Drag slider horizontally to compare <code>ref.png</code> (left) vs new pixel art (right).
      </div>
    </div>
    <div id="cmp-split-wrap" class="compare-box">
      <canvas id="cmp-canvas" width="480" height="270"></canvas>
      <div class="compare-ref-wrap" id="cmp-clip" style="width:50%;">
        <img id="cmp-ref-img" alt="Reference" />
      </div>
      <span class="compare-label" style="left:10px;">REF.PNG</span>
      <span class="compare-label" style="right:10px;">NEW PIXEL ART (480&times;270)</span>
    </div>
    <div id="cmp-side-wrap" class="compare-side" style="display:none;">
      <div class="card"><div class="card-cap">Original Reference (ref.png)</div><img id="cmp-side-ref" alt="Ref" /></div>
      <div class="card"><div class="card-cap">New Pixel Art (480&times;270 Live)</div><canvas id="cmp-side-canvas" width="480" height="270"></canvas></div>
    </div>
  </section>

  <!-- VIEW 3: SPRITE SHEETS & ASSETS -->
  <section id="view-assets" class="view">
    <div class="asset-grid">
      <div class="asset-card wide">
        <div class="card-cap">Side-Profile Walk Cycle Sprite Sheet (8 Frames &bull; 384 &times; 114 px)</div>
        <div class="checker"><img id="ast-walk-sheet" style="width:768px; max-width:none;" alt="Walk sheet" /></div>
        <div class="asset-meta"><span>8 frames &times; 48&times;114 px</span><span>Derived from charpose side profile</span></div>
        <button data-dl="char_walk_sheet">Download char_walk_sheet.png</button>
      </div>
      <div class="asset-card wide">
        <div class="card-cap">Pivot &amp; Sit-Down Transition Sprite Sheet (6 Frames &bull; 576 &times; 118 px)</div>
        <div class="checker"><img id="ast-sit-sheet" style="width:864px; max-width:none;" alt="Sit transition" /></div>
        <div class="asset-meta"><span>6 frames &times; 96&times;118 px</span><span>Arrive &rarr; Turn &rarr; Descend &rarr; Cross Leg</span></div>
        <button data-dl="char_sit_transition_sheet">Download char_sit_transition_sheet.png</button>
      </div>
      <div class="asset-card">
        <div class="card-cap">Gentleman — Sitting Relaxed</div>
        <div class="checker"><img id="ast-char-sit" style="width:192px;" alt="Sitting" /></div>
        <div class="asset-meta"><span>96 &times; 118 px</span><span>Anchor: (60, 140)</span></div>
        <button data-dl="character_sitting">Download character_sitting.png</button>
      </div>
      <div class="asset-card">
        <div class="card-cap">Gentleman — Standing Front Idle</div>
        <div class="checker"><img id="ast-char-stand" style="width:120px;" alt="Standing" /></div>
        <div class="asset-meta"><span>52 &times; 114 px</span><span>Derived from T-pose</span></div>
        <button data-dl="character_standing">Download character_standing.png</button>
      </div>
      <div class="asset-card">
        <div class="card-cap">Gentleman — Side Profile Idle</div>
        <div class="checker"><img id="ast-char-side" style="width:110px;" alt="Side idle" /></div>
        <div class="asset-meta"><span>48 &times; 114 px</span><span>Right-facing walk base</span></div>
        <button data-dl="character_side_idle">Download character_side_idle.png</button>
      </div>
      <div class="asset-card">
        <div class="card-cap">Empty Wingback Armchair</div>
        <div class="checker"><img id="ast-chair" style="width:100%;" alt="Chair" /></div>
        <div class="asset-meta"><span>480 &times; 270 px</span><span>Transparent PNG</span></div>
        <button data-dl="armchair">Download armchair.png</button>
      </div>
      <div class="asset-card">
        <div class="card-cap">Tiffany Chandelier Layer</div>
        <div class="checker"><img id="ast-lamp" style="width:100%;" alt="Lamp" /></div>
        <div class="asset-meta"><span>480 &times; 270 px</span><span>Transparent PNG</span></div>
        <button data-dl="chandelier">Download chandelier.png</button>
      </div>
      <div class="asset-card">
        <div class="card-cap">Empty Room Background</div>
        <div class="checker"><img id="ast-room-empty" style="width:100%;" alt="Empty room" /></div>
        <div class="asset-meta"><span>480 &times; 270 px</span><span>No character / no fire</span></div>
        <button data-dl="room_empty">Download room_empty.png</button>
      </div>
    </div>
    <div class="asset-card" style="width:100%;">
      <div class="card-cap">Game Engine Manifest (assets/manifest.json)</div>
      <pre class="manifest-pre" id="manifest-view"></pre>
    </div>
  </section>
</main>

<script>
const W = 480, H = 270;
const MANIFEST = {manifest_json};
const ASSETS = {{
  room_bg: "{layers_b64['room_bg']}",
  curtain_fg: "{layers_b64['curtain_fg']}",
  armchair: "{layers_b64['armchair']}",
  chandelier: "{layers_b64['chandelier']}",
  character_shadow: "{layers_b64['character_shadow']}",
  character_sitting: "{layers_b64['character_sitting']}",
  character_standing: "{layers_b64['character_standing']}",
  character_side_idle: "{layers_b64['character_side_idle']}",
  char_walk_sheet: "{layers_b64['char_walk_sheet']}",
  char_sit_transition_sheet: "{layers_b64['char_sit_transition_sheet']}",
  room_empty: "{layers_b64['room_empty']}",
  ref: "{ref_b64}",
}};

const images = {{}};
let loadedCount = 0;
const keys = Object.keys(ASSETS);

const stage = document.getElementById('stage');
const ctx = stage.getContext('2d', {{ alpha: false }});
ctx.imageSmoothingEnabled = false;

// ---- PROCEDURAL PIXEL FIRE ENGINE ----
const fireBox = MANIFEST.fireplace;
const FW = fireBox.fire_x1 - fireBox.fire_x0;
const FH = fireBox.fire_y1 - fireBox.fire_y0;
const fireCanvas = document.createElement('canvas');
fireCanvas.width = FW; fireCanvas.height = FH;
const fireCtx = fireCanvas.getContext('2d');
const fireImg = fireCtx.createImageData(FW, FH);
const heat = new Float32Array(FW * FH);
const nextHeat = new Float32Array(FW * FH);
const FIRE_RAMP = [
  [0,0,0,0],[82,16,8,195],[148,30,10,235],[208,60,14,250],
  [242,112,22,255],[255,166,40,255],[255,220,96,255],[255,248,196,255],
];
const sparks = [];
const smoke = [];
let smokeTimer = 0;

function spawnSpark() {{
  sparks.push({{
    x: fireBox.fire_x0 + 8 + Math.random() * (FW - 16),
    y: fireBox.fire_y1 - 8 - Math.random() * 12,
    vx: (Math.random() - 0.5) * 8, vy: -(16 + Math.random() * 24),
    life: 0.6 + Math.random() * 0.9, age: 0, phase: Math.random() * 6.28,
  }});
}}
function spawnSmoke(x, y, burst=false) {{
  smoke.push({{
    x: x + (Math.random() - 0.5) * (burst ? 2.5 : 1.0),
    y: y,
    vx: (burst ? 4.0 : 2.0) + Math.random() * 3.0,
    vy: -(burst ? 9.5 : 7.0) - Math.random() * 4.0,
    life: (burst ? 2.4 : 1.8) + Math.random() * 1.1,
    age: 0, phase: Math.random() * 6.28,
  }});
}}

// ---- GLOBAL VIEW STATE ----
const state = {{
  showChar: true, showFire: true, showGlow: true, showSmoke: true,
  showLamp: true, showGrid: false, retroStep: true, fireIntensity: 1.0,
  tvMode: 0, zoom: 'fit', showBubble: true,
}};

// ---- CHARACTER ANIMATION STATE MACHINE ----
// Modes: 'sit_idle' | 'walk_in' | 'pause_turn' | 'sit_down' | 'talk' | 'walk_loop'
const charAnim = {{
  mode: 'sit_idle',
  modeTime: 0,
  walkX: -26,          // room X of walk frame top-left (starts hidden behind left curtain!)
  walkPhase: 0,
  sitFrame: 0,
  // Live procedural seated & talking rig channels
  talkActive: false,
  dialogText: '',
  dialogChars: 0,
  dialogTimer: 0,
  mouth: 0,            // 0=closed, 1=half, 2=open
  blinkTimer: 2.2,
  isBlinking: false,
  browUp: false,
  headNodY: 0,
  breathY: 0,
  footSway: 0,
  // Pipe hand & armrest hand procedural gesture states
  pipeTargetX: 91, pipeTargetY: 186,
  pipeX: 91, pipeY: 186,
  pipeTilt: 0,         // subtle wrist lift angle
  armRTargetX: 130, armRTargetY: 188,
  armRX: 130, armRY: 188,
  armRGesture: 0,      // 0=rest, 1=tap, 2=conversational lift
  gestureTimer: 0.8,
  puffTimer: 0,        // >0 when drawing a puff from pipe
  nextAutoPuff: 5.5,
  pipeTipX: 97, pipeTipY: 176,
}};

function setMode(m) {{
  charAnim.mode = m;
  charAnim.modeTime = 0;
  charAnim.talkActive = (m === 'talk');
  if (m === 'walk_in') {{
    charAnim.walkX = -26;
    charAnim.walkPhase = 0;
    charAnim.sitFrame = 0;
    charAnim.dialogChars = 0;
  }} else if (m === 'walk_loop') {{
    charAnim.walkX = 40;
    charAnim.walkPhase = 0;
  }} else if (m === 'sit_idle') {{
    charAnim.puffTimer = 0;
  }} else if (m === 'talk') {{
    charAnim.gestureTimer = 0.25;
  }}
  updateAnimButtons();
}}

function updateAnimButtons() {{
  const pill = document.getElementById('state-pill');
  const labels = {{
    walk_in: 'STATE: WALKING IN',
    pause_turn: 'STATE: TURNING',
    sit_down: 'STATE: SITTING DOWN',
    sit_idle: charAnim.puffTimer > 0 ? 'STATE: PUFFING PIPE' : 'STATE: RELAXED IDLE',
    talk: charAnim.puffTimer > 0 ? 'STATE: PUFF & PAUSE' : 'STATE: TALKING',
    walk_loop: 'STATE: WALK LOOP',
  }};
  pill.textContent = labels[charAnim.mode] || charAnim.mode;
  document.getElementById('btn-talk').classList.toggle('active', charAnim.mode === 'talk');
  document.getElementById('btn-sit-idle').classList.toggle('active', charAnim.mode === 'sit_idle');
  document.getElementById('btn-walk-loop').classList.toggle('active', charAnim.mode === 'walk_loop');
}}

let simTime = 0;
function stepFire(dt) {{
  simTime += dt;
  const inten = state.fireIntensity;
  const cx = FW * 0.5;
  for (let x = 3; x < FW - 3; x++) {{
    const nx = (x - cx) / (FW * 0.42);
    const bell = Math.max(0, 1.0 - nx * nx * 1.08);
    const flick = Math.sin(simTime * 7.3 + x * 0.42) * 0.22 +
                  Math.cos(simTime * 11.7 - x * 0.71) * 0.16 +
                  Math.sin(simTime * 4.1 + x * 0.19) * 0.18;
    const fuel = (bell * 0.92 + flick * bell + (Math.random() - 0.35) * 0.55) * inten;
    heat[(FH - 2) * FW + x] = Math.max(0, Math.min(1.25, fuel));
    heat[(FH - 3) * FW + x] = Math.max(0, Math.min(1.25, fuel * 0.96 + (Math.random() - 0.45) * 0.35));
    if (bell > 0.35 && Math.random() > 0.3)
      heat[(FH - 4) * FW + x] = Math.max(heat[(FH - 4) * FW + x], Math.min(1.15, fuel * 0.85));
  }}
  const wind = Math.sin(simTime * 2.8) * 0.32 + Math.sin(simTime * 6.5) * 0.16;
  for (let y = 0; y < FH - 2; y++) {{
    const ty = (FH - y) / FH;
    for (let x = 1; x < FW - 1; x++) {{
      const sway = Math.random() < 0.38 ? (Math.random() < 0.5 ? -1 : 1) : 0;
      const sx = Math.max(0, Math.min(FW - 1, x + sway + (Math.random() < Math.abs(wind) ? (wind > 0 ? -1 : 1) : 0)));
      const avg = heat[(y + 1) * FW + sx] * 0.65 + heat[Math.min(FH - 1, y + 2) * FW + x] * 0.35;
      const nx = Math.abs(x - cx) / (FW * 0.5);
      const cool = (0.018 + Math.random() * 0.046 + nx * nx * (0.045 + ty * 0.085)) / Math.max(0.55, inten);
      nextHeat[y * FW + x] = Math.max(0, avg - cool);
    }}
  }}
  for (let i = 0; i < (FH - 2) * FW; i++) heat[i] = nextHeat[i];
  const d = fireImg.data;
  for (let y = 0; y < FH; y++) {{
    for (let x = 0; x < FW; x++) {{
      const idx = y * FW + x, h = heat[idx];
      let lvl = h > 0.88 ? 7 : h > 0.72 ? 6 : h > 0.56 ? 5 : h > 0.41 ? 4 : h > 0.28 ? 3 : h > 0.17 ? 2 : h > 0.09 ? 1 : 0;
      if (y >= FH - 5 && (x < 3 || x >= FW - 3)) lvl = 0;
      const c = FIRE_RAMP[lvl], o = idx * 4;
      d[o] = c[0]; d[o+1] = c[1]; d[o+2] = c[2]; d[o+3] = c[3];
    }}
  }}
  fireCtx.putImageData(fireImg, 0, 0);

  if (Math.random() < 0.35 * inten && sparks.length < 18) spawnSpark();
  for (let i = sparks.length - 1; i >= 0; i--) {{
    const s = sparks[i]; s.age += dt;
    s.x += (s.vx + Math.sin(simTime * 6 + s.phase) * 9) * dt;
    s.y += s.vy * dt;
    if (s.age >= s.life || s.y < fireBox.fire_y0 - 4) sparks.splice(i, 1);
  }}
  for (let i = smoke.length - 1; i >= 0; i--) {{
    const p = smoke[i]; p.age += dt;
    p.x += (p.vx + Math.sin(simTime * 2.5 + p.phase) * 4.5) * dt;
    p.y += p.vy * dt;
    if (p.age >= p.life) smoke.splice(i, 1);
  }}
}}

function stepCharacter(dt) {{
  const a = charAnim;
  a.modeTime += dt;

  // Natural blinking across all seated states
  a.blinkTimer -= dt;
  if (a.blinkTimer <= 0) {{
    if (!a.isBlinking) {{ a.isBlinking = true; a.blinkTimer = 0.13; }}
    else {{ a.isBlinking = false; a.blinkTimer = 2.4 + Math.random() * 2.6; }}
  }}

  if (a.mode === 'walk_in') {{
    a.walkX += 46 * dt;          // smooth relaxed gentleman stroll
    a.walkPhase += dt * 7.5;     // 8-frame walk cycle cadence
    if (a.walkX >= 76) {{
      a.walkX = 76;
      setMode('pause_turn');
    }}
  }} else if (a.mode === 'walk_loop') {{
    a.walkX += 46 * dt;
    a.walkPhase += dt * 7.5;
    if (a.walkX > 495) a.walkX = -32;
  }} else if (a.mode === 'pause_turn') {{
    if (a.modeTime >= 0.34) setMode('sit_down');
  }} else if (a.mode === 'sit_down') {{
    // Frames 1 -> 2 -> 3 -> 4 -> 5 over ~1.05s
    const idx = Math.min(5, 1 + Math.floor(a.modeTime / 0.21));
    a.sitFrame = idx;
    if (a.modeTime >= 1.15) {{
      setMode('talk');
      // Kick off welcome line automatically when he finishes sitting!
      a.dialogText = document.getElementById('inp-line').value.trim();
      a.dialogChars = 0;
      a.dialogTimer = 0;
    }}
  }} else {{
    // SEATED (sit_idle or talk) — live procedural breathing, puffing, talking & hand gestures!
    a.breathY = Math.sin(simTime * 1.9) > 0.55 ? -1 : 0;
    a.footSway = Math.sin(simTime * (a.mode === 'talk' ? 3.2 : 1.5)) * (a.mode === 'talk' ? 1.5 : 0.7);

    // Pipe puff sequence
    if (a.puffTimer > 0) {{
      a.puffTimer -= dt;
      a.pipeTargetX = 91; a.pipeTargetY = 171;
      a.pipeTilt = -0.35;
      a.mouth = 0;
      a.browUp = false;
      a.headNodY = 0;
      if (a.puffTimer <= 0.12 && a.puffTimer > 0.02 && Math.random() < 0.65) {{
        spawnSmoke(a.pipeTipX, a.pipeTipY, true);
      }}
    }} else {{
      // Periodic relaxed auto-puff
      a.nextAutoPuff -= dt;
      if (a.nextAutoPuff <= 0 && a.mode === 'sit_idle') {{
        a.puffTimer = 1.15;
        a.nextAutoPuff = 6.0 + Math.random() * 4.0;
      }}

      if (a.mode === 'talk') {{
        // Lip-sync syllable rhythm (irregular natural bursts!)
        const syl = Math.sin(simTime * 13.5) + 0.6 * Math.sin(simTime * 21.3) + 0.4 * Math.cos(simTime * 5.2);
        const pauseGate = Math.sin(simTime * 1.7) > -0.55;
        if (pauseGate) {{
          a.mouth = syl > 0.72 ? 2 : (syl > 0.0 ? 1 : 0);
          a.browUp = syl > 0.92;
          a.headNodY = syl > 0.85 ? 1 : (syl < -0.7 ? -1 : 0);
        }} else {{
          a.mouth = 0; a.browUp = false; a.headNodY = 0;
        }}

        // Procedural expressive hand gestures!
        a.gestureTimer -= dt;
        if (a.gestureTimer <= 0) {{
          a.gestureTimer = 0.55 + Math.random() * 0.95;
          const pick = Math.random();
          if (pick < 0.28) {{
            // Gesture pipe slightly outward & lower to make a point
            a.pipeTargetX = 87 + Math.round(Math.random() * 4);
            a.pipeTargetY = 188 + Math.round(Math.random() * 3);
            a.pipeTilt = 0.25;
          }} else if (pick < 0.60) {{
            // Raise pipe gracefully near shoulder for emphatic point
            a.pipeTargetX = 95 + Math.round(Math.random() * 3);
            a.pipeTargetY = 181 + Math.round(Math.random() * 4);
            a.pipeTilt = -0.15;
          }} else if (pick < 0.85) {{
            // Relaxed mid chest conversational hold
            a.pipeTargetX = 91;
            a.pipeTargetY = 186;
            a.pipeTilt = 0.0;
          }} else {{
            // Brief gentlemanly puff between thoughts
            a.puffTimer = 1.05;
          }}
          // Viewer-right armrest hand: rest / tap / open conversational lift!
          const rPick = Math.random();
          if (rPick < 0.42) {{
            a.armRTargetX = 130; a.armRTargetY = 188; a.armRGesture = 0;
          }} else if (rPick < 0.72) {{
            a.armRTargetX = 131; a.armRTargetY = 184; a.armRGesture = 1;
          }} else {{
            a.armRTargetX = 134; a.armRTargetY = 179; a.armRGesture = 2;
          }}
        }}
        // Typewriter reveal for custom dialog line
        if (a.dialogText && a.dialogChars < a.dialogText.length) {{
          a.dialogTimer += dt;
          if (a.dialogTimer >= 0.045) {{
            a.dialogTimer = 0;
            a.dialogChars++;
          }}
        }}
      }} else {{
        // Relaxed calm idle pose
        a.mouth = 0; a.browUp = false; a.headNodY = 0;
        a.pipeTargetX = 91; a.pipeTargetY = 186; a.pipeTilt = 0;
        a.armRTargetX = 130; a.armRTargetY = 188; a.armRGesture = 0;
      }}
    }}

    // Smoothly interpolate hands toward target positions
    const ease = Math.min(1, dt * 8.5);
    a.pipeX += (a.pipeTargetX - a.pipeX) * ease;
    a.pipeY += (a.pipeTargetY - a.pipeY) * ease;
    a.armRX += (a.armRTargetX - a.armRX) * ease;
    a.armRY += (a.armRTargetY - a.armRY) * ease;

    // Gentle ambient pipe smoke curl
    smokeTimer += dt;
    if (smokeTimer > 0.34 && smoke.length < 14) {{
      smokeTimer = 0;
      spawnSmoke(a.pipeTipX, a.pipeTipY, false);
    }}
  }}
  updateAnimButtons();
}}

// ---- PIXEL-EXACT JS RASTER HELPERS FOR LIVE PROCEDURAL SEATED & TALKING RIG ----
function pxRect(x, y, w, h, col) {{
  ctx.fillStyle = col;
  ctx.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h));
}}
function pxLine(x0, y0, x1, y1, col) {{
  x0 = Math.round(x0); y0 = Math.round(y0);
  x1 = Math.round(x1); y1 = Math.round(y1);
  ctx.fillStyle = col;
  const dx = Math.abs(x1 - x0), dy = -Math.abs(y1 - y0);
  const sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1;
  let err = dx + dy;
  while (true) {{
    ctx.fillRect(x0, y0, 1, 1);
    if (x0 === x1 && y0 === y1) break;
    const e2 = 2 * err;
    if (e2 >= dy) {{ err += dy; x0 += sx; }}
    if (e2 <= dx) {{ err += dx; y0 += sy; }}
  }}
}}
function pxThickSeg(x0, y0, x1, y1, w, colDark, colMid, colLit) {{
  const dx = x1 - x0, dy = y1 - y0;
  const len = Math.max(1, Math.hypot(dx, dy));
  const steps = Math.ceil(len * 1.4);
  const r = w * 0.5;
  for (let i = 0; i <= steps; i++) {{
    const t = i / steps;
    const px = Math.round(x0 + dx * t);
    const py = Math.round(y0 + dy * t);
    pxRect(px - r, py - r, w, w, '#160408'); // crisp 1px dark outline behind
  }}
  for (let i = 0; i <= steps; i++) {{
    const t = i / steps;
    const px = Math.round(x0 + dx * t);
    const py = Math.round(y0 + dy * t);
    pxRect(px - r + 1, py - r + 1, Math.max(1, w - 2), Math.max(1, w - 2), colMid);
    pxRect(px - r + 1, py + r - 2, Math.max(1, w - 2), 1, colDark);
    if (colLit) pxRect(px - r + 1, py - r + 1, Math.max(1, w - 2), 1, colLit);
  }}
}}

function drawLiveFrontHead(cx, cy, mouth, blink, browUp) {{
  cx = Math.round(cx); cy = Math.round(cy);
  // Tight silhouette-hugging dark outline (no boxy black corners above hair!)
  pxRect(cx - 5, cy - 10, 10, 1, '#160408');
  pxRect(cx - 6, cy - 9, 12, 4, '#160408');
  pxRect(cx - 6, cy - 5, 13, 10, '#160408');
  pxRect(cx - 7, cy - 2, 15, 5, '#160408');
  pxRect(cx - 5, cy + 5, 11, 3, '#160408');
  pxRect(cx - 3, cy + 7, 7, 6, '#160408');
  // Neck
  pxRect(cx - 2, cy + 7, 5, 6, '#b86634');
  pxRect(cx - 1, cy + 7, 4, 6, '#e08a4a');
  pxRect(cx + 1, cy + 7, 2, 5, '#f0a664');
  pxRect(cx - 2, cy + 7, 4, 1, '#8c4922');
  // Ears
  pxRect(cx - 6, cy - 1, 2, 3, '#b86634');
  pxRect(cx + 5, cy - 1, 2, 3, '#e08a4a');
  // Slender face matching Pasted image.png!
  pxRect(cx - 4, cy - 6, 9, 11, '#e08a4a');
  pxRect(cx - 3, cy + 5, 7, 2, '#e08a4a');
  pxRect(cx - 4, cy - 5, 1, 10, '#b86634');
  pxRect(cx + 3, cy - 5, 2, 10, '#f0a664');
  pxRect(cx + 4, cy - 2, 1, 2, '#f9c484');
  // Wavy swept golden-honey hair
  pxRect(cx - 5, cy - 9, 10, 4, '#a86c2a');
  pxRect(cx - 4, cy - 9, 7, 2, '#cc9040');
  pxRect(cx - 3, cy - 9, 4, 1, '#e8b864');
  pxRect(cx - 5, cy - 8, 2, 3, '#e8b864');
  pxRect(cx - 5, cy - 6, 2, 5, '#7d4d1c');
  pxRect(cx + 4, cy - 6, 2, 5, '#a86c2a');
  // Top hairline shadow
  pxRect(cx - 4, cy - 6, 9, 1, '#7d4d1c');
  pxRect(cx - 2, cy - 7, 5, 1, '#cc9040');
  // Brows (lift 1px when speaking emphatically!)
  const by = browUp ? cy - 4 : cy - 3;
  pxRect(cx - 3, by, 3, 1, '#523010');
  pxRect(cx + 1, by, 3, 1, '#7d4d1c');
  // Crisp minimal dark pixel eyes
  if (blink) {{
    pxRect(cx - 3, cy - 1, 3, 1, '#8c4922');
    pxRect(cx + 1, cy - 1, 3, 1, '#8c4922');
  }} else {{
    pxRect(cx - 2, cy - 2, 1, 2, '#1e0e08');
    pxRect(cx + 2, cy - 2, 1, 2, '#1e0e08');
  }}
  // Nose bridge
  pxRect(cx, cy - 2, 2, 3, '#f0a664');
  pxRect(cx, cy + 1, 1, 1, '#b86634');
  pxRect(cx + 1, cy + 1, 1, 1, '#f9c484');
  // Thick drooping dark-espresso handlebar mustache
  pxRect(cx - 3, cy + 2, 7, 1, '#4a240b');
  pxRect(cx - 4, cy + 3, 9, 1, '#2e1506');
  pxRect(cx - 5, cy + 4, 2, 1, '#2e1506');
  pxRect(cx + 4, cy + 4, 2, 1, '#2e1506');
  pxRect(cx - 2, cy + 2, 1, 1, '#85481b');
  pxRect(cx + 2, cy + 2, 1, 1, '#85481b');
  // Animated mouth lip-sync state directly under mustache
  if (mouth === 0) {{
    pxRect(cx - 1, cy + 4, 3, 1, '#b86634');
  }} else if (mouth === 1) {{
    pxRect(cx - 1, cy + 4, 3, 1, '#160408');
    pxRect(cx, cy + 5, 2, 1, '#a85046');
  }} else {{
    pxRect(cx - 2, cy + 4, 4, 2, '#160408');
    pxRect(cx - 1, cy + 4, 3, 1, '#d8d4cc');
    pxRect(cx - 1, cy + 5, 2, 1, '#a8463e');
  }}
}}

function drawLiveSeatedGentleman() {{
  const a = charAnim;
  const by = a.breathY;
  const sway = Math.round(a.footSway);

  // Contact shadow behind seated character
  ctx.drawImage(images.character_shadow, 60, 140);

  // 1. Back / lower hanging leg + planted cognac oxford
  pxThickSeg(90, 205, 113, 207, 9, '#1c0206', '#4f0714', '#690f1f');
  pxThickSeg(113, 207, 115, 245, 8, '#1c0206', '#4f0714', '#690f1f');
  // Planted oxford shoe
  pxRect(111, 244, 17, 6, '#160408');
  pxRect(112, 245, 15, 4, '#7a3b14');
  pxRect(113, 245, 12, 1, '#c47438');
  pxRect(112, 249, 15, 1, '#240e04');

  // 2. Crossed foreground leg (with subtle gentle foot sway!)
  const fx = 141 + sway;
  const fy = 223 + Math.abs(sway) * 0.4;
  pxThickSeg(86, 204, 114, 202, 10, '#470410', '#6e091b', '#b3283d');
  pxThickSeg(114, 202, fx, fy, 8, '#470410', '#8f1429', '#d44854');
  // Suspended crossed cognac oxford shoe
  const sx = Math.round(fx), sy = Math.round(fy);
  pxRect(sx - 2, sy - 1, 10, 9, '#160408');
  pxRect(sx - 1, sy, 8, 6, '#7a3b14');
  pxRect(sx + 1, sy + 1, 6, 2, '#c47438');
  pxRect(sx, sy + 6, 6, 2, '#4d2109');

  // 3. Tailored velvet burgundy torso + crisp ivory open-collar shirt
  const ty = 172 + by;
  pxRect(80, ty, 29, 34, '#160408');
  pxRect(81, ty + 1, 27, 32, '#6e091b');
  pxRect(81, ty + 1, 6, 32, '#470410');
  pxRect(102, ty + 1, 6, 32, '#8f1429');
  // Crisp clean white open-collar shirt V-front framed by solid notched lapels
  pxRect(90, ty, 9, 25, '#f0ede6');
  pxRect(92, ty, 5, 25, '#fffdf5');
  pxRect(90, ty, 1, 22, '#d8d4cc');
  // Open collar wing tips
  pxRect(89, ty, 3, 3, '#fffdf5');
  pxRect(97, ty, 3, 3, '#fffdf5');
  // Solid velvet lapels tapering smoothly into jacket (zero stray dots on shirt!)
  for (let i = 0; i < 20; i++) {{
    const wL = Math.max(1, 5 - Math.floor(i / 4));
    pxRect(87, ty + 2 + i, wL, 1, i < 12 ? '#8f1429' : '#6e091b');
    pxRect(102 - wL, ty + 2 + i, wL, 1, i < 12 ? '#b3283d' : '#8f1429');
    if (i < 13) pxRect(101, ty + 2 + i, 1, 1, '#d44854');
  }}
  // White pocket square
  pxRect(101, ty + 9, 4, 3, '#f0ede6');

  // 4. Viewer-left arm HOLDING BRIARWOOD PIPE (fully procedural gesture & puff motion!)
  const px = Math.round(a.pipeX), py = Math.round(a.pipeY + by);
  const elbX = 75 + Math.round((px - 91) * 0.25);
  const elbY = 195 + Math.round((py - 186) * 0.3);
  pxThickSeg(82, ty + 4, elbX, elbY, 7, '#290209', '#470410', '#6e091b');
  pxThickSeg(elbX, elbY, px, py, 7, '#470410', '#6e091b', '#b3283d');
  // White shirt cuff & expressive hand
  pxRect(px - 3, py - 2, 3, 5, '#f0ede6');
  pxRect(px - 1, py - 3, 6, 6, '#160408');
  pxRect(px, py - 2, 4, 4, '#e08a4a');
  pxRect(px + 1, py - 2, 2, 1, '#f0a664');
  // Curved briarwood smoking pipe tracking hand + subtle tilt!
  const pbx = px + 6 + Math.round(a.pipeTilt * 4);
  const pby = py - 7 - Math.round(a.pipeTilt * 2);
  pxLine(px + 1, py - 1, pbx, pby + 2, '#1a0f0a');
  pxLine(px + 2, py - 1, pbx + 1, pby + 2, '#1a0f0a');
  pxRect(pbx - 2, pby - 2, 5, 5, '#160408');
  pxRect(pbx - 1, pby - 1, 3, 3, '#472414');
  pxRect(pbx - 1, pby - 1, 2, 1, '#7a4326');
  // Glowing ember (brighter orange-white during puffs!)
  const puffHot = a.puffTimer > 0.25;
  pxRect(pbx, pby - 1, puffHot ? 2 : 1, 1, puffHot ? '#ffe896' : '#ff9124');
  // Store exact live tip coords for rising smoke
  a.pipeTipX = pbx;
  a.pipeTipY = pby - 2;

  // 5. Viewer-right arm RESTING/GESTURING on oxblood scrolled armrest
  const rx = Math.round(a.armRX), ry = Math.round(a.armRY + by);
  pxThickSeg(106, ty + 4, rx, ry, 7, '#470410', '#8f1429', '#d44854');
  pxRect(rx - 2, ry - 2, 3, 5, '#fffdf5');
  // Hand (taps fingers gently or lifts open in conversational wave!)
  const fingerLift = a.armRGesture === 1 ? (Math.sin(simTime * 11) > 0.2 ? -1 : 0) : 0;
  pxRect(rx, ry - 2 + fingerLift, 6, 6, '#160408');
  pxRect(rx + 1, ry - 1 + fingerLift, 4, 4, '#e08a4a');
  pxRect(rx + 2, ry - 1 + fingerLift, 3, 1, '#f0a664');
  if (a.armRGesture === 2) {{
    // Raised open gesturing palm fingers
    pxRect(rx + 4, ry - 3, 1, 3, '#f0a664');
    pxRect(rx + 2, ry - 3, 1, 2, '#e08a4a');
  }}

  // 6. Live talking Head (blinks, nods, raises brow & lip-syncs!)
  drawLiveFrontHead(94, 161 + by + a.headNodY, a.mouth, a.isBlinking, a.browUp);
}}

function drawSpeechBubble(text) {{
  if (!state.showBubble || !text || charAnim.mode !== 'talk') return;
  const shown = text.slice(0, charAnim.dialogChars);
  if (!shown) return;
  ctx.save();
  ctx.font = 'bold 8px monospace';
  // Wrap text to crisp retro lines (~28 chars max)
  const words = shown.split(' ');
  const lines = [];
  let cur = '';
  for (const w of words) {{
    if ((cur + ' ' + w).trim().length <= 26) cur = (cur + ' ' + w).trim();
    else {{ lines.push(cur); cur = w; }}
  }}
  if (cur) lines.push(cur);
  const bw = Math.min(182, Math.max(46, Math.max(...lines.map(l => l.length)) * 5 + 14));
  const bh = lines.length * 10 + 10;
  const bx = Math.max(8, Math.min(W - bw - 8, 94 - Math.floor(bw * 0.35)));
  const by = Math.max(8, 132 - bh);

  // Retro parchment pixel bubble with dark ink border & pointer tail
  ctx.fillStyle = '#18100c';
  ctx.fillRect(bx - 1, by - 1, bw + 2, bh + 2);
  ctx.fillRect(bx + 26, by + bh, 7, 4);
  ctx.fillStyle = '#f2e6cf';
  ctx.fillRect(bx, by, bw, bh);
  ctx.fillRect(bx + 27, by + bh - 1, 5, 3);
  ctx.fillStyle = '#b89f76';
  ctx.fillRect(bx, by + bh - 1, bw, 1);
  // Text
  ctx.fillStyle = '#1f120b';
  lines.forEach((ln, i) => ctx.fillText(ln, bx + 6, by + 11 + i * 10));
  ctx.restore();
}}

function drawGrateBarsOverlay() {{
  ctx.fillStyle = '#181416';
  ctx.fillRect(169, 204, 44, 1);
  ctx.fillRect(169, 214, 44, 1);
  for (let gx = 171; gx < 212; gx += 5) {{
    ctx.fillStyle = '#1d191b';
    ctx.fillRect(gx, 204, 2, 11);
    ctx.fillStyle = '#733018';
    ctx.fillRect(gx + 1, 206, 1, 3);
    ctx.fillStyle = '#de6221';
    ctx.fillRect(gx + 1, 209, 1, 2);
  }}
}}

function drawFirelightFlicker(pulse) {{
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  const inten = state.fireIntensity * pulse;
  const gGlow = (cx, cy, r, rc, gc, bc, a) => {{
    const g = ctx.createRadialGradient(cx, cy, 2, cx, cy, r);
    g.addColorStop(0, `rgba(${{rc}},${{gc}},${{bc}},${{a}})`);
    g.addColorStop(0.55, `rgba(${{rc}},${{Math.floor(gc*0.62)}},${{Math.floor(bc*0.3)}},${{a*0.45}})`);
    g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g;
    ctx.fillRect(Math.floor(cx - r), Math.floor(cy - r), Math.ceil(r * 2), Math.ceil(r * 2));
  }};
  gGlow(191, 200, 56, 255, 132, 36, 0.24 * inten);
  gGlow(191, 229, 74, 255, 146, 48, 0.16 * inten);
  gGlow(134, 198, 42, 255, 128, 38, 0.08 * inten);
  gGlow(292, 142, 32, 255, 145, 58, 0.075 * inten);
  ctx.restore();
}}

function drawChandelierGlow() {{
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  const g = ctx.createRadialGradient(113, 76, 4, 113, 98, 66);
  g.addColorStop(0, 'rgba(240, 218, 122, 0.18)');
  g.addColorStop(0.5, 'rgba(170, 152, 62, 0.08)');
  g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = g;
  ctx.fillRect(46, 30, 136, 140);
  ctx.restore();
}}

function drawTvOverlay() {{
  if (state.tvMode === 0) return;
  const sx = 281, sy = 65, sw = 129, sh = 92;
  ctx.save();
  ctx.beginPath(); ctx.roundRect(sx, sy, sw, sh, 12); ctx.clip();
  if (state.tvMode === 1) {{
    for (let y = sy; y < sy + sh; y += 2)
      for (let x = sx; x < sx + sw; x += 2) {{
        const v = Math.random() > 0.5 ? 170 + Math.floor(Math.random()*80) : 25 + Math.floor(Math.random()*65);
        ctx.fillStyle = `rgba(${{v}},${{v}},${{v}},0.85)`;
        ctx.fillRect(x, y, 2, 2);
      }}
    ctx.fillStyle = 'rgba(255,255,255,0.28)';
    ctx.fillRect(sx, sy + Math.floor((simTime * 38) % sh), sw, 5);
  }} else {{
    const cols = ['#d6c8a8','#d6b448','#4fa8a3','#4d9c52','#9e4c8d','#b83932','#354e94'];
    const bw = Math.ceil(sw / cols.length);
    cols.forEach((c, i) => {{ ctx.fillStyle = c; ctx.globalAlpha = 0.72; ctx.fillRect(sx + i*bw, sy, bw, Math.floor(sh*0.72)); }});
    ctx.fillStyle = '#1b1d20'; ctx.globalAlpha = 0.78; ctx.fillRect(sx, sy + Math.floor(sh*0.72), sw, Math.ceil(sh*0.28));
    ctx.globalAlpha = 0.28; ctx.fillStyle = '#000';
    for (let y = sy; y < sy + sh; y += 2) ctx.fillRect(sx, y, sw, 1);
  }}
  ctx.globalAlpha = 0.22; ctx.fillStyle = '#e8f0e4';
  ctx.beginPath(); ctx.ellipse(sx + 20, sy + 20, 18, 6, -0.58, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
  ctx.fillStyle = '#ff5b2e'; ctx.fillRect(431, 167, 2, 2);
}}

function renderScene() {{
  if (loadedCount < keys.length) return;
  // 1. Background room
  ctx.drawImage(images.room_bg, 0, 0);
  drawTvOverlay();

  // 2. Procedural animated pixel fire inside firebox
  if (state.showFire) {{
    ctx.drawImage(fireCanvas, fireBox.fire_x0, fireBox.fire_y0);
    for (const s of sparks) {{
      const t = s.age / s.life;
      ctx.fillStyle = t < 0.35 ? '#fff3a8' : (t < 0.7 ? '#ff9d2e' : '#cc3e12');
      ctx.fillRect(Math.round(s.x), Math.round(s.y), 1, 1);
    }}
    ctx.fillStyle = Math.sin(simTime * 5.2) > 0 ? '#ffae3b' : '#db4b14';
    ctx.fillRect(181, 209, 2, 1); ctx.fillRect(195, 208, 2, 1); ctx.fillRect(202, 210, 2, 1);
    drawGrateBarsOverlay();
  }}

  // 3. Empty tufted oxblood wingback armchair
  ctx.drawImage(images.armchair, 0, 0);

  // 4. Character (animated state machine!)
  if (state.showChar) {{
    if (charAnim.mode === 'walk_in' || charAnim.mode === 'walk_loop') {{
      const fi = Math.floor(charAnim.walkPhase) % 8;
      // Subtle grounded contact shadow beneath walking feet
      ctx.fillStyle = 'rgba(12,6,4,0.42)';
      ctx.fillRect(Math.round(charAnim.walkX + 12), 249, 22, 3);
      ctx.drawImage(images.char_walk_sheet, fi * 48, 0, 48, 114, Math.round(charAnim.walkX), 142, 48, 114);
    }} else if (charAnim.mode === 'pause_turn') {{
      ctx.fillStyle = 'rgba(12,6,4,0.42)';
      ctx.fillRect(82, 249, 24, 3);
      ctx.drawImage(images.character_standing, 68, 142);
    }} else if (charAnim.mode === 'sit_down') {{
      ctx.drawImage(images.char_sit_transition_sheet, charAnim.sitFrame * 96, 0, 96, 118, 60, 140, 96, 118);
    }} else {{
      // Live procedural relaxed sitting & talking rig!
      drawLiveSeatedGentleman();
      if (state.showSmoke) {{
        for (const p of smoke) {{
          const t = p.age / p.life;
          const alpha = (1.0 - t) * 0.46;
          ctx.fillStyle = `rgba(226,220,212,${{alpha.toFixed(3)}})`;
          ctx.fillRect(Math.round(p.x), Math.round(p.y), t > 0.55 ? 2 : 1, t > 0.55 ? 2 : 1);
        }}
      }}
      drawSpeechBubble(charAnim.dialogText);
    }}
  }}

  // 5. Foreground left brocade curtain (so gentleman walks cleanly out from behind it!)
  ctx.drawImage(images.curtain_fg, 0, 0);

  // 6. Hanging Tiffany stained-glass chandelier
  if (state.showLamp) {{
    if (state.showGlow) drawChandelierGlow();
    ctx.drawImage(images.chandelier, 0, 0);
  }}

  // 7. Dynamic pulsing firelight flicker across room
  if (state.showFire && state.showGlow) {{
    drawFirelightFlicker(0.88 + 0.14 * Math.sin(simTime * 8.1) + 0.08 * Math.sin(simTime * 19.3));
  }}

  // 8. Optional pixel macro grid
  if (state.showGrid) {{
    ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,0.08)'; ctx.lineWidth = 1;
    for (let x = 0; x < W; x += 16) {{ ctx.beginPath(); ctx.moveTo(x+0.5,0); ctx.lineTo(x+0.5,H); ctx.stroke(); }}
    for (let y = 0; y < H; y += 16) {{ ctx.beginPath(); ctx.moveTo(0,y+0.5); ctx.lineTo(W,y+0.5); ctx.stroke(); }}
    ctx.restore();
  }}
}}

function applyZoom() {{
  if (state.zoom === 'fit') {{
    const availW = Math.min(1320, window.innerWidth - 76);
    const availH = Math.max(270, window.innerHeight - 250);
    const scale = Math.max(1, Math.min(3, availW / W, availH / H));
    stage.style.width = Math.round(W * scale) + 'px';
    stage.style.height = Math.round(H * scale) + 'px';
  }} else {{
    const z = parseInt(state.zoom, 10);
    stage.style.width = (W * z) + 'px';
    stage.style.height = (H * z) + 'px';
  }}
}}
window.addEventListener('resize', applyZoom);

let lastTime = performance.now(), accum = 0;
function loop(now) {{
  const dt = Math.min(0.08, (now - lastTime) / 1000);
  lastTime = now;
  stepCharacter(dt);
  if (state.retroStep) {{
    accum += dt;
    if (accum >= 1 / 15) {{ stepFire(accum); accum = 0; }}
  }} else {{
    stepFire(dt);
  }}
  renderScene();
  if (document.getElementById('view-compare').classList.contains('active')) {{
    const c1 = document.getElementById('cmp-canvas').getContext('2d');
    c1.imageSmoothingEnabled = false; c1.drawImage(stage, 0, 0);
    const c2 = document.getElementById('cmp-side-canvas').getContext('2d');
    c2.imageSmoothingEnabled = false; c2.drawImage(stage, 0, 0);
  }}
  requestAnimationFrame(loop);
}}

// Load assets
for (const k of keys) {{
  const img = new Image();
  img.onload = () => {{
    loadedCount++;
    if (loadedCount === keys.length) {{
      for (let i = 0; i < 40; i++) stepFire(1 / 15);
      document.getElementById('ast-walk-sheet').src = ASSETS.char_walk_sheet;
      document.getElementById('ast-sit-sheet').src = ASSETS.char_sit_transition_sheet;
      document.getElementById('ast-char-sit').src = ASSETS.character_sitting;
      document.getElementById('ast-char-stand').src = ASSETS.character_standing;
      document.getElementById('ast-char-side').src = ASSETS.character_side_idle;
      document.getElementById('ast-chair').src = ASSETS.armchair;
      document.getElementById('ast-lamp').src = ASSETS.chandelier;
      document.getElementById('ast-room-empty').src = ASSETS.room_empty;
      document.getElementById('cmp-ref-img').src = ASSETS.ref;
      document.getElementById('cmp-side-ref').src = ASSETS.ref;
      document.getElementById('manifest-view').textContent = JSON.stringify(MANIFEST, null, 2);
      applyZoom();
      requestAnimationFrame(loop);
    }}
  }};
  img.src = ASSETS[k];
  images[k] = img;
}}

// Tabs
function switchTab(name) {{
  ['room','compare','assets'].forEach(t => {{
    document.getElementById('tab-' + t).classList.toggle('active', t === name);
    document.getElementById('view-' + t).classList.toggle('active', t === name);
  }});
}}
document.getElementById('tab-room').onclick = () => switchTab('room');
document.getElementById('tab-compare').onclick = () => switchTab('compare');
document.getElementById('tab-assets').onclick = () => switchTab('assets');

// Animation Controls
document.getElementById('btn-walk-sit').onclick = () => setMode('walk_in');
document.getElementById('btn-sit-idle').onclick = () => setMode('sit_idle');
document.getElementById('btn-talk').onclick = () => {{
  if (charAnim.mode === 'talk') setMode('sit_idle');
  else {{
    setMode('talk');
    charAnim.dialogText = document.getElementById('inp-line').value.trim();
    charAnim.dialogChars = 0;
  }}
}};
document.getElementById('btn-puff').onclick = () => {{
  if (charAnim.mode !== 'sit_idle' && charAnim.mode !== 'talk') setMode('sit_idle');
  charAnim.puffTimer = 1.2;
}};
document.getElementById('btn-walk-loop').onclick = () => setMode('walk_loop');
document.getElementById('btn-speak').onclick = () => {{
  setMode('talk');
  charAnim.dialogText = document.getElementById('inp-line').value.trim();
  charAnim.dialogChars = 0;
  charAnim.dialogTimer = 0;
}};
document.getElementById('chk-bubble').onchange = e => state.showBubble = e.target.checked;

// Room controls
document.getElementById('chk-char').onchange = e => state.showChar = e.target.checked;
document.getElementById('chk-fire').onchange = e => state.showFire = e.target.checked;
document.getElementById('chk-glow').onchange = e => state.showGlow = e.target.checked;
document.getElementById('chk-smoke').onchange = e => state.showSmoke = e.target.checked;
document.getElementById('chk-lamp').onchange = e => state.showLamp = e.target.checked;
document.getElementById('chk-grid').onchange = e => state.showGrid = e.target.checked;
document.getElementById('chk-retro').onchange = e => state.retroStep = e.target.checked;
document.getElementById('rng-fire').oninput = e => state.fireIntensity = parseFloat(e.target.value);

const tvLabels = ['Off', 'Static', 'Test Card'];
document.getElementById('btn-tv').onclick = e => {{
  state.tvMode = (state.tvMode + 1) % 3;
  e.target.textContent = tvLabels[state.tvMode];
  e.target.classList.toggle('active', state.tvMode > 0);
}};
document.querySelectorAll('.zoom-btn').forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll('.zoom-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    state.zoom = btn.dataset.zoom;
    applyZoom();
  }};
}});
document.getElementById('btn-snap').onclick = () => {{
  const a = document.createElement('a');
  a.download = 'victorian_study_frame.png';
  a.href = stage.toDataURL('image/png');
  a.click();
}};
document.querySelectorAll('button[data-dl]').forEach(btn => {{
  btn.onclick = () => {{
    const key = btn.dataset.dl;
    const a = document.createElement('a');
    a.download = key + '.png';
    a.href = ASSETS[key];
    a.click();
  }};
}});

// Compare slider
const cmpBox = document.getElementById('cmp-split-wrap');
const cmpClip = document.getElementById('cmp-clip');
const cmpRefImg = document.getElementById('cmp-ref-img');
let dragging = false;
function updateCmp(clientX) {{
  const rect = cmpBox.getBoundingClientRect();
  cmpRefImg.style.width = rect.width + 'px';
  cmpClip.style.width = Math.max(0, Math.min(100, ((clientX - rect.left) / rect.width) * 100)) + '%';
}}
cmpBox.addEventListener('pointerdown', e => {{ dragging = true; updateCmp(e.clientX); }});
window.addEventListener('pointermove', e => {{ if (dragging) updateCmp(e.clientX); }});
window.addEventListener('pointerup', () => {{ dragging = false; }});
document.getElementById('cmp-split-btn').onclick = e => {{
  e.target.classList.add('active'); document.getElementById('cmp-side-btn').classList.remove('active');
  document.getElementById('cmp-split-wrap').style.display = 'block';
  document.getElementById('cmp-side-wrap').style.display = 'none';
}};
document.getElementById('cmp-side-btn').onclick = e => {{
  e.target.classList.add('active'); document.getElementById('cmp-split-btn').classList.remove('active');
  document.getElementById('cmp-split-wrap').style.display = 'none';
  document.getElementById('cmp-side-wrap').style.display = 'grid';
}};

// Keyboard convenience: W=WalkIn, S=Sit, T=Talk, P=Puff
window.addEventListener('keydown', e => {{
  if (document.activeElement.tagName === 'INPUT') return;
  if (e.key === 'w' || e.key === 'W') setMode('walk_in');
  else if (e.key === 's' || e.key === 'S') setMode('sit_idle');
  else if (e.key === 't' || e.key === 'T') document.getElementById('btn-talk').click();
  else if (e.key === 'p' || e.key === 'P') document.getElementById('btn-puff').click();
}});
</script>
</body>
</html>
"""
    return html


def main():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(SCRATCH_DIR, exist_ok=True)

    # 1. Background room layer
    bg = PixelCanvas(W, H)
    draw_walls_and_paneling(bg)
    draw_bookcase(bg)
    draw_pedestal_and_urn(bg)
    draw_curtain(bg)
    draw_mantel_and_fireplace(bg)
    draw_floorboards(bg)
    draw_persian_rug(bg)
    draw_credenza(bg)
    draw_crt_tv(bg)
    bg.save(os.path.join(ASSETS_DIR, 'room_bg.png'))

    # 1b. Foreground far-left curtain slice (character walks cleanly out from behind it!)
    curtain_fg = PixelCanvas(W, H)
    draw_curtain(curtain_fg)
    curtain_fg.save(os.path.join(ASSETS_DIR, 'curtain_fg.png'))

    # 2. Chandelier & empty armchair layers
    lamp = PixelCanvas(W, H)
    draw_chandelier(lamp)
    lamp.save(os.path.join(ASSETS_DIR, 'chandelier.png'))

    chair = PixelCanvas(W, H)
    draw_armchair(chair)
    chair.save(os.path.join(ASSETS_DIR, 'armchair.png'))

    # 3. Upgraded Gentleman sprites & animation sheets built from Pasted image.png!
    rig = build_sprite_sheets()
    anchor = rig['anchor']
    rig['sitting'].save(os.path.join(ASSETS_DIR, 'character_sitting.png'))
    rig['shadow'].save(os.path.join(ASSETS_DIR, 'character_shadow.png'))
    rig['stand_front'].save(os.path.join(ASSETS_DIR, 'character_standing.png'))
    rig['side_idle'].save(os.path.join(ASSETS_DIR, 'character_side_idle.png'))
    rig['walk_sheet'].save(os.path.join(ASSETS_DIR, 'char_walk_sheet.png'))
    rig['sit_sheet'].save(os.path.join(ASSETS_DIR, 'char_sit_transition_sheet.png'))

    # 4. Composite empty room & preview
    room_empty = PixelCanvas(W, H)
    room_empty.alpha_composite(bg)
    room_empty.alpha_composite(chair)
    room_empty.alpha_composite(lamp)
    room_empty.save(os.path.join(ASSETS_DIR, 'room_empty.png'))

    full = PixelCanvas(W, H)
    full.alpha_composite(bg)
    make_static_fire_preview(full)
    full.alpha_composite(chair)
    full.alpha_composite(rig['shadow'], anchor['room_x'], anchor['room_y'])
    full.alpha_composite(rig['sitting'], anchor['room_x'], anchor['room_y'])
    full.alpha_composite(lamp)
    full.save(os.path.join(ASSETS_DIR, 'room_preview.png'))

    # 5. Manifest JSON
    manifest = {
        'canvas_size': {'width': W, 'height': H},
        'aspect_ratio': '16:9',
        'layers_order': [
            'room_bg.png',
            'procedural_fire (inside fireplace box)',
            'armchair.png',
            'character (animated walk_in -> pause_turn -> sit_down -> live procedural talk/idle)',
            'curtain_fg.png (left entrance occlusion)',
            'chandelier.png',
        ],
        'fireplace': {
            'opening_x0': 166, 'opening_y0': 158, 'opening_x1': 216, 'opening_y1': 217,
            'fire_x0': 168, 'fire_y0': 160, 'fire_x1': 214, 'fire_y1': 212,
        },
        'tv_screen': {'x': 281, 'y': 65, 'width': 129, 'height': 92},
        'character_sitting': anchor,
        'character_standing': {'file': 'character_standing.png', 'width': 52, 'height': 114, 'feet_y': 110},
        'char_walk_sheet': {'file': 'char_walk_sheet.png', 'frames': 8, 'frame_w': 48, 'frame_h': 114, 'walk_speed_px_s': 46},
        'char_sit_transition_sheet': {'file': 'char_sit_transition_sheet.png', 'frames': 6, 'frame_w': 96, 'frame_h': 118, 'room_x': 60, 'room_y': 140},
    }
    with open(os.path.join(ASSETS_DIR, 'manifest.json'), 'w') as f:
        json.dump(manifest, f, indent=2)

    # 6. Build standalone interactive index.html
    ref_small = Image.open(os.path.join(ROOT, 'ref.png')).convert('RGB').resize((W, H), Image.Resampling.LANCZOS)
    layers_b64 = {
        'room_bg': to_b64_png(bg.to_image()),
        'curtain_fg': to_b64_png(curtain_fg.to_image()),
        'armchair': to_b64_png(chair.to_image()),
        'chandelier': to_b64_png(lamp.to_image()),
        'character_shadow': to_b64_png(rig['shadow'].to_image()),
        'character_sitting': to_b64_png(rig['sitting'].to_image()),
        'character_standing': to_b64_png(rig['stand_front'].to_image()),
        'character_side_idle': to_b64_png(rig['side_idle'].to_image()),
        'char_walk_sheet': to_b64_png(rig['walk_sheet'].to_image()),
        'char_sit_transition_sheet': to_b64_png(rig['sit_sheet'].to_image()),
        'room_empty': to_b64_png(room_empty.to_image()),
    }
    html = generate_html(layers_b64, manifest, to_b64_png(ref_small))
    out_html = os.path.join(ROOT, 'index.html')
    with open(out_html, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f'Built assets in {ASSETS_DIR}')
    print(f'Built animated standalone viewer: {out_html} ({len(html)//1024} KB)')


if __name__ == '__main__':
    main()
