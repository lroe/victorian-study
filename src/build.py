"""Build all pixel-art layers, Disney character animation sheets, and standalone animated index.html."""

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
from tv_fullscreen import draw_tv_fullscreen_frame, draw_tv_fullscreen_glass_bg, TV_FS_SCREEN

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


def generate_html(layers_b64, manifest, ref_b64, tv_scene_html=''):
    manifest_json = json.dumps(manifest, indent=2)
    assets_js_lines = ',\n'.join(f'  {k}: "{v}"' for k, v in layers_b64.items())
    tv_scene_js = json.dumps(tv_scene_html).replace('</', '<\\/')
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Victorian Study — Disney-Animated Pixel Art Room &amp; Gentleman</title>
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
    width: 100%; max-width: 1380px; padding: 12px 20px 9px;
    display: flex; flex-wrap: wrap; align-items: center;
    justify-content: space-between; gap: 10px;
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
    width: 245px; max-width: 100%;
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
  /* Live TV broadcast iframe overlay (for the embedded Scene 33 broadcast channel) */
  #tv-scene-layer {{
    position: fixed; left: 0; top: 0; width: 0; height: 0;
    overflow: hidden; display: none; z-index: 30; pointer-events: none;
    background: #0b0d10; will-change: transform, clip-path;
  }}
  #tv-scene-layer iframe {{
    position: absolute; left: 0; top: 0; width: 960px; height: 540px;
    border: 0; transform-origin: 0 0; pointer-events: none; background: #000;
  }}
  #tv-scene-mask {{
    position: fixed; left: 0; top: 0; width: 0; height: 0;
    display: none; z-index: 31; pointer-events: none;
    image-rendering: pixelated;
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
    min-width: 124px; text-align: center;
  }}
  label.chk {{ display: inline-flex; align-items: center; gap: 5px; cursor: pointer; user-select: none; }}
  input[type="checkbox"] {{ accent-color: var(--accent); cursor: pointer; }}
  input[type="range"] {{ accent-color: var(--accent); width: 80px; vertical-align: middle; }}
  .view {{ display: none; width: 100%; }}
  .view.active {{ display: flex; flex-direction: column; gap: 10px; align-items: center; }}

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
    <span class="badge">Disney Walk &bull; Sit Transition &bull; Layered Puppet Talk</span>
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
    <div class="controls anim-bar">
      <div class="ctrl-group">
        <span style="color:var(--muted); font-size:11px;">CAM:</span>
        <button id="cam-main" class="cam-btn active" title="Full room (Key: 1)">1 Main Room</button>
        <button id="cam-tv" class="cam-btn" title="Slow camera push-in to fullscreen silver CRT (Key: 2)">2 TV Fullscreen</button>
        <button id="cam-avatar" class="cam-btn" title="Close-up on avatar &amp; fireplace (Key: 3)">3 Avatar + Fire</button>
      </div>
      <div class="ctrl-group">
        <button id="btn-walk-sit" class="primary">&#9654; Walk In &amp; Sit</button>
        <button id="btn-sit-idle">Sit &amp; Relax</button>
        <button id="btn-talk">Talk</button>
        <button id="btn-walk-loop">Walk Loop</button>
        <span class="state-pill" id="state-pill">STATE: RELAXED IDLE</span>
      </div>
      <div class="ctrl-group">
        <input type="text" id="inp-line" value="Ah, nothing beats a warm hearth and a good story." placeholder="Type dialog line..." />
        <button id="btn-speak">Speak</button>
        <label class="chk"><input type="checkbox" id="chk-bubble" checked> Bubble</label>
      </div>
    </div>

    <div class="controls">
      <div class="ctrl-group">
        <label class="chk"><input type="checkbox" id="chk-char" checked> Character</label>
        <label class="chk"><input type="checkbox" id="chk-fire" checked> Procedural Fire</label>
        <label class="chk"><input type="checkbox" id="chk-glow" checked> Firelight Flicker</label>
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
        <div class="card-cap">Disney 8-Frame Walk Cycle Sheet (416 &times; 122 px &bull; Contact &rarr; Down &rarr; Pass &rarr; Up)</div>
        <div class="checker"><img id="ast-walk-sheet" style="width:832px; max-width:none;" alt="Walk sheet" /></div>
        <div class="asset-meta"><span>8 frames &times; 52&times;122 px</span><span>Squash/stretch, heel-toe roll, coat tail drag</span></div>
        <button data-dl="char_walk_sheet">Download char_walk_sheet.png</button>
      </div>
      <div class="asset-card wide">
        <div class="card-cap">Disney 6-Frame Sit-Down Transition Sheet (600 &times; 124 px)</div>
        <div class="checker"><img id="ast-sit-sheet" style="width:900px; max-width:none;" alt="Sit transition" /></div>
        <div class="asset-meta"><span>6 frames &times; 100&times;124 px</span><span>Arrive &rarr; Anticipate &rarr; Lean &rarr; Squash &rarr; Cross Leg</span></div>
        <button data-dl="char_sit_transition_sheet">Download char_sit_transition_sheet.png</button>
      </div>
      <div class="asset-card">
        <div class="card-cap">Gentleman — Sitting Relaxed</div>
        <div class="checker"><img id="ast-char-sit" style="width:200px;" alt="Sitting" /></div>
        <div class="asset-meta"><span>100 &times; 124 px</span><span>Anchor: (58, 134)</span></div>
        <button data-dl="character_sitting">Download character_sitting.png</button>
      </div>
      <div class="asset-card">
        <div class="card-cap">Gentleman — Standing Front Idle</div>
        <div class="checker"><img id="ast-char-stand" style="width:128px;" alt="Standing" /></div>
        <div class="asset-meta"><span>54 &times; 122 px</span><span>Bigger sculpted head &amp; hair</span></div>
        <button data-dl="character_standing">Download character_standing.png</button>
      </div>
      <div class="asset-card">
        <div class="card-cap">Gentleman — Side Profile Idle</div>
        <div class="checker"><img id="ast-char-side" style="width:120px;" alt="Side idle" /></div>
        <div class="asset-meta"><span>52 &times; 122 px</span><span>No pipe / clean chin</span></div>
        <button data-dl="character_side_idle">Download character_side_idle.png</button>
      </div>
      <div class="asset-card">
        <div class="card-cap">Fixed Wingback Armchair (Empty)</div>
        <div class="checker"><img id="ast-chair" style="width:100%;" alt="Chair" /></div>
        <div class="asset-meta"><span>480 &times; 270 px</span><span>Symmetrical rolled scrolls</span></div>
        <button data-dl="armchair">Download armchair.png</button>
      </div>
      <div class="asset-card">
        <div class="card-cap">Tiffany Chandelier Layer</div>
        <div class="checker"><img id="ast-lamp" style="width:100%;" alt="Lamp" /></div>
        <div class="asset-meta"><span>480 &times; 270 px</span><span>Transparent PNG</span></div>
        <button data-dl="chandelier">Download chandelier.png</button>
      </div>
      <div class="asset-card">
        <div class="card-cap">Fullscreen Silver CRT Bezel Frame</div>
        <div class="checker"><img id="ast-tv-fs" style="width:100%;" alt="TV Fullscreen Frame" /></div>
        <div class="asset-meta"><span>480 &times; 270 px</span><span>Port of fullscreen.html bezel &bull; 440&times;246 cavity</span></div>
        <button data-dl="tv_frame_fullscreen">Download tv_frame_fullscreen.png</button>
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

