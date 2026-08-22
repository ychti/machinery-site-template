#!/usr/bin/env python3
"""Build a static heavy-machinery website from JSON content sources."""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = ROOT / "content"
ASSETS_SRC_DIR = ROOT / "src-assets"
DOCS_DIR = ROOT / "docs"
DOCS_ASSETS_DIR = DOCS_DIR / "assets"
DOCS_IMAGES_DIR = DOCS_ASSETS_DIR / "images"
LEGACY_ROOT_FILES = ["index.html", "about.html", "contact.html", "buyer-safety.html", ".nojekyll", "build-meta.json"]
LEGACY_ROOT_DIRS = ["assets", "categories", "listings"]


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def normalize_base_path(raw_value: str) -> str:
    value = (raw_value or "").strip()
    if not value or value == "/":
        return ""
    value = "/" + value.strip("/")
    return value


def page_url(base_path: str, path: str = "") -> str:
    clean = path.lstrip("/")
    if clean in {"", "index.html"}:
        return f"{base_path}/" if base_path else "/"
    return f"{base_path}/{clean}" if base_path else f"/{clean}"


def format_usd(value: int | float) -> str:
    return f"${value:,.0f}"


def copy_shared_assets() -> None:
    DOCS_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for filename in ["styles.css", "app.js", "logo.svg", "hero-yard.svg"]:
        src = ASSETS_SRC_DIR / filename
        dst = DOCS_ASSETS_DIR / filename
        shutil.copy2(src, dst)


def placeholder_palette(category: str) -> tuple[str, str]:
    table = {
        "excavators": ("#f4b321", "#6f879f"),
        "wheel-loaders": ("#ffbf2b", "#7289a1"),
        "cranes": ("#ffc63f", "#6a8198"),
        "dozers": ("#e9aa09", "#7a92a8"),
    }
    return table.get(category, ("#f4b321", "#6f879f"))


def machine_svg(listing: dict[str, Any], index: int) -> str:
    accent, steel = placeholder_palette(listing["category"])
    title = escape(f'{listing["manufacturer"]} {listing["model"]}')
    subtitle = escape(f'{listing["year"]} • {listing["hours"]:,}h • {listing["id"]}')
    scene_shift = 16 * (index - 1)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 760" role="img" aria-label="{title} placeholder image">
  <defs>
    <linearGradient id="bg-{index}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#dceafb"/>
      <stop offset="100%" stop-color="#f4f9ff"/>
    </linearGradient>
  </defs>
  <rect width="1280" height="760" fill="url(#bg-{index})"/>
  <rect y="510" width="1280" height="250" fill="#d2deea"/>
  <rect y="565" width="1280" height="8" fill="{accent}" opacity="0.6"/>
  <g transform="translate({scene_shift},0)">
    <rect x="240" y="330" width="510" height="150" rx="14" fill="{steel}" stroke="{accent}" stroke-width="6"/>
    <rect x="365" y="248" width="150" height="96" rx="10" fill="{accent}"/>
    <rect x="510" y="282" width="215" height="24" rx="8" fill="{accent}"/>
    <rect x="707" y="262" width="36" height="190" rx="10" fill="#8096ab"/>
    <path d="M726 262 L840 210 L865 238 L742 290 Z" fill="{accent}"/>
    <circle cx="340" cy="497" r="48" fill="#415568" stroke="#849eb6" stroke-width="12"/>
    <circle cx="635" cy="497" r="48" fill="#415568" stroke="#849eb6" stroke-width="12"/>
  </g>
  <text x="80" y="120" fill="#1d3f62" font-size="48" font-family="Inter,Segoe UI,sans-serif" font-weight="700">{title}</text>
  <text x="80" y="172" fill="#4f6881" font-size="30" font-family="Inter,Segoe UI,sans-serif">{subtitle}</text>
