"""IVIA Solutions group hub (www.iviasolutions.in). Run from the site root: python3 build/build.py
Generates every page, redirect stubs for the old Solutions URLs, sitemap.xml, robots.txt, llms.txt and the chat KB."""
import os, re, json, html, datetime, subprocess
import suite_tools

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = 20  # bump on every CSS/JS change (cache-busting)
SITE = 'https://www.iviasolutions.in'
MKT = 'https://marketing.iviasolutions.in'
NAME = 'IVIA Solutions'
# Legal entity, as on the GST certificate (REG-06, 23 Sep 2026). Change these only if the registration changes.
LEGAL = 'IVIA Marketing Solutions LLP'
STREET, CITY, STATE, PIN = 'Nagarkhanna, Gandhi Chowk, Bahadurgarh, Sankhol', 'Jhajjar', 'Haryana', '124507'
ADDRESS = f'{STREET}, District {CITY}, {STATE} {PIN}, India'
BRANDS = f'IVIA Solutions, IVIA Marketing, IVIA Studio and IVIA Technologies are brands of {LEGAL}.'
TERMS_DATE, REFUND_DATE = '2 January 2027', '2 January 2027'  # change only when that page's text does (TERMS_DATE: Terms and Use Policy)
EMAIL, SUPPORT = 'connect@iviasolutions.in', 'support@iviasolutions.in'
PHONE, PHONE_E164, WA = '+91 86 07 07 05 05', '+918607070505', '918607070505'
MOTION = 'https://cdn.jsdelivr.net/npm/motion@15.0.1/dist/motion.js'
INDEXNOW = '003766d8b3ae4c6ff58a90e2e03188e4'
ORG = SITE + '/#org'
# HOLD (24 Dec 2026): Google is reviewing the IVIA app and reads these pages, so the build must not rewrite them.
# When Google has approved the app, empty this tuple, rebuild and check the diff (their wording, footer and lastmod then catch up).
HELD = ('ivia-suite.html', 'connect.html', 'privacy-notice.html', 'suite-privacy.html', 'build/suite-privacy.html')
HELD_DATE = '2026-12-23'  # their last real change, for sitemap.xml
E = lambda s: html.escape(s, quote=True)

SUMMARY = ('IVIA Solutions is one India-based team with three brands that work with businesses in India and worldwide. '
           'IVIA Marketing runs performance marketing, SEO and GEO. IVIA Studio designs and builds websites, online stores and AI assistants. '
           'IVIA Technologies builds AI agents, online commerce, custom websites and apps, and virtual try-on, AR and VR.')

CO = [
    dict(key='marketing', name='IVIA Marketing', url='https://marketing.iviasolutions.in', verb='Grow',
         line='Performance marketing for D2C and ecommerce brands',
         about='Meta Ads, Google Ads, Amazon and marketplace advertising, creative, social media, SEO and GEO, tracking and marketing mix modelling, run by one team that reports in revenue, not clicks.',
         svcs=['Meta Ads', 'Google Ads', 'Amazon & marketplaces', 'Performance creative', 'SEO & GEO', 'Analytics & tracking', 'Marketing mix modelling', 'Email & WhatsApp']),
    dict(key='studio', name='IVIA Studio', url='https://studio.iviasolutions.in', verb='Launch',
         line='Websites, stores and AI assistants for growing businesses',
         about='Websites, landing pages, Shopify and WooCommerce stores, AI chatbots, voice agents and WhatsApp bots, designed and coded from scratch and built SEO and GEO-ready.',
         svcs=['Websites', 'Landing pages', 'Shopify & WooCommerce', 'AI chatbots', 'WhatsApp bots', 'Local SEO & Google Business Profile']),
    dict(key='tech', name='IVIA Technologies', url='https://tech.iviasolutions.in', verb='Scale',
         line='AI agents, commerce, websites and apps, AR and VR',
         about='AI agents that work inside your own tools, document AI and workflow automation, commerce systems for orders, stock and payments, custom web and mobile apps, UX design, and virtual try-on, AR and VR.',
         svcs=['AI agents', 'Generative AI', 'Online commerce', 'Web apps & SaaS', 'Mobile apps', 'Virtual try-on, AR & VR', 'Document AI', 'UX design']),
]
C = {c['key']: c for c in CO}

NEEDS = [
    ('More sales from Meta, Google or Amazon ads', 'marketing'),
    ('Rank on Google and get cited by AI search (SEO and GEO)', 'marketing'),
    ('Tracking and dashboards I can trust', 'marketing'),
    ('A new website, landing page or online store', 'studio'),
    ('A chatbot or WhatsApp bot that answers customers', 'studio'),
    ('An AI agent that works inside our systems', 'tech'),
    ('An app for my customers or my team', 'tech'),
    ('Orders, stock and payments that work together', 'tech'),
    ('Virtual try-on, AR or VR for my shoppers', 'tech'),
]

TOGETHER = [
    ('One conversation', 'Tell us the goal once. We bring in the brand, or brands, that fit and you get one point of contact.'),
    ('The right specialists', 'Ad buyers run ads, designers design, engineers engineer. Nobody is stretched across work they do not do every day.'),
    ('One set of numbers', 'Tracking, site and campaigns are built to the same plan, so marketing results and product data agree.'),
]

FAQ = [
    ('Who runs IVIA Solutions?', f'{LEGAL}, a limited liability partnership registered in India. {BRANDS}'),
    ('Where is IVIA Solutions based?', 'In India. We meet clients at their offices in and around Pune, and work with clients elsewhere in India and worldwide over video calls, WhatsApp and email.'),
    ('How do I contact IVIA Solutions?', f'Email {EMAIL} for new work, {SUPPORT} if you are an existing client, or WhatsApp or call {PHONE}.'),
    ('Where did the old iviasolutions.in marketing pages go?', 'They moved to marketing.iviasolutions.in, the new home of IVIA Marketing. Old links redirect automatically to the same page there.'),
]

PAGES = []
I = {
    'plus': '<path d="M12 5v14M5 12h14"/>',
    'play': '<path d="M7 4.5v15l12-7.5z" fill="currentColor"/>',
    'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    'wa': '<path d="M4 20l1.3-4A8 8 0 1 1 8 18.7z"/><path d="M9 9.5c.5 2 2.5 4 4.5 4.5l1.2-1.2 2 .8v1.6c-4.5.5-9-4-8.5-8.5h1.6l.8 2z"/>',
    'call': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    'wrench': '<path d="M14.7 6.3a4 4 0 0 0 5 5L21 13l-8 8-3-3 8-8-1.3-1.3a4 4 0 0 0-5-5l2.6 2.6-2 2-2.6-2.6"/>',
}
def ic(n, cls='ic'): return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{I[n]}</svg>'

def ld(graph): return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False) + '</script>'
def org_node():
    return {'@type': 'Organization', '@id': ORG, 'name': NAME, 'legalName': LEGAL, 'url': SITE + '/', 'logo': SITE + '/assets/logo-ink.png', 'email': EMAIL,
            'description': SUMMARY, 'areaServed': ['IN', 'Worldwide'], 'address': {'@type': 'PostalAddress', 'streetAddress': STREET, 'addressLocality': CITY, 'addressRegion': STATE, 'postalCode': PIN, 'addressCountry': 'IN'},
            'contactPoint': [{'@type': 'ContactPoint', 'contactType': 'sales', 'email': EMAIL, 'telephone': PHONE_E164, 'availableLanguage': ['en', 'hi']},
                             {'@type': 'ContactPoint', 'contactType': 'customer support', 'email': SUPPORT, 'telephone': PHONE_E164}],
            'brand': [{'@type': 'Brand', 'name': c['name'], 'url': c['url'] + '/', 'description': c['line'] + '. ' + c['about']} for c in CO],
            'knowsAbout': sorted({s for c in CO for s in c['svcs']})}
def page_node(path, title, desc, kind='WebPage'):
    return {'@type': kind, '@id': SITE + path + '#page', 'url': SITE + path, 'name': title, 'description': desc, 'isPartOf': {'@id': SITE + '/#site'}, 'about': {'@id': ORG}, 'inLanguage': 'en-IN'}
def crumbs_node(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(items)]}
def faq_node(faq):
    return {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}

def head(path, title, desc, graph, cls='', robots='index,follow,max-image-preview:large'):
    assert len(title) <= 60, (title, len(title)); assert len(desc) <= 155, (desc, len(desc))
    url = SITE + path
    return f'''<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#f1f0ec">
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/og-image-2.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{SITE}/og-image-2.jpg">
<link rel="icon" type="image/png" href="/assets/favicon.png"><link rel="apple-touch-icon" href="/assets/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@300..600&display=swap">
<link rel="stylesheet" href="/assets/hub.css?v={V}">
<link rel="stylesheet" href="/assets/chat.css?v={V}">
<script>(function(d){{d.classList.add('js');try{{if(sessionStorage.getItem('ir'))d.classList.add('ir-in')}}catch(e){{}}setTimeout(function(){{if(!window.__tk)d.classList.remove('js','ir-in')}},3000)}})(document.documentElement)</script>
{ld(graph)}
<script src="/assets/tracking.js?v={V}" defer></script>
<script src="{MOTION}" defer></script>
<script src="/assets/hub.js?v={V}" defer></script>
<script src="/assets/chat.js?v={V}" defer></script>
</head>
<body class="{cls}" data-persona="group">
<a class="skip" href="#main">Skip to content</a>
'''

