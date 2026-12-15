#!/usr/bin/env python3
"""Point every public page at its share image and connect the site graph.

Reads titles, descriptions, visible breadcrumbs, and existing FAQ / video
JSON-LD from the HTML. Does not invent prices, dates, or review scores.
"""

from __future__ import annotations

import json
import re
import sys
from html import escape, unescape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_og_images import PAGES, SLUG_FOR_HTML  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ORG = "https://amplifiedagents.ai/#organization"
SITE = "https://amplifiedagents.ai/#website"
CATALOG = "https://amplifiedagents.ai/#offer-catalog"
CHANNEL = "https://www.youtube.com/@amplifiedagents"
CHANNEL_ID = "https://www.youtube.com/@amplifiedagents#channel"
BLOG = "https://amplifiedagents.ai/blog#blog"
ORIGIN = "https://amplifiedagents.ai"

HEADLINES = {slug: lines for slug, _eyebrow, lines in PAGES}

SCRIPT_RE = re.compile(
    r"<script type=\"application/ld\+json\">\s*(.*?)\s*</script>",
    re.S,
)
YT_LINK = (
    '<p class="yt-more"><a href="https://www.youtube.com/@amplifiedagents" '
    'target="_blank" rel="noopener">Watch more on our YouTube channel</a></p>'
)
YT_STYLE = (
    "<style>.yt-more{margin:10px 0 0;text-align:center;font:600 .92rem/1.4 Inter,system-ui,sans-serif}"
    ".yt-more a{color:#0C7F78}.saveband .yt-more a,.ahero .yt-more a{color:#5FD3CB}</style>"
)

