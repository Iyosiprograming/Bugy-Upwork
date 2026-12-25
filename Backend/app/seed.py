"""Deterministic, idempotent seed script for Kestrel Goods local development.

Usage:
    python -m app.seed
"""
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import SessionLocal
from app.models.cart import Cart, CartItem
from app.models.catalog import Category, Product, ProductImage, ProductVariant
from app.models.coupon import Coupon, CouponRedemption
from app.models.inventory import InventoryMovement
from app.models.order import Order, OrderItem, OrderStatusHistory, ReturnRequest
from app.models.payment import Payment
from app.models.user import Address, User
from app.security import hash_password
from app.services.pricing_service import calculate_order_totals

CATEGORIES_DATA = [
    {
        "name": "Bags & Packs",
        "slug": "bags-packs",
        "description": "Weather-resistant backpacks, everyday totes, slings, and protective sleeves built for daily transit.",
        "image_url": "/images/categories/bags-packs.svg",
        "sort_order": 1,
    },
    {
        "name": "Workspace & Tech",
        "slug": "workspace-tech",
        "description": "Precision desk accessories, mechanical input tools, lighting, and modular cable storage.",
        "image_url": "/images/categories/workspace-tech.svg",
        "sort_order": 2,
    },
    {
        "name": "Drinkware",
        "slug": "drinkware",
        "description": "Vacuum-insulated tumblers, camp flasks, ceramic drippers, and borosilicate carafes.",
        "image_url": "/images/categories/drinkware.svg",
        "sort_order": 3,
    },
    {
        "name": "Travel & Carry",
        "slug": "travel-carry",
        "description": "Structured packing cubes, slim RFID wallets, dopp kits, and pocket organizers.",
        "image_url": "/images/categories/travel-carry.svg",
        "sort_order": 4,
    },
    {
        "name": "Outdoor & Camp",
        "slug": "outdoor-camp",
        "description": "Packable shelter comforts, rechargeable lighting, titanium campware, and dry storage.",
        "image_url": "/images/categories/outdoor-camp.svg",
        "sort_order": 5,
    },
    {
        "name": "Apparel & Accessories",
        "slug": "apparel-accessories",
        "description": "Heavyweight organic cotton layers, merino cold-weather essentials, and durable daily hardware.",
        "image_url": "/images/categories/apparel-accessories.svg",
        "sort_order": 6,
    },
]