def header():
    nav = ''.join(f'<a href="{c["url"]}" data-co="{c["key"]}"><i></i>{E(c["name"].replace("IVIA ", ""))}</a>' for c in CO)
    menu_co = ''.join(f'<a class="mco" href="{c["url"]}" data-co="{c["key"]}"><i></i><span><b>{E(c["name"])}</b><small>{E(c["line"])}</small></span>{ic("arrow")}</a>' for c in CO)
    return f'''<header class="hdr" id="hdr"><div class="hdr-in">
<a class="brand" href="/" aria-label="{NAME} home"><img src="/assets/logo-ink.png" width="58" height="36" alt="IVIA"><span>Solutions</span></a>
<nav class="hdr-nav" aria-label="Main">{nav}<a href="/ivia-suite">IVIA Suite</a></nav>
<a class="btn sm dk hdr-cta" href="/connect">Talk to us {ic("plus")}</a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu"><span class="mb-l">Menu</span><span class="mb-i" aria-hidden="true"><i></i><i></i></span></button>
</div></header>
<div class="menu" id="menu" role="dialog" aria-modal="true" aria-label="Site menu"><div class="menu-in">
<nav class="menu-main" aria-label="Pages"><p class="mk">Pages</p><ul><li><a href="/">Home</a></li><li><a href="/about">About the group</a></li><li><a href="/ivia-suite">IVIA Suite</a></li><li><a href="/connect">Contact</a></li></ul>
<div class="menu-ct"><a href="mailto:{EMAIL}">{EMAIL}</a><a href="https://wa.me/{WA}">WhatsApp {PHONE}</a></div></nav>
<nav class="menu-cos" aria-label="Brands"><p class="mk">Our brands</p>{menu_co}</nav>
</div></div>
<div class="iris" aria-hidden="true"></div>
'''

IVG = '<!--ivg--><details class="ivg"><summary><span class="ivg-d" aria-hidden="true"></span>IVIA group <small style="opacity:.8;font-weight:500">· 3 sites</small><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 15l6-6 6 6"/></svg></summary><div class="ivg-m" role="navigation" aria-label="IVIA group websites"><a class="ivg-h" href="https://www.iviasolutions.in/" aria-current="true"><small>Main site</small>IVIA Solutions<small>One team, three brands (you are here)</small></a><p class="ivg-l">Our brands</p><a href="https://marketing.iviasolutions.in/">IVIA Marketing<small>Ads, SEO and growth</small></a><a href="https://studio.iviasolutions.in/">IVIA Studio<small>Websites, stores and AI assistants</small></a><a href="https://tech.iviasolutions.in/">IVIA Technologies<small>AI agents, commerce, apps, AR and VR</small></a></div></details><!--/ivg-->'
def footer():
    cols = ''.join(f'<div><p class="fh"><a href="{c["url"]}" data-co="{c["key"]}"><i></i>{E(c["name"])}</a></p><ul>' + ''.join(f'<li>{E(s)}</li>' for s in c['svcs'][:6]) + '</ul></div>' for c in CO)
    word = ''.join(f'<span>{ch}</span>' for ch in 'IVIA')
    return f'''<footer class="ft">
<div class="wrap ft-grid">{cols}
<div><p class="fh">Group</p><ul><li><a href="/about">About</a></li><li><a href="/ivia-suite">IVIA Suite</a></li><li><a href="/connect">Contact</a></li><li><a href="/terms">Terms and Conditions</a></li><li><a href="/use-policy">Use Policy</a></li><li><a href="/refund-policy">Refund and Cancellation</a></li><li><a href="/privacy-notice">Privacy</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="mailto:{SUPPORT}">{SUPPORT}</a></li><li><a href="https://wa.me/{WA}">WhatsApp {PHONE}</a></li></ul></div>
</div>
<div class="ft-word" aria-hidden="true">{word}</div>
<div class="wrap ft-bot"><span>© {datetime.date.today().year} {LEGAL}. All rights reserved.</span><span>Marketing · Studio · Technologies</span></div>
<div class="wrap ft-legal"><p>{BRANDS}</p><p>Registered office: {ADDRESS}</p></div>
</footer>
{IVG}
</body></html>
'''

def write(path, html_, title, desc, sitemap=True):
    rel = 'index.html' if path == '/' else path.strip('/') + '.html'
    if sitemap: PAGES.append((path, title, desc))
    if rel in HELD: return
    fp = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w').write(html_)

def phero(items, h1, answer):
    cr = ' <span>/</span> '.join(f'<a href="{u}">{E(n)}</a>' if i < len(items) - 1 else f'<span aria-current="page">{E(n)}</span>' for i, (n, u) in enumerate(items))
    return f'''<section class="phero"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb">{cr}</nav>
<h1 class="h1" data-words>{E(h1)}</h1><p class="answer" data-r>{E(answer)}</p></div></section>'''

def faq_html(faq):
    return ''.join(f'<details class="qa" data-r><summary><span>{E(q)}</span>{ic("plus")}</summary><div><p>{E(a)}</p></div></details>' for q, a in faq)

def band():
    return f'''<section class="band"><div class="wrap"><h2 class="h2" data-words>Tell us where you want to go</h2>
<p data-r>We reply within a working day with the right people on the thread.</p>
<div class="band-cta" data-r><a class="btn wh" href="/connect">Talk to us {ic("plus")}</a><a class="btn ghost-l" href="https://wa.me/{WA}">WhatsApp {PHONE}</a></div></div></section>'''

def orbit():
    nodes = ''.join(f'<g class="on" data-co="{c["key"]}"><line class="ol" x1="300" y1="300" x2="300" y2="300"/><circle class="od" r="11" cx="300" cy="300"/><text class="ot" x="300" y="300">{E(c["name"].replace("IVIA ", ""))}</text></g>' for c in CO)
    rings = ''.join(f'<ellipse class="orb" pathLength="1" style="--i:{i}" cx="300" cy="300" rx="250" ry="88" transform="rotate({a} 300 300)"/>' for i, a in enumerate((-24, 36, 96)))
    return f'''<svg class="orbit" viewBox="-110 0 820 600" aria-hidden="true">{rings}{nodes}
<circle class="core" cx="300" cy="300" r="58"/><text class="core-t" x="300" y="306">IVIA</text></svg>'''

def home():
    path = '/'
    title = 'IVIA Solutions | Marketing, Studio & Technologies'
    desc = 'IVIA Solutions is three brands: IVIA Marketing for ads, SEO and GEO, IVIA Studio for websites and stores, IVIA Technologies for AI agents, apps and AR.'
    doors = ''
    for i, c in enumerate(CO):
        sv = ''.join(f'<li>{E(s)}</li>' for s in c['svcs'])
        doors += f'''<a class="door" href="{c["url"]}" data-co="{c["key"]}" data-r style="--d:{i * 0.1}s">
<span class="d-n">0{i + 1}</span><span class="d-v">{E(c["verb"])}</span>
<span class="d-body"><b class="d-name">{E(c["name"])}</b><span class="d-line">{E(c["line"])}</span><ul class="d-svcs">{sv}</ul>
<span class="d-go">Visit {E(c["url"].replace("https://", ""))} {ic("plus")}</span></span></a>'''
    needs = ''.join(f'<li data-r><a href="{C[k]["url"]}" data-co="{k}"><span class="nd">{E(n)}</span><span class="nt"><i></i>{E(C[k]["name"])}</span>{ic("arrow")}</a></li>' for n, k in NEEDS)
    tog = ''.join(f'<li data-r style="--d:{i * 0.12}s"><span class="tn">0{i + 1}</span><h3>{E(t)}</h3><p>{E(d)}</p></li>' for i, (t, d) in enumerate(TOGETHER))
    graph = [org_node(), {'@type': 'WebSite', '@id': SITE + '/#site', 'url': SITE + '/', 'name': NAME, 'publisher': {'@id': ORG}, 'inLanguage': 'en-IN'},
             page_node(path, title, desc), faq_node(FAQ),
             {'@type': 'VideoObject', '@id': SITE + '/#film', 'name': 'What IVIA does, in two and a half minutes',
              'description': 'What IVIA does: a made-up samosa shop gets its website, ads, SEO, chat and tracking from one team.',
              'thumbnailUrl': SITE + '/assets/film/cover.jpg', 'contentUrl': SITE + '/assets/film/ivia-film-1080.mp4',
              'uploadDate': '2026-12-25T21:00:00+05:30', 'duration': 'PT2M30S', 'publisher': {'@id': ORG}, 'inLanguage': 'en-IN'}]
    h = head(path, title, desc, graph, cls='home') + header() + f'''<main id="main">
<section class="hero">{orbit()}
<div class="wrap hero-in">
<h1 class="h-xl" data-words>Marketing, websites and AI from one team</h1>
<p class="hero-sub">IVIA Solutions is one team with three brands: IVIA Marketing runs ads, SEO and GEO, IVIA Studio builds websites and stores, IVIA Technologies builds AI agents, commerce systems, custom apps, AR and VR.</p>
</div>
<div class="wrap hero-bar"><a class="cue" href="#film">[ Scroll to explore ]</a><a class="btn dk" href="/connect">Talk to us {ic("plus")}</a>
<nav class="hero-soc" aria-label="Quick contact"><a href="mailto:{EMAIL}">Email</a><a href="https://wa.me/{WA}">WhatsApp</a></nav></div></section>
<section class="sec" id="film"><div class="wrap">
<div class="sec-head"><p class="kicker">What we do</p><h2 class="h2" data-words>You bring the idea. We'll do the rest.</h2><p class="muted" data-r>See it in two and a half minutes. Best with sound.</p></div>
<div class="film" data-r><video controls playsinline preload="none" poster="/assets/film/cover.jpg" width="1920" height="1080" aria-label="What we do, a video of 2 minutes 30 seconds. Music and on-screen text, no speech."><source src="/assets/film/ivia-film-720.mp4" type="video/mp4" media="(max-width:900px)"><source src="/assets/film/ivia-film-1080.mp4" type="video/mp4"></video>
<button class="btn wh film-b" type="button" aria-label="Watch what we do, 2 minutes 30 seconds" hidden>{ic("play")}<span>Watch what we do</span><small>2:30</small></button></div></div></section>
<section class="sec" id="companies"><div class="wrap">
<div class="sec-head"><p class="kicker">The group</p><h2 class="h2" data-words>Three brands, one standard</h2><p class="muted" data-r>Pick the door that matches what you need.</p></div>
<div class="doors">{doors}</div>
<a class="mco" style="margin-top:48px" href="/ivia-suite" data-r><span><b>IVIA Suite</b><small>One web app to make content, run ads, manage your store and learn what drives sales. Made by IVIA for the brands we work with.</small></span>{ic("arrow")}</a></div></section>
<section class="sec alt"><div class="wrap two">
<div class="sticky"><p class="kicker">Find your team</p><h2 class="h2" data-words>Which brand do I need?</h2><p class="muted" data-r>Match your goal to the brand that does it every day.</p></div>
<ol class="needs">{needs}</ol></div></section>
<section class="sec"><div class="wrap">
<div class="sec-head"><p class="kicker">How we work together</p><h2 class="h2" data-words>One plan across all three</h2></div>
<div class="tog"><span class="tog-line" aria-hidden="true"><i></i></span><ol>{tog}</ol></div></div></section>
<section class="sec alt"><div class="wrap two"><div><p class="kicker">FAQ</p><h2 class="h2" data-words>Questions people ask us</h2></div>
<div class="qas">{faq_html(FAQ)}</div></div></section>
{band()}
</main>
''' + footer()
    write(path, h, title, desc)

