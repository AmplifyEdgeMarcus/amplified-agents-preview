#!/usr/bin/env python3
"""One-shot site update: full-agency message, Done-For-You Website, videos, FAQ, SEO.

Safe to re-run. Inserts are skipped when their marker is already present.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORG = "https://amplifiedagents.ai/#organization"
SITE = "https://amplifiedagents.ai/#website"

HOME_TITLE = "AI Marketing Agency | Amplified Agents"
HOME_DESC = (
    "A full marketing agency: AI agents that work around the clock, plus a professional team that can plan, build, and run your marketing."
)
FAQ_TITLE = "Marketing FAQ | Amplified Agents"
FAQ_DESC = "Answers on packages, prices, the seven AI agents, our marketing team, and the Done-For-You Website."
DFY_TITLE = "Done-For-You Website | Amplified Agents"
DFY_DESC = "Our team designs, builds, and maintains your website. Hosting, updates, and a real person for changes. Ask for pricing."
VIDEOS_TITLE = "AI Marketing Videos | Amplified Agents"
VIDEOS_DESC = "Watch the AI team, product walkthroughs, and short explainers. Subscribe on YouTube for new videos."
AGENCY_LINE = "Amplified Agents is a full marketing agency: AI agents plus a professional team that can run everything for you."
FOOTER_OLD = "An in-house AI marketing team for local businesses, set up and managed by real marketers."
FOOTER_NEW = "AI agents plus a professional marketing team."

META = {
    "index.html": (HOME_TITLE, HOME_DESC),
    "faq.html": (FAQ_TITLE, FAQ_DESC),
    "products/done-for-you-website.html": (DFY_TITLE, DFY_DESC),
    "videos.html": (VIDEOS_TITLE, VIDEOS_DESC),
    "agents/jeb-ai-sales-assistant.html": (
        None,
        "Jeb follows up by email and text, runs campaigns, and keeps your customer records current after calls and meetings.",
    ),
    "agents/magnus-brand-visibility-specialist.html": (
        None,
        "Magnus checks how you show up on Google and in AI answers, then lists changes you can approve. Full Workforce includes him.",
    ),
    "agents/reggie-reputation-specialist.html": (
        None,
        "Reggie watches reviews, replies in your voice, asks customers for more, and helps keep your listings accurate.",
    ),
    "agents/sunny-social-media-content-manager.html": (
        None,
        "Sunny plans and writes social posts and blog articles, and can save them as drafts for your OK first.",
    ),
    "agents/wes-website-report-builder.html": (
        None,
        "Wes builds your website, landing pages, and reports from a plain description, then updates them when you ask.",
    ),
    "blog/ai-email-and-text-campaigns.html": (
        "AI Email and Text Campaigns | Amplified Agents",
        "Campaigns Pro writes your email or text, or starts from a template. See what was delivered, opened, and clicked.",
    ),
    "blog/index.html": (
        None,
        "Notes for local businesses: AI agents, reviews, listings, after-hours leads, and what AI-native work means.",
    ),
    "blog/online-reviews-and-local-listings.html": (
        "Reviews and Local Listings | Amplified Agents",
        None,
    ),
    "blog/what-ai-native-means-for-your-small-business.html": (
        "What AI-Native Means | Amplified Agents",
        None,
    ),
    "blog/what-an-ai-receptionist-does.html": (
        "What an AI Receptionist Does | Amplified Agents",
        None,
    ),
    "citation-builder.html": (
        "Citation Builder | Amplified Agents",
        "Citation Builder sends your name, address, and phone to the networks directories copy from, and tracks each submission.",
    ),
    "maps-ranking.html": (
        None,
        "Three levels of help on Google Maps: accurate listings, a map grid, and Magnus. No one can promise a map position.",
    ),
    "packages.html": (
        None,
        "Site Starter, Presence Power, Growth Bundle, and Full Workforce. Monthly prices, setup fees, and a team that can run it.",
    ),
    "products/ai-chat-voice-receptionist.html": (
        None,
        "Callie answers chats and texts. Piper answers phone calls. Included with Presence Power, Growth Bundle, and Full Workforce.",
    ),
    "products/ai-website-builder.html": (
        None,
        "Build and edit your website from a plain description. Wes helps on the packages that include him. Ask for pricing.",
    ),
    "products/listing-sync.html": (
        None,
        "Listing Sync keeps your name, address, and phone the same on your key listings. Reggie keeps the work moving.",
    ),
    "products/reputation-manager.html": (
        None,
        "Watch, request, and reply to reviews in one place. Standard with Presence Power. Premium with Growth Bundle and Full Workforce.",
    ),
    "products/seo-aeo.html": (
        None,
        "Four monthly SEO and AEO tiers: $1,500, $2,500, $3,500, and custom pricing. No tier promises a ranking.",
    ),
    "agents/penn-blogger.html": (
        "Sunny's page has moved | Amplified Agents",
        "This address now opens Sunny, the social media and content manager.",
    ),
    "agents/magnus-ai-search-specialist.html": (
        "Magnus's page has moved | Amplified Agents",
        "This address now opens Magnus, the brand visibility specialist.",
    ),
    "agents/sunny-social-media-manager.html": (
        "Older Sunny page | Amplified Agents",
        "This older address now opens Sunny's current page.",
    ),
    "pricing.html": (
        "Pricing has moved | Amplified Agents",
        "Pricing now lives on the packages page, with four monthly plans and setup fees.",
    ),
}

# id, title, iso duration, upload date, who label, who href
TEAM = [
    ("jCa2G5Ujong", "Meet Your AI Marketing Team: 7 AI Agents That Run Your Marketing", "PT1M24S", "2026-12-12", None, None),
    ("u8N2tU2qtsM", "A Day in the Life of Your AI Team: 7 AI Agents Working for a Local Business", "PT2M8S", "2026-12-12", None, None),
    ("_pgCuUKyEvg", "How Callie, the AI Chat Receptionist, Works", "PT51S", "2026-12-12", "Callie, Chat Receptionist", "/agents/callie-chat-receptionist"),
    ("Eeb_vVVHxAM", "How Piper, the Voice Receptionist, Answers Calls and Books Appointments", "PT1M9S", "2026-12-12", "Piper, Voice Receptionist", "/agents/piper-voice-receptionist"),
    ("Ff0XyFHyZoA", "How Jeb, the AI Sales Assistant, Follows Up With Every Lead", "PT1M8S", "2026-12-12", "Jeb, AI Sales Assistant", "/agents/jeb-ai-sales-assistant"),
    ("8Hj7A7kkeBU", "How Wes, the Website & Report Builder, Builds Pages and Reports", "PT1M8S", "2026-12-12", "Wes, Website and Report Builder", "/agents/wes-website-report-builder"),
    ("WzS1NPP9RcI", "How Sunny, the Social Media & Content Manager, Writes Posts and Blog Articles", "PT1M7S", "2026-12-12", "Sunny, Social Media and Content Manager", "/agents/sunny-social-media-content-manager"),
    ("LfTkIKLUZoU", "How Magnus, the Brand Visibility Specialist, Works on Google and AI Search", "PT1M7S", "2026-12-12", "Magnus, Brand Visibility Specialist", "/agents/magnus-brand-visibility-specialist"),
    ("-7bFS01D54I", "Why Your Business Needs Reggie: More Reviews, Accurate Listings", "PT1M18S", "2026-12-12", "Reggie, Reputation Specialist", "/agents/reggie-reputation-specialist"),
]
PRODUCTS = [
    ("1mqSO9Ssa6Y", "How to Climb Google Maps: 3 Levels of Online Visibility", "PT1M30S", "2026-12-12", "Google Maps", "/maps-ranking"),
    ("rH5rB2G74lc", "How Your Business Listings Stay Accurate Everywhere", "PT1M59S", "2026-12-10", "Listing Sync", "/products/listing-sync"),
    ("eRn4Q-P9NwM", "How Wes Builds Your Website", "PT1M2S", "2026-12-12", "AI Website Builder", "/products/ai-website-builder"),
    ("tshSb_M_FVA", "How Managed Advertising Works", "PT1M8S", "2026-12-12", None, None),
    ("yd8xWXO9bCI", "AI Email and Text Campaigns That Work With Your AI Agents", "PT1M22S", "2026-12-12", "Campaigns Pro", "/products/campaigns-pro"),
    ("5PkkmfDARdY", "Your AI Agents Listen, Then Write Your Posts", "PT1M13S", "2026-12-12", "Social Media Planner", "/products/social-media-planner"),
    ("TRYScQ8GZp8", "Connect Your CRM, Train Your AI Agents, See Your ROI", "PT1M22S", "2026-12-12", "Self-Updating CRM", "/products/self-updating-crm"),
]
EXPLAIN = [
    ("Kym9oOzmIIM", "How Much Time and Money Can AI Agents Save You? (Whiteboard)", "PT2M1S", "2026-12-12", None, None),
    ("uCEqcHB5MVI", 'What "AI-Native" Really Means for Your Small Business', "PT1M5S", "2026-12-12", None, None),
    ("9lSGnjWHZ8E", "Done-for-You Marketing: One AI Team, One Dashboard, One Bill", "PT1M30S", "2026-12-12", None, None),
]
LOCAL = [
    (
        "https://amplifiedagents.ai/assets/video/website-how-it-works.mp4",
        "Why your website matters",
        "2026-12-04",
        "/assets/video/website-how-it-works.mp4",
        "/assets/video/website-how-it-works-poster.jpg",
        "A short animated explainer from Wes's page on why the website matters, next to how he builds and updates a site you can change in plain language.",
    ),
    (
        "https://amplifiedagents.ai/assets/video/listings-how-it-works.mp4",
        "How we keep your business info accurate across directories",
        "2026-12-04",
        "/assets/video/listings-how-it-works.mp4",
        "/assets/video/listings-poster.jpg",
        "A short walkthrough from Reggie's page, using a fictional business, of how your name, phone, address, and hours stay aligned across directories.",
    ),
    (
        "https://amplifiedagents.ai/assets/video/advertising-how-it-works.mp4",
        "How digital advertising reaches your customers",
        "2026-12-04",
        "/assets/video/advertising-how-it-works.mp4",
        "/assets/video/advertising-how-it-works-poster.jpg",
        "A short animated explainer from Jeb's page on how digital advertising reaches customers, alongside the follow-up work he does by email and text.",
    ),
]

YOUTUBE_FACTS = {row[0]: (row[2], row[3]) for row in TEAM + PRODUCTS + EXPLAIN}

PLAY = '<span class="play" aria-hidden="true"><svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="#fff" d="M9 7.2v9.6l8-4.8z"/></svg></span>'


def e(text: str) -> str:
    return html.escape(text, quote=True)


def faq_sections() -> list[tuple[str, str, list[tuple[str, str]]]]:
    price = (
        "Site Starter is $899 a month and comes with Wes, Website and Report Builder. "
        "Presence Power is $1,199 a month and comes with Callie, Chat Receptionist; Piper, Voice Receptionist; "
        "Reggie, Reputation Specialist; and Sunny, Social Media and Content Manager. "
        "The Growth Bundle is $1,699 a month and comes with those five agents. Email and text campaigns are part of Full Workforce. "
        "Full Workforce is $2,499 a month: all 7 agents at their Premium level, Callie, Piper, Sunny, Reggie, Jeb, Magnus, and Wes, "
        "including Social AI Premium, plus everything in the other three. "
        "One-time setup is $600 for Site Starter on its own. If our team builds the website instead, add $500, for a total setup fee of $1,100. "
        "Setup is $800 for Presence Power, $1,000 for the Growth Bundle, and $2,000 for Full Workforce. "
        "Growth Bundle and Full Workforce can add a one-time $500 website setup, separate from their regular setup fee."
    )
    extras = (
        "Some individual products have a listed price. Custom Logo Design is $750 one-time. GBP Optimization is $399 a month. "
        "Google Maps Ranking is $499 a month. Full Service Maps + AI Rankings is $899 a month. "
        "Google Business Profile Re-verification is $350 one-time. Social Build Page is $500 one-time. "
        "The AI Team Care Plan is $49 a month. SEO/AEO is Tier 1, Local at $1,500 a month, Tier 2, Multi-Location at $2,500 a month, "
        "Tier 3, Regional at $3,500 a month, and Tier 4, Market Leader at custom pricing. "
        "Paid ads management is 25% of ad spend, and ad spend is paid separately. "
        "Every other individual product shows Ask for pricing. "
        "Google Business Profile Optimization is included in all four packages. "
        "GBP Optimization is included in Presence Power, as Google Map SEO. "
        "Full Service Maps + AI Rankings is included in Full Workforce. "
        "No SEO/AEO tier promises a ranking or a mention in an AI answer, none of the Maps options promise a ranking, "
        "and Google decides whether a suspended listing comes back."
    )
    return [
        (
            "Pricing & Packages",
            "pricing-packages",
            [
                ("How much do the packages cost?", price),
                ("What do the additional services cost?", extras),
                (
                    "Can I add ads?",
                    "Yes. Paid ads management is an individual product. If you choose to run paid ads, the management fee is 25% of your ad spend. Ad spend is paid separately, and paid ads are not included in the packages.",
                ),
                (
                    "Can I buy one product on its own?",
                    "Yes. The packages page lists each product on its own. Some have a listed price. The rest say Ask for pricing. Call (945) 307-4221 or email info@amplifiedagents.ai and we will tell you the price.",
                ),
                (
                    "Does any package promise a ranking?",
                    "No. No package, Maps option, or SEO/AEO tier promises a ranking, a map position, or a mention in an AI answer.",
                ),
            ],
        ),
        (
            "How the AI Agents Work",
            "how-agents-work",
            [
                (
                    "Are the agents real people?",
                    "No. They are AI tools, each set up for one job. Real marketers on our team can set them up and run them with you.",
                ),
                (
                    "Who are the seven agents?",
                    "Callie answers chat. Piper answers the phone. Sunny writes social posts and blog articles. Reggie looks after reviews and listings. Jeb follows up with leads and the customer list. Magnus works on search and AI answers. Wes builds pages and reports.",
                ),
                (
                    "What happens when an agent doesn't know the answer?",
                    "It says so instead of guessing. Callie lets your team follow up, and Piper offers to take a message and gets the caller's details for a callback.",
                ),
                (
                    "Can my team take over a conversation?",
                    "Yes. When someone on your team replies in a chat, Callie steps back for an hour so you can handle it. Piper can transfer calls to the right person.",
                ),
                (
                    "Will anything post without my OK?",
                    "Not unless you want it to. Sunny can save social posts and blog articles as drafts for your review. Reggie holds negative or sensitive review replies for approval. Magnus lists his changes so you can approve them all at once or one by one.",
                ),
                (
                    "Where do the agents get their information?",
                    "From what you share: your website, business basics like hours and services, FAQs, price lists, policies and documents. Reviewing it about once a month keeps answers current.",
                ),
                (
                    "Do they speak other languages?",
                    "Callie replies in over 40 languages and detects the visitor's language automatically. Piper can respond in more than one language too.",
                ),
                (
                    "Will they sound like my business?",
                    "They can be trained on your services, FAQs, and tone.",
                ),
                (
                    "Where is Piper available?",
                    "Piper, the Voice Receptionist, is available for businesses in the U.S.",
                ),
            ],
        ),
        (
            "Working With Our Team",
            "working-with-our-team",
            [
                (
                    "Is Amplified Agents a marketing agency?",
                    "Yes. Amplified Agents is a full marketing agency. You get AI agents that work around the clock and a professional, fully staffed marketing team that plans, builds, and manages your marketing.",
                ),
                (
                    "What are the three ways to work together?",
                    "Run the tools yourself. Work with our team. Or have our team run everything for you.",
                ),
                (
                    "Can your team run everything for us?",
                    "Yes. That is one of the three ways to work with us. Our marketers plan, build, and manage the work. Book a call and we will talk through what that includes for your business.",
                ),
                (
                    "Who sets everything up?",
                    "You can set things up with our help. We walk you through connecting your accounts and getting each agent ready. Or our team can set it up and run it for you.",
                ),
            ],
        ),
        (
            "Done-For-You Website",
            "done-for-you-website",
            [
                (
                    "What is the Done-For-You Website?",
                    "It is a website our team designs, builds, and keeps up for you. It includes custom design and build, hosting and updates, ongoing content and page changes, speed, security, and SEO basics, and a real person you can ask when you want a change.",
                ),
                (
                    "How is it different from the AI Website Builder?",
                    "The AI Website Builder is the tool. You describe the site, and Wes can draft and update it on the packages that include him. The Done-For-You Website is our team doing the design, the build, and the upkeep.",
                ),
                (
                    "How much does the Done-For-You Website cost?",
                    "A single price is not listed. It shows as Ask for pricing. Call (945) 307-4221 or email info@amplifiedagents.ai and tell us you want the Done-For-You Website.",
                ),
                (
                    "Is the Done-For-You Website included in a package?",
                    "No. It is not included in Site Starter, Presence Power, Growth Bundle, or Full Workforce. You can add it on its own.",
                ),
            ],
        ),
        (
            "Getting Started",
            "getting-started",
            [
                (
                    "How do I get started?",
                    "Start with a free Snapshot Report, or book a demo. You can also call (945) 307-4221 or email info@amplifiedagents.ai.",
                ),
                (
                    "What's in the Snapshot Report?",
                    "A look at your listings, reviews, social, website, and ads compared with what customers see when they search for you.",
                ),
                (
                    "Where can I watch the videos?",
                    "The videos page has the team videos, the product walkthroughs, and the short explainers. You can also subscribe at youtube.com/@amplifiedagents.",
                ),
                (
                    "How do I contact you?",
                    "Call (945) 307-4221 or email info@amplifiedagents.ai. Every page also has a Book a demo link.",
                ),
            ],
        ),
    ]


def assert_lengths() -> None:
    for path, (title, desc) in META.items():
        if title and len(title) > 60:
            raise SystemExit(f"title too long {path}: {len(title)} {title}")
        if desc and len(desc) > 154:
            raise SystemExit(f"desc too long {path}: {len(desc)} {desc}")
    for _heading, _sid, pairs in faq_sections():
        for q, a in pairs:
            if not q or not a:
                raise SystemExit("empty faq")


def write(path: Path, text: str) -> None:
    path.write_text(text)


def read(path: Path) -> str:
    return path.read_text()


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if old not in text:
        raise SystemExit(f"missing marker for {label}")
    return text.replace(old, new, 1)


def set_meta(text: str, title: str | None, desc: str | None) -> str:
    if title:
        esc = e(title)
        text = re.sub(r"<title>.*?</title>", f"<title>{esc}</title>", text, count=1, flags=re.S)
        text = upsert_meta(text, "property", "og:title", title)
        text = upsert_meta(text, "name", "twitter:title", title)
    if desc:
        if re.search(r'<meta name="description" content="[^"]*"', text):
            text = re.sub(
                r'(<meta name="description" content=")[^"]*(")',
                rf"\1{e(desc)}\2",
                text,
                count=1,
            )
        else:
            text = text.replace("</head>", f'<meta name="description" content="{e(desc)}">\n</head>', 1)
        text = upsert_meta(text, "property", "og:description", desc)
        text = upsert_meta(text, "name", "twitter:description", desc)
    return text


def upsert_meta(text: str, attr: str, key: str, value: str) -> str:
    esc = e(value)
    pat = rf'(<meta {attr}="{re.escape(key)}" content=")[^"]*(")'
    if re.search(pat, text):
        return re.sub(pat, rf"\1{esc}\2", text, count=1)
    tag = f'<meta {attr}="{key}" content="{esc}">'
    return text.replace("</head>", tag + "\n</head>", 1)


def global_fixes() -> None:
    for path in ROOT.rglob("*.html"):
        if ".git" in path.parts:
            continue
        text = read(path)
        orig = text
        text = text.replace(FOOTER_OLD, FOOTER_NEW)
        text = text.replace("<h4>Team</h4>", '<p class="fhead">Team</p>')
        text = text.replace("<h4>Company</h4>", '<p class="fhead">Company</p>')
        text = text.replace('href="#faq">FAQ', 'href="/faq">FAQ')
        text = text.replace('href="/#faq">FAQ', 'href="/faq">FAQ')
        text = text.replace("<h4>Friendly service, close to home</h4>", '<p class="mock-title">Friendly service, close to home</p>')
        text = text.replace("<h5>This week&#39;s posts</h5>", '<p class="mock-h">This week&#39;s posts</p>')
        text = text.replace("<h5>What customers are saying</h5>", '<p class="mock-h">What customers are saying</p>')
        text = text.replace("<h5>You ask</h5>", '<p class="mock-h">You ask</p>')
        text = text.replace("<h5>After your sales call</h5>", '<p class="mock-h">After your sales call</p>')
        text = text.replace("<h5>Brand visibility report</h5>", '<p class="mock-h">Brand visibility report</p>')
        if text != orig:
            write(path, text)


def css_fixes() -> None:
    site = ROOT / "assets" / "site.css"
    text = read(site)
    text = text.replace(
        "footer h4{color:#fff;font-size:.95rem;margin:0 0 14px}",
        "footer h4,footer .fhead{color:#fff;font-size:.95rem;margin:0 0 14px;font-weight:800}",
    )
    text = text.replace(".bm-hero h4{", ".bm-hero h4,.bm-hero .mock-title{")
    text = text.replace(".bm-hero h4{font-size", ".bm-hero .mock-title{font-size")
    # the second replace may have already changed the first selector's duplicate. handle media query explicitly
    text = text.replace(".mk h5{", ".mk h5,.mk .mock-h{")
    if ".vh{" not in text:
        text += (
            "\n.vh{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;"
            "clip:rect(0,0,0,0);white-space:nowrap;border:0}\n"
            ".faq summary h3{margin:0;flex:1;font:inherit;text-align:left}\n"
            ".vjump{display:flex;flex-wrap:wrap;gap:8px 18px;margin:18px 0 0}\n"
            ".vjump a{color:var(--mint);font-weight:800;text-decoration:none}\n"
            ".vcard h3{font-size:clamp(1.15rem,2vw,1.4rem);margin:16px 0 8px}\n"
        )
    text = text.replace(
        ".vgrid{display:grid;gap:56px;max-width:920px;margin:0 auto}",
        ".vgrid{display:grid;gap:32px 24px;max-width:1100px;margin:0 auto;grid-template-columns:1fr 1fr}\n@media(max-width:800px){.vgrid{grid-template-columns:1fr}}",
    )
    write(site, text)

    index = read(ROOT / "index.html")
    index = index.replace(
        "footer h4{color:#fff;font-size:.95rem;margin:0 0 14px}",
        "footer h4,footer .fhead{color:#fff;font-size:.95rem;margin:0 0 14px;font-weight:800}",
    )
    index = index.replace(".bm-hero h4{", ".bm-hero h4,.bm-hero .mock-title{")
    index = index.replace(".bm-hero h4{font-size", ".bm-hero .mock-title{font-size")
    index = index.replace(".mk h5{", ".mk h5,.mk .mock-h{")
    agency_css = """