</svg>
"""


def build_placeholders(listings: list[dict[str, Any]]) -> dict[str, list[str]]:
    DOCS_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    image_map: dict[str, list[str]] = {}
    for listing in listings:
        paths: list[str] = []
        for i in range(1, 4):
            filename = f'{listing["slug"]}-{i}.svg'
            target = DOCS_IMAGES_DIR / filename
            target.write_text(machine_svg(listing, i), encoding="utf-8")
            paths.append(filename)
        image_map[listing["slug"]] = paths
    return image_map


def nav_link(base_path: str, href: str, label: str, active_key: str, current_key: str) -> str:
    aria = ' aria-current="page"' if active_key == current_key else ""
    return f'<a href="{escape(page_url(base_path, href))}"{aria}>{escape(label)}</a>'


def render_layout(
    *,
    site: dict[str, Any],
    base_path: str,
    page_title: str,
    current_nav: str,
    body: str,
) -> str:
    site_name = escape(site["name"])
    title_text = escape(f"{page_title} | {site['name']}")
    year = datetime.now(timezone.utc).year
    phone = escape(site["phone"])
    hours = escape(site["hours"])
    location = escape(site["address"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title_text}</title>
  <meta name="description" content="{escape(site['description'])}" />
  <meta name="theme-color" content="#f3f6fa" />
  <link rel="stylesheet" href="{escape(page_url(base_path, 'assets/styles.css'))}" />
</head>
<body>
  <div class="utility-bar">
    <div class="container utility-inner">
      <div class="utility-list">
        <span>Verified listings with document-ready handover</span>
        <span>Secure payment protocol for low and high ticket purchases</span>
        <span>Direct line: {phone}</span>
        <span>{hours}</span>
        <span>{location}</span>
      </div>
      <a class="utility-link" href="{escape(page_url(base_path, 'contact.html'))}">Request a sourcing call</a>
    </div>
  </div>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="{escape(page_url(base_path, 'index.html'))}">
        <span class="brand-title"><img src="{escape(page_url(base_path, 'assets/logo.svg'))}" alt="{site_name} logo" /><span>{site_name}</span></span><small>{escape(site['tagline'])}</small>
      </a>
      <nav class="main-nav" aria-label="Primary">
        {nav_link(base_path, 'index.html', 'Home', 'home', current_nav)}
        {nav_link(base_path, 'buyer-safety.html', 'Buyer Safety', 'safety', current_nav)}
        {nav_link(base_path, 'about.html', 'About', 'about', current_nav)}
        {nav_link(base_path, 'contact.html', 'Contact', 'contact', current_nav)}
      </nav>
      <a class="btn btn-accent" href="{escape(page_url(base_path, 'contact.html'))}">Get a quote</a>
    </div>
  </header>
  {body}
  <footer class="site-footer">
    <div class="container footer-grid">
      <div>&copy; {year} {site_name} · All rights reserved.</div>
      <div>Buyer safety protocol active · {escape(site['phone'])} · <a href="mailto:{escape(site['primary_email'])}">{escape(site['primary_email'])}</a></div>
    </div>
  </footer>
  <script src="{escape(page_url(base_path, 'assets/app.js'))}" defer></script>
</body>
</html>
"""


def listing_card(base_path: str, listing: dict[str, Any], image_filename: str) -> str:
    price = format_usd(listing["price_usd"])
    title = escape(listing["title"])
    search_blob = " ".join(
        [
            str(listing["manufacturer"]),
            str(listing["model"]),
            str(listing["location"]),
            str(listing["serial"]),
            str(listing["engine"]),
        ]
    ).lower()
    listing_href = page_url(base_path, f'listings/{listing["slug"]}.html')
    image_href = page_url(base_path, f"assets/images/{image_filename}")
    category_label = escape(listing["category"].replace("-", " ").title())
    return f"""<article class="listing-card" data-listing-card data-title="{escape(title.lower())}" data-search="{escape(search_blob)}" data-category="{escape(listing['category'])}" data-price="{listing['price_usd']}" data-hours="{listing['hours']}" data-date="{escape(listing['date_added'])}">
  <a class="listing-media" href="{escape(listing_href)}">
    <img src="{escape(image_href)}" alt="{title} in yard" loading="lazy" />
    <span class="inspection-tag">Inspection Ready</span>
  </a>
  <div class="listing-card-body">
    <div class="meta-row"><span class="pill">{category_label}</span><span class="pill">{listing['year']}</span><span class="pill">Serial Verified</span></div>
    <h3><a href="{escape(listing_href)}">{title}</a></h3>
    <p>{escape(listing['location'])}</p>
    <div class="meta-row">
      <span>{listing['hours']:,} hours</span>
      <span>{listing['power_hp']} hp</span>
      <span>{listing['operating_weight_kg']:,} kg</span>
    </div>
    <div class="price">{price}</div>
  </div>
</article>"""


