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
POLICY_DATE = '26 December 2026'  # change only when the Terms or Refund text does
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
<div><p class="fh">Group</p><ul><li><a href="/about">About</a></li><li><a href="/ivia-suite">IVIA Suite</a></li><li><a href="/connect">Contact</a></li><li><a href="/terms">Terms and Conditions</a></li><li><a href="/refund-policy">Refund and Cancellation</a></li><li><a href="/privacy-notice">Privacy</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="mailto:{SUPPORT}">{SUPPORT}</a></li><li><a href="https://wa.me/{WA}">WhatsApp {PHONE}</a></li></ul></div>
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

def policy_page(path, name, title, desc, answer, secs):
    items = [('Home', '/'), (name, path)]
    A = lambda t: re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a style="text-decoration:underline" href="\2">\1</a>', E(t))
    body = ''.join(f'<h2>{E(h_)}</h2>' + ''.join(f'<p style="margin-top:10px">{A(t)}</p>' for t in ts) for h_, ts in secs) + f'<p class="muted" style="margin-top:36px">Last updated {POLICY_DATE}.</p>'
    h = head(path, title, desc, [org_node(), page_node(path, title, desc), crumbs_node(items)]) + header() + f'''<main id="main">
{phero(items, name, answer)}
<section class="sec"><div class="wrap"><article class="prose">{body}</article></div></section>
</main>
''' + footer()
    write(path, h, title, desc)

CONTACT_LINES = [f'{LEGAL}, {ADDRESS}.', f'Email [{SUPPORT}](mailto:{SUPPORT}) or [{EMAIL}](mailto:{EMAIL}). WhatsApp or phone {PHONE}.']

def terms_page():
    policy_page('/terms', 'Terms and Conditions', 'Terms and Conditions | IVIA Solutions',
        f'The terms for using IVIA websites and buying services from {LEGAL}: quotes, payment, delivery, ownership and cancellation.',
        f'These terms apply when you use an IVIA website or buy a service from {LEGAL}.', [
        ('Who we are', [f'{BRANDS} In these terms, "IVIA", "we" and "us" mean {LEGAL}, a limited liability partnership registered in India. "You" means the person or business using our websites or services.',
            'These terms cover www.iviasolutions.in, marketing.iviasolutions.in, studio.iviasolutions.in and tech.iviasolutions.in, and the services sold through them. If you sign a proposal or contract with us and it says something different, the signed document applies.']),
        ('Our services', ['We provide digital services: advertising management, creative, SEO, analytics and tracking, websites, online stores, chat and voice assistants, AI agents, and custom software and apps. The scope, price and timeline of your work are set out in the quote, proposal or invoice we send you.',
            'We do not promise specific results, such as a number of sales, a return on ad spend or a search ranking. These depend on things outside our control.']),
        ('Prices and payment', ['Prices are in Indian rupees unless your quote says otherwise. Taxes such as GST are added where they apply. Payment is due on the dates in your quote or invoice.',
            'Online payments are handled by third-party payment gateways. They process your card, UPI or bank details under their own terms. We do not store your full card details.',
            'Ad spend and third-party costs, such as domains, hosting, apps, licences and messaging charges, are separate from our fees unless your quote says they are included.']),
        ('Delivery', ['Our services are delivered online: by email, through shared accounts, or by publishing work to your website, store or ad accounts. We do not ship physical goods. Delivery dates are in your quote, and they depend on getting your content, access and approvals on time.']),
        ('What we need from you', ['Give us correct information, timely feedback, and the access we need. You confirm that you have the right to use the content, trademarks and customer data you give us, and that your products and claims follow the law and the rules of the platforms you advertise on.']),
        ('Ownership', ['Your ad accounts, data and hosting accounts stay in your name. Once you have paid in full, the final designs, code and content we made for you are yours. Tools, templates and know-how we already had, and third-party or open source parts, stay with their owners, and you may use them as part of your work.']),
        ('Cancellation and refunds', ['Our [Refund and Cancellation Policy](/refund-policy) explains how to cancel and what is refunded.']),
        ('Third-party platforms', ['Services such as Meta, Google, Amazon, Shopify and WhatsApp have their own terms. We are not responsible for their outages, policy changes, or decisions about your accounts.']),
        ('Using our websites', ['Do not misuse our websites, try to break their security, or copy their content for commercial use without our permission. The information on them is general and may change.']),
        ('Confidentiality and privacy', ['We keep your business information confidential and use it only for your work. Our [privacy notice](/privacy-notice) explains how we handle personal data.']),
        ('Liability', ['We carry out our work with reasonable care. As far as the law allows, our total liability for a service is limited to the fees you paid us for that service, and we are not liable for indirect losses such as lost profit. Nothing in these terms limits a right or liability that the law does not allow to be limited.']),
        ('Governing law', ['Indian law applies. Please contact us first so we can try to settle any problem. Disputes go to the courts that have jurisdiction over our registered office.']),
        ('Changes', ['We may update these terms. The date below shows the last update. The version in force when you buy a service applies to that purchase.']),
        ('Contact', CONTACT_LINES)])

def refund_page():
    policy_page('/refund-policy', 'Refund and Cancellation Policy', 'Refund and Cancellation Policy | IVIA Solutions',
        'How to cancel a service from IVIA, what is refunded before and after work starts, what is not refundable, and when refunds are paid.',
        'Cancel before work starts and you get a full refund. After that, we refund the part of the work not yet done.', [
        ('Who this covers', [f'This policy applies to every service bought from {LEGAL}. {BRANDS}']),
        ('How to cancel', [f'Email [{SUPPORT}](mailto:{SUPPORT}) from the address you used to buy, with your name, invoice or payment reference and the service you want to cancel. The cancellation date is the day we receive your email.']),
        ('Projects', ['Before work starts: full refund.', 'After work starts: we refund the fees for work not yet done. We work this out from the stages in your quote and send you the calculation.']),
        ('Monthly retainers', ['Either side can cancel with 30 days\' notice by email. Fees are due for work during the notice period. Fees paid for any time after it ends are refunded.']),
        ('What is not refundable', ['Ad spend paid to platforms such as Meta, Google and Amazon, and third-party fees already paid for you, such as domains, hosting, apps, licences and messaging charges. Fees for completed work are not refundable either.']),
        ('Duplicate or failed payments', ['If you were charged twice, or charged for a payment that failed, send us the payment reference. Once we confirm it, we refund the extra amount in full.']),
        ('When refunds are paid', ['Approved refunds are paid in 5 to 7 working days to the payment method you used. Your bank may take longer to show the money.']),
        ('Your legal rights', ['This policy does not reduce any right you have under Indian consumer law.']),
        ('Contact', CONTACT_LINES)])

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

HUB_PATHS = ['/', '/index.html', '/about', '/about.html', '/connect', '/connect.html', '/terms', '/terms.html', '/refund-policy', '/refund-policy.html', '/privacy-notice', '/privacy-notice.html', '/ivia-suite', '/ivia-suite.html', '/suite-privacy', '/suite-privacy.html', '/404.html']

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
    home(); about_page(); contact_page(); privacy_page(); terms_page(); refund_page(); suite_page(); suite_privacy(); not_found()
    n = stubs(); seo_files(); chat_kb()
    print(len(PAGES), 'pages,', n, 'redirect stubs')