.agency-ways{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin:8px 0 28px}
.agency-ways article{background:#fff;border:1px solid var(--line);border-radius:18px;padding:22px 22px 8px;text-align:left}
.agency-ways h3{margin:0 0 8px}
.agency-ways p{color:var(--muted)}
@media(max-width:800px){.agency-ways{grid-template-columns:1fr}}
"""
    marker = "</style>\n<script src=\"https://cdn.apigateway.co/webchat-client..prod/sdk.js\""
    if ".agency-ways{" not in index:
        index = index.replace(marker, agency_css + marker, 1)
    write(ROOT / "index.html", index)


def update_home_graph(text: str) -> str:
    match = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', text, re.S)
    if not match:
        raise SystemExit("index json-ld missing")
    data = json.loads(match.group(2))
    graph = [node for node in data["@graph"] if node.get("@type") != "FAQPage"]
    org = graph[0]
    org["description"] = (
        "Amplified Agents is a full-service marketing agency. You get AI agents that work around the clock "
        "and a professional marketing team that plans, builds, and manages your marketing."
    )
    about = org.setdefault("knowsAbout", [])
    for topic in ("full-service marketing", "managed marketing"):
        if topic not in about:
            about.append(topic)
    service = {
        "@type": "Service",
        "@id": "https://amplifiedagents.ai/#managed-marketing",
        "name": "Full-service marketing",
        "serviceType": "Managed marketing",
        "url": "https://amplifiedagents.ai/#agency",
        "description": "A professional, fully staffed marketing team that plans, builds, and manages your marketing. Run the tools yourself, work with the team, or have the team run everything.",
        "provider": {"@id": ORG},
        "areaServed": {"@type": "Country", "name": "United States"},
    }
    if not any(node.get("@id") == service["@id"] for node in graph):
        graph.insert(1, service)
    for node in graph:
        if node.get("@id") == "https://amplifiedagents.ai/#webpage":
            node["name"] = HOME_TITLE
    data["@graph"] = graph
    blob = json.dumps(data, indent=2, ensure_ascii=False)
    return text[: match.start()] + match.group(1) + "\n" + blob + "\n" + match.group(3) + text[match.end() :]


def home_sections() -> None:
    path = ROOT / "index.html"
    text = read(path)
    text = update_home_graph(text)
    agency = """<section class="sec soft" id="agency"><div class="wrap">
 <div class="center reveal"><span class="eyebrow">A full marketing agency</span><h2>Your AI team, backed by real marketers.</h2><p class="lead">You get AI agents that work around the clock and a professional, fully staffed marketing team that plans, builds and manages your marketing.</p></div>
 <div class="agency-ways">
  <article class="reveal"><h3>Run the tools yourself</h3><p>Use the AI agents on your own, with our team there when you want a hand.</p></article>
  <article class="reveal" style="--rd:80ms"><h3>Work with our team</h3><p>Plan the work together. Our marketers build and manage it with you.</p></article>
  <article class="reveal" style="--rd:160ms"><h3>Have our team run everything</h3><p>Our team runs the marketing for you, from the plan to the day-to-day work.</p></article>
 </div>
 <div class="hbtns reveal"><a class="btn btn-teal" href="#contact">Book a call <span class="arr">→</span></a><a class="btn btn-ghost" href="mailto:info@amplifiedagents.ai">Email info@amplifiedagents.ai</a></div>
</div></section>

"""
    if 'id="agency"' not in text:
        text = text.replace('<div class="snap-band" id="snapshot">', agency + '<div class="snap-band" id="snapshot">', 1)
    home_faq = """<section class="sec" id="faq"><div class="wrap faqw">
 <div class="reveal"><span class="eyebrow">FAQ</span><h2>Good questions</h2><p class="lead">Short answers to the questions we hear most. The full list is on the FAQ page.</p></div>
 <div class="faq reveal" style="--rd:120ms">
  <details><summary>Are the agents real people?</summary><p>No. They're AI tools, each set up for one job. Real marketers on our team can run them with you.</p></details>
  <details><summary>Can your team run our marketing?</summary><p>Yes. Run the tools yourself, work with our team, or have us run everything for you.</p></details>
  <details><summary>How much do the packages cost?</summary><p>Site Starter is $899 a month plus a $600 setup for the package alone. If our team builds the website, add $500, for a total setup fee of $1,100. Presence Power is $1,199 a month plus an $800 setup. Growth Bundle is $1,699 a month plus a $1,000 setup. Full Workforce is $2,499 a month plus a $2,000 setup.</p></details>
  <details><summary>Will anything post without my OK?</summary><p>Not unless you want it to. Sunny can save posts as drafts. Reggie holds sensitive review replies. Magnus lists changes for your approval.</p></details>
  <details><summary>What happens when an agent doesn't know the answer?</summary><p>It says so instead of guessing, and your team can follow up.</p></details>
  <details><summary>How do I get started?</summary><p>Book a demo, or get a free Snapshot Report. Call (945) 307-4221 or email info@amplifiedagents.ai.</p></details>
 </div>
 <p class="reveal" style="margin-top:22px"><a class="btn btn-navy" href="/faq">See all FAQs <span class="arr">→</span></a></p>
</div></section>"""
    text, n = re.subn(r'<section class="sec" id="faq">.*?</section>', home_faq, text, count=1, flags=re.S)
    if n != 1:
        raise SystemExit("home faq replace failed")
    write(path, text)


def page_notes() -> None:
    notes = {
        "packages.html": '<p class="lead" style="max-width:680px">Pick the help you need.</p>',
        "how-it-works.html": '<p class="lead" style="max-width:680px">Every agent follows the same simple path: connect your business, learn your info, go live and keep improving. You stay in control the whole way.</p>',
        "what-you-get.html": '<p class="lead" style="max-width:680px">Seven specialists, each with one job. They answer chats and calls, write posts and articles, look after reviews and listings, run email and text campaigns, show you where you stand on search, and build your pages and reports. You stay in control the whole way.</p>',
    }
    snippet = f'<p class="agency-note">{AGENCY_LINE}</p>'
    for rel, lead in notes.items():
        path = ROOT / rel
        text = read(path)
        if "agency-note" in text:
            continue
        text = replace_once(text, lead, lead + "\n " + snippet, rel)
        if rel == "packages.html" and 'class="vh">The four packages' not in text:
            text = text.replace('<div class="pteaser p4">', '<h2 class="vh">The four packages</h2>\n <div class="pteaser p4">', 1)
        write(path, text)
    magnus = ROOT / "agents/magnus-brand-visibility-specialist.html"
    text = read(magnus)
    marker = '<section class="whyband" id="why-it-matters" aria-label="Why it matters"><div class="wrap">'
    if 'class="vh">Why it matters' not in text:
        text = replace_once(text, marker, marker + '<h2 class="vh">Why it matters</h2>', "magnus h2")
        write(magnus, text)


def packages_card() -> None:
    path = ROOT / "packages.html"
    text = read(path)
    if 'id="done-for-you-website"' in text:
        return
    card = (
        '<article class="pt ip-card reveal" id="done-for-you-website">'
        '<h4><a href="/products/done-for-you-website">Done-For-You Website</a></h4>'
        '<a class="pt-link" href="/products/done-for-you-website">Learn more'
        '<span class="visually-hidden"> about the Done-For-You Website</span></a>'
        '<p class="ip-line">Built and maintained by our team. Custom design, hosting, updates, and a real person for changes.</p>'
        '<p class="ip-line">This is our team doing the work. The AI Website Builder is the tool you use yourself.</p>'
        '<p class="ip-ask-label">Ask for pricing</p>'
        '<div class="hbtns" style="margin-top:12px">'
        '<a class="btn btn-teal" href="mailto:info@amplifiedagents.ai?subject=Done-For-You%20Website">Ask for pricing</a>'
        '<a class="btn btn-ghost" href="/#contact">Book a call</a></div></article>'
    )
    idx = text.find('id="website-hosting"')
    if idx < 0:
        raise SystemExit("website hosting card missing")
    start = text.rfind("<article", 0, idx)
    text = text[:start] + card + text[start:]
    write(path, text)


def builder_links() -> None:
    path = ROOT / "products/ai-website-builder.html"
    text = read(path)
    needle = '''"@id": "https://amplifiedagents.ai/agents/wes-website-report-builder#service"\n        }'''
    insert = '''"@id": "https://amplifiedagents.ai/agents/wes-website-report-builder#service"\n        },\n        {\n          "@id": "https://amplifiedagents.ai/products/done-for-you-website#service"\n        }'''
    if "done-for-you-website#service" not in text:
        text = replace_once(text, needle, insert, "builder related service")
    link = '<a href="/products/done-for-you-website">Done-For-You Website</a>\n  '
    if "/products/done-for-you-website" not in text:
        text = text.replace('<nav class="prod-related" aria-label="Related products">\n  ', '<nav class="prod-related" aria-label="Related products">\n  ' + link, 1)
    sentence = '<li>Want our team to design, build, and maintain the site? See the <a href="/products/done-for-you-website">Done-For-You Website</a>.</li>\n  '
    if "Want our team to design" not in text:
        text = text.replace("<ul class=\"ov-list\">\n", "<ul class=\"ov-list\">\n  " + sentence, 1)
    write(path, text)


def clone_shell(src_rel: str) -> str:
    return read(ROOT / src_rel)


def write_dfy() -> None:
    path = ROOT / "products/done-for-you-website.html"
    text = clone_shell("products/ai-website-builder.html")
    text = text.replace("https://amplifiedagents.ai/products/ai-website-builder", "https://amplifiedagents.ai/products/done-for-you-website")
    text = text.replace("/assets/og/ai-website-builder.png", "/assets/og/done-for-you-website.png")
    text = text.replace("AI Website Builder | Amplified Agents", DFY_TITLE)
    text = text.replace("Amplified Agents: AI Website Builder", "Amplified Agents: Done-For-You Website")
    old_desc = "Build and edit your website from a plain description. Free, Standard, and Pro come with Amplified Agents packages. Wes helps on the packages that include him."
    text = text.replace(old_desc, DFY_DESC)
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Service",
                "@id": "https://amplifiedagents.ai/products/done-for-you-website#service",
                "name": "Done-For-You Website",
                "serviceType": "Website design and maintenance",
                "description": "A website our team designs, builds, and maintains. Custom design, hosting, updates, and a real person for changes. Ask for pricing.",
                "url": "https://amplifiedagents.ai/products/done-for-you-website",
                "provider": {"@id": ORG},
                "areaServed": {"@type": "Country", "name": "United States"},
                "isRelatedTo": [{"@id": "https://amplifiedagents.ai/products/ai-website-builder#service"}],
                "offers": {
                    "@type": "Offer",
                    "@id": "https://amplifiedagents.ai/products/done-for-you-website#offer",
                    "name": "Done-For-You Website",
                    "url": "https://amplifiedagents.ai/products/done-for-you-website",
                    "description": "Ask for pricing",
                    "priceSpecification": {"@type": "PriceSpecification", "description": "Ask for pricing"},
                },
            },
            {
                "@type": "WebPage",
                "@id": "https://amplifiedagents.ai/products/done-for-you-website#webpage",
                "url": "https://amplifiedagents.ai/products/done-for-you-website",
                "name": DFY_TITLE,
                "isPartOf": {"@id": SITE},
                "publisher": {"@id": ORG},
                "breadcrumb": {"@id": "https://amplifiedagents.ai/products/done-for-you-website#breadcrumb"},
                "about": {"@id": "https://amplifiedagents.ai/products/done-for-you-website#service"},
            },
            {
                "@type": "BreadcrumbList",
                "@id": "https://amplifiedagents.ai/products/done-for-you-website#breadcrumb",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://amplifiedagents.ai/"},
                    {"@type": "ListItem", "position": 2, "name": "Packages", "item": "https://amplifiedagents.ai/packages"},
                    {"@type": "ListItem", "position": 3, "name": "Done-For-You Website", "item": "https://amplifiedagents.ai/products/done-for-you-website"},
                ],
            },
        ],
    }
    blob = json.dumps(graph, indent=2, ensure_ascii=False)
    text, n = re.subn(
        r'<script type="application/ld\+json">.*?</script>',
        '<script type="application/ld+json">\n' + blob + "\n</script>",
        text,
        count=1,
        flags=re.S,
    )
    if n != 1:
        raise SystemExit("dfy json replace failed")
    main = """<main id="main" class="page-product">
<section class="ahero" id="top"><div class="wrap" style="padding-bottom:56px">
 <p class="crumbs"><a href="/">Home</a><span>/</span><a href="/packages">Packages</a><span>/</span>Done-For-You Website</p>
 <span class="eyebrow">Website</span>
 <h1>Done-For-You Website</h1>
 <p class="lead" style="max-width:720px">Built and maintained by our team.</p>
 <p class="agency-note">Our team designs, builds, and keeps the site up. The AI Website Builder is the tool you use yourself.</p>
 <div class="hbtns"><a class="btn btn-teal" href="mailto:info@amplifiedagents.ai?subject=Done-For-You%20Website">Ask for pricing <span class="arr">→</span></a><a class="btn btn-ghost" href="/#contact">Book a call</a></div>
</div></section>
<section class="sec" id="what"><div class="wrap">
 <div class="shead reveal"><span class="eyebrow">What it includes</span><h2>What our team does</h2></div>
 <ul class="ov-list">
  <li>Custom design and build.</li>
  <li>Hosting and updates handled.</li>
  <li>Ongoing content and page changes.</li>
  <li>Speed, security, and SEO basics kept up.</li>
  <li>A real person to ask for changes.</li>
 </ul>
</div></section>
<section class="sec soft" id="price"><div class="wrap">
 <div class="shead reveal"><span class="eyebrow">Price</span><h2>Ask for pricing</h2></div>
 <p>A single price is not listed on this page. It is not included in the four packages.</p>
 <p class="prod-ask">Ask for pricing</p>
 <p>Call <a href="tel:+19453074221">(945) 307-4221</a> or email <a href="mailto:info@amplifiedagents.ai?subject=Done-For-You%20Website">info@amplifiedagents.ai</a>.</p>
</div></section>
<section class="sec cta" id="start"><div class="wrap">
 <div class="reveal">
  <h2>Talk with our team about your website</h2>
  <p class="lead">Tell us what you need. We will tell you the price and what the first version includes.</p>
  <div class="hbtns">
   <a class="btn btn-teal" href="mailto:info@amplifiedagents.ai?subject=Done-For-You%20Website">Ask for pricing <span class="arr">→</span></a>
   <a class="btn btn-ghost" href="/#contact">Book a call</a>
  </div>
 </div>
</div></section>
<section class="sec soft" id="related"><div class="wrap">
 <div class="shead reveal"><span class="eyebrow">Related</span><h2>Related</h2></div>
 <nav class="prod-related" aria-label="Related products">
  <a href="/products/ai-website-builder">AI Website Builder</a>
  <a href="/packages">Packages</a>
  <a href="/faq">FAQ</a>
 </nav>
</div></section>
</main>
"""
    text, n = re.subn(r"<main id=\"main\".*?</main>", main.strip(), text, count=1, flags=re.S)
    if n != 1:
        raise SystemExit("dfy main replace failed")
    write(path, text)


def faq_html() -> str:
    parts = [
        """<main id="main">
<section class="ahero" id="top"><div class="wrap" style="padding-bottom:56px">
 <p class="crumbs"><a href="/">Home</a><span>/</span>FAQ</p>
 <span class="eyebrow">FAQ</span>
 <h1>Questions people ask</h1>
 <p class="lead">Packages, the seven AI agents, working with our marketing team, and the Done-For-You Website.</p>
 <nav class="vjump" aria-label="FAQ sections">
  <a href="#pricing-packages">Pricing and packages</a>
  <a href="#how-agents-work">How the agents work</a>
  <a href="#working-with-our-team">Working with our team</a>
  <a href="#done-for-you-website">Done-For-You Website</a>
  <a href="#getting-started">Getting started</a>
 </nav>
</div></section>
"""
    ]
    entities = []
    for i, (heading, sid, pairs) in enumerate(faq_sections()):
        klass = "sec" if i % 2 == 0 else "sec soft"
        parts.append(f'<section class="{klass}" id="{sid}"><div class="wrap faqw">\n <h2>{e(heading)}</h2>\n <div class="faq">\n')
        for q, a in pairs:
            parts.append(f'  <details><summary><h3>{e(q)}</h3></summary><p>{e(a)}</p></details>\n')
            entities.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}})
        parts.append(" </div>\n</div></section>\n")
    parts.append(
        """<section class="sec cta" id="contact-cta"><div class="wrap">
 <div class="reveal">
  <h2>Still have a question?</h2>
  <p class="lead">Call, email, or book a demo. A real person on our team will answer.</p>
  <div class="hbtns">
   <a class="btn btn-teal" href="/#contact">Book a call <span class="arr">→</span></a>
   <a class="btn btn-ghost" href="tel:+19453074221">Call (945) 307-4221</a>
  </div>
  <p class="cta-alt">Email <a href="mailto:info@amplifiedagents.ai">info@amplifiedagents.ai</a></p>
 </div>
</div></section>
</main>
"""
    )
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "@id": "https://amplifiedagents.ai/faq#webpage",
                "url": "https://amplifiedagents.ai/faq",
                "name": FAQ_TITLE,
                "description": FAQ_DESC,
                "isPartOf": {"@id": SITE},
                "publisher": {"@id": ORG},
                "breadcrumb": {"@id": "https://amplifiedagents.ai/faq#breadcrumb"},
            },
            {
                "@type": "BreadcrumbList",
                "@id": "https://amplifiedagents.ai/faq#breadcrumb",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://amplifiedagents.ai/"},
                    {"@type": "ListItem", "position": 2, "name": "FAQ", "item": "https://amplifiedagents.ai/faq"},
                ],
            },
            {"@type": "FAQPage", "@id": "https://amplifiedagents.ai/faq#faq", "url": "https://amplifiedagents.ai/faq", "mainEntity": entities},
        ],
    }
    return "".join(parts), graph


def write_faq() -> None:
    text = clone_shell("products/ai-website-builder.html")
    text = text.replace("https://amplifiedagents.ai/products/ai-website-builder", "https://amplifiedagents.ai/faq")
    text = text.replace("/assets/og/ai-website-builder.png", "/assets/og/faq.png")
    text = text.replace("AI Website Builder | Amplified Agents", FAQ_TITLE)
    text = text.replace("Amplified Agents: AI Website Builder", "Amplified Agents: Questions people ask")
    old_desc = "Build and edit your website from a plain description. Free, Standard, and Pro come with Amplified Agents packages. Wes helps on the packages that include him."
    # description may already have been shortened if we cloned after meta. clone reads the file at call time.
    if old_desc not in text:
        desc_m = re.search(r'<meta name="description" content="([^"]*)"', text)
        if not desc_m:
            raise SystemExit("faq shell has no description")
        old_desc = html.unescape(desc_m.group(1))
    text = text.replace(old_desc, FAQ_DESC)
    text = text.replace(e(old_desc), e(FAQ_DESC))
    main, graph = faq_html()
    blob = json.dumps(graph, indent=2, ensure_ascii=False)
    text, n = re.subn(
        r'<script type="application/ld\+json">.*?</script>',
        '<script type="application/ld+json">\n' + blob + "\n</script>",
        text,
        count=1,
        flags=re.S,
    )
    if n != 1:
        raise SystemExit("faq json replace failed")
    text, n = re.subn(r"<main id=\"main\".*?</main>", main.strip(), text, count=1, flags=re.S)
    if n != 1:
        raise SystemExit("faq main replace failed")
    text = text.replace('href="/faq">FAQ', 'href="/faq" aria-current="page">FAQ')
    write(ROOT / "faq.html", text)


def yt_card(vid: str, title: str, who: str | None, href: str | None) -> str:
    who_html = f'<p class="who"><a href="{href}">{e(who)}</a></p>' if who and href else ""
    length = next(row[2] for row in TEAM + PRODUCTS + EXPLAIN if row[0] == vid)
    # show the clock time the user supplied, derived from ISO for display via the source lists
    shown = {
        "PT51S": "0:51",
        "PT1M24S": "1:24",
        "PT2M8S": "2:08",
        "PT1M9S": "1:09",
        "PT1M8S": "1:08",
        "PT1M7S": "1:07",
        "PT1M18S": "1:18",
        "PT1M30S": "1:30",
        "PT1M59S": "1:59",
        "PT1M2S": "1:02",
        "PT1M22S": "1:22",
        "PT1M13S": "1:13",
        "PT2M1S": "2:01",
        "PT1M5S": "1:05",
    }[length]
    return f"""<article class="vcard" id="v-{vid}">
<div class="vframe">
<button class="yt-lite" type="button" data-id="{e(vid)}" data-title="{e(title)}" aria-label="Play video: {e(title)}">
<img src="https://i.ytimg.com/vi/{e(vid)}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async">
{PLAY}
</button>
</div>
<p class="yt-more"><a href="https://www.youtube.com/@amplifiedagents" target="_blank" rel="noopener">Watch more on our YouTube channel</a></p>
<h3>{e(title)}</h3>
{who_html}
<p class="blurb">{shown}</p>
</article>
"""


def local_card(title: str, src: str, poster: str) -> str:
    return f"""<article class="vcard">
<div class="vframe">
<button class="yt-lite" type="button" data-src="{src}" data-poster="{poster}" data-title="{e(title)}" aria-label="Play video: {e(title)}">
<img src="{poster}" alt="" width="1280" height="720" loading="lazy" decoding="async">
{PLAY}
</button>
</div>
<h3>{e(title)}</h3>
</article>
"""


def video_object(vid: str, title: str, duration: str, date: str) -> dict:
    return {
        "@type": "VideoObject",
        "@id": f"https://youtu.be/{vid}",
        "name": title,
        "description": title,
        "thumbnailUrl": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
        "uploadDate": date,
        "duration": duration,
        "embedUrl": f"https://www.youtube-nocookie.com/embed/{vid}",
        "contentUrl": f"https://youtu.be/{vid}",
        "publisher": {"@id": ORG},
    }


def local_object(at_id: str, title: str, date: str, poster: str, description: str) -> dict:
    return {
        "@type": "VideoObject",
        "@id": at_id,
        "name": title,
        "description": description,
        "thumbnailUrl": "https://amplifiedagents.ai" + poster,
        "uploadDate": date,
        "contentUrl": at_id,
        "publisher": {"@id": ORG},
    }


def rewrite_videos() -> None:
    path = ROOT / "videos.html"
    text = read(path)
    objects = []
    items = []
    cards_team = []
    for vid, title, duration, date, who, href in TEAM:
        cards_team.append(yt_card(vid, title, who, href))
        obj = video_object(vid, title, duration, date)
        objects.append(obj)
        items.append(obj["@id"])
    cards_products = []
    for vid, title, duration, date, who, href in PRODUCTS:
        cards_products.append(yt_card(vid, title, who, href))
        obj = video_object(vid, title, duration, date)
        objects.append(obj)
        items.append(obj["@id"])
    for at_id, title, date, src, poster, description in LOCAL:
        cards_products.append(local_card(title, src, poster))
        obj = local_object(at_id, title, date, poster, description)
        objects.append(obj)
        items.append(at_id)
    cards_explain = []
    for vid, title, duration, date, who, href in EXPLAIN:
        cards_explain.append(yt_card(vid, title, who, href))
        obj = video_object(vid, title, duration, date)
        objects.append(obj)
        items.append(obj["@id"])
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "@id": "https://amplifiedagents.ai/videos#webpage",
                "url": "https://amplifiedagents.ai/videos",
                "name": VIDEOS_TITLE,
                "isPartOf": {"@id": SITE},
                "publisher": {"@id": ORG},
                "breadcrumb": {"@id": "https://amplifiedagents.ai/videos#breadcrumb"},
            },
            {
                "@type": "BreadcrumbList",
                "@id": "https://amplifiedagents.ai/videos#breadcrumb",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://amplifiedagents.ai/"},
                    {"@type": "ListItem", "position": 2, "name": "Videos", "item": "https://amplifiedagents.ai/videos"},
                ],
            },
            {
                "@type": "ItemList",
                "@id": "https://amplifiedagents.ai/videos#list",
                "name": "Amplified Agents videos",
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1, "item": {"@id": item}}
                    for i, item in enumerate(items)
                ],
            },
            *objects,
        ],
    }
    blob = json.dumps(graph, indent=2, ensure_ascii=False)
    text, n = re.subn(
        r'<script type="application/ld\+json">.*?</script>',
        '<script type="application/ld+json">\n' + blob + "\n</script>",
        text,
        count=1,
        flags=re.S,
    )
    if n != 1:
        raise SystemExit("videos json replace failed")
    main = f"""<main id="main">
<section class="ahero" id="top"><div class="wrap" style="padding-bottom:56px">
 <p class="crumbs"><a href="/">Home</a><span>/</span>Videos</p>
 <span class="eyebrow">Videos</span>
 <h1>See Your AI Team <span class="t">in Action</span></h1>
 <p class="lead">Every video, grouped so you can jump to the team, the products, or a short explainer. Players stay unloaded until you press play.</p>
 <nav class="vjump" aria-label="Video sections">
  <a href="#meet-your-ai-team">Meet your AI team</a>
  <a href="#how-products-work">How our products work</a>
  <a href="#ai-marketing-explained">AI marketing explained</a>
 </nav>
 <p class="lead" style="margin-top:18px">Playlists: <a href="https://www.youtube.com/playlist?list=PLD8qmm-0ylf4">Meet The Team</a> and <a href="https://www.youtube.com/playlist?list=PLUbRV1vPrTrw">How Amplified Agents Products Work</a>.</p>
</div></section>
<section class="sec" id="meet-your-ai-team"><div class="wrap">
 <div class="vsec-h reveal"><h2>Meet Your AI Team</h2></div>
 <div class="vgrid">
{''.join(cards_team)}
 </div>
</div></section>
<section class="sec soft" id="how-products-work"><div class="wrap">
 <div class="vsec-h reveal"><h2>How Our Products Work</h2>
 <p class="lead">Citation Builder does not have a video on this page yet. <a href="/citation-builder">See how Citation Builder works</a>.</p></div>
 <div class="vgrid">
{''.join(cards_products)}
 </div>
</div></section>
<section class="sec" id="ai-marketing-explained"><div class="wrap">
 <div class="vsec-h reveal"><h2>AI Marketing Explained</h2></div>
 <div class="vgrid">
{''.join(cards_explain)}
 </div>
</div></section>
<section class="sec cta" id="subscribe"><div class="wrap">
 <div class="reveal">
  <h2>Subscribe for new videos</h2>
  <p class="lead">New walkthroughs go up on the Amplified Agents YouTube channel.</p>
  <div class="hbtns"><a class="btn btn-teal" href="https://www.youtube.com/@amplifiedagents">Subscribe on YouTube <span class="arr">→</span></a></div>
 </div>
</div></section>
</main>"""
    text, n = re.subn(r"<main id=\"main\">.*?</main>", main, text, count=1, flags=re.S)
    if n != 1:
        raise SystemExit(f"videos main replace failed ({n})")
    write(path, text)


def sync_video_facts() -> None:
    for path in ROOT.rglob("*.html"):
        if ".git" in path.parts:
            continue
        text = read(path)
        changed = False

        def repl(match: re.Match) -> str:
            nonlocal changed
            try:
                data = json.loads(match.group(2))
            except json.JSONDecodeError:
                return match.group(0)
            nodes = data["@graph"] if isinstance(data, dict) and "@graph" in data else [data]
            touched = False
            for node in nodes:
                if not isinstance(node, dict) or node.get("@type") != "VideoObject":
                    continue
                raw = node.get("@id") or node.get("contentUrl") or ""
                vid = raw.rsplit("/", 1)[-1] if "youtu.be/" in raw or "youtube.com" in raw else ""
                if vid not in YOUTUBE_FACTS:
                    continue
                duration, date = YOUTUBE_FACTS[vid]
                if node.get("uploadDate") != date or node.get("duration") != duration:
                    node["uploadDate"] = date
                    node["duration"] = duration
                    touched = True
                if "publisher" not in node:
                    node["publisher"] = {"@id": ORG}
                    touched = True
            if not touched:
                return match.group(0)
            changed = True
            blob = json.dumps(data, indent=2, ensure_ascii=False)
            return match.group(1) + "\n" + blob + "\n" + match.group(3)

        new = re.sub(
            r'(<script type="application/ld\+json">)(.*?)(</script>)',
            repl,
            text,
            flags=re.S,
        )
        if changed:
            write(path, new)


def redirects() -> None:
    pages = {
        "agents/penn-blogger.html": (
            "Sunny's page has moved | Amplified Agents",
            "This address now opens Sunny, the social media and content manager.",
            "This page now opens Sunny",
            "/agents/sunny-social-media-content-manager",
            "https://amplifiedagents.ai/agents/sunny-social-media-content-manager",
        ),
        "agents/magnus-ai-search-specialist.html": (
            "Magnus's page has moved | Amplified Agents",
            "This address now opens Magnus, the brand visibility specialist.",
            "This page now opens Magnus",
            "/agents/magnus-brand-visibility-specialist",
            "https://amplifiedagents.ai/agents/magnus-brand-visibility-specialist",
        ),
        "agents/sunny-social-media-manager.html": (
            "Older Sunny page | Amplified Agents",
            "This older address now opens Sunny's current page.",
            "This older Sunny page has moved",
            "/agents/sunny-social-media-content-manager",
            "https://amplifiedagents.ai/agents/sunny-social-media-content-manager",
        ),
        "pricing.html": (
            "Pricing has moved | Amplified Agents",
            "Pricing now lives on the packages page, with four monthly plans and setup fees.",
            "Pricing now opens the packages page",
            "/packages",
            "https://amplifiedagents.ai/packages",
        ),
    }
    for rel, (title, desc, h1, href, canon) in pages.items():
        social = f"""<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">"""
        body = f"""<!doctype html>
<html lang="en"><head><!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
}})(window,document,'script','dataLayer','GTM-TX3VPNSL');</script>
<!-- End Google Tag Manager -->
<script src="/assets/js/tracking.js" defer></script>
<meta charset="utf-8">
<meta name="google-site-verification" content="4vZYlNcx_11RMyIVttLcZdG_nCCoMHZ-TVh_pR-ARfE">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{social}
<link rel="canonical" href="{canon}"><meta http-equiv="refresh" content="0; url={href}">
<script>location.replace("{href}")</script><link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/favicon-48.png" type="image/png" sizes="48x48"><link rel="icon" href="/assets/logo/favicon-192.png" type="image/png" sizes="192x192"><link rel="icon" type="image/svg+xml" href="/assets/logo/favicon.svg"><link rel="icon" type="image/png" sizes="32x32" href="/assets/logo/favicon-32.png"><link rel="apple-touch-icon" href="/assets/logo/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest"><meta name="theme-color" content="#0E1A2B">
<script src="https://cdn.apigateway.co/webchat-client..prod/sdk.js" data-widget-id="43fea12b-f349-11f1-8ccc-3e7571a5db54" defer></script>
</head>
<body style="font-family:Inter,Arial,sans-serif;padding:40px"><!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-TX3VPNSL"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) --><h1>{e(h1)}</h1><p>This page has moved. <a href="{href}">Continue to the new page</a>.</p></body></html>
"""
        write(ROOT / rel, body)


def apply_meta() -> None:
    for rel, (title, desc) in META.items():
        path = ROOT / rel
        if not path.exists():
            raise SystemExit(f"missing {rel}")
        text = set_meta(read(path), title, desc)
        write(path, text)


def sitemaps_and_redirects() -> None:
    sm = ROOT / "sitemap.xml"
    text = read(sm)
    if "https://amplifiedagents.ai/faq" not in text:
        text = text.replace(
            "  <url><loc>https://amplifiedagents.ai/videos</loc>",
            "  <url><loc>https://amplifiedagents.ai/faq</loc><lastmod>2026-12-13</lastmod></url>\n  <url><loc>https://amplifiedagents.ai/videos</loc>",
            1,
        )
    if "done-for-you-website" not in text:
        text = text.replace(
            "  <url><loc>https://amplifiedagents.ai/products/ai-website-builder</loc><lastmod>2026-12-12</lastmod></url>\n",
            "  <url><loc>https://amplifiedagents.ai/products/ai-website-builder</loc><lastmod>2026-12-12</lastmod></url>\n"
            "  <url><loc>https://amplifiedagents.ai/products/done-for-you-website</loc><lastmod>2026-12-13</lastmod></url>\n",
            1,
        )
    write(sm, text)
    html_map = read(ROOT / "sitemap.html")
    if 'href="/faq"' not in html_map:
        html_map = html_map.replace(
            '<li><a href="/videos">Videos</a>',
            '<li><a href="/faq">FAQ</a><span class="path">Packages, agents, the marketing team, the Done-For-You Website, and how to start.</span></li>\n<li><a href="/videos">Videos</a>',
            1,
        )
    if "done-for-you-website" not in html_map:
        html_map = html_map.replace(
            '<li><a href="/products/ai-website-builder">AI Website Builder</a>',
            '<li><a href="/products/ai-website-builder">AI Website Builder</a>',
            1,
        )
        html_map = html_map.replace(
            '<li><a href="/products/listing-sync">Listing Sync</a>',
            '<li><a href="/products/done-for-you-website">Done-For-You Website</a><span class="path">Designed, built, and maintained by our team. Ask for pricing.</span></li>\n<li><a href="/products/listing-sync">Listing Sync</a>',
            1,
        )
    write(ROOT / "sitemap.html", html_map)
    toml = read(ROOT / "netlify.toml")
    extra = ""
    if 'from = "/faq.html"' not in toml:
        extra += """
[[redirects]]
  from = "/faq.html"
  to = "/faq"
  status = 301
  force = true
"""
    if 'from = "/products/done-for-you-website.html"' not in toml:
        extra += """
[[redirects]]
  from = "/products/done-for-you-website.html"
  to = "/products/done-for-you-website"
  status = 301
  force = true
"""
    if extra:
        write(ROOT / "netlify.toml", toml.rstrip() + "\n" + extra)


def main() -> None:
    raise SystemExit("Already applied. The Done-For-You Website is now the Full-Service Agency page. Do not re-run.")
    assert_lengths()
    # Clone new pages from the builder before global replacements, then fix everything.
    write_dfy()
    write_faq()
    global_fixes()
    css_fixes()
    home_sections()
    page_notes()
    packages_card()
    builder_links()
    rewrite_videos()
    redirects()
    apply_meta()
    sync_video_facts()
    sitemaps_and_redirects()
    # global_fixes ran before faq aria-current. Re-apply current on the faq page only.
    faq = ROOT / "faq.html"
    text = read(faq)
    text = text.replace('href="/faq">FAQ', 'href="/faq" aria-current="page">FAQ')
    write(faq, text)
    print("FAQ questions:")
    for heading, _sid, pairs in faq_sections():
        print(f"## {heading}")
        for q, _a in pairs:
            print(f"- {q}")
    print("applied")


if __name__ == "__main__":
    main()