def render_home(
    *,
    site: dict[str, Any],
    base_path: str,
    hero: dict[str, Any],
    categories: list[dict[str, Any]],
    listings: list[dict[str, Any]],
    testimonials: list[dict[str, Any]],
    badges: list[dict[str, Any]],
    reputation_stats: list[dict[str, Any]],
    buyer_protection: list[dict[str, Any]],
    payment_safety_steps: list[dict[str, Any]],
    fraud_prevention: list[str],
    confidence_steps: list[dict[str, Any]],
    assurance_points: list[dict[str, Any]],
    faqs: list[dict[str, Any]],
    listing_images: dict[str, list[str]],
) -> str:
    category_cards = "".join(
        f"""<a class="category-card" href="{escape(page_url(base_path, f'categories/{item["slug"]}.html'))}">
  <h3>{escape(item['name'])}</h3>
  <p>{escape(item['summary'])}</p>
</a>"""
        for item in categories
    )
    listing_cards = "".join(
        listing_card(base_path, listing, listing_images[listing["slug"]][0]) for listing in listings
    )
    testimonials_html = "".join(
        f"""<article class="quote"><p>"{escape(item['quote'])}"</p><strong>{escape(item['name'])}</strong><span class="muted">{escape(item['company'])}</span></article>"""
        for item in testimonials
    )
    badges_html = "".join(
        f"""<article class="badge panel"><h3>{escape(item['title'])}</h3><p>{escape(item['description'])}</p></article>"""
        for item in badges
    )
    stats_html = "".join(
        f"""<article class="kpi-card"><strong>{escape(item['value'])}</strong><span>{escape(item['label'])}</span></article>"""
        for item in reputation_stats
    )
    buyer_protection_html = "".join(
        f"""<article class="signal-card"><h3>{escape(item['title'])}</h3><p>{escape(item['description'])}</p></article>"""
        for item in buyer_protection
    )
    payment_steps_html = "".join(
        f"""<article class="process-step"><span class="step-index">{idx + 1}</span><h3>{escape(item['title'])}</h3><p>{escape(item['description'])}</p></article>"""
        for idx, item in enumerate(payment_safety_steps)
    )
    fraud_prevention_html = "".join(f"<li>{escape(item)}</li>" for item in fraud_prevention)
    assurance_html = "".join(
        f"""<article class="signal-card"><h3>{escape(item['title'])}</h3><p>{escape(item['description'])}</p></article>"""
        for item in assurance_points
    )
    confidence_steps_html = "".join(
        f"""<article class="process-step"><span class="step-index">{idx + 1}</span><h3>{escape(item['title'])}</h3><p>{escape(item['description'])}</p></article>"""
        for idx, item in enumerate(confidence_steps)
    )
    faqs_html = "".join(
        f"""<article class="faq-item"><h3>{escape(item['question'])}</h3><p>{escape(item['answer'])}</p></article>"""
        for item in faqs
    )
    category_options = "".join(
        f'<option value="{escape(item["slug"])}">{escape(item["name"])}</option>' for item in categories
    )
    body = f"""
  <main>
    <section class="hero">
      <div class="container hero-grid">
        <div class="hero-copy">
          <p class="eyebrow">{escape(site['tagline'])}</p>
          <h1>{escape(hero['headline'])}</h1>
          <p>{escape(hero['subheadline'])}</p>
          <div class="hero-points">
            <span>Document-first listing standards</span>
            <span>Serial and ownership verification</span>
            <span>Commercial terms built for low-risk procurement</span>
          </div>
          <div class="button-row">
            <a class="btn btn-primary" href="#inventory">Browse inventory</a>
            <a class="btn btn-secondary" href="{escape(page_url(base_path, 'contact.html'))}">Talk to sales</a>
          </div>
        </div>
        <div class="hero-visual panel">
          <img src="{escape(page_url(base_path, 'assets/hero-yard.svg'))}" alt="Industrial machinery yard illustration" />
        </div>
      </div>
    </section>

    <section class="section section-tight">
      <div class="container">
        <div class="kpi-grid">{stats_html}</div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>Buyer Protection Framework</h2>
        <p class="section-intro">The same risk controls apply to every deal, from lower-cost units to high-value fleet acquisitions.</p>
        <div class="signal-grid">{buyer_protection_html}</div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>Machine Categories</h2>
        <p class="section-intro">Structured inventory by application, capacity, and jobsite profile.</p>
        <div class="category-grid">{category_cards}</div>
      </div>
    </section>

    <section class="section" id="inventory">
      <div class="container">
        <h2>Current Inventory</h2>
        <p class="section-intro">Search, filter, and sort available machinery in real time.</p>
        <div class="filter-toolbar">
          <div class="field">
            <label for="listing-search">Search listings</label>
            <input class="input" id="listing-search" type="search" placeholder="Model, serial, location..." />
          </div>
          <div class="field">
            <label for="listing-category">Category</label>
            <select id="listing-category">
              <option value="all">All categories</option>
              {category_options}
            </select>
          </div>
          <div class="field">
            <label for="listing-sort">Sort by</label>
            <select id="listing-sort">
              <option value="newest">Newest</option>
              <option value="price-asc">Price: Low to high</option>
              <option value="price-desc">Price: High to low</option>
              <option value="hours-asc">Hours: Low to high</option>
              <option value="hours-desc">Hours: High to low</option>
            </select>
          </div>
        </div>
        <div class="listing-grid" id="listing-grid">{listing_cards}</div>
        <p class="empty-state" id="listing-empty" hidden>No listings match your filters right now.</p>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>Why procurement teams trust us</h2>
        <div class="badge-grid">{badges_html}</div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>How we reduce transaction risk</h2>
        <p class="section-intro">Our handover model is intentionally structured so every stage is verifiable and documented.</p>
        <div class="process-grid">{confidence_steps_html}</div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>Safe Payment Protocol</h2>
        <p class="section-intro">Payment is treated as a controlled workflow, not a last-minute email exchange.</p>
        <div class="process-grid">{payment_steps_html}</div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>Transaction Assurance</h2>
        <p class="section-intro">Every purchase cycle is structured around documentation, inspections, and commercial clarity.</p>
        <div class="signal-grid">{assurance_html}</div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="alert-card">
          <h2>Fraud Prevention Rules for Buyers</h2>
          <ul class="check-list">{fraud_prevention_html}</ul>
          <p class="muted">If any instruction conflicts with signed documentation, pause and verify by direct call before proceeding.</p>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>Field Testimonials</h2>
        <div class="testimonial-grid">{testimonials_html}</div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>FAQs</h2>
        <div class="faq-grid">{faqs_html}</div>
      </div>
    </section>
  </main>
"""
    return render_layout(site=site, base_path=base_path, page_title="Home", current_nav="home", body=body)