def about_page():
    path = '/about'
    title = 'About IVIA Solutions | Marketing, Studio & Tech'
    desc = 'IVIA Solutions is an India-based team with three specialist brands for marketing, websites and stores, and AI agents, commerce and apps.'
    items = [('Home', '/'), ('About', path)]
    cos = ''.join(f'''<article class="co" data-co="{c["key"]}" data-r><p class="co-v"><i></i>{E(c["verb"])}</p><h2 class="h3">{E(c["name"])}</h2><p class="co-l">{E(c["line"])}.</p><p>{E(c["about"])}</p><a class="link" href="{c["url"]}">{E(c["url"].replace("https://", ""))} {ic("arrow")}</a></article>''' for c in CO)
    prin = [('Plain words and real numbers', 'We explain the work without jargon and never invent results. Sample work is labelled as sample work.'),
            ('You own what we build', 'Ad accounts, code, designs, data and hosting accounts stay in your name.')]
    pr = ''.join(f'<li data-r><h3>{E(t)}</h3><p>{E(d)}</p></li>' for t, d in prin)
    graph = [org_node(), page_node(path, title, desc, 'AboutPage'), crumbs_node(items)]
    h = head(path, title, desc, graph) + header() + f'''<main id="main">
{phero(items, 'About IVIA', SUMMARY.split('. ')[0] + '. ' + BRANDS)}
<section class="sec"><div class="wrap"><div class="cos">{cos}</div></div></section>
<section class="sec alt"><div class="wrap two"><div><p class="kicker">How we work</p><h2 class="h2" data-words>What every IVIA brand holds to</h2></div><ul class="prin">{pr}</ul></div></section>
{band()}
</main>
''' + footer()
    write(path, h, title, desc)

def contact_page():
    path = '/connect'
    title = 'Contact IVIA Solutions | Marketing, Studio & Tech'
    desc = 'Contact the IVIA group by form, email or WhatsApp. Tell us what you need and we route you to IVIA Marketing, IVIA Studio or IVIA Technologies.'
    items = [('Home', '/'), ('Contact', path)]
    opts = ''.join(f'<option>{E(c["name"])}: {E(c["line"].lower())}</option>' for c in CO)
    graph = [org_node(), page_node(path, title, desc, 'ContactPage'), crumbs_node(items)]
    h = head(path, title, desc, graph) + header() + f'''<main id="main">
{phero(items, 'Talk to the IVIA group', 'Send one message and we route it to the right team. Email, WhatsApp or the form below all reach the same team.')}
<section class="sec"><div class="wrap two contact">
<div class="ways" data-r>
<a href="mailto:{EMAIL}">{ic('mail')}<span><small>New work</small><b>{EMAIL}</b></span></a>
<a href="https://wa.me/{WA}?text=Hi%20IVIA%2C%20I%20would%20like%20to%20talk%20about%20a%20project.">{ic('wa')}<span><small>WhatsApp</small><b>{PHONE}</b></span></a>
<a href="mailto:{SUPPORT}">{ic('wrench')}<span><small>Existing clients and privacy requests</small><b>{SUPPORT}</b></span></a>
<p class="muted"><b>{LEGAL}</b><br>Registered office: {ADDRESS}<br>{BRANDS}</p></div>
<form class="form" id="lead" data-r novalidate>
<div class="f2"><label>Your name<input name="name" autocomplete="name" required></label><label>Email<input name="email" type="email" autocomplete="email" required></label></div>
<div class="f2"><label>Company or brand<input name="brand" autocomplete="organization"></label><label>Phone or WhatsApp (optional)<input name="phone" type="tel" autocomplete="tel"></label></div>
<label>What do you need?<select name="service"><option value="">Choose (optional)</option>{opts}<option>Not sure yet</option></select></label>
<label>Tell us a little more<textarea name="message" rows="5" required placeholder="Your goal, your website or store, and your timing"></textarea></label>
<div class="f-row"><button class="btn dk" type="submit">Send message {ic('plus')}</button><p class="f-msg" role="status" aria-live="polite"></p></div>
<p class="fine">We use your details only to reply. See our <a href="/privacy-notice">privacy notice</a>.</p>
</form></div></section>
</main>
''' + footer()
    write(path, h, title, desc)

def privacy_page():
    path = '/privacy-notice'
    title = 'Privacy Notice | IVIA Solutions'
    desc = 'How IVIA Solutions collects, uses and protects personal data from www.iviasolutions.in, the chat assistant and the contact form.'
    items = [('Home', '/'), ('Privacy', path)]
    secs = [
        ('Who we are', f'{NAME} (www.iviasolutions.in) is the main site for IVIA Marketing, IVIA Studio and IVIA Technologies. {BRANDS} Registered office: {ADDRESS}. Each brand website has its own privacy notice. For any privacy question or request, email {SUPPORT}.'),
        ('What we collect', 'Details you send us through the contact form, the chat assistant, email or WhatsApp, such as your name, email, phone number, company and message. We also collect usage data through analytics tools: pages viewed, device, approximate location and how you arrived.'),
        ('Analytics and advertising tools', 'This site uses Google Analytics 4, Microsoft Clarity and the Meta Pixel to understand visits and measure enquiries. These tools set cookies or similar identifiers. You can block them in your browser settings or with a content blocker.'),
        ('The chat assistant', 'The assistant first answers from a knowledge base in your browser. Questions it cannot answer may be sent, with the page you are on, to an AI model through our server so it can reply. Do not share sensitive personal data in the chat. If you ask us to contact you, your details and the conversation are sent to our team.'),
        ('How we use your data', 'To reply to you, pass your enquiry to the right IVIA team, prepare proposals, improve this website and keep it secure. We do not sell personal data.'),
        ('How long we keep it', 'Enquiries are kept for as long as needed to respond and for a reasonable period after, unless you become a client, in which case contract and legal retention rules apply.'),
        ('Your rights', f'Depending on where you live, including under India\'s Digital Personal Data Protection Act and the EU GDPR, you can ask to access, correct or delete your personal data, or withdraw consent. Email {SUPPORT} and we will respond.'),
        ('Changes', 'We will update this page when our practices change. The date below shows the last update.'),
    ]
    body = ''.join(f'<h2>{E(h_)}</h2><p>{E(t)}</p>' for h_, t in secs) + '<p class="muted">Last updated 26 December 2026.</p>'  # change only when the text does
    graph = [org_node(), page_node(path, title, desc), crumbs_node(items)]
    h = head(path, title, desc, graph) + header() + f'''<main id="main">
{phero(items, 'Privacy notice', 'What we collect on this website, why, and how to ask us to change or delete it.')}
<section class="sec"><div class="wrap"><article class="prose" data-r>{body}</article></div></section>
</main>
''' + footer()
    write(path, h, title, desc)

def policy_page(path, name, title, desc, answer, secs, date):
    items = [('Home', '/'), (name, path)]
    A = lambda t: re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a style="text-decoration:underline" href="\2">\1</a>', E(t))
    P = lambda t: f'<p style="margin-top:10px">{A(t)}</p>' if isinstance(t, str) else '<ul style="list-style:disc;padding-left:22px;margin-top:10px;display:grid;gap:8px;color:var(--mu)">' + ''.join(f'<li>{A(i)}</li>' for i in t) + '</ul>'  # a list inside ts is a bullet list
    body = ''.join(f'<h2>{E(h_)}</h2>' + ''.join(map(P, ts)) for h_, ts in secs) + f'<p class="muted" style="margin-top:36px">Last updated {date}.</p>'
    h = head(path, title, desc, [org_node(), page_node(path, title, desc), crumbs_node(items)]) + header() + f'''<main id="main">
{phero(items, name, answer)}
<section class="sec"><div class="wrap"><article class="prose">{body}</article></div></section>
</main>
''' + footer()
    write(path, h, title, desc)

CONTACT_LINES = [f'{LEGAL}, {ADDRESS}.', f'Email [{SUPPORT}](mailto:{SUPPORT}) or [{EMAIL}](mailto:{EMAIL}). WhatsApp or phone {PHONE}.']

SUITE_PARTS = ['IVIA Commerce: online shop, products, orders, checkout, customers and marketplaces.',
    'SEO King at seoking.iviasolutions.in.',
    'IVIA Mix: marketing mix models, budgets, forecasts and tests.',
    'Social: content, posts, pictures and videos.',
    'The tools and rules for Meta, Google and Amazon ads, and the connections, dashboards, analytics and approvals.',
    'The shop search, recommendations, and chat and voice assistants that run on IVIA Suite.',
    'Its apps, browser extensions and plugins, and the code it places on a website or shop.',
    'Our APIs, keys, connectors and AI tools, including MCP tools used from other AI apps.',
    'Its models, prompts, rules, scoring, report designs, templates, guides, demos and documents, and every update or new version.']