# Package membership and product ties taken from visible page copy.
AGENT_RELATED = {
    "agents/callie-chat-receptionist.html": [
        "https://amplifiedagents.ai/products/ai-chat-voice-receptionist#service",
        "https://amplifiedagents.ai/agents/piper-voice-receptionist#service",
        "https://amplifiedagents.ai/packages#presence-power",
        "https://amplifiedagents.ai/packages#growth-bundle",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
    "agents/piper-voice-receptionist.html": [
        "https://amplifiedagents.ai/products/ai-chat-voice-receptionist#service",
        "https://amplifiedagents.ai/agents/callie-chat-receptionist#service",
        "https://amplifiedagents.ai/packages#presence-power",
        "https://amplifiedagents.ai/packages#growth-bundle",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
    "agents/sunny-social-media-content-manager.html": [
        "https://amplifiedagents.ai/products/social-media-planner#service",
        "https://amplifiedagents.ai/packages#presence-power",
        "https://amplifiedagents.ai/packages#growth-bundle",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
    "agents/reggie-reputation-specialist.html": [
        "https://amplifiedagents.ai/products/listing-sync#service",
        "https://amplifiedagents.ai/citation-builder#service",
        "https://amplifiedagents.ai/products/reputation-manager#service",
        "https://amplifiedagents.ai/maps-ranking#service",
        "https://amplifiedagents.ai/packages#presence-power",
        "https://amplifiedagents.ai/packages#growth-bundle",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
    "agents/jeb-ai-sales-assistant.html": [
        "https://amplifiedagents.ai/products/campaigns-pro#service",
        "https://amplifiedagents.ai/products/self-updating-crm#service",
        "https://amplifiedagents.ai/agents/magnus-brand-visibility-specialist#service",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
    "agents/magnus-brand-visibility-specialist.html": [
        "https://amplifiedagents.ai/maps-ranking#service",
        "https://amplifiedagents.ai/products/seo-aeo#service",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
    "agents/wes-website-report-builder.html": [
        "https://amplifiedagents.ai/products/ai-website-builder#service",
        "https://amplifiedagents.ai/packages#site-starter",
        "https://amplifiedagents.ai/packages#growth-bundle",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
}

AGENT_NAMES = {
    "agents/callie-chat-receptionist.html": ("Callie, Chat Receptionist", "Chat receptionist"),
    "agents/piper-voice-receptionist.html": ("Piper, Voice Receptionist", "Voice receptionist"),
    "agents/sunny-social-media-content-manager.html": (
        "Sunny, Social Media & Content Manager",
        "Social media and content",
    ),
    "agents/reggie-reputation-specialist.html": ("Reggie, Reputation Specialist", "Reputation management"),
    "agents/jeb-ai-sales-assistant.html": ("Jeb, AI Sales Assistant", "AI sales assistant"),
    "agents/magnus-brand-visibility-specialist.html": (
        "Magnus, Brand Visibility Specialist",
        "Brand visibility",
    ),
    "agents/wes-website-report-builder.html": ("Wes, Website & Report Builder", "Website and report builder"),
}

PRODUCT_RELATED = {
    "products/ai-website-builder.html": [
        "https://amplifiedagents.ai/agents/wes-website-report-builder#service",
        "https://amplifiedagents.ai/packages#site-starter",
        "https://amplifiedagents.ai/packages#presence-power",
        "https://amplifiedagents.ai/packages#growth-bundle",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
    "products/listing-sync.html": [
        "https://amplifiedagents.ai/agents/reggie-reputation-specialist#service",
        "https://amplifiedagents.ai/maps-ranking#service",
        "https://amplifiedagents.ai/citation-builder#service",
        "https://amplifiedagents.ai/products/reputation-manager#service",
        "https://amplifiedagents.ai/products/google-business-profile-optimization#service",
        "https://amplifiedagents.ai/packages#presence-power",
        "https://amplifiedagents.ai/packages#growth-bundle",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
    "products/reputation-manager.html": [
        "https://amplifiedagents.ai/agents/reggie-reputation-specialist#service",
        "https://amplifiedagents.ai/maps-ranking#service",
        "https://amplifiedagents.ai/products/listing-sync#service",
        "https://amplifiedagents.ai/citation-builder#service",
        "https://amplifiedagents.ai/products/google-business-profile-optimization#service",
        "https://amplifiedagents.ai/packages#presence-power",
        "https://amplifiedagents.ai/packages#growth-bundle",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
    "products/google-business-profile-optimization.html": [
        "https://amplifiedagents.ai/maps-ranking#service",
        "https://amplifiedagents.ai/packages#site-starter",
        "https://amplifiedagents.ai/packages#presence-power",
        "https://amplifiedagents.ai/packages#growth-bundle",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
    "products/social-media-planner.html": [
        "https://amplifiedagents.ai/agents/sunny-social-media-content-manager#service",
        "https://amplifiedagents.ai/packages#presence-power",
        "https://amplifiedagents.ai/packages#growth-bundle",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
    "products/campaigns-pro.html": [
        "https://amplifiedagents.ai/agents/jeb-ai-sales-assistant#service",
        "https://amplifiedagents.ai/packages#growth-bundle",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
    "products/ai-chat-voice-receptionist.html": [
        "https://amplifiedagents.ai/agents/callie-chat-receptionist#service",
        "https://amplifiedagents.ai/agents/piper-voice-receptionist#service",
        "https://amplifiedagents.ai/packages#presence-power",
        "https://amplifiedagents.ai/packages#growth-bundle",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
    "products/self-updating-crm.html": [
        "https://amplifiedagents.ai/agents/jeb-ai-sales-assistant#service",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
    "products/seo-aeo.html": [
        "https://amplifiedagents.ai/agents/magnus-brand-visibility-specialist#service",
        "https://amplifiedagents.ai/maps-ranking#service",
        "https://amplifiedagents.ai/products/google-business-profile-optimization#service",
        "https://amplifiedagents.ai/products/listing-sync#service",
        "https://amplifiedagents.ai/citation-builder#service",
    ],
    "citation-builder.html": [
        "https://amplifiedagents.ai/agents/reggie-reputation-specialist#service",
        "https://amplifiedagents.ai/maps-ranking#service",
        "https://amplifiedagents.ai/products/listing-sync#service",
        "https://amplifiedagents.ai/products/reputation-manager#service",
        "https://amplifiedagents.ai/products/google-business-profile-optimization#service",
        "https://amplifiedagents.ai/packages#presence-power",
        "https://amplifiedagents.ai/packages#growth-bundle",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
    "maps-ranking.html": [
        "https://amplifiedagents.ai/citation-builder#service",
        "https://amplifiedagents.ai/agents/wes-website-report-builder#service",
        "https://amplifiedagents.ai/agents/reggie-reputation-specialist#service",
        "https://amplifiedagents.ai/agents/sunny-social-media-content-manager#service",
        "https://amplifiedagents.ai/agents/magnus-brand-visibility-specialist#service",
        "https://amplifiedagents.ai/products/listing-sync#service",
        "https://amplifiedagents.ai/products/google-business-profile-optimization#service",
        "https://amplifiedagents.ai/products/reputation-manager#service",
        "https://amplifiedagents.ai/packages#site-starter",
        "https://amplifiedagents.ai/packages#presence-power",
        "https://amplifiedagents.ai/packages#growth-bundle",
        "https://amplifiedagents.ai/packages#full-workforce",
    ],
}

SERVICE_NAMES = {
    "products/ai-website-builder.html": ("AI Website Builder", "Website builder"),
    "products/listing-sync.html": ("Listing Sync", "Listing sync"),
    "products/reputation-manager.html": ("Reputation Manager", "Reputation management"),
    "products/google-business-profile-optimization.html": (
        "Google Business Profile Optimization",
        "Google Business Profile optimization",
    ),
    "products/social-media-planner.html": ("Social Media Planner", "Social media management"),
    "products/campaigns-pro.html": ("Campaigns Pro", "Email and text campaigns"),
    "products/ai-chat-voice-receptionist.html": (
        "AI Chat and Voice Receptionist",
        "AI receptionist",
    ),
    "products/self-updating-crm.html": ("Self-Updating CRM", "Customer relationship management"),
    "products/seo-aeo.html": ("SEO/AEO", "Search and AI search"),
    "citation-builder.html": ("Citation Builder", "Citation building"),
    "maps-ranking.html": ("Online Visibility", "Google Maps ranking"),
}

PATH_IDS = {
    "/": ORG,
    "/packages": CATALOG,
    "/videos": "https://amplifiedagents.ai/videos#list",
    "/blog": BLOG,
    "/maps-ranking": "https://amplifiedagents.ai/maps-ranking#service",
    "/citation-builder": "https://amplifiedagents.ai/citation-builder#service",
    "/products/ai-website-builder": "https://amplifiedagents.ai/products/ai-website-builder#service",
    "/products/listing-sync": "https://amplifiedagents.ai/products/listing-sync#service",
    "/products/reputation-manager": "https://amplifiedagents.ai/products/reputation-manager#service",
    "/products/google-business-profile-optimization": "https://amplifiedagents.ai/products/google-business-profile-optimization#service",
    "/products/social-media-planner": "https://amplifiedagents.ai/products/social-media-planner#service",
    "/products/campaigns-pro": "https://amplifiedagents.ai/products/campaigns-pro#service",
    "/products/ai-chat-voice-receptionist": "https://amplifiedagents.ai/products/ai-chat-voice-receptionist#service",
    "/products/self-updating-crm": "https://amplifiedagents.ai/products/self-updating-crm#service",
    "/products/seo-aeo": "https://amplifiedagents.ai/products/seo-aeo#service",
    "/agents/callie-chat-receptionist": "https://amplifiedagents.ai/agents/callie-chat-receptionist#service",
    "/agents/piper-voice-receptionist": "https://amplifiedagents.ai/agents/piper-voice-receptionist#service",
    "/agents/sunny-social-media-content-manager": "https://amplifiedagents.ai/agents/sunny-social-media-content-manager#service",
    "/agents/reggie-reputation-specialist": "https://amplifiedagents.ai/agents/reggie-reputation-specialist#service",
    "/agents/jeb-ai-sales-assistant": "https://amplifiedagents.ai/agents/jeb-ai-sales-assistant#service",
    "/agents/magnus-brand-visibility-specialist": "https://amplifiedagents.ai/agents/magnus-brand-visibility-specialist#service",
    "/agents/wes-website-report-builder": "https://amplifiedagents.ai/agents/wes-website-report-builder#service",
    "/blog/ai-email-and-text-campaigns": "https://amplifiedagents.ai/blog/ai-email-and-text-campaigns#article",
    "/blog/online-reviews-and-local-listings": "https://amplifiedagents.ai/blog/online-reviews-and-local-listings#article",
    "/blog/stop-missing-leads-after-hours": "https://amplifiedagents.ai/blog/stop-missing-leads-after-hours#article",
    "/blog/what-ai-native-means-for-your-small-business": "https://amplifiedagents.ai/blog/what-ai-native-means-for-your-small-business#article",
    "/blog/what-an-ai-receptionist-does": "https://amplifiedagents.ai/blog/what-an-ai-receptionist-does#article",
}


def ref(url: str) -> dict:
    return {"@id": url}


def org_ref() -> dict:
    return ref(ORG)


def dump(obj: dict) -> str:
    text = json.dumps(obj, indent=2, ensure_ascii=False)
    return text.replace("<", "\\u003c")


def script_tag(obj: dict) -> str:
    return '<script type="application/ld+json">\n' + dump(obj) + "\n</script>"


def canonical_of(html: str) -> str:
    match = re.search(r'rel="canonical" href="([^"]+)"', html)
    if not match:
        raise SystemExit("missing canonical")
    return match.group(1)


def meta_desc(html: str) -> str:
    match = re.search(r'<meta name="description" content="([^"]*)"', html)
    return unescape(match.group(1)) if match else ""


def page_title(html: str) -> str:
    match = re.search(r"<title>(.*?)</title>", html, re.S)
    return unescape(re.sub(r"\s+", " ", match.group(1))).strip() if match else ""


def abs_url(href: str) -> str:
    if href.startswith("http"):
        return href
    if href.startswith("/"):
        return ORIGIN + href
    return ORIGIN + "/" + href


def country() -> dict:
    return {"@type": "Country", "name": "United States"}


def monthly_offer(anchor: str, name: str, price: str, setup: str, blurb: str) -> dict:
    return {
        "@type": "Offer",
        "@id": f"https://amplifiedagents.ai/packages#{anchor}",
        "name": name,
        "url": f"https://amplifiedagents.ai/packages#{anchor}",
        "description": f"{blurb} One-time setup fee of ${setup}.",
        "priceCurrency": "USD",
        "priceSpecification": {
            "@type": "UnitPriceSpecification",
            "price": price,
            "priceCurrency": "USD",
            "billingDuration": "P1M",
            "referenceQuantity": {"@type": "QuantitativeValue", "value": 1, "unitCode": "MON"},
        },
    }


def package_offers() -> list[dict]:
    return [
        monthly_offer(
            "site-starter",
            "Site Starter",
            "899",
            "600",
            "A website you run yourself. Comes with Wes, Website & Report Builder.",
        ),
        monthly_offer(
            "presence-power",
            "Presence Power",
            "1199",
            "800",
            "Listings, reviews, social and AI receptionists. No website included. Comes with Callie, Piper, Reggie, and Sunny.",
        ),
        monthly_offer(
            "growth-bundle",
            "Growth Bundle",
            "1699",
            "1,000",
            "Everything in Site Starter and Presence Power. Comes with Wes, Callie, Piper, Reggie, and Sunny. Jeb is not included, and neither are email and text campaigns.",
        ),
        monthly_offer(
            "full-workforce",
            "Full Workforce",
            "2499",
            "2,000",
            "All 7 agents, with everything in Site Starter, Presence Power and Growth Bundle.",
        ),
    ]


def offer_catalog() -> dict:
    return {
        "@type": "OfferCatalog",
        "@id": CATALOG,
        "name": "Amplified Agents packages",
        "itemListElement": package_offers(),
    }


def seo_offers(page: str) -> list[dict]:
    tiers = [
        ("SEO/AEO Tier 1, Local", "1500", "Search and AI search work for about two to three service areas. Billed monthly."),
        ("SEO/AEO Tier 2, Multi-Location", "2500", "Tier 1, plus more areas, more content and link building. Billed monthly."),
        ("SEO/AEO Tier 3, Regional", "3500", "Tier 2, plus digital PR and call tracking. Billed monthly."),
    ]
    offers = []
    for name, price, blurb in tiers:
        offers.append(
            {
                "@type": "Offer",
                "name": name,
                "url": page,
                "description": blurb + " No tier promises a ranking or a mention in an AI answer.",
                "priceCurrency": "USD",
                "priceSpecification": {
                    "@type": "UnitPriceSpecification",
                    "price": price,
                    "priceCurrency": "USD",
                    "billingDuration": "P1M",
                    "referenceQuantity": {"@type": "QuantitativeValue", "value": 1, "unitCode": "MON"},
                },
            }
        )
    offers.append(
        {
            "@type": "Offer",
            "name": "SEO/AEO Tier 4, Market Leader",
            "url": page,
            "description": "Tier 3 at a larger scale, with a dedicated growth lead. Custom pricing. No tier promises a ranking or a mention in an AI answer.",
        }
    )
    return offers


def gbp_offer(page: str) -> dict:
    return {
        "@type": "Offer",
        "name": "GBP Optimization",
        "url": "https://amplifiedagents.ai/packages#gbp-optimization",
        "description": "Ongoing monthly work on your Google Business Profile, separate from the one-time setup included in every package. A single price for that one-time setup is not listed.",
        "priceCurrency": "USD",
        "priceSpecification": {
            "@type": "UnitPriceSpecification",
            "price": "299",
            "priceCurrency": "USD",
            "billingDuration": "P1M",
            "referenceQuantity": {"@type": "QuantitativeValue", "value": 1, "unitCode": "MON"},
        },
    }


def parse_crumbs(html: str, page: str) -> list[tuple[str, str]]:
    match = re.search(r'<p class="crumbs">(.*?)</p>', html, re.S)
    items: list[tuple[str, str]] = []
    if not match:
        return [("Home", ORIGIN + "/"), (page_title(html), page)]
    chunk = match.group(1)
    for href, name in re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>', chunk, re.S):
        label = unescape(re.sub(r"<[^>]+>", "", name))
        label = re.sub(r"\s+", " ", label).strip()
        items.append((label, abs_url(href)))
    tail = re.sub(r"<a\b.*?</a>", "", chunk, flags=re.S)
    tail = unescape(re.sub(r"<[^>]+>", " ", tail))
    tail = re.sub(r"\s+", " ", tail).strip(" /")
    if tail:
        items.append((tail, page))
    if items and items[-1][1] != page:
        items[-1] = (items[-1][0], page)
    return items


def breadcrumb(items: list[tuple[str, str]], page: str) -> dict:
    elements = []
    for i, (name, url) in enumerate(items, start=1):
        elements.append({"@type": "ListItem", "position": i, "name": name, "item": url})
    return {"@type": "BreadcrumbList", "@id": page + "#breadcrumb", "itemListElement": elements}


def webpage(page: str, name: str, about: str | None, extra: dict | None = None) -> dict:
    node = {
        "@type": "WebPage",
        "@id": page + "#webpage",
        "url": page,
        "name": name,
        "isPartOf": ref(SITE),
        "publisher": org_ref(),
        "breadcrumb": ref(page + "#breadcrumb"),
    }
    if about:
        node["about"] = ref(about)
    if extra:
        node.update(extra)
    return node


def find_type(node, type_name: str):
    if isinstance(node, dict):
        kind = node.get("@type")
        if kind == type_name or (isinstance(kind, list) and type_name in kind):
            return node
        for value in node.values():
            found = find_type(value, type_name)
            if found:
                return found
    elif isinstance(node, list):
        for item in node:
            found = find_type(item, type_name)
            if found:
                return found
    return None


def extract_faqs(html: str) -> list[dict]:
    pairs = re.findall(r"<summary>(.*?)</summary>\s*<p>(.*?)</p>", html, re.S)
    faqs = []
    for question, answer in pairs:
        q = unescape(re.sub(r"<[^>]+>", "", question))
        a = unescape(re.sub(r"<[^>]+>", "", answer))
        q = re.sub(r"\s+", " ", q).strip()
        a = re.sub(r"\s+", " ", a).strip()
        faqs.append(
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
        )
    return faqs


def youtube_ids(html: str) -> list[str]:
    ids = re.findall(r"youtube-nocookie\.com/embed/([A-Za-z0-9_-]+)", html)
    seen = []
    for vid in ids:
        if vid not in seen:
            seen.append(vid)
    return seen


def local_videos(html: str) -> list[str]:
    found = re.findall(r'(?:\.\./|\./)?(assets/video/[^"\']+\.mp4)', html)
    seen = []
    for path in found:
        norm = path if path.startswith("/") else "/" + path
        if norm not in seen:
            seen.append(norm)
    return seen


def load_catalog(html: str) -> dict:
    catalog = {}
    for match in SCRIPT_RE.finditer(html):
        try:
            data = json.loads(match.group(1))
        except json.JSONDecodeError:
            continue
        nodes = data.get("@graph", [data]) if isinstance(data, dict) else []
        for node in nodes:
            if not isinstance(node, dict) or node.get("@type") != "VideoObject":
                continue
            record = {
                "name": node.get("name"),
                "description": node.get("description"),
                "uploadDate": node.get("uploadDate"),
                "thumbnailUrl": node.get("thumbnailUrl"),
                "embedUrl": node.get("embedUrl"),
            }
            vid = None
            for key in ("contentUrl", "embedUrl", "thumbnailUrl"):
                found = re.search(
                    r"(?:vi/|embed/|watch\?v=|youtu\.be/)([A-Za-z0-9_-]{6,})",
                    node.get(key) or "",
                )
                if found:
                    vid = found.group(1)
                    break
            if vid:
                catalog[vid] = record
            if node.get("contentUrl"):
                catalog[node["contentUrl"]] = record
    return catalog


def video_node(vid: str, catalog: dict) -> dict:
    src = catalog.get(vid)
    if not src or not src.get("name") or not src.get("description"):
        raise SystemExit(f"missing catalog entry for video {vid}")
    node = {
        "@type": "VideoObject",
        "@id": f"https://youtu.be/{vid}",
        "name": src["name"],
        "description": src["description"],
        "thumbnailUrl": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
        "embedUrl": f"https://www.youtube-nocookie.com/embed/{vid}",
        "contentUrl": f"https://youtu.be/{vid}",
        "publisher": org_ref(),
        "creator": org_ref(),
        "author": org_ref(),
        "isPartOf": ref(CHANNEL_ID),
    }
    if src.get("uploadDate"):
        node["uploadDate"] = src["uploadDate"]
    return node


def local_node(path: str, catalog: dict) -> dict | None:
    abs_content = ORIGIN + path
    src = catalog.get(abs_content)
    if not src or not src.get("name"):
        return None
    node = {
        "@type": "VideoObject",
        "@id": abs_content,
        "name": src["name"],
        "description": src["description"],
        "contentUrl": abs_content,
        "publisher": org_ref(),
        "creator": org_ref(),
        "author": org_ref(),
    }
    if src.get("thumbnailUrl"):
        node["thumbnailUrl"] = src["thumbnailUrl"]
    if src.get("embedUrl"):
        node["embedUrl"] = src["embedUrl"]
    if src.get("uploadDate"):
        node["uploadDate"] = src["uploadDate"]
    return node


def normalize_video(node: dict) -> dict:
    if node.get("@type") != "VideoObject":
        return node
    blob = " ".join(str(node.get(key) or "") for key in ("contentUrl", "embedUrl", "thumbnailUrl"))
    found = re.search(r"(?:vi/|embed/|watch\?v=|youtu\.be/)([A-Za-z0-9_-]{6,})", blob)
    node["publisher"] = org_ref()
    node["creator"] = org_ref()
    node["author"] = org_ref()
    if found:
        vid = found.group(1)
        node["@id"] = f"https://youtu.be/{vid}"
        node["thumbnailUrl"] = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
        node["embedUrl"] = f"https://www.youtube-nocookie.com/embed/{vid}"
        node["contentUrl"] = f"https://youtu.be/{vid}"
        node["isPartOf"] = ref(CHANNEL_ID)
    elif node.get("contentUrl"):
        node["@id"] = node["contentUrl"]
    return node


def walk_videos(node):
    if isinstance(node, dict):
        if node.get("@type") == "VideoObject":
            normalize_video(node)
        for value in node.values():
            walk_videos(value)
    elif isinstance(node, list):
        for item in node:
            walk_videos(item)


def transform_scripts(html: str) -> str:
    def repl(match: re.Match) -> str:
        data = json.loads(match.group(1))
        walk_videos(data)
        return script_tag(data)

    return SCRIPT_RE.sub(repl, html)


def replace_first_script(html: str, predicate, builder) -> str:
    replaced = False

    def repl(match: re.Match) -> str:
        nonlocal replaced
        if replaced:
            return match.group(0)
        data = json.loads(match.group(1))
        if not predicate(data):
            return match.group(0)
        replaced = True
        return script_tag(builder(data))

    html = SCRIPT_RE.sub(repl, html)
    if not replaced:
        raise SystemExit("expected JSON-LD script was not found")
    return html


def insert_head(html: str, block: str) -> str:
    if "<!-- site-graph -->" in html:
        return html
    return html.replace("</head>", "<!-- site-graph -->\n" + block + "\n</head>", 1)


def insert_youtube_links(html: str) -> str:
    if "<div class=\"vframe\">" not in html:
        return html
    out = []
    i = 0
    token = '<div class="vframe">'
    while True:
        start = html.find(token, i)
        if start < 0:
            out.append(html[i:])
            break
        close = html.find("</div>", start)
        if close < 0:
            out.append(html[i:])
            break
        close_end = close + len("</div>")
        out.append(html[i:close_end])
        rest = html[close_end : close_end + 500]
        if "Watch more on our YouTube channel" in rest:
            i = close_end
            continue
        cap = re.match(r"\s*<p class=\"vcap\">.*?</p>", html[close_end:], re.S)
        if cap:
            out.append(html[close_end : close_end + cap.end()])
            out.append("\n" + YT_LINK)
            i = close_end + cap.end()
        else:
            out.append("\n" + YT_LINK)
            i = close_end
    html = "".join(out)
    if "yt-more" in html and "site.css" not in html and ".yt-more{" not in html:
        html = html.replace("</head>", YT_STYLE + "\n</head>", 1)
    return html


def set_share_meta(html: str, slug: str) -> str:
    image = f"{ORIGIN}/assets/og/{slug}.png"
    alt = "Amplified Agents: " + " ".join(HEADLINES[slug])
    alt_attr = escape(alt, quote=True)
    title = page_title(html)
    desc = meta_desc(html)
    title_attr = escape(title, quote=True)
    desc_attr = escape(desc, quote=True)
    page = canonical_of(html)
    replacements = {
        "og:image": image,
        "og:image:alt": alt_attr,
        "og:title": title_attr,
        "og:description": desc_attr,
        "og:url": page,
    }
    for prop, value in replacements.items():
        html, n = re.subn(
            rf'<meta property="{prop}" content="[^"]*">',
            f'<meta property="{prop}" content="{value}">',
            html,
            count=1,
        )
        if n != 1:
            raise SystemExit(f"missing meta {prop}")
    for prop, value in {
        "twitter:image": image,
        "twitter:title": title_attr,
        "twitter:description": desc_attr,
    }.items():
        html, n = re.subn(
            rf'<meta name="{prop}" content="[^"]*">',
            f'<meta name="{prop}" content="{value}">',
            html,
            count=1,
        )
        if n != 1:
            raise SystemExit(f"missing meta {prop}")
    if 'property="og:type"' not in html:
        raise SystemExit("missing og:type")
    if 'name="twitter:card" content="summary_large_image"' not in html:
        raise SystemExit("missing twitter card")
    if 'property="og:image:width" content="1200"' not in html:
        raise SystemExit("missing og width")
    if 'property="og:image:height" content="630"' not in html:
        raise SystemExit("missing og height")
    return html


def add_package_anchors(html: str) -> str:
    swaps = {
        "<h3>Site Starter</h3>": '<h3 id="site-starter">Site Starter</h3>',
        "<h3>Presence Power</h3>": '<h3 id="presence-power">Presence Power</h3>',
        "<h3>Growth Bundle</h3>": '<h3 id="growth-bundle">Growth Bundle</h3>',
        "<h3>Full Workforce</h3>": '<h3 id="full-workforce">Full Workforce</h3>',
    }
    for old, new in swaps.items():
        if old not in html:
            raise SystemExit(f"missing heading {old}")
        html = html.replace(old, new, 1)
    return html


def related_nodes(ids: list[str]) -> list[dict]:
    return [ref(item) for item in ids]


def service_node(page: str, name: str, service_type: str, description: str, related: list[str], videos: list[dict]) -> dict:
    node = {
        "@type": "Service",
        "@id": page + "#service",
        "name": name,
        "serviceType": service_type,
        "description": description,
        "url": page,
        "provider": org_ref(),
        "areaServed": country(),
    }
    if related:
        node["isRelatedTo"] = related_nodes(related)
    if videos:
        node["subjectOf"] = [ref(video["@id"]) for video in videos]
    return node


def video_nodes_for(html: str, catalog: dict, include_full: bool) -> list[dict]:
    nodes = []
    for vid in youtube_ids(html):
        nodes.append(video_node(vid, catalog))
    for path in local_videos(html):
        node = local_node(path, catalog)
        if node:
            nodes.append(node)
    if include_full:
        return nodes
    return nodes


def home_graph(html: str, catalog: dict) -> dict:
    desc = meta_desc(html)
    faqs = extract_faqs(html)
    videos = video_nodes_for(html, catalog, True)
    graph = [
        {
            "@type": ["Organization", "ProfessionalService", "MarketingAgency"],
            "@id": ORG,
            "name": "Amplified Agents",
            "url": ORIGIN,
            "description": desc,
            "email": "info@amplifiedagents.ai",
            "telephone": "+1-945-307-4221",
            "logo": {
                "@type": "ImageObject",
                "url": ORIGIN + "/assets/logo/lockup-wide-on-white.png",
            },
            "image": ORIGIN + "/assets/og/home.png",
            "areaServed": country(),
            "knowsAbout": [
                "AI agents for marketing",
                "AI marketing for businesses of any size",
                "local SEO",
                "Google Maps ranking",
                "AI search visibility (AEO)",
                "reputation management",
                "social media management",
                "AI receptionist",
            ],
            "sameAs": [
                "https://www.facebook.com/amplifiedagents",
                "https://www.linkedin.com/company/amplifiedagents/",
                CHANNEL,
            ],
            "hasOfferCatalog": ref(CATALOG),
        },
        {
            "@type": "WebSite",
            "@id": SITE,
            "name": "Amplified Agents",
            "url": ORIGIN,
            "publisher": org_ref(),
        },
        {
            "@type": "WebPage",
            "@id": ORIGIN + "/#webpage",
            "url": ORIGIN + "/",
            "name": page_title(html),
            "isPartOf": ref(SITE),
            "about": org_ref(),
            "publisher": org_ref(),
            "primaryImageOfPage": ORIGIN + "/assets/og/home.png",
            "subjectOf": [ref(video["@id"]) for video in videos],
        },
        offer_catalog(),
        {
            "@type": "ProfilePage",
            "@id": CHANNEL_ID,
            "name": "Amplified Agents on YouTube",
            "url": CHANNEL,
            "mainEntity": org_ref(),
            "publisher": org_ref(),
        },
    ]
    graph.extend(videos)
    if faqs:
        graph.append({"@type": "FAQPage", "mainEntity": faqs})
    return {"@context": "https://schema.org", "@graph": graph}


def has_video_outside(html: str, predicate) -> bool:
    for match in SCRIPT_RE.finditer(html):
        data = json.loads(match.group(1))
        if predicate(data):
            continue
        if find_type(data, "VideoObject"):
            return True
    return False


def service_graph(html: str, rel: str, catalog: dict, offers: list[dict] | None, include_full: bool) -> dict:
    page = canonical_of(html)
    if rel in AGENT_NAMES:
        name, service_type = AGENT_NAMES[rel]
        related = AGENT_RELATED[rel]
    else:
        name, service_type = SERVICE_NAMES[rel]
        related = PRODUCT_RELATED[rel]
    video_refs = video_nodes_for(html, catalog, True)
    node = service_node(page, name, service_type, meta_desc(html), related, video_refs)
    if offers:
        node["offers"] = offers
    graph = [
        node,
        webpage(page, page_title(html), page + "#service"),
        breadcrumb(parse_crumbs(html, page), page),
    ]
    if include_full:
        graph.extend(video_refs)
    return {"@context": "https://schema.org", "@graph": graph}


def mentions_from_main(html: str, self_page: str) -> list[dict]:
    main = re.search(r"<main\b[^>]*>(.*)</main>", html, re.S)
    if not main:
        return []
    found = []
    for href in re.findall(r'href="([^"]+)"', main.group(1)):
        path = href.split("#")[0]
        if not path.startswith("/"):
            continue
        if path != "/" and path.endswith("/"):
            path = path[:-1]
        target = PATH_IDS.get(path)
        if target and target != self_page and target not in found:
            found.append(target)
    return [ref(item) for item in found]


def blog_graph_from(old: dict, html: str, slug: str, catalog: dict) -> dict:
    page = canonical_of(html)
    posting = dict(old)
    posting["@id"] = page + "#article"
    posting["author"] = org_ref()
    posting["publisher"] = org_ref()
    posting["image"] = f"{ORIGIN}/assets/og/{slug}.png"
    posting["mainEntityOfPage"] = ref(page + "#webpage")
    posting["isPartOf"] = ref(BLOG)
    mentions = mentions_from_main(html, page + "#article")
    if mentions:
        posting["mentions"] = mentions
    videos = video_nodes_for(html, catalog, True)
    if videos:
        posting["video"] = [ref(video["@id"]) for video in videos]
        posting["subjectOf"] = [ref(video["@id"]) for video in videos]
    graph = [
        posting,
        webpage(page, page_title(html), page + "#article"),
        breadcrumb(parse_crumbs(html, page), page),
    ]
    if "VideoObject" not in html:
        graph.extend(videos)
    return {"@context": "https://schema.org", "@graph": graph}


def blog_index_graph(html: str) -> dict:
    page = canonical_of(html)
    posts = [
        ref(PATH_IDS[path])
        for path in [
            "/blog/ai-email-and-text-campaigns",
            "/blog/what-ai-native-means-for-your-small-business",
            "/blog/what-an-ai-receptionist-does",
            "/blog/stop-missing-leads-after-hours",
            "/blog/online-reviews-and-local-listings",
        ]
    ]
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Blog",
                "@id": BLOG,
                "name": "Amplified Agents blog",
                "url": page,
                "description": meta_desc(html),
                "publisher": org_ref(),
                "isPartOf": ref(SITE),
                "blogPost": posts,
            },
            webpage(page, page_title(html), BLOG),
            breadcrumb(parse_crumbs(html, page), page),
        ],
    }


def videos_graph(html: str) -> dict:
    page = canonical_of(html)
    ids = []
    for match in SCRIPT_RE.finditer(html):
        data = json.loads(match.group(1))
        nodes = data.get("@graph", [data]) if isinstance(data, dict) else []
        for node in nodes:
            if isinstance(node, dict) and node.get("@type") == "VideoObject" and node.get("@id"):
                ids.append(node["@id"])
    return {
        "@context": "https://schema.org",
        "@graph": [
            webpage(page, page_title(html), page + "#list"),
            {
                "@type": "ItemList",
                "@id": page + "#list",
                "name": "Amplified Agents videos",
                "itemListOrder": "https://schema.org/ItemListOrderAscending",
                "numberOfItems": len(ids),
                "itemListElement": [
                    {"@type": "ListItem", "position": i, "item": ref(vid)}
                    for i, vid in enumerate(ids, start=1)
                ],
            },
            breadcrumb(parse_crumbs(html, page), page),
        ],
    }


def packages_graph(html: str, catalog: dict) -> dict:
    page = canonical_of(html)
    videos = video_nodes_for(html, catalog, "VideoObject" not in html)
    video_refs = video_nodes_for(html, catalog, True)
    page_node = webpage(page, page_title(html), CATALOG)
    if video_refs:
        page_node["subjectOf"] = [ref(video["@id"]) for video in video_refs]
    graph = [page_node, offer_catalog(), breadcrumb(parse_crumbs(html, page), page)]
    graph.extend(videos if "VideoObject" not in html else [])
    return {"@context": "https://schema.org", "@graph": graph}


def is_service_script(data: dict) -> bool:
    return find_type(data, "Service") is not None or find_type(data, "FAQPage") is not None


def keep_faq(old: dict, graph: dict) -> dict:
    faq = find_type(old, "FAQPage")
    if faq and find_type(graph, "FAQPage") is None:
        graph["@graph"].append(faq)
    return graph


def process_file(rel: str, catalog: dict) -> None:
    path = ROOT / rel
    html = path.read_text()
    html = insert_youtube_links(html)
    if rel in SLUG_FOR_HTML:
        html = set_share_meta(html, SLUG_FOR_HTML[rel])
    if rel == "packages.html":
        html = add_package_anchors(html)
    html = transform_scripts(html)

    if rel == "index.html":
        html = replace_first_script(
            html,
            lambda data: find_type(data, "Organization") is not None and find_type(data, "VideoObject") is None,
            lambda _old: home_graph(html, catalog),
        )
    elif rel in AGENT_NAMES or rel in SERVICE_NAMES:
        offers = None
        page = canonical_of(html)
        if rel == "products/seo-aeo.html":
            offers = seo_offers(page)
        elif rel == "products/google-business-profile-optimization.html":
            offers = [gbp_offer(page)]

        def build(old, rel=rel, offers=offers):
            include_full = not has_video_outside(html, is_service_script)
            graph = service_graph(html, rel, catalog, offers, include_full)
            return keep_faq(old, graph)

        if "application/ld+json" in html and (rel in SERVICE_NAMES):
            html = replace_first_script(html, is_service_script, build)
        else:
            html = insert_head(html, script_tag(service_graph(html, rel, catalog, offers, True)))
    elif rel.startswith("blog/") and rel != "blog/index.html":
        slug = SLUG_FOR_HTML[rel]

        def build_post(old, slug=slug):
            if old.get("@type") != "BlogPosting":
                raise SystemExit(f"{rel} blog script was not a BlogPosting")
            return blog_graph_from(old, html, slug, catalog)

        html = replace_first_script(html, lambda data: data.get("@type") == "BlogPosting", build_post)
    elif rel == "blog/index.html":
        html = insert_head(html, script_tag(blog_index_graph(html)))
    elif rel == "videos.html":
        html = insert_head(html, script_tag(videos_graph(html)))
    elif rel == "packages.html":
        html = insert_head(html, script_tag(packages_graph(html, catalog)))

    path.write_text(html)
    print("updated", rel)


def main() -> int:
    catalog = load_catalog((ROOT / "videos.html").read_text())
    # Blog and product pages also carry video JSON. Merge those in before edits.
    for extra in [
        "blog/ai-email-and-text-campaigns.html",
        "products/campaigns-pro.html",
        "products/google-business-profile-optimization.html",
        "maps-ranking.html",
        "index.html",
    ]:
        catalog.update(load_catalog((ROOT / extra).read_text()))
    files = list(SLUG_FOR_HTML)
    for rel in files:
        process_file(rel, catalog)
    home = json.loads(SCRIPT_RE.search((ROOT / "index.html").read_text()).group(1))
    Path("/tmp/home-graph.json").write_text(dump(home) + "\n")
    print("home graph nodes", [n.get("@type") for n in home["@graph"]])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