def render_about(site: dict[str, Any], base_path: str) -> str:
    body = f"""
  <main>
    <section class="page-hero">
      <div class="container">
        <h1>About {escape(site['name'])}</h1>
        <p class="section-intro">{escape(site['description'])}</p>
      </div>
    </section>
    <section class="section">
      <div class="container content-grid">
        <div class="content-card">
          <h2>Industrial sourcing, handled by operators</h2>
          <p>Our team combines equipment valuation, jobsite operations, and transport planning so buyers can make decisions quickly with complete technical context.</p>
          <p>Every listing includes serial information, current hours, operating weight, power details, and condition notes that can be validated during remote or in-person inspection.</p>
          <p>Whether you are purchasing a lower-ticket support machine or a high-value production asset, we focus on clarity over hype: verifiable data, responsive communication, and predictable delivery support.</p>
        </div>
        <aside class="content-card">
          <h2>Our transaction standards</h2>
          <ul class="check-list">
            <li>Serial and ownership verification before listing</li>
            <li>Third-party inspection coordination available</li>
            <li>Pre-shipment condition confirmation workflow</li>
            <li>Export and logistics documentation support</li>
          </ul>
        </aside>
      </div>
    </section>
  </main>
"""
    return render_layout(site=site, base_path=base_path, page_title="About", current_nav="about", body=body)