<!-- Live scene broadcast overlay: sits above the TV glass and under the fullscreen bezel mask -->
<div id="tv-scene-layer"><iframe id="tv-scene-frame" title="Scene 33 TV Broadcast" scrolling="no" tabindex="-1"></iframe></div>
<img id="tv-scene-mask" alt="" />

<script>
const W = 480, H = 270;
const TV_SCENE_HTML = {tv_scene_js};
const MANIFEST = {manifest_json};
const ASSETS = {{
{assets_js_lines},
  ref: "{ref_b64}",
}};

const images = {{}};
let loadedCount = 0;
const keys = Object.keys(ASSETS);

const stage = document.getElementById('stage');
const ctx = stage.getContext('2d', {{ alpha: false }});
ctx.imageSmoothingEnabled = false;

// Offscreen full-room buffer so Camera Mode 3 (Avatar + Fire) crops razor-sharp live pixels!
const roomBuf = document.createElement('canvas');
roomBuf.width = W; roomBuf.height = H;
const rctx = roomBuf.getContext('2d', {{ alpha: false }});
rctx.imageSmoothingEnabled = false;

// Offscreen 192x108 live TV buffer (exact 1x in the room, crisp 2x in TV Focus camera!)
const TV_W = 192, TV_H = 108;
const tvBuf = document.createElement('canvas');
tvBuf.width = TV_W; tvBuf.height = TV_H;
const tctx = tvBuf.getContext('2d');
tctx.imageSmoothingEnabled = false;
let tvNoiseTick = -1;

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
function spawnSpark() {{
  sparks.push({{
    x: fireBox.fire_x0 + 8 + Math.random() * (FW - 16),
    y: fireBox.fire_y1 - 8 - Math.random() * 12,
    vx: (Math.random() - 0.5) * 8, vy: -(16 + Math.random() * 24),
    life: 0.6 + Math.random() * 0.9, age: 0, phase: Math.random() * 6.28,
  }});
}}

const state = {{
  showChar: true, showFire: true, showGlow: true,
  showLamp: true, showGrid: false, retroStep: true, fireIntensity: 1.0,
  tvMode: 0, zoom: 'fit', showBubble: true,
}};

// ---- DISNEY-PRINCIPLE LAYERED PUPPET ANIMATION STATE MACHINE ----
const SX = MANIFEST.character_sitting.room_x; // 58
const SY = MANIFEST.character_sitting.room_y; // 134
const charAnim = {{
  mode: 'sit_idle',
  modeTime: 0,
  walkX: -30,
  walkPhase: 0,
  sitFrame: 0,
  // Talking / Expression / Gesture channels (swaps actual high-detail PNG puppet layers!)
  dialogText: '',
  dialogChars: 0,
  dialogTimer: 0,
  headState: 'idle',    // idle | smile | blink | talk1 | talk2
  lapArmUp: false,      // lap hand -> conversational chest gesture
  restArmUp: false,     // armrest hand -> open conversational gesture
  blinkTimer: 2.4,
  isBlinking: false,
  gestureTimer: 2.2,
  // Calm occasional foot shift (rests motionless most of the time!)
  footShiftTimer: 6.5,
  footShiftActive: 0,
  // Secondary motion & overlapping action offsets (integer pixel crispness!)
  breathOff: 0,
  headLagY: 0,
  lapLagY: 0,
  restLagY: 0,
  shinFrame: 1,         // 0=tucked, 1=neutral, 2=extended (pivots cleanly from knee only!)
}};

function setMode(m) {{
  charAnim.mode = m;
  charAnim.modeTime = 0;
  if (m === 'walk_in') {{
    charAnim.walkX = -30;
    charAnim.walkPhase = 0;
    charAnim.sitFrame = 0;
    charAnim.dialogChars = 0;
  }} else if (m === 'walk_loop') {{
    charAnim.walkX = 36;
    charAnim.walkPhase = 0;
  }} else if (m === 'sit_idle') {{
    charAnim.lapArmUp = false;
    charAnim.restArmUp = false;
    charAnim.headState = 'smile';
  }} else if (m === 'talk') {{
    charAnim.gestureTimer = 0.25;
  }}
  updateAnimButtons();
}}

function updateAnimButtons() {{
  const labels = {{
    walk_in: 'STATE: WALKING IN',
    pause_turn: 'STATE: PIVOTING',
    sit_down: 'STATE: SITTING DOWN',
    sit_idle: 'STATE: RELAXED IDLE',
    talk: 'STATE: TALKING',
    walk_loop: 'STATE: WALK LOOP',
  }};
  document.getElementById('state-pill').textContent = labels[charAnim.mode] || charAnim.mode;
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
}}

function stepCharacter(dt) {{
  const a = charAnim;
  a.modeTime += dt;

  // Natural calm blinking (infrequent so eyes feel poised and steady!)
  a.blinkTimer -= dt;
  if (a.blinkTimer <= 0) {{
    if (!a.isBlinking) {{ a.isBlinking = true; a.blinkTimer = 0.12; }}
    else {{ a.isBlinking = false; a.blinkTimer = 4.6 + Math.random() * 3.2; }}
  }}

  if (a.mode === 'walk_in') {{
    a.walkX += 46 * dt;
    a.walkPhase += dt * 7.8; // brisk relaxed gentleman cadence through Contact->Down->Pass->Up!
    if (a.walkX >= 72) {{
      a.walkX = 72;
      setMode('pause_turn');
    }}
  }} else if (a.mode === 'walk_loop') {{
    a.walkX += 46 * dt;
    a.walkPhase += dt * 7.8;
    if (a.walkX > 495) a.walkX = -38;
  }} else if (a.mode === 'pause_turn') {{
    if (a.modeTime >= 0.30) setMode('sit_down');
  }} else if (a.mode === 'sit_down') {{
    // Disney weighted timing: fast descent -> cushion squash hold -> smooth leg-cross settle!
    const t = a.modeTime;
    if (t < 0.18) a.sitFrame = 1;       // Anticipation pivot
    else if (t < 0.38) a.sitFrame = 2;  // Forward lean descent
    else if (t < 0.56) a.sitFrame = 3;  // Reach back onto scroll
    else if (t < 0.80) a.sitFrame = 4;  // Cushion squash & lift leg!
    else a.sitFrame = 5;                // Relaxed C-curve settle!
    if (t >= 1.05) {{
      setMode('talk');
      a.dialogText = document.getElementById('inp-line').value.trim();
      a.dialogChars = 0;
      a.dialogTimer = 0;
    }}
  }} else {{
    // SEATED PUPPET — calm, composed gentleman breathing & rare subtle foot shift!
    const bPhase = simTime * 1.25;
    a.breathOff = Math.sin(bPhase) > 0.62 ? -1 : 0;
    // Head lags slightly behind chest breathing for relaxed calm weight
    a.headLagY = Math.sin(bPhase - 0.75) > 0.68 ? -1 : 0;

    // Crossed foot stays COMPLETELY STILL most of the time — shifts gently only once every ~7-11s!
    if (a.footShiftActive > 0) {{
      a.footShiftActive -= dt;
      a.shinFrame = 2;
      if (a.footShiftActive <= 0) {{
        a.shinFrame = 1;
        a.footShiftTimer = 7.0 + Math.random() * 4.5;
      }}
    }} else {{
      a.shinFrame = 1;
      a.footShiftTimer -= dt;
      if (a.footShiftTimer <= 0) {{
        a.footShiftActive = 1.0 + Math.random() * 0.5;
      }}
    }}

    if (a.mode === 'talk') {{
      // Calm, measured gentleman speaking rhythm with natural thoughtful pauses
      const syl = Math.sin(simTime * 9.5) + 0.5 * Math.sin(simTime * 15.2) + 0.45 * Math.cos(simTime * 3.4);
      const speaking = Math.sin(simTime * 1.15) > -0.42;
      if (a.isBlinking) a.headState = 'blink';
      else if (speaking) a.headState = syl > 0.85 ? 'talk2' : (syl > 0.05 ? 'talk1' : 'idle');
      else a.headState = 'smile';

      // Rare, slow composed hand gestures — mostly hands resting comfortably!
      a.gestureTimer -= dt;
      if (a.gestureTimer <= 0) {{
        a.gestureTimer = 2.4 + Math.random() * 2.2;
        const pick = Math.random();
        if (pick < 0.45) {{
          a.lapArmUp = false; a.restArmUp = false;
        }} else if (pick < 0.70) {{
          a.lapArmUp = true; a.restArmUp = false;
        }} else if (pick < 0.92) {{
          a.lapArmUp = false; a.restArmUp = true;
        }} else {{
          a.lapArmUp = true; a.restArmUp = true;
        }}
      }}
      // Shoulder stays 100% locked to chest while arm swaps cleanly to gesturing elbow pose!
      a.lapLagY = 0;
      a.restLagY = 0;

      if (a.dialogText && a.dialogChars < a.dialogText.length) {{
        a.dialogTimer += dt;
        if (a.dialogTimer >= 0.058) {{ a.dialogTimer = 0; a.dialogChars++; }}
      }}
    }} else {{
      // Calm relaxed idle (warm smile + occasional blink + gentle breathing!)
      a.headState = a.isBlinking ? 'blink' : (Math.sin(simTime * 0.55) > 0.15 ? 'smile' : 'idle');
      a.lapArmUp = false; a.restArmUp = false;
      a.lapLagY = 0; a.restLagY = 0;
    }}
  }}
  updateAnimButtons();
}}