# Tuple format:
# (slug, name, short_desc, base_price_cents, compare_at_cents, featured, shape, material, dims, weight_g, variants)
# variant tuple: (sku_suffix, title, color, color_hex, size, price_offset_cents, stock_qty)
CATALOG_DATA: dict[str, list[tuple]] = {
    "bags-packs": [
        ("summit-28l-pack", "Summit 28L Daypack", "Clamshell weatherproof backpack with suspended 16-inch laptop bay.", 18900, 21900, True, "backpack", "Recycled 840D Ballistic Nylon", "50 x 32 x 19 cm", 1180, [
            ("OBS", "Obsidian", "Obsidian", "#1F2328", "28L", 0, 14),
            ("SLG", "Slate Green", "Slate Green", "#3E5245", "28L", 0, 1),
            ("SND", "Warm Sand", "Warm Sand", "#C4B49A", "28L", 1000, 8),
        ]),
        ("metro-18l-pack", "Metro 18L Slim Pack", "Low-profile commuter backpack that stands upright on its own.", 13900, None, True, "backpack", "Waxed Recycled Canvas", "44 x 28 x 14 cm", 890, [
            ("CHR", "Charcoal", "Charcoal", "#2E3236", "18L", 0, 22),
            ("NVY", "Deep Navy", "Deep Navy", "#1F3047", "18L", 0, 16),
            ("TER", "Terracotta", "Terracotta", "#B45E41", "18L", 0, 0),
        ]),
        ("courier-10l-sling", "Courier 10L Crossbody Sling", "Ambidextrous sling bag with quick-release magnetic buckle.", 9500, 11000, False, "sling", "Ripstop Cordura", "36 x 22 x 11 cm", 470, [
            ("OBS", "Obsidian", "Obsidian", "#1F2328", "10L", 0, 34),
            ("KHK", "Field Khaki", "Field Khaki", "#8D8468", "10L", 0, 19),
        ]),
        ("harbor-market-tote", "Harbor Zippered Tote 22L", "Structured everyday tote with internal bottle sleeves and trolley pass-through.", 8900, None, True, "tote", "Heavyweight 16oz Canvas", "38 x 35 x 16 cm", 640, [
            ("NAT", "Natural Ecru", "Natural Ecru", "#DCD4C4", "22L", 0, 42),
            ("FOR", "Pine Forest", "Pine Forest", "#2F4A3C", "22L", 0, 28),
            ("BLK", "Ink Black", "Ink Black", "#1A1C1E", "22L", 500, 12),
        ]),
        ("weekender-40l-duffel", "Drift 40L Weekender Duffel", "Cabin-approved carry-on duffel with ventilated shoe tunnel.", 16800, 19500, False, "duffel", "TPU-Coated Recycled Nylon", "54 x 30 x 26 cm", 1320, [
            ("CHR", "Charcoal", "Charcoal", "#2E3236", "40L", 0, 11),
            ("SLG", "Olive Drab", "Olive Drab", "#565B42", "40L", 0, 4),
        ]),
        ("ridge-35l-travel-pack", "Ridge 35L Carry-On Pack", "Expandable travel backpack engineered for one-bag trips.", 22900, None, False, "backpack", "1000D Recycled Nylon", "52 x 34 x 22 cm", 1590, [
            ("OBS", "Obsidian", "Obsidian", "#1F2328", "35L", 0, 9),
            ("SLT", "Storm Slate", "Storm Slate", "#4C5866", "35L", 0, 6),
        ]),
        ("folio-14-sleeve", "Folio 14-Inch Laptop Sleeve", "Quilted microfiber sleeve with magnetic flap and pen loop.", 5400, None, False, "sleeve", "Recycled Felt & Vegan Trim", "34 x 24 x 2 cm", 260, [
            ("GRY", "Heather Grey", "Heather Grey", "#8B8E91", "14-inch", 0, 45),
            ("GR16", "Heather Grey", "Heather Grey", "#8B8E91", "16-inch", 600, 31),
            ("OBS", "Obsidian", "Obsidian", "#1F2328", "14-inch", 0, 27),
        ]),
        ("utility-hip-pack", "Trailhead 4L Hip Pack", "Minimal waist or chest pack with hidden passport pocket.", 5800, None, False, "sling", "210D Dyneema Grid", "24 x 14 x 7 cm", 195, [
            ("TER", "Rust Clay", "Rust Clay", "#A8543A", "4L", 0, 38),
            ("BLK", "Carbon Black", "Carbon Black", "#202225", "4L", 0, 49),
        ]),
        ("field-tech-pouch", "Field Desk & Tech Pouch", "Accordion-opening organizer for chargers, SSDs, and adapters.", 4800, None, False, "pouch", "Recycled 600D Polyester", "23 x 13 x 7 cm", 210, [
            ("OBS", "Obsidian", "Obsidian", "#1F2328", "Standard", 0, 56),
            ("NVY", "Deep Navy", "Deep Navy", "#1F3047", "Standard", 0, 29),
            ("SND", "Desert Sand", "Desert Sand", "#C9B79C", "Standard", 0, 3),
        ]),
    ],
    "workspace-tech": [
        ("tactile-75-keyboard", "Kestrel Tactile 75 Keyboard", "Gasket-mounted CNC aluminum wireless 75% mechanical keyboard.", 19900, 22900, True, "keyboard", "Anodized 6063 Aluminum", "32 x 13.5 x 3.2 cm", 1420, [
            ("OBS", "Obsidian", "Obsidian", "#1F2328", "Tactile Switch", 0, 1),
            ("SLV", "Raw Silver", "Raw Silver", "#BFC4C9", "Linear Switch", 0, 15),
            ("FOR", "Pine Green", "Pine Green", "#2F4A3C", "Silent Tactile", 1000, 7),
        ]),
        ("merino-desk-mat", "Wool-Felt Desk Mat", "Acoustic merino wool-felt mat with natural cork grip backing.", 6800, None, True, "deskmat", "Merino Felt & Cork", "80 x 35 x 0.4 cm", 410, [
            ("CHR", "Charcoal", "Charcoal", "#3A3D40", "Medium 80cm", 0, 39),
            ("GRY", "Warm Grey", "Warm Grey", "#9C9890", "Large 90cm", 1200, 24),
        ]),
        ("arc-monitor-riser", "Arc Walnut Monitor Stand", "Solid American walnut shelf sized to stow keyboards underneath.", 14900, None, False, "stand", "Walnut & Powder-Coated Steel", "56 x 22 x 10 cm", 2300, [
            ("WLN", "Walnut / Black", "Walnut", "#6E4D37", "Standard", 0, 18),
            ("OAK", "White Oak / White", "White Oak", "#C8AB86", "Standard", 0, 13),
        ]),
        ("halo-task-lamp", "Halo Articulated Desk Lamp", "High-CRI dimmable LED bar lamp with weighted brass base.", 12900, 14900, True, "lamp", "Brushed Aluminum & Brass", "42 x 16 x 48 cm", 1680, [
            ("BLK", "Matte Black", "Matte Black", "#232528", "Standard", 0, 21),
            ("SND", "Warm Stone", "Warm Stone", "#D4CCBC", "Standard", 0, 9),
        ]),
        ("precision-ergo-mouse", "Drift Wireless Mouse", "Quiet-click dual-mode Bluetooth & 2.4GHz ergonomic mouse.", 7900, None, False, "mouse", "Matte Recycled Polycarbonate", "11.8 x 6.5 x 3.9 cm", 98, [
            ("OBS", "Obsidian", "Obsidian", "#1F2328", "Standard", 0, 44),
            ("SLT", "Mist Slate", "Mist Slate", "#6E7B85", "Standard", 0, 26),
        ]),
        ("usb4-dock-hub", "Axis 9-in-1 USB-C Hub", "Compact aluminum hub with 100W PD, HDMI 2.1, SD, and 2.5GbE.", 8900, None, False, "hub", "CNC Aluminum", "13 x 4.5 x 1.6 cm", 165, [
            ("GRY", "Space Grey", "Space Grey", "#5A5E63", "Standard", 0, 32),
            ("SLV", "Silver", "Silver", "#C5C8CC", "Standard", 0, 20),
        ]),
        ("mag-cable-anchors", "Weighted Cable Anchors (3-Pack)", "Non-slip silicone-core desktop cable clips keeping cords aligned.", 2900, None, False, "pouch", "Solid Zinc & Silicone", "4 x 4 x 2.2 cm", 180, [
            ("BLK", "Obsidian", "Obsidian", "#1F2328", "3-Pack", 0, 75),
            ("TER", "Terracotta", "Terracotta", "#B45E41", "3-Pack", 0, 41),
        ]),
        ("nomad-laptop-stand", "Nomad Folding Laptop Stand", "Pocket-flat anodized riser offering 6 ergonomic tilt angles.", 4900, None, False, "stand", "Anodized Aluminum", "24 x 4.5 x 1.2 cm", 240, [
            ("SLV", "Silver", "Silver", "#C2C6CA", "Standard", 0, 52),
            ("CHR", "Charcoal", "Charcoal", "#2E3236", "Standard", 0, 0),
        ]),
        ("brass-grid-notebook", "Dot-Grid Brass Spiral Notebook", "Lay-flat 120gsm fountain-pen-friendly archive paper notebook.", 2400, None, False, "notebook", "FSC Cotton Paper & Brass", "21 x 14.8 x 1.4 cm", 320, [
            ("SLG", "Sage Cover", "Sage", "#6E7F6B", "A5 / 160pp", 0, 88),
            ("CHR", "Graphite Cover", "Graphite", "#33373B", "A5 / 160pp", 0, 64),
        ]),
    ],
    "drinkware": [
        ("ridge-20oz-tumbler", "Ridge 20oz Insulated Tumbler", "Double-wall ceramic-lined tumbler that keeps coffee hot for 6 hours.", 3600, 4200, True, "tumbler", "18/8 Stainless & Ceramic Lining", "18.5 x 8.2 cm", 315, [
            ("TER", "Terracotta", "Terracotta", "#B45E41", "20oz", 0, 1),
            ("OBS", "Obsidian", "Obsidian", "#1F2328", "20oz", 0, 48),
            ("FOR", "Pine Green", "Pine Green", "#2F4A3C", "20oz", 0, 35),
        ]),
        ("alpine-32oz-flask", "Alpine 32oz Wide-Mouth Flask", "Trail-tough vacuum flask with silent silicone boot and loop cap.", 4400, None, True, "bottle", "18/8 Stainless Steel", "25 x 9 cm", 440, [
            ("SLT", "Storm Slate", "Storm Slate", "#4C5866", "32oz", 0, 37),
            ("SND", "Bone Sand", "Bone Sand", "#D5CCB8", "32oz", 0, 29),
            ("BLK", "Obsidian", "Obsidian", "#1F2328", "32oz", 0, 52),
        ]),
        ("commuter-12oz-mug", "Commuter 12oz Leakproof Mug", "Splash-guard sip lid engineered to drop directly into side pockets.", 3200, None, False, "tumbler", "18/8 Stainless Steel", "14.5 x 7.7 cm", 255, [
            ("CHR", "Charcoal", "Charcoal", "#2E3236", "12oz", 0, 61),
            ("OCH", "Ochre", "Ochre", "#C28F3A", "12oz", 0, 22),
        ]),
        ("kiln-pourover-dripper", "Kiln Ceramic Pour-Over Dripper", "Hand-glazed stoneware cone designed for balanced extraction.", 4200, None, True, "carafe", "High-Fire Stoneware", "12 x 11 x 10 cm", 390, [
            ("SND", "Speckled Cream", "Cream", "#E4DDD0", "02 Size", 0, 26),
            ("CHR", "Matte Basalt", "Basalt", "#2D3033", "02 Size", 0, 18),
        ]),
        ("prism-glass-carafe", "Prism Borosilicate Carafe", "Heat-resistant server carafe paired with a silicone collar.", 4800, None, False, "carafe", "Borosilicate Glass", "15 x 12 cm", 340, [
            ("CLR", "Clear / Amber", "Amber Collar", "#B97D3C", "600ml", 0, 21),
            ("SMK", "Smoke / Charcoal", "Charcoal Collar", "#363A3E", "600ml", 0, 14),
        ]),
        ("sprint-18oz-bottle", "Sprint 18oz Straw Bottle", "One-hand flip straw hydration bottle with powder-coat grip.", 3400, None, False, "bottle", "18/8 Stainless Steel", "22 x 7.3 cm", 285, [
            ("NVY", "Deep Navy", "Deep Navy", "#1F3047", "18oz", 0, 40),
            ("SLG", "Moss", "Moss", "#4F6452", "18oz", 0, 2),
        ]),
        ("camp-enamel-mug-set", "Camp Enamel Mug Duo", "Kiln-hardened steel mugs with stainless rims for stove or desk.", 3800, None, False, "tumbler", "Porcelain-Enamel Steel", "9 x 8.5 cm", 310, [
            ("CRM", "Cream & Forest", "Cream", "#E5DFD3", "Set of 2", 0, 47),
            ("SLT", "Slate & Black", "Slate", "#4C5866", "Set of 2", 0, 33),
        ]),
        ("titanium-pocket-flask", "Titanium 8oz Trail Flask", "Ultralight flavor-neutral hip flask with tethered cap.", 5800, None, False, "bottle", "Grade-1 Titanium", "13 x 9 x 2.6 cm", 92, [
            ("TIT", "Brushed Titanium", "Titanium", "#9BA0A6", "8oz", 0, 17),
        ]),
        ("stoneware-espresso-cups", "Stacking Espresso Cups (4-Pack)", "Thick-walled cups retaining crema heat and stacking neatly.", 4600, None, False, "tumbler", "Matte Glazed Ceramic", "6.5 x 6 cm", 520, [
            ("TER", "Earth Assortment", "Terracotta", "#B45E41", "4-Pack", 0, 25),
            ("CHR", "Monochrome", "Charcoal", "#32363A", "4-Pack", 0, 19),
        ]),
    ],
    "travel-carry": [
        ("compression-cube-trio", "Compression Packing Cube Trio", "Dual-zip compression cubes reducing luggage volume by up to 40%.", 6400, 7600, True, "pouch", "70D Ripstop Recycled Nylon", "Assorted S/M/L", 310, [
            ("SLT", "Storm Slate", "Storm Slate", "#4C5866", "3-Piece Set", 0, 43),
            ("BLK", "Obsidian", "Obsidian", "#1F2328", "3-Piece Set", 0, 38),
            ("TER", "Terracotta", "Terracotta", "#B45E41", "3-Piece Set", 0, 15),
        ]),
        ("hang-flat-dopp-kit", "Hang-Flat Toiletry Kit", "Leak-lined wash bag that opens completely flat or hangs vertically.", 5200, None, False, "pouch", "Recycled Waterproof Nylon", "25 x 15 x 9 cm", 245, [
            ("OBS", "Obsidian", "Obsidian", "#1F2328", "Standard", 0, 51),
            ("SLG", "Sage Olive", "Sage Olive", "#5E6B58", "Standard", 0, 27),
        ]),
        ("slim-passport-wallet", "Horizon Passport Folio", "Full-grain vegetable-tanned leather wallet holding 2 passports and boarding pass.", 7800, None, True, "wallet", "Vegetable-Tanned Leather", "14.5 x 10.5 x 1.2 cm", 110, [
            ("SAD", "Saddle Tan", "Saddle Tan", "#9E643B", "Standard", 0, 31),
            ("BLK", "Obsidian", "Obsidian", "#1F2328", "Standard", 0, 24),
        ]),
        ("bifold-card-wallet", "Apex Slim Card Sleeve", "Minimal pull-tab leather wallet built for 4 to 8 cards plus folded bills.", 4800, None, False, "wallet", "Full-Grain Leather", "10 x 7 x 0.9 cm", 52, [
            ("BRN", "Espresso", "Espresso", "#4D3324", "Standard", 0, 58),
            ("NVY", "Midnight Navy", "Navy", "#1E2C40", "Standard", 0, 34),
            ("TER", "Cognac", "Cognac", "#B36A3E", "Standard", 0, 0),
        ]),
        ("anodized-luggage-tags", "Anodized Luggage Tags (Pair)", "Privacy-shielded aluminum tags with braided steel loops.", 2800, None, False, "tag", "CNC Aluminum & Steel Wire", "8.5 x 4.5 cm", 74, [
            ("BLK", "Matte Black", "Black", "#202225", "2-Pack", 0, 82),
            ("BRS", "Champagne Brass", "Brass", "#B69B66", "2-Pack", 0, 46),
        ]),
        ("orbit-key-organizer", "Orbit Key Organizer", "Silent stacked leather key holder eliminating pocket jingle.", 3900, None, False, "wallet", "Leather & Stainless Hardware", "8.6 x 2.2 x 1.8 cm", 42, [
            ("CHR", "Charcoal", "Charcoal", "#2E3236", "2–7 Keys", 0, 67),
            ("TAN", "Caramel", "Caramel", "#AA7444", "2–7 Keys", 0, 41),
        ]),
        ("packable-day-tote", "Pocket Packable 15L Tote", "Featherweight grocery and beach tote folding down to egg size.", 2600, None, False, "tote", "30D Siliconized Ripstop", "40 x 36 x 12 cm", 68, [
            ("FOR", "Pine", "Pine", "#2F4A3C", "15L", 0, 94),
            ("TER", "Sienna", "Sienna", "#B0583C", "15L", 0, 63),
        ]),
        ("shoe-pouch-pair", "Transit Breathable Shoe Bags", "Water-resistant drawstring shoe sacks protecting packed garments.", 2400, None, False, "pouch", "Recycled Ripstop Nylon", "38 x 24 cm", 95, [
            ("GRY", "Slate Grey", "Slate Grey", "#5F666E", "2-Pack", 0, 72),
        ]),
        ("merino-travel-eye-mask", "Merino Contoured Sleep Mask", "Zero-pressure molded sleep mask with breathable merino lining.", 2800, None, False, "pouch", "Merino Wool & Memory Foam", "22 x 9 cm", 38, [
            ("CHR", "Charcoal", "Charcoal", "#323538", "One Size", 0, 49),
            ("NVY", "Navy", "Navy", "#1F3047", "One Size", 0, 36),
        ]),
    ],
    "outdoor-camp": [
        ("ember-camp-lantern", "Ember Rechargeable Lantern", "Warm 2700K LED filament lantern with 80-hour dimmable runtime.", 7400, 8800, True, "lantern", "Powder-Coated Steel & Glass", "12 x 12 x 21 cm", 560, [
            ("FOR", "Forest Green", "Forest Green", "#2F4A3C", "Standard", 0, 19),
            ("TER", "Terracotta", "Terracotta", "#B45E41", "Standard", 0, 14),
            ("BLK", "Obsidian", "Obsidian", "#1F2328", "Standard", 0, 22),
        ]),
        ("highland-merino-blanket", "Highland Camp Blanket", "Packable wool-blend blanket with snap loops and water-repellent shell.", 12800, None, True, "blanket", "Recycled Merino Blend", "200 x 140 cm", 980, [
            ("OCH", "Ochre Plaid", "Ochre", "#C28F3A", "Standard", 0, 16),
            ("SLT", "Storm Slate", "Slate", "#4C5866", "Standard", 0, 23),
        ]),
        ("horizon-folding-chair", "Basecamp Low Folding Chair", "Shock-corded aluminum camp chair supporting 145 kg in a 1 kg bundle.", 11500, None, False, "chair", "7075 Aluminum & 600D Canvas", "52 x 50 x 65 cm", 1040, [
            ("KHK", "Field Khaki", "Khaki", "#8D8468", "Standard", 0, 12),
            ("CHR", "Charcoal", "Charcoal", "#2E3236", "Standard", 0, 4),
        ]),
        ("titanium-cook-set", "Ultralight Titanium Cookset", "Nesting 900ml pot and skillet lid built for alpine canister stoves.", 8600, None, False, "pot", "Grade-1 Titanium", "13 x 10.5 cm", 162, [
            ("TIT", "Raw Titanium", "Titanium", "#9BA0A6", "900ml", 0, 27),
        ]),
        ("beam-400-headlamp", "Beam 400 USB-C Headlamp", "Flood-and-spot rechargeable headlamp with red night-vision mode.", 4600, None, False, "lantern", "Recycled ABS & Woven Strap", "6.2 x 3.8 x 3.4 cm", 78, [
            ("BLK", "Charcoal", "Charcoal", "#2D3033", "400lm", 0, 45),
            ("OCH", "Signal Ochre", "Ochre", "#CC8F2E", "400lm", 0, 31),
        ]),
        ("drybag-20l-rolltop", "Cascade 20L Roll-Top Dry Bag", "RF-welded waterproof dry sack for kayaking and wet backcountry travel.", 3800, None, False, "duffel", "210D TPU Nylon", "58 x 24 cm", 145, [
            ("SLT", "Slate Blue", "Slate Blue", "#46637A", "20L", 0, 52),
            ("TER", "Signal Clay", "Clay", "#B45E41", "20L", 0, 38),
        ]),
        ("pocket-camp-bellows", "Collapsible Fire Bellows & Multi-Tool", "Telescoping steel blow tube tucked inside a weatherproof sheath.", 2200, None, False, "tag", "304 Stainless Steel", "13 cm collapsed", 65, [
            ("SLV", "Brushed Steel", "Steel", "#A5AAB0", "Standard", 0, 64),
        ]),
        ("insulated-sit-pad", "Trailhead Folding Sit Pad", "Closed-cell foam seat cushion with reflective heat layer.", 2500, None, False, "blanket", "IXPE Closed-Cell Foam", "38 x 28 cm", 60, [
            ("SLG", "Moss Olive", "Olive", "#56634D", "Standard", 0, 77),
        ]),
        ("weatherproof-matches-kit", "Storm Match & Striker Capsule", "Machined aluminum waterproof case loaded with 25 windproof matches.", 1900, None, False, "bottle", "Anodized Aluminum", "8.5 x 2.8 cm", 58, [
            ("BRS", "Raw Brass", "Brass", "#B69B66", "Standard", 0, 91),
            ("OBS", "Obsidian", "Obsidian", "#1F2328", "Standard", 0, 54),
        ]),
    ],
    "apparel-accessories": [
        ("heavyweight-pocket-tee", "Heavyweight 260gsm Pocket Tee", "Garment-dyed organic cotton tee built to hold its collar shape.", 4200, None, True, "tee", "100% Organic Combed Cotton", "Relaxed Fit", 280, [
            ("OBS-M", "Obsidian / M", "Obsidian", "#1F2328", "M", 0, 32),
            ("OBS-L", "Obsidian / L", "Obsidian", "#1F2328", "L", 0, 26),
            ("SND-M", "Bone Sand / M", "Bone Sand", "#D5CCB8", "M", 0, 29),
            ("FOR-L", "Pine Forest / L", "Pine Forest", "#2F4A3C", "L", 0, 18),
        ]),
        ("merino-watch-beanie", "Merino Ribbed Watch Beanie", "Itch-free midweight merino knit regulating warmth year-round.", 3800, None, True, "beanie", "100% RWS Merino Wool", "One Size", 96, [
            ("CHR", "Charcoal", "Charcoal", "#2E3236", "One Size", 0, 48),
            ("TER", "Terracotta", "Terracotta", "#B45E41", "One Size", 0, 33),
            ("OCH", "Mustard Ochre", "Ochre", "#C28F3A", "One Size", 0, 21),
        ]),
        ("canvas-field-cap", "Unstructured Canvas Field Cap", "Soft brushed cotton 6-panel cap with leather strapback.", 3400, None, False, "cap", "Organic Brushed Canvas", "Adjustable", 92, [
            ("SLG", "Sage Olive", "Sage Olive", "#5E6B58", "Adjustable", 0, 41),
            ("NVY", "Deep Navy", "Deep Navy", "#1F3047", "Adjustable", 0, 37),
            ("BLK", "Obsidian", "Obsidian", "#1F2328", "Adjustable", 0, 2),
        ]),
        ("grid-fleece-pullover", "Cascade Grid Fleece Pullover", "Breathable half-zip midlayer engineered for cabin to trail.", 11800, 13800, False, "hoodie", "Recycled Polartec Grid Fleece", "Athletic Fit", 420, [
            ("SLT-M", "Storm Slate / M", "Storm Slate", "#4C5866", "M", 0, 19),
            ("SLT-L", "Storm Slate / L", "Storm Slate", "#4C5866", "L", 0, 14),
            ("KHK-M", "Field Khaki / M", "Field Khaki", "#8D8468", "M", 0, 11),
        ]),
        ("merino-crew-socks-3pk", "Merino Everyday Crew Socks (3-Pack)", "Reinforced heel-and-toe cushioned socks resisting odor naturally.", 4800, None, False, "socks", "68% Merino / 29% Nylon / 3% Elastane", "M / L", 180, [
            ("CHR-M", "Charcoal Mix / M", "Charcoal", "#3A3D40", "M (US 7–9)", 0, 62),
            ("CHR-L", "Charcoal Mix / L", "Charcoal", "#3A3D40", "L (US 10–12)", 0, 54),
        ]),
        ("stretch-webbing-belt", "Alpine Magnetic Webbing Belt", "Infinitely adjustable woven belt with low-profile aircraft buckle.", 4400, None, False, "belt", "Recycled Nylon & 7075 Alloy", "Up to 44\" waist", 125, [
            ("BLK", "Obsidian", "Obsidian", "#1F2328", "Standard", 0, 49),
            ("KHK", "Field Khaki", "Khaki", "#8D8468", "Standard", 0, 35),
        ]),
        ("organic-french-terry-hoodie", "Studio Heavyweight Hoodie", "420gsm loopback cotton fleece with double-lined hood.", 10800, None, False, "hoodie", "Organic French Terry Cotton", "Boxy Relaxed Fit", 690, [
            ("CHR-M", "Washed Charcoal / M", "Charcoal", "#363A3E", "M", 0, 21),
            ("CHR-L", "Washed Charcoal / L", "Charcoal", "#363A3E", "L", 0, 17),
            ("SND-M", "Stone Sand / M", "Stone Sand", "#C9BFA9", "M", 0, 12),
        ]),
        ("merino-neck-gaiter", "Merino Trail Neck Gaiter", "Convertible scarf and ear warmer packed into a jacket pocket.", 3200, None, False, "beanie", "100% Superfine Merino", "One Size", 55, [
            ("OBS", "Obsidian", "Obsidian", "#1F2328", "One Size", 0, 43),
            ("FOR", "Pine Green", "Pine Green", "#2F4A3C", "One Size", 0, 29),
        ]),
        ("full-grain-valet-tray", "Leather & Brass Valet Tray", "Corner-snap catchall tray for keys, watch, and pocket gear.", 4600, None, False, "wallet", "Bridle Leather & Solid Brass", "16 x 16 x 3 cm", 145, [
            ("SAD", "Saddle Brown", "Saddle Brown", "#8C5632", "Standard", 0, 38),
            ("OBS", "Obsidian", "Obsidian", "#1F2328", "Standard", 0, 27),
        ]),
    ],
}