def render_contact(site: dict[str, Any], base_path: str) -> str:
    body = f"""
  <main>
    <section class="page-hero">
      <div class="container">
        <h1>Contact Sales Engineering</h1>
        <p class="section-intro">Tell us your job profile and target spec. We will match inventory and delivery options.</p>
      </div>
    </section>
    <section class="section">
      <div class="container listing-layout">
        <article class="content-card">
          <h2>Office details</h2>
          <p><strong>Email:</strong> <a href="mailto:{escape(site['primary_email'])}">{escape(site['primary_email'])}</a></p>
          <p><strong>Phone:</strong> {escape(site['phone'])}</p>
          <p><strong>Address:</strong> {escape(site['address'])}</p>
          <p><strong>Hours:</strong> {escape(site['hours'])}</p>
          <h3>What happens after you contact us</h3>
          <ul class="check-list">
            <li>Sales engineer response in under 24 hours</li>
            <li>Specification and availability confirmation</li>
            <li>Inspection options and commercial proposal</li>
            <li>Documented next-step timeline with accountability owner</li>
          </ul>
          <div class="alert-card" style="margin-top: 0.9rem;">
            <h3>Payment safety notice</h3>
            <p>We never request payment through chat-only channels. Always verify recipient details against signed documents and by phone before transferring funds.</p>
            <a class="btn btn-secondary" href="{escape(page_url(base_path, 'buyer-safety.html'))}">View full buyer safety protocol</a>
          </div>
        </article>
        <article class="content-card">
          <h2>Send an enquiry</h2>
          <form class="enquiry-form js-mailto-form" data-mailto="{escape(site['primary_email'])}" data-subject-prefix="General Enquiry">
            <div class="form-row">
              <div class="field"><label for="name">Name</label><input id="name" name="name" required /></div>
              <div class="field"><label for="company">Company</label><input id="company" name="company" /></div>
            </div>
            <div class="form-row">
              <div class="field"><label for="email">Email</label><input id="email" name="email" type="email" required /></div>
              <div class="field"><label for="phone">Phone</label><input id="phone" name="phone" /></div>
            </div>
            <div class="field"><label for="subject">Subject</label><input id="subject" name="subject" required /></div>
            <div class="field"><label for="message">Message</label><textarea id="message" name="message" rows="5" required></textarea></div>
            <button class="btn btn-primary" type="submit">Create email draft</button>
          </form>
          <p class="muted">For fastest routing, include target machine type, budget range, destination port/jobsite, and required delivery window.</p>
        </article>
      </div>
    </section>
  </main>
"""
    return render_layout(site=site, base_path=base_path, page_title="Contact", current_nav="contact", body=body)