function drawLayeredSeatedPuppet(skipNativeHead) {{
  const a = charAnim;
  const by = a.breathOff;
  const hy = by + a.headLagY;

  // Contact shadow deep into armchair & rug
  ctx.drawImage(images.seat_shadow, SX, SY);
  // 1. Back / supporting leg (planted solidly on Persian rug!)
  ctx.drawImage(images.seat_leg_back, SX, SY);
  // 2. Head tucked seamlessly behind open shirt collar (skipped in HD Avatar+Fire mode so ZERO double-layer!)
  if (!skipNativeHead) {{
    const headImg = images['seat_head_' + a.headState] || images.seat_head_idle;
    ctx.drawImage(headImg, SX, SY + hy);
  }}
  // 3. Reclining C-curve velvet torso (subtle breath!)
  ctx.drawImage(images.seat_torso, SX, SY + by);
  // 4a. Crossed foreground THIGH — 100% LOCKED to hip underneath jacket skirt!
  ctx.drawImage(images.seat_leg_cross_thigh, SX, SY);
  // 4b. Swinging lower SHIN + shoe — pivots cleanly from KNEE ONLY (zero broken-toy hip slide!)
  const shinImg = images['seat_leg_cross_shin_' + a.shinFrame] || images.seat_leg_cross_shin_1;
  ctx.drawImage(shinImg, SX, SY);
  // 5. Left arm (viewer-right): real bent elbow on scroll armrest, seamless shoulder blend!
  ctx.drawImage(a.restArmUp ? images.seat_arm_rest_talk : images.seat_arm_rest, SX, SY + by + a.restLagY);
  // 6. Right arm (viewer-left): relaxed elbow on ribs, hand resting on lap / gesturing!
  ctx.drawImage(a.lapArmUp ? images.seat_arm_lap_talk : images.seat_arm_lap, SX, SY + by + a.lapLagY);
}}

function drawSpeechBubble(text) {{
  if (!state.showBubble || !text || charAnim.mode !== 'talk') return;
  const shown = text.slice(0, charAnim.dialogChars);
  if (!shown) return;
  ctx.save();
  ctx.font = 'bold 8px monospace';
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
  const bx = Math.max(8, Math.min(W - bw - 8, 91 - Math.floor(bw * 0.35)));
  const by = Math.max(8, 128 - bh);
  ctx.fillStyle = '#18100c';
  ctx.fillRect(bx - 1, by - 1, bw + 2, bh + 2);
  ctx.fillRect(bx + 26, by + bh, 7, 4);
  ctx.fillStyle = '#f2e6cf';
  ctx.fillRect(bx, by, bw, bh);
  ctx.fillRect(bx + 27, by + bh - 1, 5, 3);
  ctx.fillStyle = '#b89f76';
  ctx.fillRect(bx, by + bh - 1, bw, 1);
  ctx.fillStyle = '#1f120b';
  lines.forEach((ln, i) => ctx.fillText(ln, bx + 6, by + 11 + i * 10));
  ctx.restore();
}}

function drawGrateBarsOverlay() {{
  ctx.fillStyle = '#181416';
  ctx.fillRect(169, 204, 44, 1); ctx.fillRect(169, 214, 44, 1);
  for (let gx = 171; gx < 212; gx += 5) {{
    ctx.fillStyle = '#1d191b'; ctx.fillRect(gx, 204, 2, 11);
    ctx.fillStyle = '#733018'; ctx.fillRect(gx + 1, 206, 1, 3);
    ctx.fillStyle = '#de6221'; ctx.fillRect(gx + 1, 209, 1, 2);
  }}
}}

function drawFirelightFlicker(pulse) {{
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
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
  gGlow(272, 138, 36, 255, 145, 58, 0.075 * inten);
  ctx.restore();
}}

function drawChandelierGlow() {{
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const g = ctx.createRadialGradient(113, 76, 4, 113, 98, 66);
  g.addColorStop(0, 'rgba(240, 218, 122, 0.18)');
  g.addColorStop(0.5, 'rgba(170, 152, 62, 0.08)');
  g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = g;
  ctx.fillRect(46, 30, 136, 140);
  ctx.restore();
}}

function drawCandleFlames() {{
  if (!state.showFire) return;
  [155, 227].forEach((cx, i) => {{
    const flick = Math.sin(simTime * 10.2 + i * 2.4) * 0.6 + Math.cos(simTime * 17.5 + i) * 0.4;
    const tipX = cx + (flick > 0.35 ? 1 : (flick < -0.35 ? -1 : 0));
    const h = flick > 0.2 ? 5 : 4;
    // Soft warm amber halo
    if (state.showGlow) {{
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      const g = ctx.createRadialGradient(cx, 112, 1, cx, 112, 14);
      g.addColorStop(0, 'rgba(255, 195, 85, 0.30)');
      g.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = g;
      ctx.fillRect(cx - 14, 98, 28, 28);
      ctx.restore();
    }}
    // Crisp tiny pixel taper flame
    ctx.fillStyle = '#e85f14';
    ctx.fillRect(cx - 1, 112, 3, 2);
    ctx.fillStyle = '#ffbe3d';
    ctx.fillRect(cx, 114 - h, 1, h);
    ctx.fillRect(tipX, 114 - h, 1, 2);
    ctx.fillStyle = '#fff6c4';
    ctx.fillRect(cx, 112, 1, 2);
  }});
}}

