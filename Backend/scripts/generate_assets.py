"""Generate crisp, cohesive offline studio SVG illustrations for Kestrel Goods.

Reads the catalog definitions directly from app.seed so every product, variant,
category, and hero banner matches the seeded brand palette 1:1.

Usage:
    python scripts/generate_assets.py
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Backend"))

from app.seed import CATALOG_DATA, CATEGORIES_DATA  # noqa: E402

OUT_DIR = ROOT / "Frontend" / "public" / "images"


def _shade(hex_color: str, factor: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    r = max(0, min(255, int(r * factor)))
    g = max(0, min(255, int(g * factor)))
    b = max(0, min(255, int(b * factor)))
    return f"#{r:02x}{g:02x}{b:02x}"


def _tint(hex_color: str, amount: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    r = int(r + (255 - r) * amount)
    g = int(g + (255 - g) * amount)
    b = int(b + (255 - b) * amount)
    return f"#{r:02x}{g:02x}{b:02x}"


def _shape_svg(shape: str, base: str) -> str:
    dark = _shade(base, 0.72)
    light = _tint(base, 0.24)
    accent = _shade(base, 0.5)
    trim = "#D7CFC2" if int(base[1:3], 16) < 90 else "#33373B"

    shapes = {
        "backpack": f"""
            <rect x="235" y="138" width="130" height="40" rx="20" fill="none" stroke="{dark}" stroke-width="14"/>
            <rect x="195" y="168" width="210" height="310" rx="44" fill="url(#prodGrad)"/>
            <path d="M195 255 Q300 282 405 255 L405 292 Q300 318 195 292 Z" fill="{dark}" opacity="0.28"/>
            <rect x="225" y="315" width="150" height="122" rx="18" fill="{light}" opacity="0.22" stroke="{dark}" stroke-width="2" stroke-opacity="0.3"/>
            <rect x="260" y="340" width="80" height="6" rx="3" fill="{trim}" opacity="0.75"/>
            <rect x="242" y="218" width="116" height="6" rx="3" fill="{dark}" opacity="0.6"/>
            <rect x="292" y="218" width="16" height="18" rx="4" fill="{trim}"/>
            <path d="M225 478 L225 486 M375 478 L375 486" stroke="{dark}" stroke-width="8" stroke-linecap="round"/>
        """,
        "tote": f"""
            <path d="M235 235 C235 128, 365 128, 365 235" fill="none" stroke="{dark}" stroke-width="16" stroke-linecap="round"/>
            <path d="M180 228 L420 228 L402 478 Q399 496 380 496 L220 496 Q201 496 198 478 Z" fill="url(#prodGrad)"/>
            <rect x="180" y="228" width="240" height="22" rx="8" fill="{dark}" opacity="0.25"/>
            <line x1="300" y1="250" x2="300" y2="496" stroke="{dark}" stroke-width="2" opacity="0.18"/>
            <rect x="248" y="325" width="104" height="72" rx="10" fill="{light}" opacity="0.18" stroke="{dark}" stroke-width="2" stroke-opacity="0.25"/>
            <rect x="280" y="236" width="40" height="8" rx="4" fill="{trim}" opacity="0.8"/>
        """,
        "duffel": f"""
            <path d="M228 242 C228 165, 372 165, 372 242" fill="none" stroke="{dark}" stroke-width="14" stroke-linecap="round"/>
            <rect x="122" y="238" width="356" height="202" rx="48" fill="url(#prodGrad)"/>
            <rect x="172" y="238" width="22" height="202" fill="{dark}" opacity="0.24"/>
            <rect x="406" y="238" width="22" height="202" fill="{dark}" opacity="0.24"/>
            <line x1="168" y1="268" x2="432" y2="268" stroke="{trim}" stroke-width="4" opacity="0.55"/>
            <rect x="255" y="318" width="90" height="62" rx="10" fill="{light}" opacity="0.16" stroke="{dark}" stroke-width="2" stroke-opacity="0.25"/>
        """,
        "sling": f"""
            <path d="M135 280 Q215 170 300 230 Q395 290 465 215" fill="none" stroke="{dark}" stroke-width="16" stroke-linecap="round" opacity="0.7"/>
            <rect x="148" y="242" width="304" height="175" rx="52" fill="url(#prodGrad)"/>
            <path d="M168 308 Q300 335 432 308" fill="none" stroke="{trim}" stroke-width="5" opacity="0.65"/>
            <rect x="284" y="294" width="32" height="18" rx="5" fill="{trim}"/>
            <rect x="220" y="352" width="160" height="36" rx="10" fill="{dark}" opacity="0.22"/>
        """,
        "sleeve": f"""
            <rect x="126" y="200" width="348" height="248" rx="22" fill="url(#prodGrad)"/>
            <path d="M126 222 Q300 310 474 222 L474 206 Q474 200 460 200 L140 200 Q126 200 126 206 Z" fill="{dark}" opacity="0.26"/>
            <circle cx="300" cy="272" r="10" fill="{trim}" opacity="0.9"/>
            <rect x="150" y="422" width="300" height="4" rx="2" fill="{dark}" opacity="0.2"/>
        """,
        "pouch": f"""
            <rect x="155" y="220" width="290" height="210" rx="34" fill="url(#prodGrad)"/>
            <line x1="175" y1="262" x2="425" y2="262" stroke="{trim}" stroke-width="6" stroke-linecap="round" opacity="0.7"/>
            <rect x="405" y="254" width="28" height="16" rx="5" fill="{trim}"/>
            <path d="M190 335 L410 335" stroke="{dark}" stroke-width="3" stroke-dasharray="10 8" opacity="0.28"/>
            <rect x="255" y="365" width="90" height="28" rx="8" fill="{dark}" opacity="0.18"/>
        """,
        "keyboard": f"""
            <rect x="108" y="225" width="384" height="186" rx="20" fill="url(#prodGrad)"/>
            <rect x="124" y="241" width="352" height="154" rx="12" fill="{dark}" opacity="0.4"/>
            {"".join(f'<rect x="{134 + c * 28}" y="{252 + r * 27}" width="23" height="21" rx="4" fill="{light if (r+c)%7 else "#B45E41"}" opacity="0.88"/>' for r in range(5) for c in range(12))}
            <rect x="218" y="360" width="164" height="21" rx="4" fill="{light}" opacity="0.92"/>
        """,
        "deskmat": f"""
            <rect x="92" y="218" width="416" height="210" rx="18" fill="url(#prodGrad)"/>
            <rect x="108" y="234" width="384" height="178" rx="12" fill="none" stroke="{light}" stroke-width="2" stroke-dasharray="6 6" opacity="0.45"/>
            <rect x="148" y="280" width="180" height="84" rx="8" fill="{dark}" opacity="0.2"/>
            <ellipse cx="395" cy="322" rx="26" ry="38" fill="{dark}" opacity="0.25"/>
        """,
        "stand": f"""
            <rect x="115" y="278" width="370" height="32" rx="10" fill="url(#prodGrad)"/>
            <rect x="148" y="310" width="26" height="96" rx="6" fill="{dark}"/>
            <rect x="426" y="310" width="26" height="96" rx="6" fill="{dark}"/>
            <rect x="135" y="270" width="330" height="12" rx="6" fill="{light}" opacity="0.5"/>
        """,
        "lamp": f"""
            <ellipse cx="300" cy="462" rx="95" ry="20" fill="{dark}"/>
            <rect x="289" y="220" width="22" height="240" rx="8" fill="url(#prodGrad)"/>
            <rect x="215" y="160" width="170" height="24" rx="12" transform="rotate(-14 300 172)" fill="url(#prodGrad)"/>
            <path d="M210 198 L395 162 L440 390 L165 390 Z" fill="#FFF3D2" opacity="0.24"/>
            <circle cx="300" cy="185" r="14" fill="#B69B66"/>
        """,
        "mouse": f"""
            <rect x="232" y="176" width="136" height="278" rx="68" fill="url(#prodGrad)"/>
            <line x1="300" y1="178" x2="300" y2="296" stroke="{dark}" stroke-width="3" opacity="0.4"/>
            <rect x="292" y="218" width="16" height="44" rx="8" fill="{dark}" opacity="0.75"/>
            <path d="M250 380 Q300 415 350 380" fill="none" stroke="{light}" stroke-width="4" opacity="0.3"/>
        """,
        "hub": f"""
            <rect x="155" y="268" width="290" height="92" rx="18" fill="url(#prodGrad)"/>
            {"".join(f'<rect x="{182 + i * 44}" y="302" width="28" height="22" rx="4" fill="{dark}" opacity="0.75"/>' for i in range(5))}
            <path d="M445 314 L490 314 C512 314 512 248 480 248" fill="none" stroke="{dark}" stroke-width="10" stroke-linecap="round"/>
        """,
        "notebook": f"""
            <rect x="188" y="148" width="234" height="332" rx="16" fill="url(#prodGrad)"/>
            {"".join(f'<circle cx="192" cy="{178 + i * 24}" r="6" fill="#B69B66"/>' for i in range(12))}
            <rect x="242" y="220" width="128" height="10" rx="5" fill="{light}" opacity="0.5"/>
            <rect x="242" y="248" width="90" height="6" rx="3" fill="{light}" opacity="0.35"/>
            <rect x="380" y="148" width="12" height="332" fill="{dark}" opacity="0.32"/>
        """,
        "tumbler": f"""
            <rect x="218" y="160" width="164" height="30" rx="12" fill="{dark}"/>
            <path d="M210 186 L390 186 L368 468 Q366 486 346 486 L254 486 Q234 486 232 468 Z" fill="url(#prodGrad)"/>
            <rect x="228" y="218" width="18" height="225" rx="9" fill="#ffffff" opacity="0.16"/>
            <rect x="234" y="476" width="132" height="10" rx="5" fill="{dark}" opacity="0.35"/>
        """,
        "bottle": f"""
            <path d="M262 128 C262 96, 338 96, 338 128" fill="none" stroke="{dark}" stroke-width="14" stroke-linecap="round"/>
            <rect x="250" y="132" width="100" height="44" rx="12" fill="{dark}"/>
            <rect x="210" y="182" width="180" height="300" rx="46" fill="url(#prodGrad)"/>
            <rect x="210" y="430" width="180" height="52" rx="22" fill="{dark}" opacity="0.28"/>
            <rect x="232" y="220" width="20" height="190" rx="10" fill="#ffffff" opacity="0.16"/>
        """,
        "carafe": f"""
            <path d="M368 232 C432 232, 432 390, 368 390" fill="none" stroke="{dark}" stroke-width="18" stroke-linecap="round"/>
            <path d="M220 190 L380 190 L405 456 Q408 480 382 480 L218 480 Q192 480 195 456 Z" fill="url(#prodGrad)" opacity="0.88"/>
            <rect x="202" y="300" width="196" height="56" rx="10" fill="{dark}" opacity="0.45"/>
            <path d="M240 218 L224 445" stroke="#ffffff" stroke-width="12" stroke-linecap="round" opacity="0.2"/>
        """,
        "wallet": f"""
            <rect x="155" y="210" width="290" height="214" rx="26" fill="url(#prodGrad)"/>
            <path d="M155 280 Q300 318 445 280" fill="none" stroke="{light}" stroke-width="4" opacity="0.4"/>
            <rect x="178" y="232" width="244" height="170" rx="18" fill="none" stroke="{dark}" stroke-width="2" stroke-dasharray="8 7" opacity="0.35"/>
            <circle cx="300" cy="360" r="10" fill="#B69B66" opacity="0.85"/>
        """,
        "tag": f"""
            <path d="M300 185 C300 120, 340 120, 340 185" fill="none" stroke="#8C9196" stroke-width="8"/>
            <rect x="220" y="185" width="160" height="280" rx="28" fill="url(#prodGrad)"/>
            <circle cx="300" cy="228" r="14" fill="#F4F1EC"/>
            <rect x="248" y="310" width="104" height="90" rx="12" fill="{dark}" opacity="0.26"/>
        """,
        "lantern": f"""
            <path d="M245 182 C245 112, 355 112, 355 182" fill="none" stroke="{dark}" stroke-width="12" stroke-linecap="round"/>
            <rect x="218" y="178" width="164" height="36" rx="12" fill="url(#prodGrad)"/>
            <rect x="234" y="214" width="132" height="196" rx="20" fill="#FFF1C2" opacity="0.82"/>
            <ellipse cx="300" cy="312" rx="34" ry="52" fill="#FFE082" opacity="0.9"/>
            <rect x="292" y="268" width="16" height="82" rx="8" fill="#F59E0B" opacity="0.9"/>
            <rect x="210" y="408" width="180" height="72" rx="20" fill="url(#prodGrad)"/>
            <circle cx="300" cy="444" r="14" fill="#B69B66"/>
        """,
        "blanket": f"""
            <rect x="140" y="198" width="320" height="224" rx="28" fill="url(#prodGrad)"/>
            <rect x="140" y="268" width="320" height="28" fill="{light}" opacity="0.26"/>
            <rect x="140" y="348" width="320" height="22" fill="{dark}" opacity="0.24"/>
            <rect x="215" y="190" width="22" height="240" rx="6" fill="#5A4230"/>
            <rect x="363" y="190" width="22" height="240" rx="6" fill="#5A4230"/>
        """,
        "chair": f"""
            <path d="M190 180 L410 180 L385 350 L215 350 Z" fill="url(#prodGrad)"/>
            <path d="M215 350 L170 475 M385 350 L430 475 M250 350 L275 470 M350 350 L325 470" stroke="{accent}" stroke-width="14" stroke-linecap="round"/>
            <rect x="196" y="328" width="208" height="28" rx="14" fill="{dark}"/>
        """,
        "pot": f"""
            <path d="M258 228 L342 228" stroke="{dark}" stroke-width="10" stroke-linecap="round"/>
            <rect x="190" y="246" width="220" height="196" rx="26" fill="url(#prodGrad)"/>
            <rect x="180" y="232" width="240" height="24" rx="12" fill="{light}" opacity="0.65"/>
            <rect x="410" y="290" width="58" height="14" rx="7" fill="{dark}"/>
            <rect x="410" y="368" width="58" height="14" rx="7" fill="{dark}"/>
        """,
        "tee": f"""
            <path d="M225 162 L265 186 Q300 202 335 186 L375 162 L462 222 L428 286 L388 262 L388 476 L212 476 L212 262 L172 286 L138 222 Z" fill="url(#prodGrad)"/>
            <rect x="322" y="286" width="44" height="50" rx="6" fill="{dark}" opacity="0.22"/>
        """,
        "beanie": f"""
            <path d="M188 345 C188 182, 412 182, 412 345 Z" fill="url(#prodGrad)"/>
            <rect x="172" y="330" width="256" height="92" rx="26" fill="{dark}" opacity="0.34"/>
            {"".join(f'<line x1="{196 + i * 24}" y1="336" x2="{196 + i * 24}" y2="416" stroke="{light}" stroke-width="3" opacity="0.24"/>' for i in range(10))}
        """,
        "cap": f"""
            <path d="M178 338 C178 212, 396 212, 404 338 Z" fill="url(#prodGrad)"/>
            <path d="M240 332 L456 352 Q472 362 440 374 L212 370 Q178 362 178 338 Z" fill="{dark}" opacity="0.6"/>
            <circle cx="290" cy="240" r="8" fill="{dark}" opacity="0.5"/>
        """,
        "hoodie": f"""
            <path d="M236 168 Q300 120 364 168 L458 232 L434 396 L392 388 L392 478 L208 478 L208 388 L166 396 L142 232 Z" fill="url(#prodGrad)"/>
            <path d="M245 170 Q300 220 355 170" fill="none" stroke="{dark}" stroke-width="10"/>
            <rect x="234" y="346" width="132" height="72" rx="18" fill="{dark}" opacity="0.2"/>
            <line x1="286" y1="196" x2="286" y2="262" stroke="{light}" stroke-width="4" stroke-linecap="round"/>
            <line x1="314" y1="196" x2="314" y2="262" stroke="{light}" stroke-width="4" stroke-linecap="round"/>
        """,
        "socks": f"""
            <path d="M230 156 L310 156 L310 340 L398 402 Q420 426 392 454 Q370 468 336 450 L236 376 Z" fill="url(#prodGrad)"/>
            <rect x="230" y="156" width="80" height="44" fill="{dark}" opacity="0.28"/>
            <circle cx="268" cy="368" r="32" fill="#B45E41" opacity="0.45"/>
        """,
        "belt": f"""
            <ellipse cx="300" cy="316" rx="156" ry="118" fill="none" stroke="url(#prodGrad)" stroke-width="48"/>
            <rect x="255" y="408" width="90" height="58" rx="10" fill="#2A2D31"/>
            <rect x="275" y="422" width="50" height="30" rx="5" fill="#B69B66"/>
        """,
    }
    return shapes.get(shape, shapes["pouch"])


def write_product_svg(path: Path, shape: str, color_hex: str, label: str, bg_hex: str = "#F3F0EA") -> None:
    light = _tint(color_hex, 0.22)
    dark = _shade(color_hex, 0.78)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" width="600" height="600" role="img" aria-label="{label}">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FAF8F4"/>
      <stop offset="100%" stop-color="{bg_hex}"/>
    </linearGradient>
    <linearGradient id="prodGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{light}"/>
      <stop offset="55%" stop-color="{color_hex}"/>
      <stop offset="100%" stop-color="{dark}"/>
    </linearGradient>
    <radialGradient id="shadowGrad" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#1F2328" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#1F2328" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="600" height="600" fill="url(#bgGrad)"/>
  <circle cx="490" cy="110" r="140" fill="{color_hex}" opacity="0.06"/>
  <ellipse cx="300" cy="508" rx="158" ry="26" fill="url(#shadowGrad)"/>
  {_shape_svg(shape, color_hex)}
</svg>
"""
    path.write_text(svg, encoding="utf-8")