def render_buyer_safety(
    *,
    site: dict[str, Any],
    base_path: str,
    buyer_protection: list[dict[str, Any]],
    payment_safety_steps: list[dict[str, Any]],
    fraud_prevention: list[str],
) -> str:
    protection_html = "".join(
        f"""<article class="signal-card"><h3>{escape(item['title'])}</h3><p>{escape(item['description'])}</p></article>"""
        for item in buyer_protection
    )
    payment_html = "".join(
        f"""<article class="process-step"><span class="step-index">{idx + 1}</span><h3>{escape(item['title'])}</h3><p>{escape(item['description'])}</p></article>"""
        for idx, item in enumerate(payment_safety_steps)
    )
    fraud_html = "".join(f"<li>{escape(item)}</li>" for item in fraud_prevention)
    body = f"""
  <main>
    <section class="page-hero">
      <div class="container">
        <h1>Buyer Safety Protocol</h1>
        <p class="section-intro">A trust-first transaction framework for both low-ticket and high-ticket machinery purchases.</p>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>Protection Controls</h2>
        <div class="signal-grid">{protection_html}</div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>Secure Payment Sequence</h2>
        <p class="section-intro">Use this sequence before any payment instruction is executed.</p>
        <div class="process-grid">{payment_html}</div>
      </div>
    </section>

    <section class="section">
      <div class="container content-grid">
        <article class="content-card">
          <h2>Buyer Verification Checklist</h2>
          <ul class="check-list">
            <li>Match listing title, ID, and serial across all documents</li>
            <li>Confirm seller and recipient account details by direct phone call</li>
            <li>Complete inspection review and written approval before release</li>
            <li>Keep signed quote, invoice, and logistics scope in one audit trail</li>
          </ul>
        </article>
        <article class="alert-card">
          <h2>Fraud Prevention Rules</h2>
          <ul class="check-list">{fraud_html}</ul>
          <p class="muted">If anything changes late in the process, pause and re-verify using known contacts.</p>
          <p><strong>Verification line:</strong> {escape(site['phone'])}</p>
          <p><strong>Escalation:</strong> <a href="mailto:{escape(site['primary_email'])}?subject={escape('Urgent Verification Request')}">{escape(site['primary_email'])}</a></p>
        </article>
      </div>
    </section>
  </main>
"""
    return render_layout(
        site=site,
        base_path=base_path,
        page_title="Buyer Safety",
        current_nav="safety",
        body=body,
    )


def render_category_page(
    *,
    site: dict[str, Any],
    base_path: str,
    category: dict[str, Any],
    listings: list[dict[str, Any]],
    listing_images: dict[str, list[str]],
) -> str:
    cards = "".join(listing_card(base_path, listing, listing_images[listing["slug"]][0]) for listing in listings)
    body = f"""
  <main>
    <section class="page-hero">
      <div class="container">
        <h1>{escape(category['name'])}</h1>
        <p class="section-intro">{escape(category['summary'])}</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="button-row" style="margin-bottom: 1rem;">
          <a class="btn btn-secondary" href="{escape(page_url(base_path, 'index.html'))}#inventory">← Back to inventory</a>
        </div>
        <div class="listing-grid">{cards}</div>
      </div>
    </section>
  </main>
"""
    return render_layout(
        site=site,
        base_path=base_path,
        page_title=f"{category['name']} Inventory",
        current_nav="home",
        body=body,
    )