function drawTvSlide(t) {{
  // Clean 16:9 broadcast slide at native 192x108 (crisp 2x pixels in TV Focus!)
  t.fillStyle = '#16212a';
  t.fillRect(0, 0, TV_W, TV_H);
  // subtle vignette bands
  t.fillStyle = '#1c2a34';
  t.fillRect(0, 0, TV_W, 6);
  t.fillStyle = '#e89b3c';
  t.fillRect(10, 10, TV_W - 20, 2);
  t.fillStyle = '#f2e8d5';
  t.font = 'bold 12px monospace';
  t.fillText('PRESENTATION DECK', 12, 29);
  t.fillStyle = '#e89b3c';
  t.font = 'bold 8px monospace';
  t.fillText('CH 03', TV_W - 46, 29);
  t.fillStyle = '#9bb5bf';
  t.font = '8px monospace';
  t.fillText('\u2022 Exact 16:9 CRT Canvas', 14, 45);
  t.fillText('\u2022 2x Pixel-Crisp TV Focus', 14, 57);
  // crisp mini bar chart
  const bars = [16, 26, 20, 34, 28];
  bars.forEach((bh, i) => {{
    t.fillStyle = i === 3 ? '#e89b3c' : '#4a8599';
    t.fillRect(24 + i * 30, 98 - bh, 18, bh);
    t.fillStyle = i === 3 ? '#f6c37a' : '#6fa7ba';
    t.fillRect(24 + i * 30, 98 - bh, 18, 1);
  }});
  t.fillStyle = '#394f59';
  t.fillRect(12, 98, TV_W - 24, 1);
  // footer broadcast strip (static accent + tiny pulsing live dot)
  t.fillStyle = '#22323c';
  t.fillRect(0, 101, TV_W, 7);
  t.fillStyle = '#e89b3c';
  t.fillRect(12, 104, 18, 1);
  t.fillStyle = '#4a8599';
  t.fillRect(34, 104, 54, 1);
  t.fillStyle = '#2f434f';
  t.fillRect(92, 104, TV_W - 104, 1);
  if (Math.sin(simTime * 4.2) > 0) {{
    t.fillStyle = '#ff5b2e';
    t.fillRect(TV_W - 8, 103, 2, 2);
  }}
}}

function drawTvStatic(t) {{
  const tick = Math.floor(simTime * 15);
  if (tick !== tvNoiseTick) {{
    tvNoiseTick = tick;
    t.fillStyle = '#0b0c0c';
    t.fillRect(0, 0, TV_W, TV_H);
    for (let y = 0; y < TV_H; y += 2) {{
      for (let x = 0; x < TV_W; x += 2) {{
        const r = Math.random();
        const v = r > 0.62 ? 150 + Math.floor(Math.random() * 100) : (r > 0.25 ? 55 + Math.floor(Math.random() * 80) : 12 + Math.floor(Math.random() * 35));
        t.fillStyle = `rgb(${{v}},${{v + (Math.random() < 0.2 ? 8 : 0)}},${{v}})`;
        t.fillRect(x, y, 2, 2);
      }}
    }}
  }}
  // rolling vertical-hold tear band
  const rollY = Math.floor(((simTime * 74) % (TV_H + 24)) - 12);
  t.fillStyle = 'rgba(255,255,255,0.22)';
  t.fillRect(0, rollY, TV_W, 5);
  t.fillStyle = 'rgba(0,0,0,0.28)';
  t.fillRect(0, rollY + 5, TV_W, 3);
  t.fillStyle = 'rgba(255,255,255,0.10)';
  t.fillRect(0, rollY - 3, TV_W, 2);
}}

function drawTvTestCard(t) {{
  // Classic illustrated VICTORIA test card, hand-drawn at 192x108
  t.fillStyle = '#20262a';
  t.fillRect(0, 0, TV_W, TV_H);
  // main colour bars (top 62 rows)
  const bars = ['#cfcfcf', '#cfcf32', '#32cfcf', '#32cf32', '#cf32cf', '#cf3232', '#3232cf'];
  const bw = TV_W / bars.length;
  bars.forEach((c, i) => {{
    t.fillStyle = c;
    t.fillRect(Math.round(i * bw), 0, Math.ceil(bw), 62);
  }});
  // reversed narrow chroma strip
  const rev = ['#3232cf', '#111114', '#cf32cf', '#111114', '#32cfcf', '#111114', '#cfcfcf'];
  rev.forEach((c, i) => {{
    t.fillStyle = c;
    t.fillRect(Math.round(i * bw), 62, Math.ceil(bw), 7);
  }});
  // staircase / pluge row
  const steps = ['#111114', '#2c2c30', '#515157', '#77777d', '#a0a0a6', '#c9c9cf', '#ffffff'];
  const sw = TV_W / steps.length;
  steps.forEach((c, i) => {{
    t.fillStyle = c;
    t.fillRect(Math.round(i * sw), 69, Math.ceil(sw), 9);
  }});
  // bottom band with pulsing sweep
  t.fillStyle = '#171b1e';
  t.fillRect(0, 78, TV_W, 30);
  // centre reticle: circle + crosshair + centre box
  const cx = TV_W / 2, cy = 47;
  t.strokeStyle = 'rgba(14,14,16,0.88)';
  t.lineWidth = 2;
  t.beginPath(); t.arc(cx, cy, 33, 0, Math.PI * 2); t.stroke();
  t.lineWidth = 1;
  t.beginPath(); t.arc(cx, cy, 23, 0, Math.PI * 2); t.stroke();
  t.beginPath(); t.moveTo(cx, 2); t.lineTo(cx, 78); t.stroke();
  t.beginPath(); t.moveTo(cx - 58, cy); t.lineTo(cx + 58, cy); t.stroke();
  // diagonal resolution wedges in corners
  t.strokeStyle = 'rgba(255,255,255,0.55)';
  for (let k = 0; k < 4; k++) {{
    t.beginPath(); t.moveTo(cx - 34 - k * 3, cy - 30); t.lineTo(cx - 34 - k * 3, cy + 30); t.stroke();
    t.beginPath(); t.moveTo(cx + 34 + k * 3, cy - 30); t.lineTo(cx + 34 + k * 3, cy + 30); t.stroke();
  }}
  // centre station ident plate
  t.fillStyle = '#111416';
  t.fillRect(cx - 28, cy - 5, 56, 11);
  t.fillStyle = '#e89b3c';
  t.font = 'bold 9px monospace';
  t.textAlign = 'center';
  t.fillText('VICTORIA', cx, cy + 3);
  t.textAlign = 'left';
  // bottom band labels
  t.fillStyle = '#d8cfae';
  t.font = 'bold 9px monospace';
  t.fillText('TEST CARD', 8, 93);
  t.fillStyle = '#8fa3ad';
  t.font = '8px monospace';
  t.fillText('16:9  \u2022  480i', 8, 103);
  t.textAlign = 'right';
  t.fillStyle = '#e89b3c';
  t.fillText('CH 03', TV_W - 8, 93);
  t.fillStyle = '#8fa3ad';
  t.fillText(Math.floor(simTime * 1.0).toString().padStart(2, '0') + ':' + String(Math.floor((simTime * 60) % 60)).padStart(2, '0'), TV_W - 8, 103);
  t.textAlign = 'left';
  // sweeping sync pulse along bottom
  t.fillStyle = '#39454b';
  t.fillRect(0, 78, TV_W, 1);
}}

function drawTvSceneCard(t) {{
  // Underlay card for the live Scene 33 broadcast (iframe overlays this with the real scene)
  t.fillStyle = '#0d1014';
  t.fillRect(0, 0, TV_W, TV_H);
  t.fillStyle = '#1b222b';
  t.fillRect(0, 0, TV_W, 26);
  t.fillStyle = '#e3b252';
  t.font = 'bold 11px monospace';
  t.fillText('CH 33  \u2022  LIVE', 10, 18);
  t.fillStyle = '#f6eed9';
  t.font = 'bold 13px monospace';
  t.fillText('SCENE 33', 12, 54);
  t.fillStyle = '#a0918b';
  t.font = '9px monospace';
  t.fillText('NOT EVEN CLOSE — THE OPTIMISM CRACK', 12, 68);
}}