# one sentence in both pages: without it the ban could fail where a contract may not remove these rights
RIGHTS = ('Nothing in these rules takes away a right that the law gives you and that a contract cannot remove. Depending on the law that applies to you, that may include a needed back-up copy, '
    'observing, studying or testing how a program works while you use it in the allowed way, getting information that is essential to make your own separate program work with ours and that is not otherwise easy to get, '
    'and fair dealing, such as a review, with a work that is not a computer program. These rules also do not stop you from telling us about a security problem in good faith, from reporting to an authority something you believe is unlawful, or from giving your honest opinion.')

def use_policy_page():
    policy_page('/use-policy', 'Use Policy: no copying, no reverse engineering', 'Use Policy: no copying or reverse engineering | IVIA',
        'The rules for using IVIA Suite and other IVIA products: no copying, no cloning, no reverse engineering, no scraping, and what happens on a breach.',
        'You may use our products to run your business. You may not copy them, clone them, take them apart or use them to build something similar.', [
        ('1. What this policy is', [f'This policy is part of our [Terms and Conditions](/terms). "IVIA", "we" and "us" mean {LEGAL}. "You" means the person or business that uses our product.',
            'By signing in to, connecting to, installing, calling or using our product, you agree to this policy. If you do not agree, do not use it. If you agree for a business, you confirm that you may do that, and then both you and the business must follow it.',
            'It applies if you pay for our product, if you use a part that is free, and if you use the access of a client, an employer, a friend or anybody else. It applies wherever you are. If you work on our product for us, it applies next to your contract with us, and you may do only what that work needs.',
            'Did you never sign in, but were you shown a part that is not public, in a demo, a call, a document or by somebody else? Then you must keep it confidential, and you must not copy it, clone it or pass it on. Copyright and the duty of confidence can protect it even where you have no contract with us.',
            'Are you only a shopper in a shop that runs on our product, or a reader of our public websites? Then shop, chat, read, print, take screenshots and share links as you always do. You may also quote a short part if you name us as the source. Just do not copy our code or design, or rebuild them as your own.']),
        ('2. What is protected', ['"Our product" means IVIA Suite at suite.iviasolutions.in and every part of it, whatever name it has now or later:',
            SUITE_PARTS,
            'It also means our websites: www.iviasolutions.in, marketing.iviasolutions.in, studio.iviasolutions.in and tech.iviasolutions.in, and any other app, tool or software of ours, also one that we bring out later.',
            'It does not mean your own data, or work we made for you under a quote, once you have paid for it in full. See part 16.',
            'Every layer of it is protected by these rules:',
            ['Code: source code, built code, scripts, style sheets, settings, tests and code comments.',
             'What you see: screens, layouts, design, colours, icons, pictures, animations, and the look and feel as a whole.',
             'How it runs: flows, steps, menus, forms, automations, and the way the parts are ordered and joined.',
             'Words: labels, messages, help texts, emails, reports, guides and sales material.',
             'How it is built: structure, database design, field names, file formats, API design and system plans.',
             'How it decides: prompts, instructions to AI, rules, limits, formulas, scores, weights, models, training data and test sets.',
             'Our own data: lists, benchmarks, categories and collections that we put together.'],
            'The law does not protect every one of these in the same way. Where copyright does not cover something, these rules still bind you as a contract, and as a duty to keep confidential things confidential.']),
        ('3. What you may do', ['While your plan or contract runs, or while you use a part that is free, you may:',
            ['Use the parts we open for you, for your own business, in the normal way.',
             'Let your own staff, and agencies or freelancers who work on your business, use it with their own sign-in, within your plan.',
             'Download and use your own data, reports and results, also in other tools and AI apps of your choice.',
             'Connect other tools and AI apps through the API, keys and connectors we give you for that, within their limits.',
             'Take screenshots and short recordings to train your own staff, to ask us for support, or to show your own results.',
             'Put the search, chat and other plugins we give you on your own website or shop, under your own name and in your own design.',
             'Test and repair your own website or shop where our code runs on it, also with normal developer tools, so that it works well.',
             'Use screen readers and other accessibility tools. These are always fine.'],
            'This right is limited. It is not exclusive, you cannot pass it on, and we can end it as these rules and your contract say. Everything we do not clearly allow in writing is kept for us. Access or copying outside what we allow is access or copying without our permission.']),
        ('4. No copying', ['Without our written yes, you must not:',
            ['Copy, save, reproduce, mirror, photograph, record or print our product or any substantial part of it, except as parts 1 and 3 allow.',
             'Copy our screens, design, look and feel, flows, wording, structure, database, prompts, rules, scores, models or documents into another product, website, app, template, theme, course or document.',
             'Translate, change, adapt or make a new version of any part, or move it to another programming language, platform or design tool.',
             'Keep old copies, saved pages, exports of our code or design files after your access ends.',
             'Publish, share, sell, upload or hand over any part, also not in a code store, a design community, a portfolio, a forum or a chat.',
             'Take, buy, keep or use a copy, code, a screenshot or a secret of our product if you know, or should know, that somebody got it or passed it on without our permission.'],
            'Small changes do not make a copy allowed. New colours, new words, a new name, another order or another programming language do not turn a copy of our work into your own work. It also makes no difference if the copy was made by hand, from a picture, from a description or from memory.']),
        ('5. No clone and no product built from ours', ['Without our written yes, you must not use our product, any copy of it, or anything confidential you learned from it to:',
            ['Make a clone, a copycat or a replacement of our product or of any part of it.',
             'Plan, design, write, train, test, improve, price or sell a competing or similar product or service.',
             'Write a specification, feature list, screen list, data model, prompt or job order so that somebody else, or an AI tool, can rebuild it.',
             'Move our way of working into your own software, or into software for a client, as a stand-in for our product.'],
            'This is a rule about the use of our product and our confidential information. It does not forbid you to run a business. You are free to offer any product you like, also one that competes with ours, if you make it with your own work and without our product, copies of it or our confidential information. General ideas and skills that everybody in the trade knows stay free for all.',
            'You may also write down what your own business needs and ask any provider for it. And you may leave us and take your own data and content to somebody else.']),
        ('6. No reverse engineering', ['Without our written yes, you must not, and must not try to:',
            ['Reverse engineer, decompile, disassemble, unpack, unminify, deobfuscate, decrypt or take apart any part of our product.',
             'Read out, save or study our scripts, app files, extension files or server answers to find out how the product is made.',
             'Watch, record, decode, change or replay the traffic between our product and our servers to find out how it works, or to find or use parts of our API that we have not opened for you.',
             'Find, pull out, rebuild or guess our source code, hidden settings, prompts, AI instructions, rules, scoring, formulas, models or model weights.',
             'Ask, trick, pay or push our chat, AI tools, staff, freelancers or suppliers to show their instructions, prompts, keys, data or inner workings.',
             'Send many or specially made questions or inputs in order to copy how a model, score, ranking or search result is made.',
             'Use debuggers, hooks, emulators, proxies, changed browsers or similar tools on our product for any of these goals.'],
            'Ordinary security tools that protect your own computers and network are fine, as long as you do not use them to study or copy our product.']),
        ('7. No copying with AI or other tools', ['A thing you may not do yourself, you may not do with a tool. Without our written yes, you must not:',
            ['Use an AI tool, AI agent, coding assistant, bot, script, recorder or website copier to do anything this policy forbids.',
             'Give an AI tool screenshots, recordings, exports, pages, code, texts or descriptions of our product so that it recreates our screens, design, flows, prompts or code.',
             'Use any part of our product, its texts, its design, its answers or its scores to train, tune, distil, test or feed an AI model or a data set.',
             'Let an AI agent move through our product to map, list, record or copy it.'],
            'You may still use your own data for anything, also to train your own AI. You may use your own results in the AI apps of your choice too, only not to copy or rebuild our product or its models. And you may use our product from other AI apps through the connectors we give you. It makes no difference whether a person or a machine did the copying. You answer for the tools you use.']),
        ('8. No scraping and no bulk download', ['Without our written yes, you must not:',
            ['Scrape, crawl, mirror, index or harvest our product by hand or by machine.',
             'Bulk download pages, files, lists, suggestions, scores, templates, help texts or other data that is not your own.',
             'Build a data set or database from parts of our product that are not your own data or results.',
             'Load our systems more than normal use does, or hide who you are while you do so.'],
            'Taking out your own data and results with our export, API and connectors is always fine, within their limits.',
            'Search engines and AI search services may read the public pages of our websites and of our clients\' shops, as the robots.txt file there allows, to show them in results and link to them. That does not allow anybody to rebuild our product or to copy our pages.']),
        ('9. Tests, benchmarks and reviews', ['Do not test, measure or compare our product in order to copy it or to build a similar one. Do not publish or pass on benchmarks, speed tests, accuracy tests or security tests of parts that are not public, unless we agreed in writing first.',
            'You may always give your honest opinion about our product and your own experience with it. Just do not reveal confidential information.']),
        ('10. No way round limits, keys or sign-in', ['You must not:',
            ['Get round, switch off, break or weaken sign-in, keys, limits, payment, plan rules, permissions, copy protection, tracking of use or any other protection.',
             'Use a key, token, account or demo that is not yours, or use yours for something it was not made for.',
             'Open several accounts to get past a limit or a block, or come back under another name after we stopped your access.',
             'Look at, or try to reach, the data of other clients or the inner parts of our systems.',
             'Put harmful code into our product, or disturb it for others.']]),
        ('11. No sharing, reselling or white label', ['Each person uses their own sign-in. Do not share, sell, lend or publish an account, a password or a key.',
            'Without a written yes that we have signed, you must not resell, rent, lease, lend, sublicense or host our product for others, offer it as your own service, put your own or another name on it (white label), or frame it or build it into another product. Your own shop or website with our plugins on it, under your own name, is not white label and is fine.']),
        ('12. Competitors, and work for somebody else\'s product', ['Do not ask for, open, use or borrow an account, a demo, a key, a document or a call with us in order to study our product for a competing product, for yourself or for anybody else.',
            'If you make or sell software that competes with our product, or work for somebody who does, tell us and get our written yes before you use any part that is not open to the public. If this becomes true only later, tell us at once and ask us then. An agency or freelancer who only uses our product to run a client\'s shop or marketing does not need this.',
            'Be honest about who you are and why you want access. We may refuse or stop access that was given because of a false or hidden reason.']),
        ('13. Names, logos and marks', ['Do not remove, hide or change our names, logos, copyright notices, watermarks, labels or other marks in our product, in exports or in code.',
            'Do not use or register the names IVIA, IVIA Suite, IVIA Commerce, SEO King, IVIA Mix, IVIA Solutions, IVIA Marketing, IVIA Studio or IVIA Technologies, our logos, or anything that looks or sounds confusingly like them, for your own product, company, domain, app, shop or ad. This applies to registered and unregistered names, as far as the law protects them. You may name us truthfully, for example to say that you use our product.']),
        ('14. Your staff, freelancers and agencies', ['Give access only to people who need it for your business. Tell them about these rules before they start, and make sure they follow them. Take their access away when they stop working for you.',
            'You must not ask, pay, help or allow anybody to do what this policy forbids, and you must not get round it through another person or company, such as a company that you own or control or that owns or controls you. If somebody who got access through you breaks a rule, we may treat it as if you had broken it, and we may also act against that person directly.']),
        ('15. Keep what you see confidential', ['What you see or learn inside our product, and that is not public, is our confidential information. It includes screens behind sign-in, settings, documents, API details, keys, prompts, rules, scores, security details, prices made for you, plans, and features that are not out yet.',
            'You must use it only to use our product, show it only to people who need it for that and who must also keep it confidential, protect it at least as well as your own secrets and with reasonable care, and tell us quickly if it got out.',
            'Your own data, reports and results are not our secret, and you may show them to anybody. This duty also does not cover information that is public without your fault, that you already knew, that you got lawfully from somebody who was free to share it, or that you worked out on your own without our product. If a law or a court makes you share something, you may share what is needed. Where you are allowed to, tell us first.',
            'We keep your business information confidential too, as our [Terms](/terms) say.']),
        ('16. Who owns what', ['Yours: your own data, your shop content, your products, texts, pictures and customer lists, your ad accounts, and the reports and results our product makes for your business. You may use them as you like, also after you leave us, only not to copy or rebuild our product (parts 4 to 8). We do not become their owner.',
            'Also yours: work we made for you under a quote, such as a website, design or custom app, once you have paid in full, as the Ownership part of our [Terms](/terms) says. You may change it, copy it, and have others work on it. This policy does not take any of that back. Tools, templates and know-how we already had stay ours, and you may use them as part of that work.',
            'Ours: our product and every part of it, including the code, design, prompts, rules, scoring, models, templates and methods that make your reports and results, and all changes and new versions. We own them or have the right to use them. Using our product gives you no ownership in it. Do not register or claim our product, or a copy of it, as your own work, design or invention.']),
        ('17. Ideas and feedback', ['We like to hear your ideas. If you send us an idea, a wish or an error report about our product, we may use it freely, without paying and without asking again, and what we build from it is ours. Do not send us anything that is secret or belongs to somebody else. Your own data and business information are not feedback.']),
        ('18. Open source and parts from others', ['Some parts of our product come from open source projects or other companies. They stay under their own licences. If such a licence gives you a right, or says something different from this policy, the licence wins for that part. It does not open up the rest of our product.']),
        ('19. Rights the law gives you', [RIGHTS,
            'If European Union law applies to your use of our software, articles 5(2), 5(3) and 6 of Directive 2009/24/EC (the Software Directive) come before anything in this policy. What you learn by decompiling under article 6 may be used only to make your own program work with ours, not to make a program that is substantially similar in its expression.',
            f'Need information to make your own program work with ours? Write to [{SUPPORT}](mailto:{SUPPORT}) first. We may be able to simply give it to you.',
            f'Found a security problem? Write to [{SUPPORT}](mailto:{SUPPORT}) with what you saw. Use only your own account and your own data, stop as soon as you see data of somebody else, do not harm or slow down anything, and give us fair time to repair it before you tell others. A report made this way and in good faith is not a breach of this policy.']),
        ('20. What we may do if you break these rules', ['We may do one or more of the following, as far as the law allows and in a way that fits how serious the breach is:',
            ['Stop or limit access at once, for you and for anybody who got access through you. We may do this without warning if waiting could cause harm.',
             'End the contract and take back all rights to use our product.',
             'Keep fees already paid for the time that is left, but only up to what fairly covers our work and our loss. We refund the rest. Our [Refund and Cancellation Policy](/refund-policy) says the same.',
             'Ask you to stop, to take down what was published, and to delete or return every copy and everything that was built from it.',
             'Ask for a written confirmation, signed by a person who can speak for your business, that this is done, what was copied, where it was kept and who received it.',
             'If you had access and we have good reason to think that our product or our confidential information was used to make what you offer, ask you to show us how it was made. You must then answer honestly and show enough to check it. We keep what you show us confidential.',
             'Ask a court for an order that stops the breach, also an urgent order. You accept that money alone may not repair the harm when a product or a secret is copied.',
             'Claim damages or, where the law gives that choice, the profits made from the copy, and ask for infringing copies to be handed over.',
             'Claim our reasonable costs of finding, stopping and proving the breach, including lawyers and court costs.',
             'Report the copy to hosting companies, domain companies, app stores, marketplaces, code stores, search engines and social networks, and ask them to remove it.',
             'Report what happened to the police or another authority, where it may be an offence.'],
            'If it was a small and honest mistake and you repair it at once, we will normally ask for nothing more.',
            'We do not set a fixed fine here. We claim what the breach really cost us and what the law allows. Using one step does not stop us from using another, and waiting does not mean that we give up a right.',
            f'Your own data stays yours also in this case, and you may ask us for a copy of it. If you think we made a mistake, write to [{SUPPORT}](mailto:{SUPPORT}) and we will look at it again.']),
        ('21. The law behind these rules', ['These rules are a contract between you and us. On top of the contract, the law itself protects our work. In India these are mainly:',
            ['Copyright Act, 1957: computer programs, texts, pictures and artwork on screen can be protected works. Section 14 keeps copying, adapting, selling and renting out a program for its owner. Section 51 says when copyright is infringed, and sections 55 and 58 say what the owner can claim. Knowingly using an infringing copy of a computer program on a computer may be an offence under section 63B. Getting round technical protection in order to infringe (section 65A) and knowingly removing rights information without authority (section 65B) may also be offences.',
             'Information Technology Act, 2000: under section 43, a person who, without permission, gets into a computer system, copies or takes out data from it, or helps others to do so, may have to pay compensation. The same section covers stealing, hiding, destroying or changing source code with the aim of causing damage. Doing such an act dishonestly or fraudulently may be an offence under section 66.',
             'Indian Contract Act, 1872, and the duty of confidence that Indian courts recognise: what you agreed to and what you learned in confidence can be protected by a court.',
             'Specific Relief Act, 1963: a court may order a person to keep a promise not to do something (sections 38 and 42).',
             'Trade Marks Act, 1999: registered marks are protected against infringement (section 29). For names that are not registered, the right to act against passing off stays open (section 27).'],
            'Sections 52(1)(aa) to (ad) of the Copyright Act list things that do not infringe the copyright in a computer program. Part 19 of this policy respects the rights that a contract cannot remove. This list is a short summary, not legal advice. Outside India, the law of your country may protect our work too.']),
        ('22. How long these rules last', ['These rules start when you first use our product or are first shown a part of it that is not public. They go on after your plan, contract or access ends, whoever ended it and for whatever reason. The duty to keep a thing confidential lasts as long as it is confidential. The rules on copying, cloning and reverse engineering last as long as the law protects our work or the information stays confidential, and in any case as long as you still have access or hold a copy.',
            'When your access ends, stop using our product, take out our code, keys and extensions, and delete the copies you still have. You keep your own data, your results and the work we made for you.']),
        ('23. How to report a copy', [f'Have you seen a copy of our product, our screens or our code, or has somebody offered you one? Email [{SUPPORT}](mailto:{SUPPORT}) with the subject "Copy report". Send the link or name, when you saw it, and a screenshot if you have one. Please do not break into anything or buy the copy to get proof.']),
        ('24. How to ask for permission', [f'Want to do something that these rules do not allow, such as a test you want to publish, a partnership, reselling or white label? Email [{SUPPORT}](mailto:{SUPPORT}) before you start. Say who you are, what you want to do, with which part, for whom and for how long.',
            'Permission counts only when we give it in writing, and only for what it says. No answer means no. A yes in a call, a chat message from a bot, or an answer from an AI tool is not permission.']),
        ('25. How this policy fits with other documents', ['This policy applies together with our [Terms and Conditions](/terms). A signed contract with us can change it only where the contract names the rule it changes. If a court finds that one part cannot be enforced, that part applies as far as the law allows and the rest stays in force. Indian law applies, and disputes go to the courts named in our Terms. Either side may ask any court that has the power for an urgent order.',
            'Each rule, and each point in a list, stands on its own. If one falls away, the others stay. If you are a consumer under the law, you keep every right that consumer law gives you.']),
        ('26. Changes', ['We may update this policy. The date below shows the last update. If you already use our product and a change makes the rules stricter for you, it applies to you from the day we tell you about it, by email or inside the product. If you do not agree, stop using our product and tell us. You can then cancel as our [Refund and Cancellation Policy](/refund-policy) says.']),
        ('27. Contact', CONTACT_LINES)], TERMS_DATE)