def render_listing_page(
    *,
    site: dict[str, Any],
    base_path: str,
    listing: dict[str, Any],
    category_name: str,
    images: list[str],
) -> str:
    image_html = "".join(
        f"""<button class="thumb{' active' if idx == 0 else ''}" type="button" data-gallery-thumb data-src="{escape(page_url(base_path, f'assets/images/{img}'))}" data-alt="{escape(listing['title'])} view {idx + 1}" data-index="{idx}">
  <img src="{escape(page_url(base_path, f'assets/images/{img}'))}" alt="{escape(listing['title'])} thumbnail {idx + 1}" />
</button>"""
        for idx, img in enumerate(images)
    )
    specs = [
        ("ID", listing["id"]),
        ("Category", category_name),
        ("Year", listing["year"]),
        ("Hours", f"{listing['hours']:,} h"),
        ("Power", f"{listing['power_hp']} hp"),
        ("Operating weight", f"{listing['operating_weight_kg']:,} kg"),
        ("Engine", listing["engine"]),
        ("Serial", listing["serial"]),
        ("Condition", listing["condition"]),
        ("Location", listing["location"]),
        ("Availability", listing["availability"]),
    ]
    specs_html = "".join(
        f"<li><span>{escape(key)}</span><strong>{escape(str(value))}</strong></li>" for key, value in specs
    )
    highlights_html = "".join(f"<li>{escape(item)}</li>" for item in listing["highlights"])
    category_href = page_url(base_path, f'categories/{listing["category"]}.html')
    body = f"""
  <main>
    <section class="page-hero">
      <div class="container">
        <p class="muted"><a href="{escape(page_url(base_path, 'index.html'))}">Home</a> / <a href="{escape(category_href)}">{escape(category_name)}</a></p>
        <h1>{escape(listing['title'])}</h1>
        <p class="section-intro">{escape(listing['description'])}</p>
      </div>
    </section>
    <section class="section">
      <div class="container listing-layout">
        <article class="gallery" data-gallery>
          <div class="gallery-main-wrap">
            <img class="gallery-main" data-gallery-main src="{escape(page_url(base_path, f'assets/images/{images[0]}'))}" alt="{escape(listing['title'])} main image" />
            <div class="gallery-controls">
              <button type="button" data-gallery-prev aria-label="Previous image">‹</button>
              <button type="button" data-gallery-next aria-label="Next image">›</button>
            </div>
          </div>
          <div class="gallery-thumbs">{image_html}</div>
        </article>
        <aside class="detail-panel panel">
          <div class="status-line">Verified listing · Inspection packet available</div>
          <div class="price">{format_usd(listing['price_usd'])}</div>
          <p class="muted" style="margin: 0.2rem 0 0.7rem;">Safe-payment protocol and document verification available before funds release.</p>
          <ul class="spec-list">{specs_html}</ul>
          <h3>Highlights</h3>
          <ul>{highlights_html}</ul>
        </aside>
      </div>
    </section>
    <section class="section">
      <div class="container listing-layout">
        <article class="content-card">
          <h2>Machine notes</h2>
          <p>{escape(listing['description'])}</p>
          <p class="muted">Added to inventory: {escape(listing['date_added'])}</p>
          <h3>Documentation available on request</h3>
          <ul class="check-list">
            <li>Serial plate verification photos</li>
            <li>Service interval history and notes</li>
            <li>Cold-start and operation walkaround video</li>
            <li>Signed commercial terms and payment controls</li>
          </ul>
        </article>
        <article class="content-card">
          <h2>Enquire about this machine</h2>
          <form class="enquiry-form js-mailto-form" data-mailto="{escape(site['primary_email'])}" data-subject-prefix="Machine Enquiry">
            <input type="hidden" name="listing" value="{escape(listing['title'])}" />
            <div class="form-row">
              <div class="field"><label for="name-{escape(listing['slug'])}">Name</label><input id="name-{escape(listing['slug'])}" name="name" required /></div>
              <div class="field"><label for="company-{escape(listing['slug'])}">Company</label><input id="company-{escape(listing['slug'])}" name="company" /></div>
            </div>
            <div class="form-row">
              <div class="field"><label for="email-{escape(listing['slug'])}">Email</label><input id="email-{escape(listing['slug'])}" name="email" type="email" required /></div>
              <div class="field"><label for="phone-{escape(listing['slug'])}">Phone</label><input id="phone-{escape(listing['slug'])}" name="phone" /></div>
            </div>
            <div class="field"><label for="message-{escape(listing['slug'])}">Project details</label><textarea id="message-{escape(listing['slug'])}" name="message" rows="4" required></textarea></div>
            <button class="btn btn-primary" type="submit">Create email draft</button>
          </form>
        </article>
      </div>
    </section>
  </main>
"""
    return render_layout(
        site=site,
        base_path=base_path,
        page_title=listing["title"],
        current_nav="home",
        body=body,
    )


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def clean_docs_dir() -> None:
    if DOCS_DIR.exists():
        shutil.rmtree(DOCS_DIR)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)