function renderTvBuffer() {{
  if (state.tvMode === 0) return;
  tctx.save();
  tctx.globalAlpha = 1;
  if (state.tvMode === 1) drawTvSlide(tctx);
  else if (state.tvMode === 2) drawTvStatic(tctx);
  else if (state.tvMode === 4) drawTvSceneCard(tctx);
  else drawTvTestCard(tctx);
  tctx.restore();
  // subtle raster scanlines (1 logical px every other row)
  tctx.fillStyle = 'rgba(0, 0, 0, 0.16)';
  for (let y = 1; y < TV_H; y += 2) tctx.fillRect(0, y, TV_W, 1);
}}

function drawTvGlassGlare(sx, sy, sw, sh, radius) {{
  ctx.save();
  ctx.beginPath(); ctx.roundRect(sx, sy, sw, sh, radius); ctx.clip();
  ctx.fillStyle = 'rgba(236, 244, 234, 0.075)';
  ctx.beginPath();
  ctx.moveTo(sx + sw * 0.05, sy); ctx.lineTo(sx + sw * 0.20, sy);
  ctx.lineTo(sx + sw * 0.03, sy + sh); ctx.lineTo(sx - sw * 0.12, sy + sh);
  ctx.closePath(); ctx.fill();
  ctx.fillStyle = 'rgba(236, 244, 234, 0.045)';
  ctx.beginPath();
  ctx.moveTo(sx + sw * 0.25, sy); ctx.lineTo(sx + sw * 0.285, sy);
  ctx.lineTo(sx + sw * 0.115, sy + sh); ctx.lineTo(sx + sw * 0.08, sy + sh);
  ctx.closePath(); ctx.fill();
  ctx.restore();
}}

function drawTvOverlay() {{
  if (state.tvMode === 0) return;
  const {{ x: sx, y: sy, width: sw, height: sh }} = MANIFEST.tv_screen;
  ctx.save();
  ctx.beginPath(); ctx.roundRect(sx, sy, sw, sh, 4); ctx.clip();
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(tvBuf, 0, 0, TV_W, TV_H, sx, sy, sw, sh);
  ctx.restore();
  drawTvGlassGlare(sx, sy, sw, sh, 4);
  ctx.fillStyle = '#ff5b2e'; ctx.fillRect(454, 166, 2, 2);
}}

function renderTvFullscreenTo(g) {{
  const fs = MANIFEST.tv_fullscreen_screen;
  // Unlit convex CRT glass OR active live TV picture inside the curved cavity
  if (state.tvMode === 0) {{
    g.drawImage(images.tv_fullscreen_glass, 0, 0);
  }} else {{
    g.imageSmoothingEnabled = false;
    g.drawImage(tvBuf, 0, 0, TV_W, TV_H, fs.x, fs.y, fs.width, fs.height);
  }}
  // Ported fullscreen.html brushed-silver bezel (cavity is transparent + baked glass glare)
  g.drawImage(images.tv_frame_fullscreen, 0, 0);
  g.imageSmoothingEnabled = false;
}}

// ---- CAMERA RIG: full room / avatar+fire crop / fullscreen TV with slow push-in ----
const tvFullBuf = document.createElement('canvas');
tvFullBuf.width = W; tvFullBuf.height = H;
const tvfctx = tvFullBuf.getContext('2d', {{ alpha: false }});
tvfctx.imageSmoothingEnabled = false;

const CAM_AVATAR = () => {{
  const c = MANIFEST.camera_avatar_crop;
  return {{ x: c.x, y: c.y, w: c.width, h: c.height }};
}};
const CAM_TV = () => {{
  // Zoom target in ROOM coords chosen so the room TV's 192x108 glass maps EXACTLY onto the
  // fullscreen bezel's cavity (20,12,440,246): the TV content stays put while the room's own
  // silver bezel swells to the stage edges and sharpens into the fullscreen bezel.
  const t = MANIFEST.tv_screen, cav = MANIFEST.tv_fullscreen_screen;
  const w = t.width * W / cav.width;
  const h = t.height * H / cav.height;
  return {{ x: t.x - cav.x * w / W, y: t.y - cav.y * h / H, w: w, h: h }};
}};
const CAM_MAIN = () => ({{ x: 0, y: 0, w: W, h: H }});

const cam = {{
  mode: 'main',                               // target / highlighted mode
  view: {{ x: 0, y: 0, w: W, h: H }},         // current room crop
  tvBlend: 0,                                 // 0..1 fullscreen TV composite weight
  busy: false,
  t: 0, dur: 1,
  from: null, to: null, tvFrom: 0, tvTo: 0,
}};

function easeInOutCubic(t) {{ return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }}
function easeInOutSine(t) {{ return 0.5 - 0.5 * Math.cos(Math.PI * t); }}
function lerpRect(a, b, t) {{
  return {{ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, w: a.w + (b.w - a.w) * t, h: a.h + (b.h - a.h) * t }};
}}
// Smooth liquid-silk TV push-in: zoom reaches full bezel at 92%, silver grain crossfades smoothly from 58%..96%
function camRectSpan() {{ return (cam.tvTo > cam.tvFrom + 0.001) ? 0.92 : 1.0; }}
function camViewAt(p) {{
  const span = camRectSpan();
  return lerpRect(cam.from, cam.to, easeInOutCubic(Math.min(1, p / span)));
}}
function camBlendAt(p) {{
  if (cam.tvTo > cam.tvFrom) {{
    const s = Math.max(0, Math.min(1, (p - 0.58) / 0.38));
    return cam.tvFrom + (cam.tvTo - cam.tvFrom) * easeInOutSine(s);
  }}
  if (cam.tvTo < cam.tvFrom) {{
    const s = Math.min(1, p / 0.36);
    return cam.tvFrom + (cam.tvTo - cam.tvFrom) * easeInOutSine(s);
  }}
  return cam.tvTo;
}}
function stepCamera(dt) {{
  if (!cam.busy) return;
  cam.t = Math.min(1, cam.t + dt / cam.dur);
  cam.view = camViewAt(cam.t);
  cam.tvBlend = camBlendAt(cam.t);
  if (cam.t >= 1) {{
    cam.busy = false;
    cam.view = cam.to;
    cam.tvBlend = cam.tvTo;
  }}
}}

function drawAvatarBubble() {{
  // Crisp native-resolution speech bubble placed top-right, tail pointing at the avatar
  if (!(state.showBubble && charAnim.dialogText && charAnim.mode === 'talk')) return;
  const shown = charAnim.dialogText.slice(0, charAnim.dialogChars);
  if (!shown) return;
  ctx.save();
  ctx.font = 'bold 10px monospace';
  const words = shown.split(' ');
  const lines = []; let cur = '';
  for (const w of words) {{
    if ((cur + ' ' + w).trim().length <= 24) cur = (cur + ' ' + w).trim();
    else {{ lines.push(cur); cur = w; }}
  }}
  if (cur) lines.push(cur);
  const tw = Math.max(...lines.map(l => l.length)) * 6 + 2;
  const bw = Math.min(190, tw + 18);
  const bh = lines.length * 13 + 11;
  const bx = W - bw - 14, by = 12;
  ctx.fillStyle = '#18100c';
  ctx.fillRect(bx - 2, by - 2, bw + 4, bh + 4);
  ctx.beginPath();
  ctx.moveTo(bx + 1, by + bh - 26); ctx.lineTo(bx - 12, by + bh - 14); ctx.lineTo(bx + 1, by + bh - 6);
  ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#f2e6cf';
  ctx.fillRect(bx, by, bw, bh);
  ctx.beginPath();
  ctx.moveTo(bx, by + bh - 24); ctx.lineTo(bx - 8, by + bh - 14); ctx.lineTo(bx, by + bh - 8);
  ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#b89f76'; ctx.fillRect(bx, by + bh - 2, bw, 2);
  ctx.fillStyle = '#1f120b';
  lines.forEach((ln, i) => ctx.fillText(ln, bx + 9, by + 14 + i * 13));
  ctx.restore();
}}