def terms_page():
    policy_page('/terms', 'Terms and Conditions', 'Terms and Conditions | IVIA Solutions',
        f'The terms for IVIA websites, IVIA Suite and services from {LEGAL}: payment, ownership, cancellation and no copying.',
        f'These terms apply when you use an IVIA website, use IVIA Suite or any part of it, or buy a service from {LEGAL}.', [
        ('Who we are', [f'{BRANDS} In these terms, "IVIA", "we" and "us" mean {LEGAL}, a limited liability partnership registered in India. "You" means the person or business using our websites, products or services.',
            'These terms cover www.iviasolutions.in, marketing.iviasolutions.in, studio.iviasolutions.in and tech.iviasolutions.in, and the services sold through them. They also cover IVIA Suite at suite.iviasolutions.in and all its parts, listed under "IVIA Suite" below.',
            'If you sign a proposal or contract with us and it says something different, the signed document applies. If it says nothing about copying, cloning or reverse engineering, the rules on this page and in our [Use Policy](/use-policy) still apply in full. Only a signed document that names those rules can change them.']),
        ('Our services', ['We provide digital services: advertising management, creative, SEO, analytics and tracking, websites, online stores, chat and voice assistants, AI agents, and custom software and apps. The scope, price and timeline of your work are set out in the quote, proposal or invoice we send you.',
            'We do not promise specific results, such as a number of sales, a return on ad spend or a search ranking. These depend on things outside our control.']),
        ('IVIA Suite', ['IVIA Suite is our own software. In these terms it means suite.iviasolutions.in and every part of it, whatever name it has now or later:',
            SUITE_PARTS,
            'While your plan or contract runs, or while you use a part that is free, you may use the parts we open for you, for your own business only. This right is limited. It is not exclusive, you cannot pass it on or sell it, and it ends when your plan, contract or free use ends. You get the use of IVIA Suite. You do not buy it, and no ownership in it passes to you.',
            'Keep your sign-in details and keys safe, and tell us at once if somebody else may have them. You are responsible for what people do with the access you give them.']),
        ('Prices and payment', ['Prices are in Indian rupees unless your quote says otherwise. Taxes such as GST are added where they apply. Payment is due on the dates in your quote or invoice.',
            'Online payments are handled by third-party payment gateways. They process your card, UPI or bank details under their own terms. We do not store your full card details.',
            'Ad spend and third-party costs, such as domains, hosting, apps, licences and messaging charges, are separate from our fees unless your quote says they are included.']),
        ('Delivery', ['Our services are delivered online: by email, through shared accounts, or by publishing work to your website, store or ad accounts. We do not ship physical goods. Delivery dates are in your quote, and they depend on getting your content, access and approvals on time.']),
        ('What we need from you', ['Give us correct information, timely feedback, and the access we need. You confirm that you have the right to use the content, trademarks and customer data you give us, and that your products and claims follow the law and the rules of the platforms you advertise on.']),
        ('Ownership', ['Your ad accounts, data and hosting accounts stay in your name. Once you have paid in full, the final designs, code and content we made for you are yours. Tools, templates and know-how we already had, and third-party or open source parts, stay with their owners, and you may use them as part of your work.',
            'IVIA Suite and its parts are our own product, not work made for a client. They stay ours. Your own data, shop content and results in IVIA Suite stay yours.']),
        ('No copying, cloning or reverse engineering', [
            'This part is very important. It protects IVIA Suite with all its parts, such as IVIA Commerce, SEO King, IVIA Mix, Social, ad tools, shop search, chat, apps, browser extensions, APIs and AI tools. It also protects our own websites and documents, and any other software of ours, also later ones. Below, "our product" means all of these. Our [Use Policy](/use-policy) gives the same rules in more detail and is part of these terms. If the two differ, the Use Policy applies.',
            'It does not cover your own data, or work we made for you under a quote, once you have paid for it in full. That work is yours, as "Ownership" above says.',
            'Without our written yes, you must not do any of the things below, try to do them, or help, pay, ask or allow anybody else to do them:',
            ['Copy, save, rebuild, translate, change or publish our code, screens, design, look and feel, flows, wording, structure, database, prompts, rules, scores, models or documents, in whole or in any substantial part.',
             'Clone our product, or use our product, a copy of it or anything confidential you learned from it to plan, design, train, test, build or sell a competing or similar product.',
             'Reverse engineer, decompile, disassemble, unpack, decode or take apart any part of our product, read out its scripts, or watch its network traffic to find out how it works.',
             'Try to find, pull out or work out our source code, prompts, instructions, rules, scoring, models or model weights, also by asking our own chat or AI tools for them.',
             'Use an AI tool, agent, script or any other tool to do any of this, or to recreate our screens, design or code from screenshots, recordings, exports or descriptions.',
             'Scrape, crawl or bulk download our product, or use any of it to train, tune or test an AI model.',
             'Run benchmarks in order to copy us, or publish test results about parts that are not public.',
             'Get round limits, keys, sign-in, payment, permissions or any other protection.',
             'Share accounts, resell, rent or lend our product, or offer it under another name or brand (white label).',
             'Open, use or borrow access in order to help a competitor or to build somebody else\'s product.',
             'Remove or hide our names, logos, copyright notices or other marks.'],
            'You may still do all that parts 1 and 3 of our [Use Policy](/use-policy) allow. For example: use the parts open to you, take out your own data and results, use our API and connectors as meant, put our plugins on your own shop, have your developer test your own website, and take screenshots to train your own staff.',
            'You must make sure that your staff, freelancers, agencies and everybody else who gets access through you follow these rules. If they break a rule, we may treat it as if you had broken it. You must also not get round the rules through another person or company.',
            'What you see inside our product that is not public is confidential. That includes screens, settings, documents, prices made for you, plans, keys, prompts and the way things work. Use it only to use our product, do not pass it on, and protect it with reasonable care. Your own data and results are not our secret. Part 15 of the Use Policy says what else this does not cover.',
            'You are free to run any business you like, also one that competes with us, if you build it with your own work and without our product, copies of it or our confidential information. General ideas and skills that everybody in the trade knows stay free for all. You may also leave us and take your own data and content to another provider.',
            RIGHTS,
            'If you break these rules, we may do one or more of the following, as far as the law allows and in a way that fits how serious the breach is:',
            ['Stop or limit your access at once, and end the contract.',
             'Keep fees already paid for the time that is left, but only up to what fairly covers our work and our loss. We refund the rest. Our Refund and Cancellation Policy says the same.',
             'Ask you to stop, to delete or return every copy and everything built from it, and to confirm this to us in writing.',
             'Ask a court for an order that stops the breach, also an urgent one. You accept that money alone may not repair the harm when a product is copied.',
             'Claim damages or, where the law gives that choice, the profits made from the copy, and our reasonable legal and other costs.',
             'Report the copy to hosting companies, app stores, marketplaces, search engines and other platforms, and report an offence to the authorities.'],
            'These rules go on after your plan or contract ends, for as long as the law protects our work, the information stays confidential, or you still hold a copy. We may use one, several or all of these steps, and not using one at once does not mean that we give it up.',
            f'If you have seen a copy of our product, or want to ask for permission, email [{SUPPORT}](mailto:{SUPPORT}). Permission counts only when we give it in writing.']),
        ('Cancellation and refunds', ['Our [Refund and Cancellation Policy](/refund-policy) explains how to cancel and what is refunded.']),
        ('Third-party platforms', ['Services such as Meta, Google, Amazon, Shopify and WhatsApp have their own terms. We are not responsible for their outages, policy changes, or decisions about your accounts.']),
        ('Using our websites', ['Do not misuse our websites, try to break their security, or copy their code, design or content without our written permission. You may share a link, and you may quote a short part if you name us as the source. The information on them is general and may change.']),
        ('Confidentiality and privacy', ['We keep your business information confidential and use it only for your work. Our [privacy notice](/privacy-notice) explains how we handle personal data. You keep our confidential information safe in the same way, as set out under "No copying, cloning or reverse engineering".']),
        ('Liability', ['We carry out our work with reasonable care. As far as the law allows, our total liability for a service is limited to the fees you paid us for that service, and we are not liable for indirect losses such as lost profit. Nothing in these terms limits a right or liability that the law does not allow to be limited.']),
        ('Governing law', ['Indian law applies. Please contact us first so we can try to settle any problem. Disputes go to the courts that have jurisdiction over our registered office. Either side may ask any court that has the power for an urgent order without waiting for that first talk.',
            'If a court finds that one part of these terms cannot be enforced, that part applies as far as the law allows and the rest stays in force. Each rule, and each point in a list, stands on its own.',
            'If you are a consumer under the law, you keep every right that consumer law gives you, also the right to go to a consumer commission.']),
        ('Changes', ['We may update these terms. The date below shows the last update. The version in force when you buy a service applies to that purchase.',
            'The rules on using IVIA Suite, on copying and on confidential information, here and in the [Use Policy](/use-policy), work differently. If you already use our product, the new version applies to you from the day we tell you about it, by email or inside the product. If you do not agree, stop using our product and tell us. You can then cancel as our [Refund and Cancellation Policy](/refund-policy) says.']),
        ('Contact', CONTACT_LINES)], TERMS_DATE)