def _now() -> datetime:
    return datetime.now(timezone.utc)


def seed_database(db: Session) -> dict[str, int]:
    settings = get_settings()
    stats = {"users": 0, "categories": 0, "products": 0, "variants": 0, "coupons": 0, "orders": 0}

    # 1. Users (admin + synthetic local customers)
    user_defs = [
        (settings.seed_admin_email, "Hannah Morales (Admin)", "+1-503-555-0100", settings.seed_admin_password, "admin"),
        ("ops@kestrelgoods.example", "Devon Clark (Ops Admin)", "+1-503-555-0101", "OpsPass123!", "admin"),
        ("alex.rivera@kestrelgoods.example", "Alex Rivera", "+1-206-555-0112", "CustomerPass123!", "customer"),
        ("jordan.lee@kestrelgoods.example", "Jordan Lee", "+1-415-555-0124", "CustomerPass123!", "customer"),
        ("maya.patel@kestrelgoods.example", "Maya Patel", "+1-512-555-0138", "CustomerPass123!", "customer"),
        ("sam.chen@kestrelgoods.example", "Sam Chen", "+1-303-555-0149", "CustomerPass123!", "customer"),
        ("taylor.brooks@kestrelgoods.example", "Taylor Brooks", "+1-617-555-0155", "CustomerPass123!", "customer"),
    ]
    users_by_email: dict[str, User] = {}
    for email, name, phone, pwd, role in user_defs:
        existing = db.execute(select(User).where(User.email == email)).scalars().first()
        if not existing:
            existing = User(
                email=email,
                full_name=name,
                phone=phone,
                password_hash=hash_password(pwd),
                role=role,
                is_active=True,
            )
            db.add(existing)
            db.flush()
            stats["users"] += 1
        users_by_email[email] = existing

    # Addresses for customers
    address_seeds = [
        ("alex.rivera@kestrelgoods.example", "Home", "Alex Rivera", "418 Alder Street", "Apt 4B", "Seattle", "WA", "98104", "US", "+1-206-555-0112", True),
        ("alex.rivera@kestrelgoods.example", "Studio", "Alex Rivera", "1220 Western Ave", "Suite 300", "Seattle", "WA", "98101", "US", "+1-206-555-0199", False),
        ("jordan.lee@kestrelgoods.example", "Home", "Jordan Lee", "742 Valencia St", None, "San Francisco", "CA", "94110", "US", "+1-415-555-0124", True),
        ("maya.patel@kestrelgoods.example", "Home", "Maya Patel", "1809 South Congress Ave", None, "Austin", "TX", "78704", "US", "+1-512-555-0138", True),
        ("sam.chen@kestrelgoods.example", "Home", "Sam Chen", "1540 Blake St", "Unit 7", "Denver", "CO", "80202", "US", "+1-303-555-0149", True),
        ("taylor.brooks@kestrelgoods.example", "Home", "Taylor Brooks", "290 Newbury St", "Apt 2", "Boston", "MA", "02115", "US", "+1-617-555-0155", True),
    ]
    for email, label, recip, l1, l2, city, st, zipc, country, phone, is_def in address_seeds:
        u = users_by_email[email]
        has_addr = db.execute(select(Address).where(Address.user_id == u.id, Address.label == label)).scalars().first()
        if not has_addr:
            db.add(Address(
                user_id=u.id, label=label, recipient_name=recip, line1=l1, line2=l2,
                city=city, state=st, postal_code=zipc, country=country, phone=phone, is_default=is_def,
            ))
    db.flush()

    # 2. Categories
    cats_by_slug: dict[str, Category] = {}
    for c in CATEGORIES_DATA:
        existing = db.execute(select(Category).where(Category.slug == c["slug"])).scalars().first()
        if not existing:
            existing = Category(**c, is_active=True)
            db.add(existing)
            db.flush()
            stats["categories"] += 1
        cats_by_slug[c["slug"]] = existing

    # 3. Products & Variants (54 products)
    variants_by_sku: dict[str, ProductVariant] = {}
    base_time = _now() - timedelta(days=90)
    idx_counter = 0

    for cat_slug, items in CATALOG_DATA.items():
        cat = cats_by_slug[cat_slug]
        cat_prefix = cat_slug.split("-")[0][:4].upper()
        for prod_idx, (slug, name, short_desc, base_price, compare_at, featured, shape, material, dims, weight_g, variants) in enumerate(items, start=1):
            idx_counter += 1
            product = db.execute(select(Product).where(Product.slug == slug)).scalars().first()
            if not product:
                created_ts = base_time + timedelta(days=idx_counter)
                product = Product(
                    category_id=cat.id,
                    name=name,
                    slug=slug,
                    short_description=short_desc,
                    description=(
                        f"{short_desc} Crafted from {material.lower()}, the {name} is designed for "
                        f"dependable daily performance with restrained industrial detailing. "
                        f"Covered by Kestrel Goods' 5-year repair warranty."
                    ),
                    brand="Kestrel Goods",
                    base_price_cents=base_price,
                    compare_at_price_cents=compare_at,
                    material=material,
                    dimensions=dims,
                    weight_grams=weight_g,
                    is_featured=featured,
                    is_active=True,
                    created_at=created_ts,
                    updated_at=created_ts,
                )
                db.add(product)
                db.flush()
                stats["products"] += 1

                primary_svg = f"/images/products/{slug}.svg"
                db.add(ProductImage(
                    product_id=product.id,
                    url=primary_svg,
                    alt_text=f"{name} studio product view",
                    sort_order=0,
                    is_primary=True,
                ))

            for v_idx, (sku_suf, v_title, color, color_hex, size, price_off, stock_qty) in enumerate(variants):
                sku = f"KST-{cat_prefix}-{prod_idx:03d}-{sku_suf}"
                variant = db.execute(select(ProductVariant).where(ProductVariant.sku == sku)).scalars().first()
                if not variant:
                    v_img = f"/images/products/{slug}-{sku_suf.lower()}.svg" if v_idx > 0 else f"/images/products/{slug}.svg"
                    variant = ProductVariant(
                        product_id=product.id,
                        sku=sku,
                        title=v_title,
                        color=color,
                        color_hex=color_hex,
                        size=size,
                        price_cents=base_price + price_off,
                        stock_quantity=stock_qty,
                        low_stock_threshold=5,
                        image_url=v_img,
                        sort_order=v_idx,
                        is_active=True,
                    )
                    db.add(variant)
                    db.flush()
                    stats["variants"] += 1
                    if stock_qty > 0:
                        db.add(InventoryMovement(
                            variant_id=variant.id,
                            delta=stock_qty,
                            quantity_before=0,
                            quantity_after=stock_qty,
                            reason="initial_seed",
                            reference_type="seed",
                            reference_id="initial",
                            note="Initial synthetic development stock",
                            created_at=base_time,
                        ))
                variants_by_sku[sku] = variant

    # 4. Coupons
    now = _now()
    coupon_defs = [
        ("WELCOME10", "10% off orders over $40", "percentage", 10, 4000, None, 500, 1, now - timedelta(days=60), now + timedelta(days=180), True),
        ("SAVE20", "20% off orders over $100 (up to $80 off)", "percentage", 20, 10000, 8000, 200, 2, now - timedelta(days=30), now + timedelta(days=120), True),
        ("FLAT15", "$15 off orders over $75", "fixed_amount", 1500, 7500, None, 100, 2, now - timedelta(days=30), now + timedelta(days=120), True),
        ("FREESHIP", "Free standard shipping on orders over $50", "free_shipping", 0, 5000, None, 300, 3, now - timedelta(days=30), now + timedelta(days=180), True),
        ("EXPIRED50", "Seasonal 50% off promotion (expired)", "percentage", 50, 5000, None, 50, 1, now - timedelta(days=90), now - timedelta(days=5), True),
        ("LIMITED1", "Single-use $25 promo voucher", "fixed_amount", 2500, 3000, None, 1, 1, now - timedelta(days=10), now + timedelta(days=90), True),
    ]
    coupons_by_code: dict[str, Coupon] = {}
    for code, desc, dtype, dval, min_ord, max_disc, max_u, max_pu, starts, expires, active in coupon_defs:
        existing = db.execute(select(Coupon).where(Coupon.code == code)).scalars().first()
        if not existing:
            existing = Coupon(
                code=code, description=desc, discount_type=dtype, discount_value=dval,
                min_order_cents=min_ord, max_discount_cents=max_disc, max_uses=max_u,
                max_uses_per_user=max_pu, times_used=0, starts_at=starts, expires_at=expires, is_active=active,
            )
            db.add(existing)
            db.flush()
            stats["coupons"] += 1
        coupons_by_code[code] = existing

    # 5. Saved Cart for Alex Rivera (useful for guest-merge test scenario)
    alex = users_by_email["alex.rivera@kestrelgoods.example"]
    alex_cart = db.execute(select(Cart).where(Cart.user_id == alex.id)).scalars().first()
    if not alex_cart:
        alex_cart = Cart(user_id=alex.id)
        db.add(alex_cart)
        db.flush()
        tumbler_obs = variants_by_sku["KST-DRIN-001-OBS"]
        db.add(CartItem(
            cart_id=alex_cart.id,
            variant_id=tumbler_obs.id,
            quantity=2,
            unit_price_cents_snapshot=tumbler_obs.price_cents,
        ))
        db.flush()

    # 6. Sample Orders across all 8 lifecycle states
    jordan = users_by_email["jordan.lee@kestrelgoods.example"]
    maya = users_by_email["maya.patel@kestrelgoods.example"]
    taylor = users_by_email["taylor.brooks@kestrelgoods.example"]

    order_specs = [
        ("KG-20261201-A101", alex, "delivered", "succeeded", [("KST-BAGS-001-OBS", 1), ("KST-DRIN-001-OBS", 1)], "WELCOME10", 24, "UPS", "1Z999AA10123456784"),
        ("KG-20261205-A102", alex, "shipped", "succeeded", [("KST-WORK-002-CHR", 1), ("KST-TRAV-001-SLT", 1)], None, 10, "FedEx", "794644790128"),
        ("KG-20261212-A103", alex, "paid", "succeeded", [("KST-WORK-004-BLK", 1)], "FLAT15", 3, None, None),
        ("KG-20261215-A104", alex, "cancelled", "cancelled", [("KST-OUTD-001-FOR", 1)], None, 14, None, None),
        ("KG-20261202-J201", jordan, "delivered", "succeeded", [("KST-WORK-001-SLV", 1), ("KST-WORK-005-OBS", 1)], "SAVE20", 21, "UPS", "1Z999AA10987654321"),
        ("KG-20261214-J202", jordan, "processing", "succeeded", [("KST-BAGS-004-NAT", 2)], None, 4, None, None),
        ("KG-20261218-J203", jordan, "pending_payment", "failed", [("KST-APPA-004-SLT-M", 1)], None, 1, None, None),
        ("KG-20261219-J204", jordan, "payment_processing", "pending", [("KST-DRIN-002-BLK", 2)], "FREESHIP", 1, None, None),
        ("KG-20261208-M301", maya, "refunded", "refunded", [("KST-TRAV-003-SAD", 1)], None, 17, "UPS", "1Z999AA10555666777"),
        ("KG-20261216-T401", taylor, "delivered", "succeeded", [("KST-APPA-001-OBS-M", 2), ("KST-APPA-002-TER", 1)], None, 11, "USPS", "9400111899223849102"),
    ]

    orders_by_num: dict[str, Order] = {}
    for ord_num, u, status_val, pay_status, sku_qtys, c_code, days_ago, carrier, tracking in order_specs:
        existing = db.execute(select(Order).where(Order.order_number == ord_num)).scalars().first()
        if existing:
            orders_by_num[ord_num] = existing
            continue

        addr = db.execute(select(Address).where(Address.user_id == u.id).order_by(Address.is_default.desc())).scalars().first()
        assert addr is not None
        sub = 0
        line_rows = []
        for sku, qty in sku_qtys:
            v = variants_by_sku[sku]
            p = db.get(Product, v.product_id)
            assert p is not None
            lt = v.price_cents * qty
            sub += lt
            line_rows.append((p, v, qty, lt))

        prod_disc = 0
        free_ship = False
        coupon_obj = coupons_by_code.get(c_code) if c_code else None
        if coupon_obj:
            if coupon_obj.discount_type == "percentage":
                prod_disc = round(sub * coupon_obj.discount_value / 100)
                if coupon_obj.max_discount_cents:
                    prod_disc = min(prod_disc, coupon_obj.max_discount_cents)
            elif coupon_obj.discount_type == "fixed_amount":
                prod_disc = min(coupon_obj.discount_value, sub)
            elif coupon_obj.discount_type == "free_shipping":
                free_ship = True

        totals = calculate_order_totals(
            subtotal_cents=sub, shipping_method="standard",
            product_discount_cents=prod_disc, free_shipping=free_ship,
        )
        created = now - timedelta(days=days_ago)
        order = Order(
            order_number=ord_num,
            user_id=u.id,
            status=status_val,
            currency="USD",
            subtotal_cents=totals["subtotal_cents"],
            discount_cents=totals["discount_cents"],
            shipping_cents=totals["shipping_cents"],
            tax_cents=totals["tax_cents"],
            total_cents=totals["total_cents"],
            coupon_id=coupon_obj.id if coupon_obj else None,
            coupon_code=c_code,
            shipping_method="standard",
            ship_recipient_name=addr.recipient_name,
            ship_line1=addr.line1,
            ship_line2=addr.line2,
            ship_city=addr.city,
            ship_state=addr.state,
            ship_postal_code=addr.postal_code,
            ship_country=addr.country,
            ship_phone=addr.phone,
            tracking_carrier=carrier,
            tracking_number=tracking,
            paid_at=(created + timedelta(minutes=2)) if status_val in ("paid", "processing", "shipped", "delivered", "refunded") else None,
            shipped_at=(created + timedelta(days=1)) if status_val in ("shipped", "delivered", "refunded") else None,
            delivered_at=(created + timedelta(days=4)) if status_val == "delivered" else None,
            cancelled_at=(created + timedelta(hours=3)) if status_val == "cancelled" else None,
            refunded_at=(created + timedelta(days=6)) if status_val == "refunded" else None,
            created_at=created,
            updated_at=created,
        )
        db.add(order)
        db.flush()
        stats["orders"] += 1

        for p, v, qty, lt in line_rows:
            db.add(OrderItem(
                order_id=order.id,
                product_id=p.id,
                variant_id=v.id,
                product_name=p.name,
                variant_title=v.title,
                sku=v.sku,
                image_url=v.image_url,
                quantity=qty,
                unit_price_cents=v.price_cents,
                line_total_cents=lt,
            ))

        db.add(OrderStatusHistory(
            order_id=order.id, from_status=None, to_status="pending_payment",
            actor_user_id=u.id, note="Order placed (seeded)", created_at=created,
        ))
        if status_val != "pending_payment":
            db.add(OrderStatusHistory(
                order_id=order.id, from_status="pending_payment", to_status=status_val,
                actor_user_id=u.id, note=f"Seeded order state: {status_val}", created_at=created + timedelta(hours=1),
            ))

        db.add(Payment(
            order_id=order.id,
            provider="simulated",
            provider_reference=f"sim_seed_{ord_num.lower()}",
            is_simulated=True,
            status=pay_status,
            amount_cents=order.total_cents,
            currency="USD",
            card_last4="0002" if pay_status == "failed" else ("0001" if pay_status == "pending" else "4242"),
            card_brand="Visa (Test)",
            failure_code="card_declined" if pay_status == "failed" else None,
            failure_message="Simulated decline: test payment was declined by the mock issuer." if pay_status == "failed" else None,
            created_at=created,
            updated_at=created,
        ))

        if coupon_obj and status_val not in ("cancelled",):
            coupon_obj.times_used += 1
            db.add(CouponRedemption(
                coupon_id=coupon_obj.id, user_id=u.id, order_id=order.id,
                discount_applied_cents=totals["discount_cents"], created_at=created,
            ))

        orders_by_num[ord_num] = order

    # 7. Sample Return Requests
    ret_specs = [
        ("KG-20261216-T401", taylor, "return", "requested", "Sizing ran slightly snug on the heavyweight tee; requesting exchange/refund.", None),
        ("KG-20261208-M301", maya, "return", "completed", "Gift recipient already owned the same passport folio.", "Approved and refunded in full."),
        ("KG-20261201-A101", alex, "return", "rejected", "Changed mind after outdoor trip.", "Outside 30-day unused return window."),
    ]
    for ord_num, u, rtype, rstat, reason, admin_note in ret_specs:
        order = orders_by_num[ord_num]
        exists = db.execute(select(ReturnRequest).where(ReturnRequest.order_id == order.id)).scalars().first()
        if not exists:
            db.add(ReturnRequest(
                order_id=order.id,
                user_id=u.id,
                request_type=rtype,
                status=rstat,
                reason=reason,
                refund_amount_cents=order.total_cents,
                restock_items=True,
                admin_note=admin_note,
                resolved_at=(now - timedelta(days=1)) if rstat != "requested" else None,
            ))

    db.commit()
    return stats


def main() -> None:
    db = SessionLocal()
    try:
        summary = seed_database(db)
        print(f"Kestrel Goods seed complete: {summary}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