function renderScene() {{
  if (loadedCount < keys.length) return;
  renderTvBuffer();

  // Fully settled in TV Fullscreen camera: bezel + live CRT fills the whole stage
  if (cam.mode === 'tv' && !cam.busy && cam.tvBlend > 0.999) {{
    renderTvFullscreenTo(ctx);
    return;
  }}

  // ---- 1. Render the full room scene cleanly onto `ctx` ----
  ctx.drawImage(images.room_bg, 0, 0);
  drawTvOverlay();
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
  drawCandleFlames();
  ctx.drawImage(images.armchair, 0, 0);

  if (state.showChar) {{
    if (charAnim.mode === 'walk_in' || charAnim.mode === 'walk_loop') {{
      const fi = Math.floor(charAnim.walkPhase) % 8;
      ctx.fillStyle = 'rgba(12,6,4,0.42)';
      ctx.fillRect(Math.round(charAnim.walkX + 14), 249, 24, 3);
      ctx.drawImage(images.char_walk_sheet, fi * 52, 0, 52, 122, Math.round(charAnim.walkX), 134, 52, 122);
    }} else if (charAnim.mode === 'pause_turn') {{
      ctx.fillStyle = 'rgba(12,6,4,0.42)';
      ctx.fillRect(80, 249, 26, 3);
      ctx.drawImage(images.character_standing, 66, 134);
    }} else if (charAnim.mode === 'sit_down') {{
      ctx.drawImage(images.char_sit_transition_sheet, charAnim.sitFrame * 100, 0, 100, 124, SX, SY, 100, 124);
    }} else {{
      const useHdHead = (cam.mode === 'avatar' && !cam.busy);
      drawLayeredSeatedPuppet(useHdHead);
      if (cam.mode === 'main' && !cam.busy) drawSpeechBubble(charAnim.dialogText);
    }}
  }}

  ctx.drawImage(images.curtain_fg, 0, 0);
  if (state.showLamp) {{
    if (state.showGlow) drawChandelierGlow();
    ctx.drawImage(images.chandelier, 0, 0);
  }}
  if (state.showFire && state.showGlow) {{
    drawFirelightFlicker(0.88 + 0.14 * Math.sin(simTime * 8.1) + 0.08 * Math.sin(simTime * 19.3));
  }}
  if (state.showGrid) {{
    ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,0.08)'; ctx.lineWidth = 1;
    for (let x = 0; x < W; x += 16) {{ ctx.beginPath(); ctx.moveTo(x+0.5,0); ctx.lineTo(x+0.5,H); ctx.stroke(); }}
    for (let y = 0; y < H; y += 16) {{ ctx.beginPath(); ctx.moveTo(0,y+0.5); ctx.lineTo(W,y+0.5); ctx.stroke(); }}
    ctx.restore();
  }}

  // ---- 2. Apply camera crop (avatar close-up, slow push-in toward the TV, pulls) ----
  const v = cam.view;
  const isFull = v.x <= 0.01 && v.y <= 0.01 && v.w >= W - 0.01 && v.h >= H - 0.01;
  if (!isFull) {{
    rctx.imageSmoothingEnabled = false;
    rctx.drawImage(stage, 0, 0);
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(roomBuf, v.x, v.y, v.w, v.h, 0, 0, W, H);
  }}

  // ---- 3. Spotless 1:1 HD `refface.png` head + clean sculpted neck in Avatar + Fire close-up ----
  if (cam.mode === 'avatar' && !cam.busy) {{
    if (state.showChar && charAnim.mode !== 'walk_in' && charAnim.mode !== 'walk_loop' && charAnim.mode !== 'pause_turn' && charAnim.mode !== 'sit_down') {{
      const crop = MANIFEST.camera_avatar_crop;
      const hdHead = images['head_hd_' + charAnim.headState] || images.head_hd_idle;
      if (hdHead) {{
        const hy = charAnim.breathOff + charAnim.headLagY;
        const dx = Math.round((81 - crop.x) * 2);         // 158 (exact center x=178!)
        const dy = Math.round((141 + hy - crop.y) * 2);    // 58 + hy*2
        const neckTop = dy + 44;
        const neckBot = Math.round((168 + charAnim.breathOff - crop.y) * 2) + 2; // exact collar lip!
        // Draw single clean centered neck (ZERO double-layer native neck poking out!)
        ctx.fillStyle = '#180907';
        ctx.fillRect(dx + 10, neckTop, 19, Math.max(4, neckBot - neckTop));
        ctx.fillStyle = '#c86838';
        ctx.fillRect(dx + 12, neckTop, 4, Math.max(4, neckBot - neckTop));
        ctx.fillStyle = '#e89656';
        ctx.fillRect(dx + 16, neckTop, 8, Math.max(4, neckBot - neckTop));
        ctx.fillStyle = '#f4b072';
        ctx.fillRect(dx + 24, neckTop, 3, Math.max(4, neckBot - neckTop));
        // Soft natural jaw cast shadow directly beneath chin
        ctx.fillStyle = '#a8522c';
        ctx.fillRect(dx + 12, neckTop + 2, 15, 2);
        // Clean pixel-exact 1:1 `refface.png` head sitting straight on top!
        ctx.imageSmoothingEnabled = false;
        ctx.drawImage(hdHead, dx, dy, 40, 52);
      }}
    }}
    drawAvatarBubble();
  }}

  // ---- 4. Fullscreen bezel dissolve (TV push-in arrival / departure crossfade) ----
  if (cam.tvBlend > 0.004) {{
    renderTvFullscreenTo(tvfctx);
    ctx.save();
    ctx.globalAlpha = Math.min(1, Math.max(0, cam.tvBlend));
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(tvFullBuf, 0, 0);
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

// ---- LIVE TV SCENE OVERLAY (Scene 33 broadcast rendered inside the CRT glass) ----
let tvSceneLoaded = false;
const tvSceneLayer = document.getElementById('tv-scene-layer');
const tvSceneFrame = document.getElementById('tv-scene-frame');
const tvSceneMask = document.getElementById('tv-scene-mask');
tvSceneMask.src = ASSETS.tv_frame_fullscreen;
function syncTvSceneOverlay() {{
  if (state.tvMode !== 4 || !TV_SCENE_HTML || !document.getElementById('view-room').classList.contains('active')) {{
    if (tvSceneLayer.style.display !== 'none') tvSceneLayer.style.display = 'none';
    if (tvSceneMask.style.display !== 'none') tvSceneMask.style.display = 'none';
    return;
  }}
  if (!tvSceneLoaded) {{ tvSceneLoaded = true; tvSceneFrame.srcdoc = TV_SCENE_HTML; }}
  const r = stage.getBoundingClientRect();
  if (r.width < 8 || r.height < 8 || r.bottom < 0 || r.top > window.innerHeight) {{
    tvSceneLayer.style.display = 'none'; tvSceneMask.style.display = 'none';
    return;
  }}
  const sx = r.width / W, sy = r.height / H;
  const ts = MANIFEST.tv_screen, v = cam.view;
  // Project the room TV's glass rect through the current camera crop. In settled fullscreen
  // TV mode cam.view maps tv_screen EXACTLY onto the fullscreen cavity rect.
  const gx = (ts.x - v.x) * W / v.w;
  const gy = (ts.y - v.y) * H / v.h;
  const gw = ts.width * W / v.w;
  const gh = ts.height * H / v.h;
  // Completely outside the stage view? hide.
  if (gx + gw <= 0 || gy + gh <= 0 || gx >= W || gy >= H) {{
    tvSceneLayer.style.display = 'none'; tvSceneMask.style.display = 'none';
    return;
  }}
  const L = r.left + gx * sx, T = r.top + gy * sy, Wp = gw * sx, Hp = gh * sy;
  // Clip layer against the stage bounds so partially-visible TV (avatar crop / zoom) never leaks
  const cl = Math.max(0, r.left - L), ct = Math.max(0, r.top - T);
  const cr = Math.max(0, (L + Wp) - r.right), cb = Math.max(0, (T + Hp) - r.bottom);
  const blend = Math.min(1, Math.max(0, cam.tvBlend));
  const radRoom = 4 * (gw / 192) * sx;
  const radFs = 14 * sy;
  const rad = radRoom * (1 - blend) + radFs * blend;
  const e = tvSceneLayer.style;
  e.display = 'block';
  e.left = L + 'px'; e.top = T + 'px'; e.width = Wp + 'px'; e.height = Hp + 'px';
  e.clipPath = `inset(${{ct.toFixed(2)}}px ${{cr.toFixed(2)}}px ${{cb.toFixed(2)}}px ${{cl.toFixed(2)}}px round ${{rad.toFixed(2)}}px)`;
  tvSceneFrame.style.transform = `scale(${{(Wp / 960).toFixed(5)}}, ${{(Hp / 540).toFixed(5)}})`;
  // Fullscreen bezel cavity mask fades in as the camera arrives in TV Fullscreen mode
  if (blend > 0.004) {{
    const m = tvSceneMask.style;
    m.display = 'block';
    m.left = r.left + 'px'; m.top = r.top + 'px'; m.width = r.width + 'px'; m.height = r.height + 'px';
    m.opacity = blend.toFixed(3);
  }} else if (tvSceneMask.style.display !== 'none') {{
    tvSceneMask.style.display = 'none';
  }}
}}

let lastTime = performance.now(), accum = 0;
function loop(now) {{
  const dt = Math.min(0.08, (now - lastTime) / 1000);
  lastTime = now;
  stepCharacter(dt);
  stepCamera(dt);
  if (state.retroStep) {{
    accum += dt;
    if (accum >= 1 / 15) {{ stepFire(accum); accum = 0; }}
  }} else {{
    stepFire(dt);
  }}
  renderScene();
  syncTvSceneOverlay();
  if (document.getElementById('view-compare').classList.contains('active')) {{
    const c1 = document.getElementById('cmp-canvas').getContext('2d');
    c1.imageSmoothingEnabled = false; c1.drawImage(stage, 0, 0);
    const c2 = document.getElementById('cmp-side-canvas').getContext('2d');
    c2.imageSmoothingEnabled = false; c2.drawImage(stage, 0, 0);
  }}
  requestAnimationFrame(loop);
}}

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
      document.getElementById('ast-tv-fs').src = ASSETS.tv_frame_fullscreen;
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

function switchTab(name) {{
  ['room','compare','assets'].forEach(t => {{
    document.getElementById('tab-' + t).classList.toggle('active', t === name);
    document.getElementById('view-' + t).classList.toggle('active', t === name);
  }});
}}
document.getElementById('tab-room').onclick = () => switchTab('room');
document.getElementById('tab-compare').onclick = () => switchTab('compare');
document.getElementById('tab-assets').onclick = () => switchTab('assets');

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
document.getElementById('btn-walk-loop').onclick = () => setMode('walk_loop');
document.getElementById('btn-speak').onclick = () => {{
  setMode('talk');
  charAnim.dialogText = document.getElementById('inp-line').value.trim();
  charAnim.dialogChars = 0; charAnim.dialogTimer = 0;
}};
document.getElementById('chk-bubble').onchange = e => state.showBubble = e.target.checked;
document.getElementById('chk-char').onchange = e => state.showChar = e.target.checked;
document.getElementById('chk-fire').onchange = e => state.showFire = e.target.checked;
document.getElementById('chk-glow').onchange = e => state.showGlow = e.target.checked;
document.getElementById('chk-lamp').onchange = e => state.showLamp = e.target.checked;
document.getElementById('chk-grid').onchange = e => state.showGrid = e.target.checked;
document.getElementById('chk-retro').onchange = e => state.retroStep = e.target.checked;
document.getElementById('rng-fire').oninput = e => state.fireIntensity = parseFloat(e.target.value);

const tvLabels = ['Off', 'Slide', 'Static', 'Test Card', 'Scene 33'];
document.getElementById('btn-tv').onclick = e => {{
  state.tvMode = (state.tvMode + 1) % tvLabels.length;
  e.target.textContent = tvLabels[state.tvMode];
  e.target.classList.toggle('active', state.tvMode > 0);
}};
document.querySelectorAll('.zoom-btn').forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll('.zoom-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active'); state.zoom = btn.dataset.zoom; applyZoom();
  }};
}});
document.getElementById('btn-snap').onclick = () => {{
  const a = document.createElement('a'); a.download = 'victorian_study_frame.png'; a.href = stage.toDataURL('image/png'); a.click();
}};
document.querySelectorAll('button[data-dl]').forEach(btn => {{
  btn.onclick = () => {{
    const key = btn.dataset.dl;
    const a = document.createElement('a'); a.download = key + '.png'; a.href = ASSETS[key]; a.click();
  }};
}});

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