def refund_page():
    policy_page('/refund-policy', 'Refund and Cancellation Policy', 'Refund and Cancellation Policy | IVIA Solutions',
        'How to cancel a service from IVIA, what is refunded before and after work starts, what is not refundable, and when refunds are paid.',
        'Cancel before work starts and you get a full refund. After that, we refund the part of the work not yet done.', [
        ('Who this covers', [f'This policy applies to every service bought from {LEGAL}. {BRANDS}']),
        ('How to cancel', [f'Email [{SUPPORT}](mailto:{SUPPORT}) from the address you used to buy, with your name, invoice or payment reference and the service you want to cancel. The cancellation date is the day we receive your email.']),
        ('Projects', ['Before work starts: full refund.', 'After work starts: we refund the fees for work not yet done. We work this out from the stages in your quote and send you the calculation.']),
        ('Monthly retainers', ['Either side can cancel with 30 days\' notice by email. Fees are due for work during the notice period. Fees paid for any time after it ends are refunded.']),
        ('What is not refundable', ['Ad spend paid to platforms such as Meta, Google and Amazon, and third-party fees already paid for you, such as domains, hosting, apps, licences and messaging charges. Fees for completed work are not refundable either.']),
        ('If a plan ends because of copying', ['If we end your access because you broke the rules against copying in our [Terms](/terms) and [Use Policy](/use-policy), we may keep only what fairly covers our work and the loss it caused us. We refund the rest. We send you the calculation.']),
        ('Duplicate or failed payments', ['If you were charged twice, or charged for a payment that failed, send us the payment reference. Once we confirm it, we refund the extra amount in full.']),
        ('When refunds are paid', ['Approved refunds are paid in 5 to 7 working days to the payment method you used. Your bank may take longer to show the money.']),
        ('Your legal rights', ['This policy does not reduce any right you have under Indian consumer law.']),
        ('Contact', CONTACT_LINES)], REFUND_DATE)