def sync_legacy_root_output() -> None:
    """Mirror generated site to repository root for legacy Pages `main /` mode."""
    for rel in LEGACY_ROOT_FILES:
        target = ROOT / rel
        if target.exists():
            target.unlink()

    for rel in LEGACY_ROOT_DIRS:
        target = ROOT / rel
        if target.exists():
            shutil.rmtree(target)

    for rel in LEGACY_ROOT_FILES:
        src = DOCS_DIR / rel
        dst = ROOT / rel
        shutil.copy2(src, dst)

    for rel in LEGACY_ROOT_DIRS:
        src = DOCS_DIR / rel
        dst = ROOT / rel
        shutil.copytree(src, dst)


def main() -> None:
    site_data = load_json(CONTENT_DIR / "site.json")
    inventory_data = load_json(CONTENT_DIR / "inventory.json")
    testimonials_data = load_json(CONTENT_DIR / "testimonials.json")

    site = site_data["site"]
    hero = site_data["hero"]
    badges = site_data["trust_badges"]
    reputation_stats = site_data.get("reputation_stats", [])
    buyer_protection = site_data.get("buyer_protection", [])
    payment_safety_steps = site_data.get("payment_safety_steps", [])
    fraud_prevention = site_data.get("fraud_prevention", [])
    confidence_steps = site_data.get("confidence_steps", [])
    assurance_points = site_data.get("assurance_points", [])
    faqs = site_data["faqs"]
    categories = inventory_data["categories"]
    listings = inventory_data["listings"]
    testimonials = testimonials_data["testimonials"]
    base_path = normalize_base_path(site.get("base_path", ""))

    clean_docs_dir()
    copy_shared_assets()
    listing_images = build_placeholders(listings)

    listings_by_category: dict[str, list[dict[str, Any]]] = {}
    for category in categories:
        listings_by_category[category["slug"]] = []
    for listing in listings:
        listings_by_category.setdefault(listing["category"], []).append(listing)

    listings_sorted = sorted(listings, key=lambda item: item["date_added"], reverse=True)

    write_text(
        DOCS_DIR / "index.html",
        render_home(
            site=site,
            base_path=base_path,
            hero=hero,
            categories=categories,
            listings=listings_sorted,
            testimonials=testimonials,
            badges=badges,
            reputation_stats=reputation_stats,
            buyer_protection=buyer_protection,
            payment_safety_steps=payment_safety_steps,
            fraud_prevention=fraud_prevention,
            confidence_steps=confidence_steps,
            assurance_points=assurance_points,
            faqs=faqs,
            listing_images=listing_images,
        ),
    )
    write_text(
        DOCS_DIR / "buyer-safety.html",
        render_buyer_safety(
            site=site,
            base_path=base_path,
            buyer_protection=buyer_protection,
            payment_safety_steps=payment_safety_steps,
            fraud_prevention=fraud_prevention,
        ),
    )
    write_text(DOCS_DIR / "about.html", render_about(site, base_path))
    write_text(DOCS_DIR / "contact.html", render_contact(site, base_path))

    category_lookup = {item["slug"]: item["name"] for item in categories}
    for category in categories:
        category_listings = sorted(
            listings_by_category.get(category["slug"], []),
            key=lambda item: item["date_added"],
            reverse=True,
        )
        write_text(
            DOCS_DIR / "categories" / f'{category["slug"]}.html',
            render_category_page(
                site=site,
                base_path=base_path,
                category=category,
                listings=category_listings,
                listing_images=listing_images,
            ),
        )

    for listing in listings:
        write_text(
            DOCS_DIR / "listings" / f'{listing["slug"]}.html',
            render_listing_page(
                site=site,
                base_path=base_path,
                listing=listing,
                category_name=category_lookup.get(listing["category"], listing["category"]),
                images=listing_images[listing["slug"]],
            ),
        )

    write_text(
        DOCS_DIR / ".nojekyll",
        "# Prevent Jekyll processing for static assets\n",
    )
    generated_at = datetime.now(timezone.utc).isoformat()
    write_text(
        DOCS_DIR / "build-meta.json",
        json.dumps({"generated_at": generated_at, "listing_count": len(listings)}, indent=2),
    )
    sync_legacy_root_output()
    print(f"Generated site into {DOCS_DIR} and mirrored legacy root output with {len(listings)} listings.")


if __name__ == "__main__":
    main()