function setCamera(target) {{
  if (target === cam.mode && !cam.busy) return;
  const startView = {{ ...cam.view }};
  const startBlend = cam.tvBlend;
  cam.mode = target;
  document.querySelectorAll('.cam-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('cam-' + target).classList.add('active');
  // Auto power the set on when pushing into TV Fullscreen if it was off
  if (target === 'tv' && state.tvMode === 0) {{
    state.tvMode = 3;
    const b = document.getElementById('btn-tv');
    b.textContent = tvLabels[state.tvMode];
    b.classList.add('active');
  }}
  cam.from = startView;
  cam.tvFrom = startBlend;
  if (target === 'tv') {{
    cam.to = CAM_TV();
    cam.tvTo = 1;
    // Slow ceremonial push-in (longer from the wide room, shorter from avatar close-up)
    cam.dur = startView.w > 400 ? 2.5 : 1.8;
  }} else {{
    cam.to = target === 'avatar' ? CAM_AVATAR() : CAM_MAIN();
    cam.tvTo = 0;
    if (startBlend > 0.01) cam.dur = 1.8;        // pull back out from the fullscreen TV
    else cam.dur = target === 'avatar' ? 1.25 : 1.15;
  }}
  cam.t = 0;
  cam.busy = true;
}}
document.getElementById('cam-main').onclick = () => setCamera('main');
document.getElementById('cam-tv').onclick = () => setCamera('tv');
document.getElementById('cam-avatar').onclick = () => setCamera('avatar');

window.addEventListener('keydown', e => {{
  if (document.activeElement.tagName === 'INPUT') return;
  if (e.key === '1') setCamera('main');
  else if (e.key === '2') setCamera('tv');
  else if (e.key === '3') setCamera('avatar');
  else if (e.key === 'w' || e.key === 'W') setMode('walk_in');
  else if (e.key === 's' || e.key === 'S') setMode('sit_idle');
  else if (e.key === 't' || e.key === 'T') document.getElementById('btn-talk').click();
}});
</script>
</body>
</html>
"""
    return html


def main():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(SCRATCH_DIR, exist_ok=True)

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

    curtain_fg = PixelCanvas(W, H)
    draw_curtain(curtain_fg)
    curtain_fg.save(os.path.join(ASSETS_DIR, 'curtain_fg.png'))

    lamp = PixelCanvas(W, H)
    draw_chandelier(lamp)
    lamp.save(os.path.join(ASSETS_DIR, 'chandelier.png'))

    tv_fs_frame = PixelCanvas(W, H)
    draw_tv_fullscreen_frame(tv_fs_frame)
    tv_fs_frame.save(os.path.join(ASSETS_DIR, 'tv_frame_fullscreen.png'))

    tv_fs_glass = PixelCanvas(W, H)
    draw_tv_fullscreen_glass_bg(tv_fs_glass)
    tv_fs_glass.save(os.path.join(ASSETS_DIR, 'tv_fullscreen_glass.png'))

    chair = PixelCanvas(W, H)
    draw_armchair(chair)
    chair.save(os.path.join(ASSETS_DIR, 'armchair.png'))

    rig = build_sprite_sheets()
    anchor = rig['anchor']
    sl = rig['seated_layers']

    rig['sitting'].save(os.path.join(ASSETS_DIR, 'character_sitting.png'))
    rig['shadow'].save(os.path.join(ASSETS_DIR, 'character_shadow.png'))
    rig['stand_front'].save(os.path.join(ASSETS_DIR, 'character_standing.png'))
    rig['side_idle'].save(os.path.join(ASSETS_DIR, 'character_side_idle.png'))
    rig['walk_sheet'].save(os.path.join(ASSETS_DIR, 'char_walk_sheet.png'))
    rig['sit_sheet'].save(os.path.join(ASSETS_DIR, 'char_sit_transition_sheet.png'))

    # Also save all 5 HD 40x52 `refface.png` heads for crisp 1:1 Avatar + Fire close-up!
    hd_dir = os.path.join(ASSETS_DIR, 'head_hd')
    os.makedirs(hd_dir, exist_ok=True)
    hd_heads = sl['heads_hd']
    for hk, hc in hd_heads.items():
        hc.save(os.path.join(hd_dir, f'head_{hk}.png'))
    puppet_dir = os.path.join(ASSETS_DIR, 'seated_puppet')
    os.makedirs(puppet_dir, exist_ok=True)
    puppet_keys = [
        'shadow', 'leg_back', 'torso',
        'leg_cross_thigh', 'leg_cross_shin_0', 'leg_cross_shin_1', 'leg_cross_shin_2',
        'arm_lap', 'arm_lap_talk', 'arm_rest', 'arm_rest_talk',
        'head_idle', 'head_smile', 'head_blink', 'head_talk1', 'head_talk2',
    ]
    for pk in puppet_keys:
        sl[pk].save(os.path.join(puppet_dir, f'{pk}.png'))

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

    manifest = {
        'canvas_size': {'width': W, 'height': H},
        'aspect_ratio': '16:9',
        'layers_order': [
            'room_bg.png',
            'procedural_fire (inside fireplace box)',
            'armchair.png',
            'character (animated walk_in -> pause_turn -> sit_down -> layered puppet talk/idle)',
            'curtain_fg.png (left entrance occlusion)',
            'chandelier.png',
        ],
        'fireplace': {
            'opening_x0': 166, 'opening_y0': 158, 'opening_x1': 216, 'opening_y1': 217,
            'fire_x0': 168, 'fire_y0': 160, 'fire_x1': 214, 'fire_y1': 212,
        },
        'tv_screen': {'x': 252, 'y': 42, 'width': 192, 'height': 108, 'aspect_ratio': '16:9'},
        'tv_fullscreen_screen': TV_FS_SCREEN,
        'camera_avatar_crop': {'x': 2, 'y': 112, 'width': 240, 'height': 135, 'aspect_ratio': '16:9', 'scale': 2},
        'camera_modes': ['main', 'tv', 'avatar'],
        'character_sitting': anchor,
        'character_standing': {'file': 'character_standing.png', 'width': 54, 'height': 122, 'feet_y': 116},
        'char_walk_sheet': {'file': 'char_walk_sheet.png', 'frames': 8, 'frame_w': 52, 'frame_h': 122, 'walk_speed_px_s': 46},
        'char_sit_transition_sheet': {'file': 'char_sit_transition_sheet.png', 'frames': 6, 'frame_w': 100, 'frame_h': 124, 'room_x': 58, 'room_y': 134},
        'seated_puppet_layers': [f'seated_puppet/{k}.png' for k in puppet_keys],
    }
    with open(os.path.join(ASSETS_DIR, 'manifest.json'), 'w') as f:
        json.dump(manifest, f, indent=2)

    ref_small = Image.open(os.path.join(ROOT, 'ref.png')).convert('RGB').resize((W, H), Image.Resampling.LANCZOS)
    layers_b64 = {
        'room_bg': to_b64_png(bg.to_image()),
        'curtain_fg': to_b64_png(curtain_fg.to_image()),
        'armchair': to_b64_png(chair.to_image()),
        'chandelier': to_b64_png(lamp.to_image()),
        'tv_frame_fullscreen': to_b64_png(tv_fs_frame.to_image()),
        'tv_fullscreen_glass': to_b64_png(tv_fs_glass.to_image()),
        'character_sitting': to_b64_png(rig['sitting'].to_image()),
        'character_standing': to_b64_png(rig['stand_front'].to_image()),
        'character_side_idle': to_b64_png(rig['side_idle'].to_image()),
        'char_walk_sheet': to_b64_png(rig['walk_sheet'].to_image()),
        'char_sit_transition_sheet': to_b64_png(rig['sit_sheet'].to_image()),
        'room_empty': to_b64_png(room_empty.to_image()),
    }
    for pk in puppet_keys:
        layers_b64[f'seat_{pk}'] = to_b64_png(sl[pk].to_image())
    for hk, hc in hd_heads.items():
        layers_b64[f'head_hd_{hk}'] = to_b64_png(hc.to_image())

    # Embed the AI Studio 'Scene 33' HTML as a looping clean-mode TV broadcast channel
    tv_scene_html = ''
    scene_file = os.path.join(ROOT, 'ai_studio_code - 2026-12-29T095837.812.html')
    if os.path.exists(scene_file):
        with open(scene_file, encoding='utf-8') as sf:
            tv_scene_html = sf.read()
        tv_scene_html = tv_scene_html.replace('<body>', '<body class="clean-mode">', 1)
        loop_from = """      if (currentTime >= DURATION) {
        currentTime = DURATION;
        setPlaying(false);
      }"""
        loop_to = """      if (currentTime >= DURATION) {
        currentTime = 0;
      }"""
        if loop_from in tv_scene_html:
            tv_scene_html = tv_scene_html.replace(loop_from, loop_to, 1)
        else:
            print('WARN: scene loop patch not applied')
    html = generate_html(layers_b64, manifest, to_b64_png(ref_small), tv_scene_html)
    out_html = os.path.join(ROOT, 'index.html')
    with open(out_html, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f'Built assets in {ASSETS_DIR}')
    print(f'Built Disney-animated standalone viewer: {out_html} ({len(html)//1024} KB)')


if __name__ == '__main__':
    main()