def suite_page():
    # Google's app review reads this page: it says what the app does with Google data and links the privacy policy.
    # The tools are in suite_tools.py. The Google and "How to stop" words must say the same as suite-privacy.html.
    path = '/ivia-suite'
    title = 'IVIA Suite: ads, analytics and store in one app'
    desc = 'Everything IVIA Suite does: connect your channels, make content, run ads, manage your store, measure and plan. And how it uses your Google data.'
    items = [('Home', '/'), ('IVIA Suite', path)]
    def tools(sid, name, intro, rows, alt):
        li = ''.join(f'<li><h3>{E(t)}</h3><p>{E(d)}</p></li>' for _, t, d in rows)
        return f'''<section class="sec st{" alt" if alt else ""}" id="{sid}"><div class="wrap two"><div class="sticky"><h2 class="h2">{E(name)}</h2><p class="muted">{E(intro)}</p></div><details class="st-d" open><summary><span>See the tools</span>{ic("plus")}</summary><ul class="st-l">{li}</ul></details></div></section>'''
    groups = [*suite_tools.STEPS, suite_tools.AI]
    secs = [
        ('who', 'Who it is for', ['Brands that work with IVIA. You sign in with your own IVIA account and see only the brands you have access to.',
            'IVIA staff run the tools and make the changes. You see the results, and approve or reject what we send you.',
            'Budget plans need a yes from your approver or an IVIA admin. Posts need a yes too, unless automatic approval is switched on.',
            'Some tools need a connection first, and IVIA sets those up with you. Posting straight to Instagram, Facebook, YouTube and Google Business Profile is still being set up.']),
        ('google', 'How it uses your Google account', [
            'Connecting Google is your choice. You, or someone you have authorised, press Sign in with Google inside IVIA Suite, and Google shows each permission, under the app name IVIA, before anything is shared. We also read the email address of the Google account that signs in. You can share Google Ads or Google Analytics by giving IVIA\'s own Google account access instead.',
            'Google Ads: reads campaigns, cost and results, and changes campaigns, budgets, bids, keywords, ads, audiences and conversion tracking.',
            'Google Analytics: reads visit, revenue and key event reports, and manages key events, audiences, data streams, property settings, and links to Google Ads and BigQuery.',
            'Search Console: reads searches, positions and page index status, and submits or removes sitemaps.',
            'Tag Manager: reads your container, and edits and publishes tags.',
            'Merchant Center, only if you allow it separately: reads products and issues, and adds, changes or deletes products and data sources, adds promotions, and changes account settings, such as shipping and returns. It can also create an account for you if you ask.',
            'Sales and customer lists, only if you allow it separately: sends the sales and customer lists you choose to your own Google Ads account. Emails, phone numbers and names are turned into a code first. Country, postal code, the details of the sale, the Google click ID and the consent you state are sent as they are.',
            'Google Business Profile and YouTube, still being set up, and only if you connect them separately for social posting: reads your account details and Business Profile reviews, and publishes the posts and videos approved in IVIA Suite. Posts can be approved automatically if you switch that on. A review reply is sent only after a person approves it.',
            'Changes are made when a person asks for or approves them, or automatically inside limits set for your brand. IVIA staff working on your account can view this data to provide the service. When you or IVIA staff ask the assistant a question, or ask for a drafted reply to a Google review, the data needed is sent to Anthropic, which provides the AI model. We do not sell your data or use it to advertise to you.']),
        ('stop', 'How to stop', [
            f'Email {SUPPORT} and we will disconnect Google for you. If your login can change connections, you can press Disconnect on the Google card yourself. IVIA then deletes its saved sign-in for your brand. It also cancels the permission at Google, unless the same Google login may still be used elsewhere in IVIA.',
            f'Saved Google reports are deleted within 30 days, unless you connect Google again first. Ask us, or press Delete it now, to delete them at once. The copy used in marketing models is deleted within 30 days after you ask, under Settings, Delete saved data, or by email to {SUPPORT}. A record of the changes made in Google is kept.',
            'Business Profile and YouTube are connected separately, so they need their own Disconnect, on the Brand page of the Social part or by email. Their permission at Google stays on until you remove IVIA in your Google Account. Saved reviews are deleted within 7 days after that Disconnect, unless you connect again first.',
            'You can also remove IVIA in your Google Account at any time. That stops our access everywhere that login is used. Disconnect or email us as well, so your saved data is deleted. If you gave IVIA\'s own Google account access to your Google Ads or Google Analytics, remove it there too.']),
        ('help', 'Help', [f'IVIA Suite is made and run by IVIA. Email {SUPPORT} for help or for any question about your data.']),
    ]
    body = ''.join(f'<h2 id="{i}">{E(h_)}</h2>' + ''.join(f'<p style="margin-top:10px">{E(t)}</p>' for t in ts) for i, h_, ts in secs)
    body += '<p style="margin-top:10px"><a style="text-decoration:underline" href="/suite-privacy">Read the IVIA Suite privacy policy</a></p>'
    jump = ''.join(f'<li><a href="#{i}">{E(n)}</a></li>' for i, n in [*((g[0], g[1]) for g in groups), ('works-with', 'What it connects to'), ('google', 'Your Google account')])
    conn = ''.join(f'<li><h3>{E(t)}</h3><p>{E(d)}</p></li>' for t, d in suite_tools.CONNECTS)
    graph = [org_node(), page_node(path, title, desc), crumbs_node(items),
             {'@type': 'SoftwareApplication', 'name': 'IVIA Suite', 'url': SITE + path, 'applicationCategory': 'BusinessApplication', 'operatingSystem': 'Web', 'description': desc,
              'featureList': [t for g in groups for _, t, _ in g[3] if t != 'Still being set up'], 'publisher': {'@id': ORG}}]
    h = head(path, title, desc, graph) + header() + f'''<main id="main">
{phero(items, 'IVIA Suite', 'One web app to connect your channels, make content, run ads, manage your store and learn what drives your sales. Made by IVIA for the brands we work with.')}
<div class="wrap"><p class="cta-row"><a class="btn dk" href="/suite/">Sign in {ic("plus")}</a> <a class="btn ghost" href="/connect">Talk to us</a></p>
<p class="muted" style="max-width:60ch">IVIA staff run these tools for your brand. You see the results, and approve or reject what we send you.</p>
<nav aria-label="On this page"><ul class="st-j">{jump}</ul></nav></div>
{"".join(tools(*g, i % 2) for i, g in enumerate(groups))}
<script>if(matchMedia("(max-width:640px)").matches)document.querySelectorAll(".st-d").forEach(function(d){{d.open=false}})</script>
<section class="sec st" id="works-with"><div class="wrap two"><div class="sticky"><h2 class="h2">What it connects to</h2><p class="muted">You choose what to connect.</p></div><ul class="st-l">{conn}</ul></div></section>
<section class="sec st alt"><div class="wrap"><article class="prose">{body}</article></div></section>
</main>
''' + footer()
    write(path, h, title, desc)
    if (gone := suite_tools.missing()): print('NOT IN STEP with the Suite, fix build/suite_tools.py:', ', '.join(gone))

def suite_privacy():
    # the text is build/suite-privacy.html; its date is typed there and changes only when the text does
    path, title = '/suite-privacy', 'IVIA Suite privacy policy | IVIA Solutions'
    desc = 'What IVIA Suite reads and changes in your Google accounts, who can see it, how long it is kept, and how to disconnect or delete it.'
    items = [('Home', '/'), ('IVIA Suite', '/ivia-suite'), ('Privacy policy', path)]
    text = open(os.path.join(ROOT, 'build', 'suite-privacy.html')).read()
    assert '[' not in text and 'DRAFT' not in text, 'unconfirmed draft text in suite-privacy.html'
    h = head(path, title, desc, [org_node(), page_node(path, title, desc), crumbs_node(items)]) + header() + f'''<main id="main">
{phero(items, 'IVIA Suite privacy policy', 'What IVIA Suite does with data from your Google, Facebook and Instagram accounts, and how to stop it or delete it.')}
<section class="sec"><div class="wrap"><style>.prose p,.prose li{{margin-top:10px}}.prose ul{{list-style:disc;padding-left:20px;color:var(--mu)}}.prose a{{text-decoration:underline}}</style><article class="prose">{text}</article></div></section>
</main>
''' + footer()
    write(path, h, title, desc)

HUB_PATHS = ['/', '/index.html', '/about', '/about.html', '/connect', '/connect.html', '/terms', '/terms.html', '/use-policy', '/use-policy.html', '/refund-policy', '/refund-policy.html', '/privacy-notice', '/privacy-notice.html', '/ivia-suite', '/ivia-suite.html', '/suite-privacy', '/suite-privacy.html', '/404.html']

def not_found():
    # unknown path: almost always an old Solutions URL, so send it to the same path on marketing
    title, desc = 'Page not found | IVIA Solutions', 'This page does not exist on www.iviasolutions.in. Old marketing pages moved to marketing.iviasolutions.in.'
    h = head('/404.html', title, desc, [org_node()], robots='noindex') + f'''<script>(function(){{var p=location.pathname,k={json.dumps(HUB_PATHS)};if(k.indexOf(p)<0)location.replace("{MKT}"+p+location.search+location.hash)}})()</script>
''' + header() + f'''<main id="main">
{phero([('Home', '/'), ('Not found', '/404.html')], 'Page not found', 'Old IVIA marketing pages now live at marketing.iviasolutions.in. You are being taken there; if nothing happens, use the links below.')}
<section class="sec"><div class="wrap"><p class="cta-row"><a class="btn dk" href="{MKT}/">IVIA Marketing {ic("plus")}</a> <a class="btn ghost" href="/">Group home</a></p></div></section>
</main>
''' + footer()
    write('/404', h, title, desc, sitemap=False)

