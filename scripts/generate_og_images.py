#!/usr/bin/env python3
"""Generate 1200x630 Open Graph images for public pages.

One template: navy background, white headline, teal bar, small logo.
Regenerate with:  python3 scripts/generate_og_images.py

Inter is bundled under scripts/fonts/ (SIL Open Font License).
The logo is assets/logo/lockup-on-dark.png (transparent, for dark backgrounds).
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "og"
FONT_BOLD = Path(__file__).resolve().parent / "fonts" / "Inter-Bold.ttf"
FONT_SEMI = Path(__file__).resolve().parent / "fonts" / "Inter-SemiBold.ttf"
LOGO = ROOT / "assets" / "logo" / "lockup-on-dark.png"

W, H = 1200, 630
NAVY = (14, 26, 43, 255)
WHITE = (255, 255, 255, 255)
TEAL = (18, 163, 154, 255)
MINT = (95, 211, 203, 255)

# Headlines are short versions of each page H1 or title.
# Lines are explicit so the type stays large on a phone.
# eyebrow is optional: PRODUCT, AI AGENT, PACKAGES, BLOG.
PAGES = [
    ("home", "", ["Your marketing team", "never clocks out"]),
    ("packages", "PACKAGES", ["Four ways to work", "with your AI team"]),
    ("products", "PRODUCTS", ["AI agents and", "marketing products"]),
    ("marketing-agency", "AGENCY", ["Full-service", "marketing agency"]),
    ("maps-ranking", "PRODUCT", ["Rank faster on", "Google Maps"]),
    ("videos", "", ["See your AI team", "in action"]),
    ("citation-builder", "PRODUCT", ["Citation Builder"]),
    ("ai-website-builder", "PRODUCT", ["AI Website Builder"]),
    ("listing-sync", "PRODUCT", ["Listing Sync"]),
    ("reputation-manager", "PRODUCT", ["Reputation Manager"]),
    ("google-business-profile-optimization", "PRODUCT", ["Google Business", "Profile Optimization"]),
    ("social-media-planner", "PRODUCT", ["Social Media Planner"]),
    ("campaigns-pro", "PRODUCT", ["Campaigns Pro"]),
    ("ai-chat-voice-receptionist", "PRODUCT", ["AI Chat and", "Voice Receptionist"]),
    ("self-updating-crm", "PRODUCT", ["Self-Updating CRM"]),
    ("seo-aeo", "PRODUCT", ["SEO and AEO"]),
    ("full-service-agency", "", ["Full-Service", "Agency"]),
    ("about", "", ["About", "Amplified Agents"]),
    ("faq", "", ["Questions", "people ask"]),
    ("callie-chat-receptionist", "AI AGENT", ["Callie", "Chat Receptionist"]),
    ("piper-voice-receptionist", "AI AGENT", ["Piper", "Voice Receptionist"]),
    ("sunny-social-media-content-manager", "AI AGENT", ["Sunny", "Social Media", "Content Manager"]),
    ("reggie-reputation-specialist", "AI AGENT", ["Reggie", "Reputation Specialist"]),
    ("jeb-ai-sales-assistant", "AI AGENT", ["Jeb", "AI Sales Assistant"]),
    ("magnus-brand-visibility-specialist", "AI AGENT", ["Get found on Google.", "Get chosen by AI."]),
    ("wes-website-report-builder", "AI AGENT", ["Wes", "Website and", "Report Builder"]),
    ("blog", "BLOG", ["Notes for", "local businesses"]),
    ("ai-email-and-text-campaigns", "BLOG", ["AI email and", "text campaigns"]),
    ("online-reviews-and-local-listings", "BLOG", ["Reviews and", "local listings"]),
    ("stop-missing-leads-after-hours", "BLOG", ["Stop missing leads", "after hours"]),
    ("what-ai-native-means-for-your-small-business", "BLOG", ["What AI-native means", "for a small business"]),
    ("what-an-ai-receptionist-does", "BLOG", ["What an AI receptionist", "does"]),
    ("how-it-works", "", ["How your AI team", "gets to work"]),
    ("what-you-get", "", ["What you get with", "your AI team"]),
    ("time-savings-calculator", "", ["See the hours", "you could get back"]),
    ("privacy", "", ["Privacy Policy"]),
    ("terms", "", ["Terms and conditions"]),
    ("sitemap", "", ["All pages"]),
]

# Slug -> site path, used by the meta updater and the checker.
SLUG_FOR_HTML = {
    "index.html": "home",
    "packages.html": "packages",
    "products.html": "products",
    "marketing-agency.html": "marketing-agency",
    "maps-ranking.html": "maps-ranking",
    "videos.html": "videos",
    "citation-builder.html": "citation-builder",
    "how-it-works.html": "how-it-works",
    "what-you-get.html": "what-you-get",
    "time-savings-calculator.html": "time-savings-calculator",
    "privacy.html": "privacy",
    "terms.html": "terms",
    "sitemap.html": "sitemap",
    "blog/index.html": "blog",
    "blog/ai-email-and-text-campaigns.html": "ai-email-and-text-campaigns",
    "blog/online-reviews-and-local-listings.html": "online-reviews-and-local-listings",
    "blog/stop-missing-leads-after-hours.html": "stop-missing-leads-after-hours",
    "blog/what-ai-native-means-for-your-small-business.html": "what-ai-native-means-for-your-small-business",
    "blog/what-an-ai-receptionist-does.html": "what-an-ai-receptionist-does",
    "products/ai-website-builder.html": "ai-website-builder",
    "products/listing-sync.html": "listing-sync",
    "products/reputation-manager.html": "reputation-manager",
    "products/google-business-profile-optimization.html": "google-business-profile-optimization",
    "products/social-media-planner.html": "social-media-planner",
    "products/campaigns-pro.html": "campaigns-pro",
    "products/ai-chat-voice-receptionist.html": "ai-chat-voice-receptionist",
    "products/self-updating-crm.html": "self-updating-crm",
    "products/seo-aeo.html": "seo-aeo",
    "products/full-service-agency.html": "full-service-agency",
    "about.html": "about",
    "faq.html": "faq",
    "agents/callie-chat-receptionist.html": "callie-chat-receptionist",
    "agents/piper-voice-receptionist.html": "piper-voice-receptionist",
    "agents/sunny-social-media-content-manager.html": "sunny-social-media-content-manager",
    "agents/reggie-reputation-specialist.html": "reggie-reputation-specialist",
    "agents/jeb-ai-sales-assistant.html": "jeb-ai-sales-assistant",
    "agents/magnus-brand-visibility-specialist.html": "magnus-brand-visibility-specialist",
    "agents/wes-website-report-builder.html": "wes-website-report-builder",
}

# Keep text inside a center column so a square feed crop still shows the headline.
SAFE_W = 640


def load_logo(target_h: int) -> Image.Image:
    logo = Image.open(LOGO).convert("RGBA")
    bbox = logo.getbbox()
    if bbox:
        logo = logo.crop(bbox)
    scale = target_h / logo.height
    return logo.resize((max(1, round(logo.width * scale)), target_h), Image.Resampling.LANCZOS)


def fit_font(lines: list[str], max_w: int) -> ImageFont.FreeTypeFont:
    size = 92
    while size >= 58:
        font = ImageFont.truetype(str(FONT_BOLD), size)
        if all(font.getlength(line) <= max_w for line in lines):
            return font
        size -= 2
    return ImageFont.truetype(str(FONT_BOLD), 58)


def render(slug: str, eyebrow: str, lines: list[str]) -> Image.Image:
    img = Image.new("RGBA", (W, H), NAVY)
    draw = ImageDraw.Draw(img)
    headline_font = fit_font(lines, SAFE_W)
    eyebrow_font = ImageFont.truetype(str(FONT_SEMI), 26)

    line_h = headline_font.size * 1.08
    text_h = line_h * len(lines)
    eyebrow_h = 36 if eyebrow else 0
    bar_h = 8
    gap_after_eyebrow = 22 if eyebrow else 0
    gap_before_bar = 26
    block_h = eyebrow_h + gap_after_eyebrow + text_h + gap_before_bar + bar_h
    # Leave the bottom band for the logo.
    top = int((H - 90 - block_h) / 2)
    top = max(78, top)

    y = top
    if eyebrow:
        ew = eyebrow_font.getlength(eyebrow)
        draw.text(((W - ew) / 2, y), eyebrow, font=eyebrow_font, fill=MINT)
        y += eyebrow_h + gap_after_eyebrow

    for line in lines:
        lw = headline_font.getlength(line)
        draw.text(((W - lw) / 2, y), line, font=headline_font, fill=WHITE)
        y += line_h

    y += gap_before_bar
    bar_w = 148
    draw.rectangle([( (W - bar_w) / 2, y), ((W + bar_w) / 2, y + bar_h)], fill=TEAL)

    logo = load_logo(52)
    lx = (W - logo.width) // 2
    ly = H - logo.height - 42
    img.alpha_composite(logo, (lx, ly))
    return img.convert("RGB")


def save_png(img: Image.Image, path: Path) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG", optimize=True)
    size = path.stat().st_size
    if size > 300_000:
        # Flattened navy cards quantize cleanly if a file ever runs large.
        q = img.quantize(colors=64, method=Image.Quantize.MEDIANCUT).convert("RGB")
        q.save(path, "PNG", optimize=True)
        size = path.stat().st_size
    return size


def contact_sheet(paths: list[Path], dest: Path) -> None:
    cols = 6
    thumb_w, thumb_h = 280, 147
    pad = 16
    label_h = 28
    rows = (len(paths) + cols - 1) // cols
    sheet_w = cols * thumb_w + (cols + 1) * pad
    sheet_h = rows * (thumb_h + label_h) + (rows + 1) * pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (246, 248, 250))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(str(FONT_SEMI), 14)
    for i, path in enumerate(paths):
        r, c = divmod(i, cols)
        x = pad + c * (thumb_w + pad)
        y = pad + r * (thumb_h + label_h + pad)
        thumb = Image.open(path).convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        sheet.paste(thumb, (x, y))
        draw.text((x, y + thumb_h + 4), path.stem, font=font, fill=(14, 26, 43))
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dest, "PNG", optimize=True)


def main() -> int:
    if not FONT_BOLD.exists() or not LOGO.exists():
        print("Missing font or logo", file=sys.stderr)
        return 1
    sizes = []
    paths = []
    for slug, eyebrow, lines in PAGES:
        img = render(slug, eyebrow, lines)
        path = OUT / f"{slug}.png"
        size = save_png(img, path)
        if img.size != (W, H):
            print(f"BAD SIZE {slug}", file=sys.stderr)
            return 1
        sizes.append((slug, size, " | ".join(lines)))
        paths.append(path)
        print(f"{slug}.png  {size // 1024}KB  {lines}")
    over = [s for s in sizes if s[1] > 300_000]
    if over:
        print("OVER 300KB", over, file=sys.stderr)
        return 1
    sheet = Path("/tmp/og-contact-sheet.png")
    contact_sheet(paths, sheet)
    print(f"contact sheet {sheet} ({sheet.stat().st_size // 1024}KB)  {len(paths)} images")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