def write_category_svg(path: Path, title: str, bg1: str, bg2: str, accent: str, shape: str) -> None:
    light = _tint(accent, 0.24)
    dark = _shade(accent, 0.72)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 500" width="800" height="500" role="img" aria-label="{title}">
  <defs>
    <linearGradient id="cbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{bg1}"/>
      <stop offset="100%" stop-color="{bg2}"/>
    </linearGradient>
    <linearGradient id="prodGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{light}"/>
      <stop offset="100%" stop-color="{dark}"/>
    </linearGradient>
  </defs>
  <rect width="800" height="500" fill="url(#cbg)"/>
  <circle cx="640" cy="90" r="180" fill="#ffffff" opacity="0.06"/>
  <g transform="translate(290, -25) scale(0.88)">
    {_shape_svg(shape, accent)}
  </g>
</svg>
"""
    path.write_text(svg, encoding="utf-8")


def write_hero_svg(path: Path) -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" width="1600" height="900" role="img" aria-label="Kestrel Goods Everyday Collection">
  <defs>
    <linearGradient id="heroBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#192120"/>
      <stop offset="55%" stop-color="#27342E"/>
      <stop offset="100%" stop-color="#3C493F"/>
    </linearGradient>
    <radialGradient id="sunGlow" cx="76%" cy="32%" r="42%">
      <stop offset="0%" stop-color="#D9C3A3" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#D9C3A3" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="tableGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#6B513E"/>
      <stop offset="100%" stop-color="#4A3628"/>
    </linearGradient>
    <linearGradient id="packGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#566959"/>
      <stop offset="100%" stop-color="#2E3C31"/>
    </linearGradient>
    <linearGradient id="mugGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#CF7A5B"/>
      <stop offset="100%" stop-color="#9A482E"/>
    </linearGradient>
    <linearGradient id="kbdGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#D4D8DC"/>
      <stop offset="100%" stop-color="#8C9298"/>
    </linearGradient>
  </defs>
  <rect width="1600" height="900" fill="url(#heroBg)"/>
  <rect width="1600" height="900" fill="url(#sunGlow)"/>
  <path d="M0 640 L1600 640 L1600 900 L0 900 Z" fill="url(#tableGrad)"/>
  <line x1="0" y1="640" x2="1600" y2="640" stroke="#9B7A5E" stroke-width="2" opacity="0.45"/>

  <!-- Subtle architectural grid -->
  <g opacity="0.06" stroke="#ffffff" stroke-width="1">
    <line x1="900" y1="0" x2="900" y2="640"/>
    <line x1="1150" y1="0" x2="1150" y2="640"/>
    <line x1="1400" y1="0" x2="1400" y2="640"/>
    <line x1="760" y1="220" x2="1600" y2="220"/>
    <line x1="760" y1="430" x2="1600" y2="430"/>
  </g>

  <!-- Backpack silhouette -->
  <g transform="translate(880, 145)">
    <ellipse cx="195" cy="542" rx="145" ry="22" fill="#000" opacity="0.28"/>
    <rect x="130" y="62" width="130" height="45" rx="22" fill="none" stroke="#222D25" stroke-width="18"/>
    <rect x="60" y="96" width="270" height="432" rx="54" fill="url(#packGrad)"/>
    <path d="M60 220 Q195 256 330 220 L330 264 Q195 298 60 264 Z" fill="#1F2A22" opacity="0.34"/>
    <rect x="98" y="302" width="194" height="158" rx="24" fill="#6F8473" opacity="0.22" stroke="#1F2A22" stroke-width="2" stroke-opacity="0.35"/>
    <rect x="180" y="176" width="30" height="24" rx="5" fill="#C9B79C"/>
    <rect x="138" y="338" width="114" height="8" rx="4" fill="#C9B79C" opacity="0.72"/>
  </g>

  <!-- Lantern -->
  <g transform="translate(1258, 300)">
    <ellipse cx="90" cy="390" rx="72" ry="16" fill="#000" opacity="0.28"/>
    <path d="M46 116 C46 52, 134 52, 134 116" fill="none" stroke="#262A2C" stroke-width="10" stroke-linecap="round"/>
    <rect x="28" y="114" width="124" height="30" rx="10" fill="#2A3236"/>
    <rect x="40" y="144" width="100" height="158" rx="16" fill="#FFF0C4" opacity="0.88"/>
    <ellipse cx="90" cy="224" rx="28" ry="44" fill="#FFD970"/>
    <rect x="22" y="300" width="136" height="80" rx="18" fill="#2A3236"/>
    <circle cx="90" cy="340" r="10" fill="#C29F63"/>
  </g>

  <!-- Keyboard -->
  <g transform="translate(760, 620) rotate(-3)">
    <rect x="0" y="30" width="380" height="118" rx="14" fill="#000" opacity="0.25"/>
    <rect x="0" y="0" width="380" height="122" rx="14" fill="url(#kbdGrad)"/>
    <rect x="12" y="12" width="356" height="98" rx="8" fill="#2D3135"/>
    <rect x="20" y="20" width="22" height="20" rx="3" fill="#B45E41"/>
    <rect x="47" y="20" width="22" height="20" rx="3" fill="#E6E1D6"/>
    <rect x="74" y="20" width="22" height="20" rx="3" fill="#E6E1D6"/>
    <rect x="101" y="20" width="22" height="20" rx="3" fill="#E6E1D6"/>
    <rect x="128" y="20" width="22" height="20" rx="3" fill="#E6E1D6"/>
    <rect x="155" y="20" width="22" height="20" rx="3" fill="#E6E1D6"/>
    <rect x="182" y="20" width="22" height="20" rx="3" fill="#E6E1D6"/>
    <rect x="209" y="20" width="22" height="20" rx="3" fill="#E6E1D6"/>
    <rect x="236" y="20" width="22" height="20" rx="3" fill="#E6E1D6"/>
    <rect x="263" y="20" width="22" height="20" rx="3" fill="#E6E1D6"/>
    <rect x="290" y="20" width="22" height="20" rx="3" fill="#E6E1D6"/>
    <rect x="317" y="20" width="42" height="20" rx="3" fill="#3E5245"/>
    <rect x="20" y="46" width="338" height="20" rx="3" fill="#E6E1D6" opacity="0.9"/>
    <rect x="20" y="72" width="338" height="20" rx="3" fill="#DCD6C9" opacity="0.88"/>
    <rect x="100" y="96" width="160" height="10" rx="3" fill="#E6E1D6"/>
  </g>

  <!-- Tumbler -->
  <g transform="translate(1165, 535)">
    <ellipse cx="64" cy="242" rx="52" ry="12" fill="#000" opacity="0.32"/>
    <rect x="16" y="0" width="96" height="24" rx="10" fill="#222528"/>
    <path d="M10 20 L118 20 L104 228 Q102 240 88 240 L40 240 Q26 240 24 228 Z" fill="url(#mugGrad)"/>
    <rect x="26" y="42" width="12" height="168" rx="6" fill="#fff" opacity="0.18"/>
  </g>
</svg>
"""
    path.write_text(svg, encoding="utf-8")