def stubs():
    # every page of the old Solutions site redirects to the same path on marketing (query and hash kept)
    src = os.path.expanduser('~/Downloads/iviasolutions-site')
    files = subprocess.run(['git', 'ls-files', '*.html'], cwd=src, capture_output=True, text=True, check=True).stdout.split()
    n = 0
    for f in files:
        # /mmm goes to IVIA Suite, not marketing; pages newer than the move never had an address here
        if f in ('index.html', '404.html', 'mmm.html', 'mmm/index.html') or not os.path.exists(os.path.join(ROOT, f)): continue
        clean = '/' + (f[:-len('index.html')] if f.endswith('/index.html') else f[:-5])
        t = MKT + clean
        out = os.path.join(ROOT, f); os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w').write(f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><title>Moved to IVIA Marketing</title>
<link rel="canonical" href="{t}"><meta http-equiv="refresh" content="0; url={t}">
<script>location.replace("{t}"+location.search+location.hash)</script></head>
<body><p>This page moved to <a href="{t}">{t}</a>.</p></body></html>
''')
        n += 1
    return n

def seo_files():
    today = datetime.date.today().isoformat()
    urls = ''.join(f'<url><loc>{SITE}{p}</loc><lastmod>{HELD_DATE if p.strip("/") + ".html" in HELD else today}</lastmod></url>' for p, _, _ in PAGES)
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    open(os.path.join(ROOT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    lines = [f'# {NAME}', '', f'> {SUMMARY}', '', f'{BRANDS} Registered office: {ADDRESS}.', '', f'Contact: {EMAIL} (enquiries), {SUPPORT} (existing clients), WhatsApp {PHONE}.', '', '## Brands', '']
    lines += [f'- [{c["name"]}]({c["url"]}/): {c["line"]}. {c["about"]}' for c in CO]
    lines += ['', '## Pages', '']
    lines += [f'- [{t.split(" | ")[0]}]({SITE}{p})' + ('' if p in ('/', '/about') else f': {d}') for p, t, d in PAGES]  # those two would repeat the summary above
    open(os.path.join(ROOT, 'llms.txt'), 'w').write('\n'.join(lines) + '\n')
    open(os.path.join(ROOT, INDEXNOW + '.txt'), 'w').write(INDEXNOW)
    open(os.path.join(ROOT, 'CNAME'), 'w').write('www.iviasolutions.in\n')
    open(os.path.join(ROOT, '.nojekyll'), 'w').write('')

def chat_kb():
    ent = []
    def add(id, title, k, q, a, chips=(), link='', lt=''):
        e = {'id': id, 'title': title, 'k': k, 'q': list(q), 'a': a, 'chips': list(chips)}
        if link: e['link'], e['lt'] = link, lt or 'Open page'
        ent.append(e)
    add('about', 'About IVIA Solutions', 'about who are you what do you do ivia solutions group companies brands legal name llp registered',
        ['what do you do', 'who are you', 'what is ivia solutions'],
        SUMMARY + ' ' + BRANDS + ' See [about us](/about).', ['Which brand do I need?', 'IVIA Marketing', 'IVIA Studio', 'IVIA Technologies'], '/about', 'About')
    for c in CO:
        add('co_' + c['key'], c['name'], (c['name'] + ' ' + c['line'] + ' ' + ' '.join(c['svcs'])).lower(),
            [c['name'].lower(), 'what is ' + c['name'].lower()] + [q for s in c['svcs'] for q in (s.lower(), s.lower().rstrip('s'))],
            f"**{c['name']}**: {c['line']}. {c['about']}\nVisit [{c['url'].replace('https://', '')}]({c['url']}).",
            ['Which brand do I need?', 'lead:Talk to the team'], c['url'], 'Visit ' + c['name'])
    add('suite', 'IVIA Suite', 'ivia suite app platform dashboard software tool login sign in features connect create advertise sell deliver learn plan',
        ['ivia suite', 'what is ivia suite', 'what does ivia suite do', 'suite login'],
        '**IVIA Suite** is our web app for the brands we work with. It connects your channels, makes content, runs Meta, Google and Amazon ads, helps manage your store, and measures what drives sales. See [everything it does](/ivia-suite) or [sign in](/suite/).',
        ['Which brand do I need?', 'lead:Talk to the team'], '/ivia-suite', 'IVIA Suite')
    add('which', 'Which company', 'which company need choose who should i talk route help ads website app software',
        ['which brand do i need', 'which company do i need', 'who should i talk to'],
        'For ads, SEO, GEO and tracking: **IVIA Marketing**. For a website, landing page, store, chatbot or WhatsApp bot: **IVIA Studio**. For AI agents inside your own tools, custom apps, commerce systems, virtual try-on, AR or VR: **IVIA Technologies**. Tell me what you want to do and I will point you to the right one.',
        ['IVIA Marketing', 'IVIA Studio', 'IVIA Technologies', 'lead:Talk to the team'])
    add('pricing', 'Pricing', 'pricing cost price quote budget how much rates fees',
        ['how much does it cost', 'pricing'],
        'Each team quotes after a short call, because cost depends on scope. Marketing usually works on a monthly retainer, Studio on fixed project prices, and Technologies as a fixed-scope project. Share your goal and we will reply with a first idea of scope.',
        ['lead:Get a quote'], '/connect', 'Contact')
    add('contact', 'Contact', 'contact email phone whatsapp call reach talk human team support existing client',
        ['how do i contact you', 'phone number', 'email', 'support', 'i need support', 'how do i get support', 'customer support', 'contact support', 'i need support with my site', 'i need support with my website', 'existing client', 'i am an existing client', 'help with my project', 'do you give support after launch'],
        f'Email **{EMAIL}** for new work, **{SUPPORT}** if you are an existing client, or WhatsApp/call **{PHONE}**. Or use the [contact form](/connect).',
        ['lead:Leave my details', 'wa:Chat on WhatsApp'], '/connect', 'Contact')
    add('refunds', 'Refunds and cancellation', 'refund cancel cancellation money back terms conditions policy payment',
        ['what is your refund policy', 'how do i cancel', 'can i get a refund', 'terms and conditions'],
        f'Cancel before work starts and you get a full refund. After that we refund the work not yet done. Ad spend and third-party fees are not refundable. Read the [refund policy](/refund-policy) and the [terms](/terms), or email **{SUPPORT}**.',
        [], '/refund-policy', 'Refund policy')
    add('moved', 'Old pages', 'old pages moved marketing site ivia solutions services meta ads google ads amazon seo blog case studies',
        ['where did the marketing pages go', 'meta ads', 'google ads', 'amazon ads', 'seo'],
        f'The marketing services and guides moved to **IVIA Marketing** at [marketing.iviasolutions.in]({MKT}). Old links redirect there automatically.',
        ['IVIA Marketing', 'lead:Talk to the team'], MKT, 'IVIA Marketing')
    add('location', 'Location', 'where located based india office city country remote worldwide',
        ['where are you based', 'do you work with international clients'],
        f'We are based in India. We meet clients at their offices in and around Pune, and work with clients elsewhere in India and worldwide over video calls, WhatsApp and email. Registered office: {LEGAL}, {ADDRESS}.', ['Which brand do I need?'])
    add('together', 'Working together', 'together both ads and website one team combined package',
        ['can you do ads and website together', 'one team for everything'],
        'Yes. IVIA Studio builds the site or store and IVIA Marketing runs the campaigns and tracking, under one plan with one point of contact. IVIA Technologies joins when you need a custom app, an AI agent or virtual try-on.',
        ['lead:Talk to the team'])
    add('not_offered', 'Cloud, security and Salesforce', 'cloud devops cybersecurity security salesforce hubspot erp',
        ['do you do cloud', 'do you do cloud security', 'do you do cybersecurity', 'do you do salesforce', 'do you do it support', 'it support', 'it support services', 'do you offer it support', 'do you offer it support services', 'do you do devops', 'devops engineer'],
        'No, cloud, security, Salesforce and IT support are not services we offer. Tell us what you need and we will say if we can help.',
        ['Which brand do I need?', 'lead:Talk to the team'])
    kb = {'v': 1, 'stop': ' '.join(['the', 'a', 'an', 'is', 'are', 'do', 'does', 'you', 'your', 'i', 'me', 'my', 'we', 'to', 'of', 'for', 'and', 'or', 'in', 'on', 'with', 'can', 'what', 'how', 'it']),  # chat.js splits a string
          'syn': {'ads': 'ads marketing', 'advertising': 'ads marketing', 'website': 'website studio', 'site': 'website studio', 'store': 'store studio shopify',
                  'app': 'app technologies', 'software': 'software technologies', 'ai': 'ai technologies', 'price': 'pricing', 'cost': 'pricing', 'quote': 'pricing', 'kitna': 'pricing'},
          'entries': ent,
          'start': {'default': ['Which brand do I need?', 'What is IVIA Solutions?', 'How much does it cost?']},
          'fallback': {'group': 'I am not sure about that one. I can tell you what each IVIA brand does, help you pick the right one, or pass your question to the team.',
                       'ivia': 'I am not sure about that one. Ask me about the IVIA brands, or talk to the team on WhatsApp.'},
          'svcNames': {}}
    open(os.path.join(ROOT, 'assets', 'chat-kb.js'), 'w').write('/* IVIA Solutions group chat KB. Generated by build/build.py. */\nwindow.IVIA_KB = ' + json.dumps(kb, ensure_ascii=False) + ';\n')

if __name__ == '__main__':
    home(); about_page(); contact_page(); privacy_page(); terms_page(); use_policy_page(); refund_page(); suite_page(); suite_privacy(); not_found()
    n = stubs(); seo_files(); chat_kb()
    print(len(PAGES), 'pages,', n, 'redirect stubs')