def main() -> None:
    prod_dir = OUT_DIR / "products"
    cat_dir = OUT_DIR / "categories"
    prod_dir.mkdir(parents=True, exist_ok=True)
    cat_dir.mkdir(parents=True, exist_ok=True)

    write_hero_svg(OUT_DIR / "hero-kestrel.svg")

    cat_themes = {
        "bags-packs": ("#2C3A32", "#1C2420", "#5A6B5C", "backpack"),
        "workspace-tech": ("#2D3238", "#1C1F23", "#9DA3AA", "keyboard"),
        "drinkware": ("#4A3830", "#2C211C", "#B45E41", "tumbler"),
        "travel-carry": ("#3D3832", "#26221D", "#A06E46", "wallet"),
        "outdoor-camp": ("#2B3B35", "#192420", "#C28F3A", "lantern"),
        "apparel-accessories": ("#383B40", "#232528", "#6E7B85", "hoodie"),
    }
    for cat in CATEGORIES_DATA:
        bg1, bg2, accent, shape = cat_themes[cat["slug"]]
        write_category_svg(cat_dir / f"{cat['slug']}.svg", cat["name"], bg1, bg2, accent, shape)

    count = 0
    for cat_slug, items in CATALOG_DATA.items():
        for prod in items:
            slug, name, _sd, _bp, _cp, _feat, shape, _mat, _dims, _wg, variants = prod
            for v_idx, v in enumerate(variants):
                sku_suf, v_title, _color, color_hex, _size, _po, _stk = v
                filename = f"{slug}.svg" if v_idx == 0 else f"{slug}-{sku_suf.lower()}.svg"
                write_product_svg(prod_dir / filename, shape, color_hex, f"{name} - {v_title}")
                count += 1

    print(f"Generated hero, {len(CATEGORIES_DATA)} category banners, and {count} product/variant SVGs in {OUT_DIR}")


if __name__ == "__main__":
    main()
