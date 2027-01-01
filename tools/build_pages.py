#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Static page generator for the 컬리버 (CULIVER) company site.

Emits the homepage and the sub-pages (솔루션, 제품, 회사소개, 지속가능경영,
투자정보, 뉴스룸, 채용, 문의), all sharing one header, footer and mobile
menu. Output is plain static HTML; the site needs no build step to run.

    python3 tools/build_pages.py

Design ("설계도" / blueprint): a light technical schematic. Pale paper
page, one isometric line drawing of a land-based shrimp tank as the main
visual, hairline lists instead of cards, one orange accent. The drawing
is generated below (tank_symbol) as pure geometry: it carries no text, so
every label is HTML laid over it and can be bilingual and a fixed size.
Tokens and components live in assets/css/style.css.

Content rule: company facts on these pages come from the company's own
IR deck / product database. Anything that was never supplied (phone,
e-mail, street address, prices, specifications, ...) is not written and
is routed to the contact form. Do not fill those in by guessing. Drawings
and charts are schematic ("개념도", "예시") and show no readings.

Bilingual rule: every visible string is a t-ko / t-en pair (see t()).
Strings CSS cannot reach are carried as data attributes and applied by
assets/js/main.js: data-ph-ko/-en (placeholders), data-ko/-en (<option>),
data-al-ko/-en (aria-label), data-title-ko/-en on <html> (document title).
"""
import hashlib
import os
import re
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Gothic A1 300/500/700 (headings), Archivo variable (figures, logo),
# IBM Plex Mono 500 (numbers, dates) from Google Fonts; Pretendard (body)
# from jsDelivr. All with font-display: swap; fallbacks in style.css.
FONTS = (
    '  <link rel="preconnect" href="https://cdn.jsdelivr.net">\n'
    '  <link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.css">\n'
    '  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&family=Gothic+A1:wght@300;500;700&family=IBM+Plex+Mono:wght@500&display=swap">\n'
)

# tiny inline script placed immediately after <body> opens so a returning
# English-preferring visitor's choice applies before first paint.
LANG_RESTORE_SCRIPT = (
    "<script>(function(){try{var l=localStorage.getItem('cg_lang');"
    "if(l==='en'){document.body.setAttribute('data-lang','en');"
    "document.documentElement.setAttribute('lang','en');}}catch(e){}})();</script>\n"
)


def asset(path):
    """Asset URL with a content hash. vercel.json serves /assets/ as
    immutable for a year, so a changed stylesheet or script needs a new
    URL or returning visitors keep the old file against new markup.
    Rebuild the pages after every change to style.css or main.js."""
    with open(os.path.join(ROOT, path), "rb") as f:
        return f"{path}?v={hashlib.sha256(f.read()).hexdigest()[:10]}"


def t(ko, en):
    """One bilingual inline pair."""
    return f'<span class="t-ko">{ko}</span><span class="t-en">{en}</span>'


def al(ko, en):
    """A localized aria-label (Korean by default, swapped by main.js)."""
    return f'aria-label="{ko}" data-al-ko="{ko}" data-al-en="{en}"'


ARROW = '<svg class="arw" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4"/></svg>'

# ------------------------------------------------------------------ links
# every adoption / consultation CTA goes to the contact form with the
# inquiry type preselected (see contact_form options, main.js prefillFromQuery)
ADOPT_HREF = "contact.html?" + urllib.parse.urlencode({"type": "도입 상담"})
PRODUCT_HREF = "contact.html?" + urllib.parse.urlencode({"type": "제품 · 구매"})
CAREERS_HREF = "contact.html?" + urllib.parse.urlencode({"type": "채용"})
IR_HREF = "contact.html?" + urllib.parse.urlencode({"type": "투자 · IR"})
OTHER_HREF = "contact.html?" + urllib.parse.urlencode({"type": "기타"})

# header: five items + KO/EN + the one orange action
NAV = [
    ("business.html", "솔루션", "Solution"),
    ("products.html", "제품", "Products"),
    ("about.html", "회사소개", "About"),
    ("ir.html", "투자정보", "Investors"),
    ("newsroom.html", "뉴스룸", "Newsroom"),
]
# reachable from the footer and the mobile menu
NAV_MORE = [
    ("sustainability.html", "지속가능경영", "Sustainability"),
    ("careers.html", "채용", "Careers"),
    ("contact.html", "문의", "Contact"),
]
CTA_KO, CTA_EN = "도입 상담", "Request a consultation"


# Public address of the site. Used for canonical links, share previews,
# robots.txt and sitemap.xml. Change it here when a custom domain is connected.
SITE_URL = "https://implement-culiver-group.vercel.app"


def page_url(name):
    return SITE_URL + "/" + ("" if name == "index.html" else name)


def head(title, title_en, desc, name="index.html"):
    return (
        "<!DOCTYPE html>\n"
        f'<html lang="ko" class="no-js" data-title-ko="{title}" data-title-en="{title_en}">\n'
        "<head>\n"
        '  <meta charset="utf-8">\n'
        '  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"  <title>{title}</title>\n"
        f'  <meta name="description" content="{desc}">\n'
        f'  <link rel="canonical" href="{page_url(name)}">\n'
        '  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">\n'
        '  <meta property="og:type" content="website">\n'
        f'  <meta property="og:site_name" content="{SITE}">\n'
        f'  <meta property="og:title" content="{title}">\n'
        f'  <meta property="og:description" content="{desc}">\n'
        f'  <meta property="og:url" content="{page_url(name)}">\n'
        f'  <meta property="og:image" content="{SITE_URL}/assets/og.png">\n'
        '  <meta property="og:locale" content="ko_KR">\n'
        '  <meta name="twitter:card" content="summary_large_image">\n'
        "  <script>document.documentElement.className = 'js';</script>\n"
        + FONTS +
        f'  <link rel="stylesheet" href="{asset("assets/css/style.css")}">\n'
        "</head>\n"
    )


def _lang_group():
    return (
        f'<div class="lang" role="group" {al("언어 선택", "Language")}>'
        '<button type="button" data-set-lang="ko" aria-pressed="true" aria-label="한국어" lang="ko">KO</button>'
        '<button type="button" data-set-lang="en" aria-pressed="false" aria-label="English" lang="en">EN</button>'
        "</div>"
    )


def header(active):
    links = ""
    for href, ko, en in NAV:
        cur = ' aria-current="page"' if href == active else ""
        links += f'        <a href="{href}"{cur}>{t(ko, en)}</a>\n'
    return (
        f'  <a class="skip" href="#main">{t("본문으로 건너뛰기", "Skip to content")}</a>\n\n'
        '  <header class="gnb" id="gnb">\n'
        '    <div class="wrap gnb-in">\n'
        f'      <a class="logo" href="index.html" {al("컬리버 홈", "CULIVER home")}>CULIVER <span class="t-ko">컬리버</span></a>\n'
        f'      <nav class="nav" {al("주 메뉴", "Main menu")}>\n'
        + links +
        "      </nav>\n"
        f"      {_lang_group()}\n"
        f'      <a class="btn btn-sm gnb-cta" href="{ADOPT_HREF}"><span class="t-ko">{CTA_KO}</span>'
        f'<span class="t-en"><span class="cta-l">{CTA_EN}</span><span class="cta-s" aria-hidden="true">Consultation</span></span></a>\n'
        f'      <button class="menu-b" id="menuBtn" type="button" aria-expanded="false" aria-controls="mobileMenu" {al("메뉴 열기", "Open menu")}>'
        '<svg viewBox="0 0 20 20" aria-hidden="true"><path class="m-open" d="M3 6h14M3 10h14M3 14h14"/><path class="m-close" d="M5 5l10 10M15 5L5 15"/></svg></button>\n'
        "    </div>\n"
        "  </header>\n"
    )


def mobile_menu(active):
    items = ""
    for i, (href, ko, en) in enumerate(NAV + NAV_MORE, 1):
        cur = ' aria-current="page"' if href == active else ""
        items += f'      <a href="{href}"{cur}><span class="mm-no">{i:02d}</span>{t(ko, en)}</a>\n'
    return (
        '  <div class="mobile-menu" id="mobileMenu" hidden>\n'
        f'    <nav {al("전체 메뉴", "All pages")}>\n' + items + "    </nav>\n"
        '    <div class="mm-foot">\n'
        f"      {_lang_group()}\n"
        f'      <a class="btn" href="{ADOPT_HREF}">{t(CTA_KO, CTA_EN)} {ARROW}</a>\n'
        "    </div>\n"
        "  </div>\n"
    )


def footer():
    links = "".join(f'<a href="{h}">{t(ko, en)}</a>' for h, ko, en in NAV + NAV_MORE)
    return f"""  <footer class="footer">
    <div class="wrap">
      <div class="ft-top">
        <div>
          <a class="logo" href="index.html" {al("컬리버 홈", "CULIVER home")}>CULIVER <span class="t-ko">컬리버</span></a>
          <p class="ft-tag">{t('흰다리새우 육상 양식 통합 솔루션', 'An integrated solution for land-based whiteleg shrimp farming')}</p>
        </div>
        <nav {al("바닥 메뉴", "Footer menu")}>{links}</nav>
      </div>
      <div class="ft-bot">
        <span>{t('컬리버 · 대표이사 정석 · 전남 순천시', 'CULIVER · CEO Jeong Seok · Suncheon, Jeonnam, Korea')} · <a href="https://culiver.ai" target="_blank" rel="noopener">culiver.ai</a></span>
        <span>© 2026 CULIVER</span>
      </div>
    </div>
  </footer>

  <script src="{asset('assets/js/main.js')}"></script>
</body>
</html>
"""


def page_hero(crumb_ko, crumb_en, title_ko, title_en, sub_ko, sub_en, index=None, extra="", parent=None):
    """Light, typographic page head: breadcrumb, h1, one lead paragraph and
    (right) a hairline index of the sections on the page.
    index: [(href, ko, en)]; parent: optional (href, ko, en) crumb."""
    crumbs = f'<a href="index.html">{t("홈", "Home")}</a><span class="sep" aria-hidden="true">/</span>'
    if parent:
        crumbs += f'<a href="{parent[0]}">{t(parent[1], parent[2])}</a><span class="sep" aria-hidden="true">/</span>'
    crumbs += f'<span aria-current="page">{t(crumb_ko, crumb_en)}</span>'
    idx = ""
    if index:
        rows = "".join(
            f'          <li><a href="{h}"><span class="no">{i:02d}</span>{t(ko, en)}</a></li>\n'
            for i, (h, ko, en) in enumerate(index, 1))
        idx = (f'        <nav class="ph-index" {al("이 페이지의 구성", "On this page")}>\n'
               f'          <p class="lab">{t("이 페이지", "On this page")}</p>\n'
               f'          <ol>\n{rows}          </ol>\n'
               "        </nav>\n")
    return f"""  <section class="ph">
    <div class="wrap">
      <nav class="crumb" {al("현재 위치", "Breadcrumb")}>{crumbs}</nav>
      <div class="ph-grid">
        <div>
          <h1>{t(title_ko, title_en)}</h1>
          <p class="lead">{t(sub_ko, sub_en)}</p>
          {extra}
        </div>
{idx}      </div>
    </div>
  </section>
"""


def sec_head(hko, hen, lko=None, len_=None, tag="h2"):
    lead = f'\n        <p class="lead">{t(lko, len_)}</p>' if lko else ""
    return f"""      <div class="sec-head">
        <{tag}>{t(hko, hen)}</{tag}>{lead}
      </div>
"""


# ------------------------------------------------------------------ data
# Every figure and product fact below comes from the company's business
# material (IR deck / product database). Nothing here is measured or
# verified by this site, so result figures are always shown with
# RESULT_NOTE and never with a causal explanation the material does not give.
RESULT_NOTE_KO = "컬리버 사업 자료 기준 수치입니다."
RESULT_NOTE_EN = "Figures from CULIVER's business materials."

# The five elements of land-based whiteleg-shrimp farming that CULIVER
# supplies together.
#   key, no, ko, en, callout ko/en (hero drawing), tag ko/en (home list),
#   short ko/en (home), full ko/en (solution page: the ONE full explanation),
#   meta (home) and spec (solution page): [(label ko, label en, value ko, value en)]
ELEMENTS = [
    dict(key="feed", no="01", ko="사료", en="Feed",
         cko="흰다리새우용 프리미엄 사료", cen="Premium feed for whiteleg shrimp",
         tko="프리미엄 사료", ten="Premium feed",
         sko="흰다리새우용 프리미엄 사료를 공급합니다.",
         sen="We supply premium feed for whiteleg shrimp.",
         fko="흰다리새우용 프리미엄 사료를 공급합니다.",
         fen="We supply premium feed for whiteleg shrimp.",
         meta=[],
         spec=[("공급", "Supplied", "흰다리새우용 프리미엄 사료", "Premium feed for whiteleg shrimp")]),
    dict(key="microbe", no="02", ko="미생물", en="Microbes",
         cko="복합 유용미생물 6종", cen="Six beneficial strains",
         tko="복합 유용미생물 6종", ten="Six-strain blend",
         sko="바실러스, 락토바실러스 등 유용미생물 6종을 조합해 사육수 수질을 개선하고 유해균을 억제합니다.",
         sen="A blend of six beneficial strains, including Bacillus and Lactobacillus, improves the rearing water and suppresses harmful bacteria.",
         fko="바실러스·락토바실러스 등 6종을 조합한 유용미생물로 수질을 개선하고 유해균을 억제합니다. 조성물·배합 특허 출원을 진행 중입니다.",
         fen="A blend of six strains, including Bacillus and Lactobacillus, improves water quality and suppresses harmful bacteria. Composition and blend patents are pending.",
         meta=[("제품", "Product", "컬리버 1호", "Culiver No.1")],
         spec=[("구성", "Composition", "바실러스 · 락토바실러스 등 6종", "Six strains incl. Bacillus and Lactobacillus"),
               ("제품", "Product", '<a href="products.html#culiver-1">컬리버 1호</a>', '<a href="products.html#culiver-1">Culiver No.1</a>'),
               ("특허", "Patents", "조성물 · 배합 특허 출원 진행 중", "Composition and blend patents pending")]),
    dict(key="water", no="03", ko="수질", en="Water quality",
         cko="수온·pH·용존산소 매일 3회 측정", cen="Temperature, pH and dissolved oxygen, 3× a day",
         tko="매일 3회 측정", ten="Measured 3× a day",
         sko="수온, pH, 용존산소 등 수질을 하루 세 번 측정합니다. pH 완충제 숨쉘을 함께 공급합니다.",
         sen="Water quality, including temperature, pH and dissolved oxygen, is measured three times a day. The SUMSHELL pH buffer is supplied with it.",
         fko="수온·pH·용존산소 등 수질을 매일 3회 측정합니다. 굴패각 소성분말로 만든 양식장 수질 pH 완충제 ‘숨쉘’을 공급합니다.",
         fen="Water quality (temperature, pH, dissolved oxygen and more) is measured three times a day. SUMSHELL, a pH buffer for farm water made from calcined oyster-shell powder, is supplied.",
         meta=[("측정 항목", "Measured", "수온 · pH · 용존산소 등", "Temperature · pH · dissolved oxygen and more"),
               ("제품", "Product", "숨쉘", "SUMSHELL")],
         spec=[("측정 항목", "Measured", "수온 · pH · 용존산소 등", "Temperature · pH · dissolved oxygen and more"),
               ("측정 주기", "Frequency", "매일 3회", "3× a day"),
               ("제품", "Product", '<a href="products.html#sumshell">숨쉘</a> (pH 완충제)', '<a href="products.html#sumshell">SUMSHELL</a> (pH buffer)')]),
    dict(key="disease", no="04", ko="질병", en="Disease",
         cko="PCR 검사 주 1회", cen="Weekly PCR test",
         tko="PCR 검사 주 1회", ten="Weekly PCR test",
         sko="급성간췌장괴사병, 흰반점바이러스 등을 주 1회 PCR 검사로 조기 진단합니다.",
         sen="A weekly PCR test diagnoses AHPND, white-spot virus and other diseases early.",
         fko="PCR 검사로 급성간췌장괴사병·흰반점바이러스 등을 주 1회 조기 진단합니다. 조기 대응 시 생존율을 크게 끌어올립니다.",
         fen="A weekly PCR test diagnoses AHPND, white-spot virus and other diseases early. Responding early raises survival sharply.",
         meta=[("검사 대상", "Tested for", "급성간췌장괴사병 · 흰반점바이러스 등", "AHPND · white-spot virus and others")],
         spec=[("검사 방법", "Method", "PCR 검사", "PCR test"),
               ("검사 주기", "Frequency", "주 1회", "Weekly"),
               ("검사 대상", "Tested for", "급성간췌장괴사병 · 흰반점바이러스 등", "AHPND · white-spot virus and others")]),
    dict(key="data", no="05", ko="데이터", en="Data",
         cko="Shrimp365 주간 리포트", cen="Shrimp365 weekly report",
         tko="Shrimp365 주간 리포트", ten="Shrimp365 weekly report",
         sko="수질과 생육 데이터를 Shrimp365에서 관리하고, 주간 리포트로 문제를 조기에 파악합니다.",
         sen="Water and growth data are managed on Shrimp365, and weekly reports surface problems early.",
         fko="수질·생육 데이터를 Shrimp365 플랫폼에서 관리하고, 주간 리포트로 문제를 조기에 파악합니다.",
         fen="Water and growth data are managed on the Shrimp365 platform, and weekly reports surface problems early.",
         meta=[("제품", "Product", "Shrimp365", "Shrimp365")],
         spec=[("플랫폼", "Platform", '<a href="products.html#shrimp365">Shrimp365</a>', '<a href="products.html#shrimp365">Shrimp365</a>'),
               ("데이터", "Data", "수질 · 생육 데이터", "Water and growth data"),
               ("리포트", "Report", "주간", "Weekly")]),
]
EL = {e["key"]: e for e in ELEMENTS}

# result figures: (value, unit ko, unit en, label ko, label en)
RESULTS = [
    ("70", "%", "%", "흰다리새우 생존율", "Whiteleg shrimp survival rate"),
    ("7", "일", "days", "수질 정상화 기간", "Water normalization period"),
    ("65", "%", "%", "미생물 비용 절감", "Microbial cost reduction"),
]
STRAINS = ("6", "종", "strains", "복합 유용미생물", "Beneficial-microbe blend")

# The seed articles: the two 컬리버 news items in the company's material.
# This list drives (a) the static first-paint / no-JS news rows and (b)
# the news-N.html redirect stubs. Bodies live only in
# api/_lib/news-store.js (SEED); keep id order (news-1 = first entry),
# titles, tags and dates identical in both places.
NEWS = [
    dict(tagko="보도자료", tagen="Press", date="2025.05", iso="2025-05",
         title="컬리버, 복합 유용미생물제제 출시",
         titleen="CULIVER launches its complex probiotic agent"),
    dict(tagko="소식", tagen="Updates", date="2024.12", iso="2024-12",
         title="컬리버, 기업부설연구소 설립·벤처기업 확인·TIPS 선정",
         titleen="CULIVER: R&amp;D lab established, venture-firm certified, selected for TIPS"),
]

# credentials — listed once in full (ir.html#credentials)
CREDENTIALS = [
    ("TIPS 선정", "Selected for TIPS"), ("기업부설연구소", "Corporate R&amp;D lab"), ("벤처기업확인", "Venture-firm certification"),
    ("전남 청년기업 인증", "Jeonnam youth enterprise certification"), ("순천대 강소지역기업", "Suncheon National University small-but-strong regional enterprise"),
    ("청창사 ‘우수’ 졸업", "Cheongchangsa ‘Excellent’ graduate"), ("Shrimp365 상표", "Shrimp365 trademark"),
    ("아쿠아포닉스 특허", "Aquaponics patent"), ("복합 유용미생물 특허 출원 중", "Probiotic blend patent pending"),
]

# From the company's IR material; both languages carry the same facts.
# The 2027+ and 비전 entries are plans, not results, and are marked as such.
HISTORY = [
    ("2024", False, "컬리버 법인설립 · 연구 기반 마련", "Incorporation · R&amp;D foundation",
     "컬리버 법인을 설립하고 기업부설연구소·벤처기업 확인·전남 청년기업 인증과 함께 Shrimp365 상표, 아쿠아포닉스 특허 등 기술 기반을 마련했습니다.",
     "CULIVER was incorporated and laid its technical foundation: a corporate R&amp;D lab, venture-firm certification, Jeonnam youth-enterprise certification, the Shrimp365 trademark and an aquaponics patent."),
    ("2025", False, "복합 유용미생물 출시 · TIPS 선정", "Probiotics launch · TIPS",
     "복합 유용미생물제제를 출시하고 양식 관리 플랫폼 개발에 착수했습니다. TIPS 선정 등 초기 투자를 유치했습니다.",
     "Launched the complex probiotic agent and began developing the farm-management platform. Secured early investment, including selection for TIPS."),
    ("2026", False, "양식 관리 플랫폼 출시", "Farm-management platform launch",
     "Shrimp365 양식 관리 플랫폼을 출시하고 국내외 시장 확장을 시작했습니다.",
     "Launched the Shrimp365 farm-management platform and began expanding in Korea and overseas."),
    ("2027+", True, "동남아 진출 · 사업 확장", "Southeast Asia · expansion",
     "베트남 등 동남아 시장과 국내 양어(뱀장어 등) 시장으로 확장하고, 양식 기술·관리 플랫폼을 고도화할 계획입니다.",
     "Plan: expand into Southeast Asian markets such as Vietnam and into domestic fish farming such as eel, and advance the farming technology and management platform."),
    (None, True, "농·축산업 확장 · IPO 목표", "Agriculture and livestock · IPO goal",
     "유용미생물제제 제조시설과 인공지능 기반 솔루션을 확장하고, 농·축산업 시장 진출과 IPO를 목표로 합니다.",
     "Goal: expand probiotic manufacturing facilities and AI-based solutions, enter the agriculture and livestock markets, and go public."),
]


# ------------------------------------------------------------------ drawing
# One isometric concept drawing of a land-based shrimp tank. Pure geometry:
# no dimensions, no readings, no text. It is emitted once per page as an
# SVG <symbol id="tank"> and instanced with <use>, so the hero, the zoom
# pane and the detail views are the same drawing.
#
# Colour is driven by custom properties that inherit through <use>: each
# element group paints with --k = var(--s-<key>, ink). A host sets
# data-active="<key>" (accent) and / or class "focus" (other parts faint).
# Faces are opaque, so the tank reads as a solid box seen from above:
# nothing shows through the walls, and what is in the water is clipped to
# the opening (clip id "tankOpen").
_C, _S, _OX, _OY = 0.866, 0.5, 320, 118
DW, DH = 800, 560                     # symbol viewBox
TX, TY, TZ, WALL, WZ = 440, 240, 100, 12, 78   # tank box, wall thickness, water level


def _r(n):
    return round(n * 10) / 10


def _fmt(n):
    n = _r(n)
    return str(int(n)) if n == int(n) else str(n)


def P(x, y, z=0):
    return (_r(_OX + (x - y) * _C), _r(_OY + (x + y) * _S - z))


def _pts(a):
    return " ".join("%s,%s" % tuple(map(_fmt, P(*p))) for p in a)


def _poly(a, c="d-ln"):
    return f'<polygon class="{c}" points="{_pts(a)}"/>'


def _pl(a, c="d-ln"):
    return f'<polyline class="{c}" points="{_pts(a)}"/>'


def _tube(a):
    return _pl(a, "d-tube") + _pl(a, "d-tube-in")


def _ell(x, y, z, rad, c="d-ln"):
    cx, cy = P(x, y, z)
    return f'<ellipse class="{c}" cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(rad * 1.2247)}" ry="{_fmt(rad * 0.7071)}"/>'


def _box(x0, y0, z0, x1, y1, z1, c="d-ln d-f", c2=None):
    """The three visible faces of a box (left-front, right-front, top)."""
    c2 = c2 or c
    return (_poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], c)
            + _poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], c2)
            + _poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], c))


def _shrimp(x, y, z, flip=1, s=1.0, rot=0):
    cx, cy = P(x, y, z)
    return (f'<g transform="translate({_fmt(cx)} {_fmt(cy)}) rotate({rot}) scale({_fmt(flip * s)} {_fmt(s)})">'
            '<path class="d-ln" d="M-12,2 C-9,-6 5,-7 11,-1 C14,2 14,6 11,8 M-12,2 C-7,5 3,4 8,3 M11,8 l5,1 M11,8 l2,4.5 '
            'M-12,2 c-6,-5 -13,-5 -18,-2 M-12,2 c-6,-1 -11,1 -14,5 M-6,4 l-1.5,4 M-2,4.4 l-1.5,4 M2,4 l-1.5,4"/>'
            '<circle class="d-dot" cx="-9.5" cy="0" r="1"/></g>')


# anchor points (symbol units) the hero leader lines start from
ANCHOR = {}


def tank_symbol():
    o = ""
    wet = '<g clip-path="url(#tankOpen)">'   # anything inside the tank below the rim

    # ---- ground grid
    g = ""
    for x in range(-40, 521, 40):
        g += _pl([(x, -20, 0), (x, 340, 0)], "d-grid")
    for y in range(-20, 341, 40):
        g += _pl([(-40, y, 0), (520, y, 0)], "d-grid")
    o += f'<g class="d-base">{g}</g>'

    # ---- tank interior: back inner walls, water surface, what is in the water
    i = ""
    i += _poly([(WALL, WALL, TZ), (TX - WALL, WALL, TZ), (TX - WALL, WALL, WZ), (WALL, WALL, WZ)], "d-f2")
    i += _poly([(WALL, WALL, TZ), (WALL, TY - WALL, TZ), (WALL, TY - WALL, WZ), (WALL, WALL, WZ)], "d-f")
    i += _poly([(WALL, WALL, WZ), (TX - WALL, WALL, WZ), (TX - WALL, TY - WALL, WZ), (WALL, TY - WALL, WZ)], "d-w")
    i += _pl([(WALL, TY - WALL, WZ), (WALL, WALL, WZ), (TX - WALL, WALL, WZ)], "d-ln d-thin")
    i += _pl([(WALL, WALL, TZ), (WALL, WALL, WZ)], "d-ln d-thin")
    for x, y, ln in [(40, 40, 44), (150, 96, 56), (300, 130, 46), (96, 176, 36), (330, 40, 30)]:
        i += _pl([(x, y, WZ), (x + ln, y, WZ)], "d-ln d-faint")
    # bubbles
    for bx, by in [(150, 112), (318, 150)]:
        for z, rad, dx in [(58, 1.6, 2), (66, 2.2, -3), (73, 2.9, 2)]:
            cx, cy = P(bx, by, z)
            i += f'<circle class="d-ln d-thin" cx="{_fmt(cx + dx)}" cy="{_fmt(cy)}" r="{rad}"/>'
    s = ""
    for v in [(78, 66, 64, 1, 1.1, -8), (176, 44, 62, -1, 1.0, 6), (122, 148, 62, 1, 1.05, 8),
              (318, 96, 64, -1, 1.05, -6), (352, 160, 66, 1, 1.0, 4), (222, 112, 60, -1, 1.1, -12)]:
        s += _shrimp(*v)
    o += f'<g class="d-base">{wet}{i}<g class="d-shrimp">{s}</g></g></g>'

    # ---- 02 microbe: glyphs in the water under the dosing point
    m = ""
    for n, (x, y, z, rot) in enumerate([(205, 172, 74, 20), (228, 164, 70, -35), (252, 178, 74, 60), (264, 160, 70, 10),
                                        (214, 190, 75, -60), (246, 194, 76, -20), (190, 184, 72, 40)]):
        cx, cy = P(x, y, z)
        if n % 3 == 2:
            m += f'<circle class="d-ln" cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="2.4"/>'
        else:
            m += (f'<rect class="d-ln" x="{_fmt(cx - 4.5)}" y="{_fmt(cy - 2)}" width="9" height="4" rx="2" '
                  f'transform="rotate({rot} {_fmt(cx)} {_fmt(cy)})"/>')
    o += f'<g class="d-microbe">{wet}{m}</g></g>'

    # ---- 01 feed: pellets and ripple rings on the water
    f = ""
    for x, y, z in [(259, 51, 122), (261, 49, 110), (259, 50, 98), (260, 51, 88)]:
        cx, cy = P(x, y, z)
        f += f'<circle class="d-dot" cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="1.5"/>'
    f_wet = _ell(260, 50, WZ, 7, "d-ln d-thin") + _ell(260, 50, WZ, 14, "d-ln d-thin")
    o += f'<g class="d-feed">{wet}{f_wet}</g>{f}</g>'

    # ---- 03 water: probe hanging in the water
    w = ""
    px, py = P(375, 36, 62)
    w += _pl([(375, 36, TZ), (375, 36, 76)], "d-ln")
    w += f'<rect class="d-ln d-f" x="{_fmt(px - 3.5)}" y="{_fmt(py - 16)}" width="7" height="18" rx="2"/>'
    w += f'<path class="d-ln d-thin" d="M{_fmt(px - 8)},{_fmt(py + 7)} a8,4.6 0 0 0 16,0 M{_fmt(px - 13)},{_fmt(py + 10)} a13,7.5 0 0 0 26,0"/>'
    o += f'<g class="d-water">{wet}{w}</g></g>'

    # ---- 04 disease: sampling point on the water
    sx, sy = P(86, 188, WZ)
    o += (f'<g class="d-disease">{wet}<path class="d-ln d-thin" d="M{_fmt(sx - 7)},{_fmt(sy)} a7,4 0 1 0 14,0 a7,4 0 1 0 -14,0"/></g></g>')

    # ---- tank shell: rim and the two opaque front faces
    k = ""
    k += _poly([(0, TY, 0), (TX, TY, 0), (TX, TY, TZ), (0, TY, TZ)], "d-ln d-f")
    k += _poly([(TX, 0, 0), (TX, TY, 0), (TX, TY, TZ), (TX, 0, TZ)], "d-ln d-f2")
    rim_o = _pts([(0, 0, TZ), (TX, 0, TZ), (TX, TY, TZ), (0, TY, TZ)])
    rim_i = _pts([(WALL, WALL, TZ), (TX - WALL, WALL, TZ), (TX - WALL, TY - WALL, TZ), (WALL, TY - WALL, TZ)])
    k += (f'<path class="d-ln d-f" fill-rule="evenodd" d="M{rim_o.replace(" ", " L")} Z M{rim_i.replace(" ", " L")} Z"/>')
    # water level mark on the front face
    k += _pl([(300, TY, WZ), (372, TY, WZ)], "d-ln d-thin")
    mx, my = P(318, TY, WZ)
    k += f'<path class="d-ln d-thin" d="M{_fmt(mx - 5)},{_fmt(my - 9)} h10 l-5,8 z"/>'
    o += f'<g class="d-base">{k}</g>'

    # ---- 01 feed: post on the back wall, hopper over the water
    f = ""
    f += _tube([(280, 6, TZ), (280, 6, 184)])
    f += _pl([(280, 6, 160), (280, 30, 160)], "d-ln") + _pl([(280, 6, 178), (280, 30, 178)], "d-ln")
    f += _poly([(240, 70, 150), (280, 70, 150), (266, 56, 132), (254, 56, 132)], "d-ln d-f")
    f += _poly([(280, 70, 150), (280, 30, 150), (266, 44, 132), (266, 56, 132)], "d-ln d-f2")
    f += _box(240, 30, 150, 280, 70, 188, c2="d-ln d-f2")
    f += _poly([(246, 36, 188), (274, 36, 188), (274, 64, 188), (246, 64, 188)], "d-ln d-thin")
    o += f'<g class="d-feed">{f}</g>'
    ANCHOR["feed"] = P(260, 50, 188)

    # ---- 03 water: post, transmitter and arm above the rim
    w = ""
    w += _tube([(375, 6, TZ), (375, 6, 150)])
    w += _tube([(375, 6, 118), (375, 36, 118)])
    w += _pl([(375, 36, 118), (375, 36, TZ)], "d-ln")
    w += _box(366, 0, 150, 384, 12, 168, c2="d-ln d-f2")
    ax, ay = P(375, 6, 180)
    w += _pl([(375, 6, 168), (375, 6, 180)], "d-ln")
    w += (f'<circle class="d-dot" cx="{_fmt(ax)}" cy="{_fmt(ay)}" r="2"/>'
          f'<path class="d-ln d-thin" d="M{_fmt(ax + 6)},{_fmt(ay - 6)} a8,8 0 0 1 0,12 M{_fmt(ax + 11)},{_fmt(ay - 10)} a14,14 0 0 1 0,20"/>')
    o += f'<g class="d-water">{w}</g>'
    ANCHOR["water"] = P(384, 6, 159)

    # ---- 04 disease: sampling line, bench, PCR device, tubes
    d = ""
    x1, y1 = P(112, 310, 78)
    d += f'<path class="d-ln d-dash" d="M{_fmt(sx)},{_fmt(sy)} Q{_fmt(sx - 20)},{_fmt(sy - 56)} {_fmt(x1)},{_fmt(y1 - 6)}"/>'
    d += f'<path class="d-ln" d="M{_fmt(x1 - 4)},{_fmt(y1 - 13)} l4,7 l5,-6"/>'
    d += _pl([(40, 335, 0), (40, 335, 50)]) + _pl([(130, 335, 0), (130, 335, 50)]) + _pl([(130, 285, 0), (130, 285, 50)])
    d += _pl([(40, 335, 14), (130, 335, 14), (130, 285, 14)], "d-ln d-thin")
    d += _box(36, 281, 50, 134, 339, 55, c2="d-ln d-f2")
    d += _box(48, 293, 55, 90, 327, 76, c2="d-ln d-f2")
    d += _poly([(54, 327, 61), (72, 327, 61), (72, 327, 71), (54, 327, 71)], "d-ln d-thin")
    for x in (104, 113, 122):
        cx, cy = P(x, 312, 55)
        d += (f'<rect class="d-ln d-f" x="{_fmt(cx - 2.6)}" y="{_fmt(cy - 17)}" width="5.2" height="17" rx="2.6"/>'
              f'<path class="d-ln d-thin" d="M{_fmt(cx - 2.6)},{_fmt(cy - 8)} h5.2"/>')
    o += f'<g class="d-disease">{d}</g>'
    ANCHOR["disease"] = P(48, 310, 68)

    # ---- 02 microbe: drum and dosing hose over the front wall
    m = ""
    cx, cyT = P(230, 285, 62)
    _, cyB = P(230, 285, 0)
    rx, ry = 29.4, 17
    m += f'<path class="d-ln d-f" d="M{_fmt(cx - rx)},{_fmt(cyT)} L{_fmt(cx - rx)},{_fmt(cyB)} A{rx},{ry} 0 0 0 {_fmt(cx + rx)},{_fmt(cyB)} L{_fmt(cx + rx)},{_fmt(cyT)}"/>'
    for z in (20, 41):
        _, cy = P(230, 285, z)
        m += f'<path class="d-ln d-thin" d="M{_fmt(cx - rx)},{_fmt(cy)} A{rx},{ry} 0 0 0 {_fmt(cx + rx)},{_fmt(cy)}"/>'
    m += f'<ellipse class="d-ln d-f" cx="{_fmt(cx)}" cy="{_fmt(cyT)}" rx="{rx}" ry="{ry}"/>'
    m += f'<ellipse class="d-ln d-f" cx="{_fmt(cx)}" cy="{_fmt(cyT)}" rx="8" ry="4.6"/>'
    m += _tube([(230, 285, 62), (230, 285, 126), (230, 196, 126), (230, 196, 90)])
    dx, dy = P(230, 196, WZ)
    m += (f'<path class="d-ln d-thin" d="M{_fmt(dx - 7)},{_fmt(dy)} a7,4 0 1 0 14,0 a7,4 0 1 0 -14,0"/>'
          f'<circle class="d-dot" cx="{_fmt(dx)}" cy="{_fmt(dy - 6)}" r="1.4"/>')
    o += f'<g class="d-microbe">{m}</g>'
    ANCHOR["microbe"] = (cx, _r(cyB + ry))

    # ---- 05 data: tablet on a stand, link from the transmitter
    e = ""
    e += _ell(558, 250, 0, 13, "d-ln d-f")
    e += _tube([(558, 250, 0), (558, 250, 70)])
    e += _poly([(556, 300, 62), (560, 300, 62), (560, 300, 128), (556, 300, 128)], "d-ln d-f")
    e += _poly([(556, 200, 128), (560, 200, 128), (560, 300, 128), (556, 300, 128)], "d-ln d-f")
    e += _poly([(560, 200, 62), (560, 300, 62), (560, 300, 128), (560, 200, 128)], "d-ln d-f")

    def Q(u, z):
        return (560, 294 - u, z)
    e += _poly([Q(0, 68), Q(88, 68), Q(88, 122), Q(0, 122)], "d-ln d-thin")
    e += _pl([Q(6, 115), Q(34, 115)])
    for a0, a1 in [(6, 26), (32, 52), (58, 82)]:
        e += _poly([Q(a0, 100), Q(a1, 100), Q(a1, 109), Q(a0, 109)], "d-ln d-thin")
    e += _pl([Q(6, 74), Q(82, 74)], "d-ln d-thin")
    e += _pl([Q(6, 80), Q(18, 86), Q(30, 82), Q(42, 90), Q(54, 86), Q(66, 93), Q(82, 95)])
    x0, y0 = P(384, 6, 150)
    x1, y1 = P(560, 222, 128)
    e += (f'<path class="d-ln d-dash d-flow" d="M{_fmt(x0 + 6)},{_fmt(y0 + 6)} '
          f'C{_fmt(x0 + 62)},{_fmt(y0 + 70)} {_fmt(x1 + 54)},{_fmt(y1 - 96)} {_fmt(x1 + 2)},{_fmt(y1 - 6)}"/>')
    o += f'<g class="d-data">{e}</g>'
    ANCHOR["data"] = P(560, 206, 100)

    clip = _pts([(WALL, WALL, TZ), (TX - WALL, WALL, TZ), (TX - WALL, TY - WALL, TZ), (WALL, TY - WALL, TZ)])
    return ('  <svg class="defs" width="0" height="0" aria-hidden="true" focusable="false">'
            f'<defs><clipPath id="tankOpen"><polygon points="{clip}"/></clipPath></defs>'
            f'<symbol id="tank" viewBox="0 0 {DW} {DH}">{o}</symbol></svg>\n')


TANK_SYMBOL = tank_symbol()
VB_ALL = f"0 0 {DW} {DH}"
# 4:3 detail windows on the same drawing (zoom pane on the home page,
# detail views on the solution page)
VB = {
    "feed": "392 38 232 174",
    "microbe": "186 176 272 204",
    "water": "524 108 232 174",
    "disease": "40 140 264 198",
    "data": "480 304 296 222",
}


def tank_use(vb=VB_ALL, cls="dwg", attrs="", labelled_by=None):
    """An instance of the tank drawing. With labelled_by it is an image with
    a text alternative; otherwise it is decorative (described nearby)."""
    a11y = f'role="img" aria-labelledby="{labelled_by}"' if labelled_by else 'aria-hidden="true"'
    return (f'<svg class="{cls}" viewBox="{vb}" preserveAspectRatio="xMidYMid meet" {a11y} focusable="false"{attrs}>'
            f'<use href="#tank" width="{DW}" height="{DH}"/></svg>')


def pct(x, y):
    return _fmt(x / DW * 100), _fmt(y / DH * 100)


# ------------------------------------------------------------------ shared blocks
def hero_drawing():
    """The home-page centrepiece: the tank with five numbered callouts.
    Callouts are real <button>s laid over the drawing (positions in % of
    the drawing box), so their text keeps its size at every width and can
    be bilingual. --x/--y: desktop position, --mx/--my: small screens,
    where only the number shows and the legend below carries the text."""
    # number positions (symbol units): desktop, mobile
    pos = {
        "feed": ((760, 44), (502, 36)),
        "water": ((760, 154), (716, 150)),
        "data": ((760, 436), (716, 446)),
        "microbe": ((272.4, 452), (272.4, 448)),
        "disease": ((40, 430), (50, 176)),
    }
    mid = {  # desktop leader elbows between anchor and number
        "feed": [(ANCHOR["feed"][0], 44)],
        "water": [],
        "data": [(690, 436)],
        "microbe": [],
        "disease": [(40, ANCHOR["disease"][1])],
    }
    lines, buttons, legend = "", "", ""
    for e in ELEMENTS:
        k = e["key"]
        ax, ay = ANCHOR[k]
        (dx, dy), (mx, my) = pos[k]
        d = f"M{_fmt(ax)},{_fmt(ay)} " + " ".join(f"L{_fmt(x)},{_fmt(y)}" for x, y in mid[k] + [(dx, dy)])
        lines += (f'<g class="ld ld-{k}"><path class="ld-d" pathLength="1" d="{d}"/>'
                  f'<path class="ld-m" d="M{_fmt(ax)},{_fmt(ay)} L{_fmt(mx)},{_fmt(my)}"/>'
                  f'<circle cx="{_fmt(ax)}" cy="{_fmt(ay)}" r="2.8"/></g>')
        x, y = pct(dx, dy)
        mxp, myp = pct(mx, my)
        pressed = "true" if k == "feed" else "false"
        buttons += (f'          <button type="button" class="co co-{k}" data-el="{k}" aria-pressed="{pressed}" '
                    f'style="--x:{x};--y:{y};--mx:{mxp};--my:{myp}">'
                    f'<span class="n">{e["no"]}</span><span class="tx"><b>{t(e["ko"], e["en"])}</b>'
                    f'<span class="sub">{t(e["cko"], e["cen"])}</span></span></button>\n')
        legend += (f'          <li><button type="button" data-el="{k}" aria-pressed="{pressed}">'
                   f'<span class="n">{e["no"]}</span><b>{t(e["ko"], e["en"])}</b>'
                   f'<span class="sub">{t(e["cko"], e["cen"])}</span></button></li>\n')
    svg = tank_use(labelled_by="dwgAlt").replace("</svg>", f'<g class="lds">{lines}</g></svg>')
    lx, ly = pct(*P(-14, 120, TZ))
    wx, wy = pct(*P(304, TY, WZ - 15))
    return f"""      <figure class="hero-fig" id="heroStage" data-active="feed">
        <p class="sr-only" id="dwgAlt">{t('흰다리새우 육상 양식 수조 개념도. 수조 뒤쪽 벽의 사료 공급기(01), 수조 앞 미생물제제 통과 투입 호스(02), 수조 벽의 수질 측정기(03), 수조 옆 PCR 검사대(04), 수조 앞 데이터 화면(05)의 위치를 번호로 표시했습니다.',
                 'Concept drawing of a land-based whiteleg shrimp tank. Numbers mark the feeder on the back wall (01), the microbial-agent drum and dosing hose in front (02), the water-quality sensor on the wall (03), the PCR test bench beside the tank (04) and the data screen in front (05).')}</p>
        <div class="stage">
          {svg}
          <span class="dlab dlab-tank" style="--x:{lx};--y:{ly}" aria-hidden="true">{t('흰다리새우 사육수조 (육상)', 'Shrimp rearing tank (land-based)')}</span>
          <span class="dlab dlab-water" style="--x:{wx};--y:{wy}" aria-hidden="true">{t('수면', 'Water level')}</span>
{buttons}        </div>
        <div class="tblock">
          <span class="k">{t('도면 구분', 'Drawing type')}</span><span class="v">{t('개념도 · 축척 없음', 'Concept drawing · not to scale')}</span>
          <span class="w">{t('흰다리새우 육상 양식 수조와 다섯 요소. 실제 설비 구성은 양식장마다 다릅니다.', 'A land-based whiteleg shrimp tank and the five elements. Actual equipment layouts differ from farm to farm.')}</span>
        </div>
        <ol class="legend" id="legend">
{legend}        </ol>
      </figure>
"""


def dim_strip(items, cls=""):
    """Figures on a dimension line. items: [(value, unit ko, unit en, label ko, label en)]"""
    segs = ""
    for val, uko, uen, lko, len_ in items:
        unit = f'<i class="pc">{uko}</i>' if uko == uen else f'<i>{t(uko, uen)}</i>'
        segs += (f'        <div class="seg"><div class="fig">{val}{unit}</div>'
                 f'<div class="rule" aria-hidden="true"></div><strong>{t(lko, len_)}</strong></div>\n')
    return f'      <div class="dim dim-{len(items)}{cls}">\n{segs}      </div>\n'


def result_note():
    return f'      <p class="note">{t(RESULT_NOTE_KO, RESULT_NOTE_EN)}</p>\n'


def fig_rows(items):
    """Figures as a hairline list (label left, value right)."""
    rows = ""
    for val, uko, uen, lko, len_ in items:
        unit = f'<i class="pc">{uko}</i>' if uko == uen else f'<i>{t(uko, uen)}</i>'
        rows += f'        <li><span class="fl">{t(lko, len_)}</span><span class="fdots" aria-hidden="true"></span><span class="fv">{val}{unit}</span></li>\n'
    return f'      <ul class="figs">\n{rows}      </ul>\n'


def kv(rows, cls="kv"):
    """Hairline definition list. rows: [(label ko, label en, value ko, value en)]"""
    body = "".join(f"          <dt>{t(lk, le)}</dt><dd>{t(vk, ve) if vk != ve else vk}</dd>\n" for lk, le, vk, ve in rows)
    return f'        <dl class="{cls}">\n{body}        </dl>\n'


_DAYS = [(f"{d}일", f"Day {d}") for d in range(1, 8)]


def week_chart():
    """One week of the monitoring rhythm. Which day the PCR test and the
    report fall on is an example only (said under the chart)."""
    head = '<div class="wl" role="columnheader"><span class="sr-only">' + t("항목", "Item") + "</span></div>" + "".join(
        f'<div role="columnheader">{t(ko, en)}</div>' for ko, en in _DAYS)
    three = ('<div role="cell"><span class="t3" aria-hidden="true"><i></i><i></i><i></i></span>'
             f'<span class="sr-only">{t("3회", "3 times")}</span></div>')
    empty = '<div role="cell"></div>'
    pcr = f'<div role="cell"><span class="mk" aria-hidden="true"></span><span class="sr-only">{t("검사 1회", "1 test")}</span></div>'
    rep = f'<div role="cell"><span class="mk sq" aria-hidden="true"></span><span class="sr-only">{t("리포트 1회", "1 report")}</span></div>'
    return f"""      <div class="week" role="table" {al("일주일 관리 주기", "One week of monitoring")}>
        <div class="wrow whead" role="row">{head}</div>
        <div class="wrow" role="row"><div class="wl" role="rowheader"><b>{t('수질 측정', 'Water measurement')}</b><span>{t('수온 · pH · 용존산소 등, 매일 3회', 'Temperature · pH · dissolved oxygen and more, 3× a day')}</span></div>{three * 7}</div>
        <div class="wrow" role="row"><div class="wl" role="rowheader"><b>{t('PCR 검사', 'PCR test')}</b><span>{t('급성간췌장괴사병 · 흰반점바이러스 등, 주 1회', 'AHPND · white-spot virus and others, weekly')}</span></div>{empty * 3}{pcr}{empty * 3}</div>
        <div class="wrow" role="row"><div class="wl" role="rowheader"><b>{t('주간 리포트', 'Weekly report')}</b><span>Shrimp365</span></div>{empty * 6}{rep}</div>
      </div>
      <p class="week-key"><span><span class="t3" aria-hidden="true"><i></i><i></i><i></i></span>{t('수질 측정 3회', '3 water measurements')}</span><span><span class="mk" aria-hidden="true"></span>{t('PCR 검사', 'PCR test')}</span><span><span class="mk sq" aria-hidden="true"></span>{t('주간 리포트', 'Weekly report')}</span><span class="ex">{t('예시: 표의 검사 요일과 리포트 요일은 주기를 보여 주기 위한 것입니다.', 'Example: the test day and report day in the chart only illustrate the rhythm.')}</span></p>
"""


def _svg_t(x, y, ko, en, cls="", anchor=None):
    a = f' text-anchor="{anchor}"' if anchor else ""
    c = f" {cls}" if cls else ""
    return (f'<text class="t-ko{c}" x="{x}" y="{y}"{a}>{ko}</text>'
            f'<text class="t-en{c}" x="{x}" y="{y}"{a}>{en}</text>')


def _arw(x, y):
    return f'<path class="ln" d="M{x} {y}h24M{x + 17} {y - 6}l8 6-8 6"/>'


def dia_culiver1(alt_id):
    rods = ('<g class="ln"><rect x="24" y="48" width="17" height="6.5" rx="3.2" transform="rotate(-20 32 51)"/>'
            '<rect x="40" y="60" width="17" height="6.5" rx="3.2" transform="rotate(25 48 63)"/>'
            '<rect x="26" y="66" width="14" height="6" rx="3" transform="rotate(-50 33 69)"/></g>')
    chain = ('<g class="ln"><rect x="86" y="47" width="12" height="5.5" rx="2.7"/><rect x="99" y="47" width="12" height="5.5" rx="2.7"/>'
             '<rect x="112" y="47" width="12" height="5.5" rx="2.7"/><rect x="92" y="63" width="12" height="5.5" rx="2.7" transform="rotate(18 98 66)"/>'
             '<rect x="105" y="67" width="12" height="5.5" rx="2.7" transform="rotate(18 111 70)"/></g>')
    circles = "".join(f'<circle class="ln" cx="{cx}" cy="{cy}" r="26"/>' for cy in (58, 124) for cx in (40, 106, 172))
    dots = "".join(f'<circle cx="{cx + d}" cy="{cy}" r="1.6"/>' for cx, cy in [(172, 58), (40, 124), (106, 124), (172, 124)] for d in (-7, 0, 7))
    return (f'<svg viewBox="0 0 420 200" role="img" aria-labelledby="{alt_id}" focusable="false">'
            f'{circles}{rods}{chain}<g class="dot">{dots}</g>'
            '<text x="14" y="20">Bacillus</text><text x="92" y="20">Lactobacillus</text>'
            + _svg_t(14, 180, "6종 조합 (나머지 4종은 생략)", "Six strains (four not drawn)")
            + _arw(216, 91)
            + '<path class="ln w" d="M286 82h112v62a6 6 0 0 1-6 6H292a6 6 0 0 1-6-6z"/>'
              '<path class="ln" d="M280 52v92a12 12 0 0 0 12 12h100a12 12 0 0 0 12-12V52"/>'
              '<path class="ln thin" d="M296 92h22M332 100h30M308 112h18M352 120h26M312 132h30"/>'
            + _svg_t(342, 180, "사육수", "Rearing water", "k", "middle")
            + "</svg>")


def dia_sumshell(alt_id):
    return (f'<svg viewBox="0 0 420 200" role="img" aria-labelledby="{alt_id}" focusable="false">'
            + _svg_t(14, 24, "원료에서 사육수까지", "From raw material to rearing water")
            + '<path class="ln" d="M16 114c-4-22 8-44 30-48 20-4 38 8 42 26 3 16-6 30-22 34-10 3-18 0-26 2-8 2-12 8-18 4-4-3-5-10-6-18z"/>'
              '<path class="ln thin" d="M28 122c2-18 10-34 26-42M40 124c4-16 12-28 26-36M54 124c4-10 10-18 22-24M24 106c2-8 6-16 12-22"/>'
            + _svg_t(52, 164, "굴패각", "Oyster shell", "k", "middle")
            + _arw(102, 102)
            + '<path class="ln" d="M142 132V88a26 26 0 0 1 52 0v44z"/><path class="ln" d="M136 132h64"/>'
              '<path class="ln" d="M168 122c-9 0-13-7-10-14 2-5 6-7 6-13 5 3 6 7 6 10 2-2 3-4 3-7 6 5 8 10 7 15-1 6-6 9-12 9z"/>'
            + _svg_t(168, 164, "소성", "Calcining", "k", "middle")
            + _arw(210, 102)
            + '<path class="ln" d="M246 132c10-2 14-22 28-22s18 20 28 22z"/>'
              '<g class="dot"><circle cx="268" cy="122" r="1.2"/><circle cx="276" cy="118" r="1.2"/><circle cx="282" cy="124" r="1.2"/>'
              '<circle cx="274" cy="126" r="1.2"/><circle cx="262" cy="127" r="1.2"/><circle cx="288" cy="128" r="1.2"/>'
              '<circle cx="272" cy="102" r="1.2"/><circle cx="278" cy="94" r="1.2"/><circle cx="270" cy="86" r="1.2"/></g>'
            + _svg_t(274, 164, "분말", "Powder", "k", "middle")
            + _arw(312, 102)
            + '<path class="ln w" d="M352 98h46v28a6 6 0 0 1-6 6h-34a6 6 0 0 1-6-6z"/>'
              '<path class="ln" d="M348 76v50a10 10 0 0 0 10 10h34a10 10 0 0 0 10-10V76"/>'
              '<path class="ln thin" d="M360 108h14M378 116h14"/>'
            + _svg_t(375, 164, "pH 완충", "pH buffer", "k", "middle")
            + '<path class="ln thin" d="M14 184h392"/>'
            + "</svg>")


def dia_shrimp365(alt_id):
    side = "".join(_svg_t(18, y, ko, en, "k" if i == 0 else "") for i, (y, ko, en) in enumerate(
        [(52, "수조", "Tank"), (83, "수질", "Water"), (109, "생육", "Growth"), (135, "검사", "Tests"), (161, "리포트", "Reports")]))
    return (f'<svg viewBox="0 0 420 200" role="img" aria-labelledby="{alt_id}" focusable="false">'
            '<rect class="ln f" x="8" y="8" width="404" height="160" rx="5"/>'
            '<path class="ln" d="M8 30h404M92 30v138"/>'
            '<circle class="ln thin" cx="20" cy="19" r="3"/><circle class="ln thin" cx="31" cy="19" r="3"/>'
            '<text x="50" y="23.5">Shrimp365</text>'
            + side + '<path class="ln" d="M18 62h60"/>'
            + '<rect class="ln thin" x="104" y="40" width="94" height="42" rx="2"/><rect class="ln thin" x="206" y="40" width="94" height="42" rx="2"/>'
              '<rect class="ln thin" x="308" y="40" width="94" height="42" rx="2"/>'
            + _svg_t(112, 56, "수온", "Temp.") + '<text x="214" y="56">pH</text>' + _svg_t(316, 56, "용존산소", "DO")
            + '<path class="ln" d="M112 70h40M214 70h52M316 70h34"/>'
              '<path class="ln thin" d="M104 154h298M104 94v60"/>'
              '<path class="ln thin" d="M104 109h298M104 124h298M104 139h298" stroke-dasharray="2 4"/>'
              '<path class="ln" d="M108 136c20-8 30 4 48-4s26-16 44-10 30 14 50 6 30-18 48-14 28 12 42 8 22-10 58-12"/>'
            + _svg_t(8, 190, "화면 구성 예시 · 실제 화면과 수치가 아닙니다", "Example only · not a real screen or readings")
            + "</svg>")


# products: one list drives the home rows and the product-page sheets.
PRODUCTS = [
    dict(id="culiver-1", el="microbe", nko="컬리버 1호", nen="Culiver No.1", sub=None,
         cko="미생물제제", cen="Microbial agent", sko="양산 중", sen="In production",
         oko="새우양식용 복합 유용미생물제제입니다.",
         oen="A complex beneficial-microbe agent for shrimp farming.",
         dko="바실러스 등 유익균을 복합 조성한 새우양식용 미생물제제입니다. 사육수 수질 개선과 유해균 억제에 씁니다.",
         den="A complex beneficial-microbe agent for shrimp farming, including Bacillus. Used to improve rearing-water quality and suppress harmful bacteria.",
         dia=dia_culiver1,
         ako="컬리버 1호 구성 도식. 바실러스, 락토바실러스 등 유용미생물 6종을 조합해 사육수에 넣습니다.",
         aen="Diagram of Culiver No.1: a blend of six beneficial strains, including Bacillus and Lactobacillus, goes into the rearing water.",
         home=[("분류", "Type", "미생물제제", "Microbial agent"),
               ("구성", "Composition", "바실러스, 락토바실러스 등 6종", "Six strains incl. Bacillus and Lactobacillus"),
               ("용도", "Use", "사육수 수질 개선, 유해균 억제", "Improves rearing water, suppresses harmful bacteria"),
               ("상태", "Status", "양산 중", "In production")],
         more=[("특허", "Patents", "조성물 · 배합 특허 출원 중", "Composition and blend patents pending"),
               ("솔루션 요소", "Element", '<a href="business.html#el-microbe">02 미생물</a>', '<a href="business.html#el-microbe">02 Microbes</a>')]),
    dict(id="sumshell", el="water", nko="숨쉘", nen="SUMSHELL", sub="SUMSHELL",
         cko="수질 관리", cen="Water care", sko="양산 중", sen="In production",
         oko="굴패각 소성분말로 만든 양식장 수질 pH 완충제입니다.",
         oen="A pH buffer for farm water made from calcined oyster-shell powder.",
         dko="폐굴껍데기(굴패각 소성분말)로 만든 양식장 수질 pH 완충제입니다.",
         den="A pH buffer for farm water made from waste oyster shell (calcined oyster-shell powder).",
         dia=dia_sumshell,
         ako="숨쉘 원료 흐름 도식. 굴패각을 소성해 분말로 만들고 사육수 pH 완충에 씁니다.",
         aen="Diagram of SUMSHELL: oyster shell is calcined, made into powder and used to buffer the pH of rearing water.",
         home=[("분류", "Type", "수질 pH 완충제", "Water pH buffer"),
               ("원료", "Material", "굴패각 소성분말", "Calcined oyster-shell powder"),
               ("용도", "Use", "양식장 수질 pH 완충", "Buffers pH in farm water"),
               ("상태", "Status", "양산 중", "In production")],
         more=[("시험성적서", "Test report", "보유", "On file"),
               ("솔루션 요소", "Element", '<a href="business.html#el-water">03 수질</a>', '<a href="business.html#el-water">03 Water quality</a>')]),
    dict(id="shrimp365", el="data", nko="Shrimp365", nen="Shrimp365", sub=None,
         cko="AI · SW", cen="AI · SW", sko="운영 중", sen="Live",
         oko="수질·생육 데이터 기반의 AI 새우양식 통합관리 플랫폼입니다.",
         oen="An AI-based integrated shrimp-farm management platform built on water and growth data.",
         dko="수질·생육 데이터 기반의 AI 새우양식 통합관리 플랫폼(SaaS)입니다.",
         den="An AI-based integrated shrimp-farm management platform (SaaS) built on water and growth data.",
         dia=dia_shrimp365,
         ako="Shrimp365 화면 구성 예시 도식. 실제 화면과 수치가 아닙니다.",
         aen="Example layout of a Shrimp365 screen. Not an actual screen or readings.",
         home=[("분류", "Type", "AI 새우양식 통합관리 플랫폼", "AI shrimp-farm management platform"),
               ("제공 방식", "Delivery", "SaaS (웹 · 앱)", "SaaS (web and app)"),
               ("기반 데이터", "Built on", "수질, 생육 데이터", "Water and growth data"),
               ("상태", "Status", "운영 중", "Live")],
         more=[("리포트", "Reports", "주간 리포트", "Weekly reports"),
               ("솔루션 요소", "Element", '<a href="business.html#el-data">05 데이터</a>', '<a href="business.html#el-data">05 Data</a>')]),
]


def product_rows():
    """Home: three compact specification rows."""
    out = ""
    for i, p in enumerate(PRODUCTS, 1):
        sub = f'<span class="h3-sub t-ko">{p["sub"]}</span>' if p["sub"] else ""
        aid = f'pdia{i}'
        out += f"""        <article class="prow">
          <div>
            <div class="id"><span class="lab">{t(f'제품 {i:02d}', f'Product {i:02d}')}</span><span class="stat">{t(p['sko'], p['sen'])}</span></div>
            <h3><a href="products.html#{p['id']}">{t(p['nko'], p['nen'])}</a>{sub}</h3>
            <p class="one">{t(p['oko'], p['oen'])}</p>
          </div>
          <figure class="pdia"><p class="sr-only" id="{aid}">{t(p['ako'], p['aen'])}</p>{p['dia'](aid)}</figure>
{kv(p['home'], 'kv spec')}        </article>
"""
    return out


def news_rows(limit=None):
    """Server-rendered seed snapshot used as (a) the no-JS fallback and
    (b) instant first paint before assets/js/main.js's setupNews() fetches
    /api/news and replaces this with the live, admin-managed list.
    main.js newsRowHtml() renders the same markup."""
    out = ""
    for i, n in enumerate(NEWS[:limit]):
        out += (f'        <li data-tag="{n["tagko"]}"><a href="news.html?id=news-{i+1}">'
                f'<time datetime="{n["iso"]}">{n["date"]}</time>'
                f'<span class="ntag">{t(n["tagko"], n["tagen"])}</span>'
                f'<strong>{t(n["title"], n["titleen"])}</strong>{ARROW}</a></li>\n')
    return out


_TYPES = [("도입 상담", "Adoption consultation"), ("사업 제휴", "Business partnership"), ("투자 · IR", "Investment · IR"),
          ("제품 · 구매", "Product · Purchase"), ("채용", "Careers"), ("기타", "Other")]


def contact_form(home=False):
    """The one inquiry form (home page and contact.html). It posts JSON to
    /api/contact, which requires name, e-mail and message (api/contact.js).
    home=True is the 도입 상담 form: the inquiry type is fixed, and the
    optional 양식장 정보 line is put at the top of the message by main.js,
    because the API has no such field."""
    def fld(name, lko, len_, control, wide=False, opt=False, extra=""):
        o = f' <span class="opt">{t("선택", "optional")}</span>' if opt else ""
        w = " w" if wide else ""
        return (f'          <div class="fld{w}"><div class="fld-top"><label for="cf-{name}">{t(lko, len_)}{o}</label>{extra}</div>'
                f'{control}<p class="fld-err" id="cf-{name}-err" hidden></p></div>\n')

    name = fld("name", "이름", "Name",
               '<input id="cf-name" name="name" required maxlength="100" autocomplete="name" aria-describedby="cf-name-err">')
    email = fld("email", "이메일", "Email",
                '<input id="cf-email" type="email" name="email" required maxlength="200" autocomplete="email" inputmode="email" '
                'placeholder="회신 받을 이메일 주소" data-ph-ko="회신 받을 이메일 주소" data-ph-en="Where we should reply" aria-describedby="cf-email-err">')
    counter_max = 3800 if home else 4000
    counter = f'<span class="counter" data-counter aria-hidden="true">0 / {counter_max}</span>'
    if home:
        mid = fld("farm", "양식장 정보", "About your farm",
                  '<input id="cf-farm" name="farm" maxlength="150" autocomplete="off" placeholder="지역, 수조 수, 사육 품종 등" '
                  'data-ph-ko="지역, 수조 수, 사육 품종 등" data-ph-en="Region, number of tanks, species, etc." '
                  'data-prefix-ko="양식장 정보" data-prefix-en="Farm" aria-describedby="cf-farm-err">', wide=True, opt=True)
        mid += '          <input type="hidden" name="type" value="도입 상담">\n'
        note = t("문의 유형은 ‘도입 상담’으로 접수됩니다. 다른 문의는 <a href=\"contact.html\">문의 페이지</a>에서 보내 주세요.",
                 "This is filed as an ‘Adoption consultation’ inquiry. For anything else, use the <a href=\"contact.html\">contact page</a>.")
        bko, ben = "도입 상담 신청", "Request a consultation"
        label = al("도입 상담 문의", "Adoption consultation inquiry")
    else:
        opts = "".join(f'<option value="{ko}" data-ko="{ko}" data-en="{en}">{ko}</option>' for ko, en in _TYPES)
        mid = fld("company", "회사·소속", "Company",
                  '<input id="cf-company" name="company" maxlength="120" autocomplete="organization" aria-describedby="cf-company-err">', opt=True)
        # native <option> can't hold t-ko/t-en spans; value stays the fixed
        # Korean string (matched by prefillFromQuery and read by the mail),
        # main.js swaps the displayed label from data-ko/data-en
        mid += fld("type", "문의 유형", "Inquiry type", f'<select id="cf-type" name="type">{opts}</select>')
        note = t("이름, 이메일, 내용은 꼭 적어 주세요.", "Name, email and message are required.")
        bko, ben = "문의 보내기", "Send inquiry"
        label = al("문의", "Inquiry")
    msg = fld("message", "문의 내용", "Message",
              f'<textarea id="cf-message" name="message" rows="4" required maxlength="{counter_max}" aria-describedby="cf-message-err"></textarea>',
              wide=True, extra=counter)
    return f"""      <div class="form-wrap" data-contact>
        <form class="form" data-contact-form {label}>
          <input type="text" name="_gotcha" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
{name}{email}{mid}{msg}          <div class="form-end">
            <p class="form-note">{note}</p>
            <button class="btn" type="submit">{t(bko, ben)} {ARROW}</button>
          </div>
          <p class="form-error" role="alert" hidden></p>
          <noscript><p class="form-note">{t('문의 폼을 보내려면 JavaScript가 필요합니다.', 'Sending this form needs JavaScript.')}</p></noscript>
        </form>
        <div class="form-sent" tabindex="-1" hidden>
          <h3>{t('문의가 접수되었습니다', 'Your inquiry has been received')}</h3>
          <p>{t('보내신 문의가 컬리버에 전달되었습니다.', 'Your message has been sent to CULIVER.')}</p>
          <button class="tlink" type="button" data-form-reset>{t('새 문의 작성', 'Write another inquiry')}</button>
        </div>
      </div>
"""


def ask(sec_id, hko, hen, pko, pen, href, bko, ben, band=True):
    """Closing block of a page: one question, one sentence, one action."""
    cls = "sec band" if band else "sec"
    return f"""  <section id="{sec_id}" class="{cls}">
    <div class="wrap ask">
      <div>
        <h2>{t(hko, hen)}</h2>
        <p class="lead">{t(pko, pen)}</p>
      </div>
      <a class="btn" href="{href}">{t(bko, ben)} {ARROW}</a>
    </div>
  </section>
"""


SITE = "컬리버 CULIVER"
SITE_EN = "CULIVER"
# file: (title ko, title en, description)
TITLES = {
    "index.html": (f"흰다리새우 육상 양식 통합 솔루션 | {SITE}", f"Integrated solution for land-based whiteleg shrimp farming | {SITE_EN}",
                   "컬리버(CULIVER)는 흰다리새우 육상 양식에 필요한 사료, 미생물제제, 수질 관리, 질병 검사, 데이터 플랫폼을 함께 공급합니다."),
    "about.html": (f"회사소개 | {SITE}", f"About | {SITE_EN}", "컬리버(CULIVER) 회사 소개, 연혁, 회사 개요. 대표이사 정석, 2024년 설립, 본사 전남 순천."),
    "business.html": (f"솔루션 | {SITE}", f"Solution | {SITE_EN}", "사료·미생물·수질·질병·데이터 다섯 가지를 하나로 묶은 컬리버의 흰다리새우 육상 양식 통합 솔루션."),
    "products.html": (f"제품 | {SITE}", f"Products | {SITE_EN}", "미생물제제 컬리버 1호, 굴패각 소성분말로 만든 pH 완충제 숨쉘, 양식 관리 플랫폼 Shrimp365."),
    "sustainability.html": (f"지속가능경영 | {SITE}", f"Sustainability | {SITE_EN}", "컬리버 사업 자료의 생존율·수질·미생물 비용 수치와, 폐굴껍데기로 만든 pH 완충제 숨쉘을 소개합니다."),
    "ir.html": (f"투자정보 | {SITE}", f"Investors | {SITE_EN}", "컬리버(CULIVER)의 시장, 성장 계획과 매출 목표, 인증 현황, IR 문의 안내."),
    "newsroom.html": (f"뉴스룸 | {SITE}", f"Newsroom | {SITE_EN}", "컬리버(CULIVER)의 보도자료와 소식을 전합니다."),
    "news.html": (f"뉴스룸 | {SITE}", f"Newsroom | {SITE_EN}", "컬리버(CULIVER)의 보도자료와 소식을 전합니다."),
    "careers.html": (f"채용 | {SITE}", f"Careers | {SITE_EN}", "컬리버(CULIVER) 채용 안내. 현재 진행 중인 공고는 없으며, 채용 문의는 문의 폼으로 받습니다."),
    "contact.html": (f"문의 | {SITE}", f"Contact | {SITE_EN}", "도입 상담, 사업 제휴, 투자·IR, 제품·구매, 채용 등 컬리버(CULIVER)에 문의하세요."),
}


def write(name, body, active=None, tank=False):
    title, title_en, desc = TITLES[name]
    html = (
        head(title, title_en, desc, name)
        + '<body data-lang="ko">\n'
        + LANG_RESTORE_SCRIPT
        + "\n"
        + header(active)
        + mobile_menu(active)
        + '\n  <main id="main">\n'
        + (TANK_SYMBOL if tank else "")
        + body
        + "  </main>\n\n"
        + footer()
    )
    with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", name, f"({len(html)} bytes)")


# ================================================================= HOME
def _el_rows():
    out = ""
    for e in ELEMENTS:
        meta = ""
        if e["meta"]:
            meta = '            <p class="meta">' + "".join(
                f'<span>{t(lk, le)}<b>{t(vk, ve) if vk != ve else vk}</b></span>' for lk, le, vk, ve in e["meta"]) + "</p>\n"
        out += f"""          <div class="elrow" data-el="{e['key']}">
            <h3><button type="button" class="elbtn" aria-pressed="{'true' if e['key'] == REST else 'false'}" aria-controls="pane"><span class="n">{e['no']}</span><span class="nm">{t(e['ko'], e['en'])}</span><small>{t(e['tko'], e['ten'])}</small></button></h3>
            <p>{t(e['sko'], e['sen'])}</p>
{meta}          </div>
"""
    return out


REST = "water"  # the explorer's resting state: 03 수질, already zoomed (no JS needed)
_pane_caps = (f'<span data-cap="all" hidden><b>{t("전체", "Whole tank")}</b>{t("개념도 · 축척 없음", "Concept drawing · not to scale")}</span>'
              + "".join(f'<span data-cap="{e["key"]}"{"" if e["key"] == REST else " hidden"}><b>{e["no"]} {t(e["ko"], e["en"])}</b>{t("확대 · 개념도", "Detail · concept drawing")}</span>'
                        for e in ELEMENTS))
_vb_attrs = f' id="zoomSvg" data-vb-all="{VB_ALL}"' + "".join(f' data-vb-{k}="{v}"' for k, v in VB.items())

PROBLEMS = [
    ("‘감’에 의존하는 관리", "Managed by feel",
     "양식은 오랫동안 ‘감’에 의존해 왔습니다. 표준 공정과 데이터가 필요합니다.",
     "Farming has long been run by feel. It needs a standard process and data."),
    ("늦게 발견되는 질병", "Disease found late",
     "급성간췌장괴사병, 흰반점바이러스 같은 질병은 일찍 찾을수록 대응할 수 있습니다.",
     "Diseases such as AHPND and white-spot virus can be dealt with only when they are found early."),
    ("수질과 유해균", "Water quality and harmful bacteria",
     "사육수 수질을 유지하고 유해균을 억제해야 하며, 약품 의존도 줄여야 합니다.",
     "Rearing water has to be kept in condition, harmful bacteria suppressed, and reliance on chemicals reduced."),
]
_problems = "".join(f'          <li><h3>{t(ko, en)}</h3><p>{t(dko, den)}</p></li>\n' for ko, en, dko, den in PROBLEMS)


def product_brief():
    """Home: the three products as one line each with a small diagram. Specifications live on products.html."""
    out = ""
    for i, p in enumerate(PRODUCTS, 1):
        aid = f'pb{i}'
        out += (f'        <li><figure class="pdia"><p class="sr-only" id="{aid}">{t(p["ako"], p["aen"])}</p>{p["dia"](aid)}</figure>'
                f'<h3><a href="products.html#{p["id"]}">{t(p["nko"], p["nen"])}</a></h3>'
                f'<p>{t(p["oko"], p["oen"])}</p>'
                f'<span class="stat">{t(p["cko"], p["cen"])} · {t(p["sko"], p["sen"])}</span></li>\n')
    return out


def _fx(item, cls):
    val, uko, uen, lko, len_ = item
    unit = f'<i class="pc">{uko}</i>' if uko == uen else f'<i>{t(uko, uen)}</i>'
    return f'<div class="{cls}"><div class="bign">{val}{unit}</div><strong>{t(lko, len_)}</strong></div>'


home = f"""  <section class="hero hero-home" id="top">
    <div class="wrap">
      <div class="hero-grid">
        <div class="hero-copy">
          <h1>{t('흰다리새우 육상 양식,<br><b>폐사를 줄이는</b> <span class="nb">통합 솔루션</span>', 'An integrated solution that <b>cuts losses</b> in <span class="nb">land<span class="hy">-</span>based</span> whiteleg shrimp farming')}</h1>
          <div class="hero-side">
          <p class="hero-lead">{t('컬리버는 사료, 미생물, 수질, 질병, 데이터 다섯 요소를 표준 공정으로 묶어 공급합니다.',
                                  'CULIVER supplies feed, microbes, water quality, disease testing and data as one standard process.')}</p>
          <div class="hero-act">
            <a class="btn" href="#consult">{t(CTA_KO, CTA_EN)} {ARROW}</a>
            <a class="tlink" href="#problem">{t('왜 필요한지 보기', 'Why it is needed')}</a>
          </div>
          </div>
        </div>
{hero_drawing()}      </div>
    </div>
  </section>

  <section class="sec band" id="problem">
    <div class="wrap">
      <div class="pb">
        <div>
          <h2>{t('흰다리새우 양식은 <b>왜 어려운가</b>', 'Why whiteleg shrimp farming <b>is hard</b>')}</h2>
          <div class="pb-fig">
            <div class="bign">10<i class="pc">%</i></div>
            <strong>{t('국내 새우 자급률', 'Domestic shrimp self-sufficiency')}</strong>
            <p class="note">{t(RESULT_NOTE_KO, RESULT_NOTE_EN)}</p>
          </div>
        </div>
        <ul class="pb-list">
{_problems}        </ul>
      </div>
    </div>
  </section>

  <section class="sec" id="elements">
    <div class="wrap">
{sec_head('다섯 요소를 <b>하나의 공정</b>으로 관리합니다', 'Five elements managed as <b>one process</b>',
          '항목을 누르면 같은 도면에서 그 부분을 확대해 보여 줍니다.',
          'Select an item to zoom into that part of the same drawing.')}      <div class="sys-grid">
        <div class="pane" id="pane" data-active="{REST}">
          {tank_use(vb=VB[REST], labelled_by="paneCap", attrs=_vb_attrs)}
          <p class="pane-cap lab" id="paneCap" aria-live="polite">{_pane_caps}</p>
          <button class="pane-all" type="button" id="paneAll" hidden>{t('전체 보기', 'Whole tank')}</button>
        </div>
        <div>
          <div class="els" id="els">
{_el_rows()}          </div>
          <p class="after"><a class="tlink" href="business.html">{t('솔루션 자세히 보기', 'More on the solution')}</a></p>
        </div>
      </div>
    </div>
  </section>

  <section class="sec band" id="products">
    <div class="wrap">
{sec_head('여기에 쓰는 제품은 <b>세 가지</b>입니다', '<b>Three products</b> go into it',
          '컬리버 1호와 숨쉘은 양산 중이고, Shrimp365는 운영 중입니다.',
          'Culiver No.1 and SUMSHELL are in production, and Shrimp365 is live.')}      <ul class="pbrief">
{product_brief()}      </ul>
      <p class="after"><a class="tlink" href="products.html">{t('제품 규격 보기', 'See product specifications')}</a></p>
    </div>
  </section>

  <section class="sec deep" id="monitoring">
    <div class="wrap">
{sec_head('매일 세 번 재고, <b>매주 한 번</b> 검사합니다', 'Measured three times a day, <b>tested once a week</b>',
          '수질 측정과 PCR 검사는 횟수를 정해 두고 합니다. 수질·생육 데이터는 Shrimp365에서 관리하고, 주간 리포트로 문제를 조기에 파악합니다.',
          'Water measurement and PCR testing follow a set frequency. Water and growth data are managed on Shrimp365, and weekly reports catch problems early.')}{week_chart()}      <div class="mon-foot">
        <p class="flow"><span>{t('수질 측정', 'Water measurement')}</span>{ARROW}<span>Shrimp365</span>{ARROW}<span>{t('주간 리포트', 'Weekly report')}</span>{ARROW}<span>{t('문제 조기 파악', 'Problems found early')}</span></p>
        <p><a class="tlink" href="business.html#cycle">{t('측정 · 검사 주기 자세히 보기', 'More on the measurement and test schedule')}</a></p>
      </div>
    </div>
  </section>

  <section class="sec" id="effects">
    <div class="wrap">
      <h2>{t('도입으로 기대하는 <b>효과</b>', 'The <b>effect</b> to expect')}</h2>
      <div class="fx">
        {_fx(RESULTS[0], "fx-main")}
        <div class="fx-side">
          {_fx(RESULTS[1], "fx-sub")}
          {_fx(RESULTS[2], "fx-sub")}
        </div>
      </div>
      <div class="fx-foot">
        <p class="note">{t(RESULT_NOTE_KO, RESULT_NOTE_EN)}</p>
        <div class="fx-act">
          <a class="tlink" href="business.html#results">{t('수치 자세히 보기', 'More on the figures')}</a>
          <a class="btn" href="#consult">{t(CTA_KO, CTA_EN)} {ARROW}</a>
        </div>
      </div>
    </div>
  </section>

  <section class="sec band" id="company">
    <div class="wrap">
      <div class="co-grid">
        <div>
          <h2>{t('2024년 <b>순천</b>에서 시작했습니다', 'Started in <b>Suncheon</b> in 2024')}</h2>
          <p class="lead">{t('컬리버는 2024년에 설립한 회사이고 본사는 전남 순천시에 있습니다. 흰다리새우 육상 양식에 쓰는 미생물제제, pH 완충제, 데이터 플랫폼을 공급합니다.',
                             'CULIVER was founded in 2024 and is headquartered in Suncheon, Jeonnam. It supplies a microbial agent, a pH buffer and a data platform for land-based whiteleg shrimp farming.')}</p>
          <p class="links"><a class="tlink" href="about.html">{t('회사소개', 'About')}</a><a class="tlink" href="ir.html">{t('투자정보', 'Investors')}</a></p>
        </div>
        <div>
          <p class="lab">{t('인증 · 지식재산', 'Certifications · IP')}</p>
          <ul class="hl">
            <li>TIPS <span>{t('선정', 'Selected')}</span></li>
            <li>{t('기업부설연구소', 'Corporate R&amp;D lab')} <span>{t('설립', 'Established')}</span></li>
            <li>{t('벤처기업', 'Venture firm')} <span>{t('확인', 'Certified')}</span></li>
            <li>Shrimp365 <span>{t('상표', 'Trademark')}</span></li>
            <li>{t('아쿠아포닉스', 'Aquaponics')} <span>{t('특허', 'Patent')}</span></li>
          </ul>
          <p class="after"><a class="tlink" href="ir.html#credentials">{t('인증 · 실적 전체 보기', 'See all credentials')}</a></p>
        </div>
      </div>
    </div>
  </section>

  <section class="sec" id="news">
    <div class="wrap">
      <div class="news-head"><h2>{t('소식', 'News')}</h2><a class="tlink" href="newsroom.html">{t('뉴스룸 전체 보기', 'All news')}</a></div>
      <ul class="nl" id="newsPreview">
{news_rows(3)}      </ul>
    </div>
  </section>

  <section class="sec band" id="consult">
    <div class="wrap">
      <div class="ask-grid">
        <div>
          <h2>{t('우리 양식장에도 쓸 수 있는지 <b>물어보세요</b>', 'Ask whether it would work <b>on your farm</b>')}</h2>
          <p class="lead">{t('도입 절차, 일정, 비용은 이 문의 폼으로 물어보실 수 있습니다. 아래 내용을 함께 적어 주시면 문의 내용이 분명해집니다.',
                             'You can ask about the adoption steps, schedule and cost through this form. Including the details below makes your question clearer.')}</p>
          <ol class="ask-list">
            <li><span>1</span>{t('양식장 위치와 수조 규모', 'Where the farm is and how large the tanks are')}</li>
            <li><span>2</span>{t('지금 겪고 있는 문제 (폐사, 수질, 질병 등)', 'Problems you have now (mortality, water quality, disease, etc.)')}</li>
            <li><span>3</span>{t('관심 있는 제품이나 요소', 'Products or elements you are interested in')}</li>
          </ol>
        </div>
{contact_form(home=True)}      </div>
    </div>
  </section>
"""
write("index.html", home, active=None, tank=True)

# ================================================================= SOLUTION (business.html)
# Each fact is explained once, in the five detail rows. There is no
# adoption procedure / schedule / price here because the company has not
# supplied one: that block only points to the inquiry form.
_mpos = {"feed": (502, 40), "water": (712, 150), "data": (712, 446), "microbe": (272.4, 446), "disease": (52, 178)}
_lay_lines = "".join(
    f'<g class="ld"><path d="M{_fmt(ANCHOR[k][0])},{_fmt(ANCHOR[k][1])} L{_fmt(x)},{_fmt(y)}"/>'
    f'<circle cx="{_fmt(ANCHOR[k][0])}" cy="{_fmt(ANCHOR[k][1])}" r="2.8"/></g>' for k, (x, y) in _mpos.items())
_lay_badges = "".join(
    '          <a class="badge" href="#el-{k}" style="--x:{x};--y:{y}"><span class="n">{no}</span><span class="sr-only">{nm}</span></a>\n'.format(
        k=e["key"], x=pct(*_mpos[e["key"]])[0], y=pct(*_mpos[e["key"]])[1], no=e["no"], nm=t(e["ko"], e["en"])) for e in ELEMENTS)
_lay_legend = "".join(
    f'<li><a href="#el-{e["key"]}"><span class="no">{e["no"]}</span>{t(e["ko"], e["en"])}</a></li>' for e in ELEMENTS)


def _detail_rows():
    out = ""
    for e in ELEMENTS:
        out += f"""        <article class="det" id="el-{e['key']}">
          <figure class="pane focus" data-active="{e['key']}">
            {tank_use(VB[e['key']])}
            <figcaption class="pane-cap lab"><span><b>{t('상세', 'Detail')} {e['no']}</b>{t('개념도 · 축척 없음', 'Concept drawing · not to scale')}</span></figcaption>
          </figure>
          <div class="det-body">
            <h3><span class="n">{e['no']}</span>{t(e['ko'], e['en'])}</h3>
            <p>{t(e['fko'], e['fen'])}</p>
{kv(e['spec'])}          </div>
        </article>
"""
    return out


business = (
    page_hero("솔루션", "Solution",
              "사료부터 데이터까지 <b>다섯 가지</b>를 함께 공급합니다", "<b>Five elements</b>, from feed to data, supplied together",
              "프리미엄 사료, 복합 유용미생물, 질병 조기진단, 수질 데이터 관리를 하나로 묶었습니다.",
              "Premium feed, complex probiotics, early disease diagnosis and data-based water management in one system.",
              index=[("#problem", "솔루션 개요", "Overview"), ("#elements", "다섯 가지 요소", "Five elements"),
                     ("#cycle", "측정 · 검사 주기", "Measurement and test schedule"), ("#results", "수치", "Figures"),
                     ("#adoption", "도입 문의", "Asking about adoption")])
    + f"""  <section id="problem" class="sec">
    <div class="wrap">
      <div class="two">
        <div class="prose">
          <h2>{t('흰다리새우 폐사, 어떻게 줄이나', 'How to lose fewer shrimp')}</h2>
          <p>{t('컬리버는 흰다리새우 육상 양식의 5대 요소(사료·미생물·수질·질병·데이터)를 표준화한 통합 솔루션 기업입니다. ‘감’에 의존하던 양식을 데이터 기반 표준 공정으로 바꿉니다.',
                'CULIVER is an integrated-solution company that standardizes the five elements of land-based whiteleg shrimp farming: feed, microbes, water, disease and data. It turns farming by feel into a data-based standard process.')}</p>
          <p>{t('유용미생물로 사육수 수질을 개선하고 유해균을 억제하며, 급성간췌장괴사병·흰반점바이러스 같은 질병은 조기에 진단합니다. 다섯 가지 요소를 한 회사에서 제공합니다.',
                'Probiotics improve the rearing water and suppress harmful bacteria, and diseases such as AHPND and white-spot virus are diagnosed early. One company supplies all five elements.')}</p>
        </div>
        <figure class="layout">
          <p class="sr-only" id="layAlt">{t('수조 배치도. 사료 공급기, 미생물제제 통, 수질 측정기, PCR 검사대, 데이터 화면이 수조 안팎에 놓인 자리를 01부터 05까지 번호로 표시했습니다.',
                                           'Layout of the tank. Numbers 01 to 05 mark where the feeder, the microbial-agent drum, the water-quality sensor, the PCR test bench and the data screen sit in and around the tank.')}</p>
          <div class="stage">
            {tank_use(labelled_by="layAlt").replace("</svg>", f'<g class="lds lds-static">{_lay_lines}</g></svg>')}
{_lay_badges}          </div>
          <figcaption>
            <ol class="lay-legend">{_lay_legend}</ol>
            <p class="lab">{t('배치도 · 개념도 · 축척 없음. 실제 설비 구성은 양식장마다 다릅니다.', 'Layout · concept drawing · not to scale. Actual equipment layouts differ from farm to farm.')}</p>
          </figcaption>
        </figure>
      </div>
    </div>
  </section>

  <section id="elements" class="sec sec-top">
    <div class="wrap">
{sec_head('요소마다 무엇을 하나', 'What each element does',
          '위 배치도의 번호 순서대로, 같은 도면에서 해당 부분만 확대했습니다.',
          'In the order of the numbers above, each view enlarges one part of the same drawing.')}      <div class="dets">
{_detail_rows()}      </div>
    </div>
  </section>

  <section id="cycle" class="sec band">
    <div class="wrap">
{sec_head('측정과 검사는 정해진 주기로 합니다', 'Measurement and testing follow a set schedule',
          '수질은 매일 3회 측정하고, PCR 검사는 주 1회 합니다. 수질·생육 데이터는 Shrimp365에서 관리하고, 주간 리포트로 문제를 조기에 파악합니다.',
          'Water is measured three times a day and the PCR test is run weekly. Water and growth data are managed on Shrimp365, and weekly reports catch problems early.')}{week_chart()}    </div>
  </section>

  <section id="results" class="sec">
    <div class="wrap">
      <div class="two two-figs">
        <div>
          <h2>{t('어떤 수치가 나왔나', 'The figures')}</h2>
{result_note()}        </div>
        <div>
{fig_rows(RESULTS)}        </div>
      </div>
    </div>
  </section>

  <section class="sec sec-tight">
    <div class="wrap">
      <h2 class="h-sm">{t('함께 보면 좋은 내용', 'Related')}</h2>
      <ul class="nl">
        <li><a href="products.html"><span class="ntag">{t('제품', 'Products')}</span><strong>{t('컬리버 1호 · 숨쉘 · Shrimp365', 'Culiver No.1 · SUMSHELL · Shrimp365')}</strong>{ARROW}</a></li>
        <li><a href="news.html?id=news-1"><span class="ntag">{t('소식', 'News')}</span><strong>{t(NEWS[0]['title'], NEWS[0]['titleen'])}</strong>{ARROW}</a></li>
      </ul>
    </div>
  </section>

"""
    + ask("adoption", "도입 절차는 어떻게 되나", "How does adoption work?",
          "도입 절차, 일정, 비용은 문의 폼으로 물어보실 수 있습니다.", "You can ask about the adoption steps, schedule and cost through the inquiry form.",
          ADOPT_HREF, "도입 상담 문의", "Ask about adoption")
)
write("business.html", business, active="business.html", tank=True)

# ================================================================= PRODUCTS
def _product_sheets():
    out = ""
    for i, p in enumerate(PRODUCTS, 1):
        aid = f"psheet{i}"
        sub = f' <span class="h2-sub t-ko">{p["sub"]}</span>' if p["sub"] else ""
        out += f"""  <section id="{p['id']}" class="sec psheet">
    <div class="wrap">
      <div class="ps-head">
        <p class="id"><span class="lab">{t(f'제품 {i:02d}', f'Product {i:02d}')}</span><span class="lab">{t(p['cko'], p['cen'])}</span><span class="stat">{t(p['sko'], p['sen'])}</span></p>
        <h2>{t(p['nko'], p['nen'])}{sub}</h2>
      </div>
      <div class="ps-grid">
        <figure class="pane pdia pdia-lg">
          <p class="sr-only" id="{aid}">{t(p['ako'], p['aen'])}</p>
          {p['dia'](aid)}
          <figcaption class="pane-cap lab"><span><b>{t('도식', 'Diagram')} {i:02d}</b>{t('축척 없음', 'Not to scale')}</span></figcaption>
        </figure>
        <div>
          <p class="ps-desc">{t(p['dko'], p['den'])}</p>
{kv(p['home'][:-1] + p['more'][:1] + p['home'][-1:] + p['more'][1:])}        </div>
      </div>
    </div>
  </section>

"""
    return out


_fit_rows = "".join(
    f'            <li><a href="#{p["id"]}">{t(p["nko"], p["nen"])}</a> <span>{EL[p["el"]]["no"]} {t(EL[p["el"]]["ko"], EL[p["el"]]["en"])}</span></li>\n'
    for p in PRODUCTS)

products = (
    page_hero("제품", "Products",
              "제품 <b>세 가지</b>와 쓰임", "<b>Three products</b> and what they are for",
              "미생물제제 컬리버 1호, pH 완충제 숨쉘, 양식 관리 플랫폼 Shrimp365. 컬리버 1호와 숨쉘은 양산 중이고, Shrimp365는 운영 중입니다.",
              "Culiver No.1 microbial agent, SUMSHELL pH buffer, and the Shrimp365 farm-management platform. Culiver No.1 and SUMSHELL are in production, and Shrimp365 is live.",
              index=[("#culiver-1", "컬리버 1호", "Culiver No.1"), ("#sumshell", "숨쉘", "SUMSHELL"), ("#shrimp365", "Shrimp365", "Shrimp365"),
                     ("#fit", "솔루션에서 쓰이는 요소", "Where they fit in the solution"), ("#buy", "구매 문의", "How to buy")])
    + _product_sheets()
    + f"""  <section id="fit" class="sec band">
    <div class="wrap">
      <div class="two">
        <div class="prose">
          <h2>{t('세 제품은 솔루션의 어느 요소에 쓰이나', 'Where each product fits in the solution')}</h2>
          <p>{t('세 제품은 컬리버 통합 솔루션의 다섯 가지 요소 가운데 미생물, 수질, 데이터에 해당합니다. 도면에서 진하게 그린 부분입니다.',
                "The three products cover the microbes, water and data elements among the five in CULIVER's integrated solution. They are the parts drawn in dark lines.")}</p>
          <ul class="hl">
{_fit_rows}          </ul>
          <p class="after"><a class="tlink" href="business.html#elements">{t('다섯 가지 요소 보기', 'See the five elements')}</a></p>
        </div>
        <figure class="layout fit-fig">
          <p class="sr-only" id="fitAlt">{t('수조 개념도. 미생물(02), 수질(03), 데이터(05) 요소를 진한 선으로, 나머지는 옅은 선으로 그렸습니다.',
                                           'Concept drawing of the tank. The microbe (02), water (03) and data (05) elements are in dark lines; the rest is faint.')}</p>
          <div class="stage fit">{tank_use(labelled_by="fitAlt")}</div>
          <figcaption><p class="lab">{t('개념도 · 축척 없음', 'Concept drawing · not to scale')}</p></figcaption>
        </figure>
      </div>
    </div>
  </section>

"""
    + ask("buy", "제품은 어떻게 구매하나", "How to buy",
          "규격, 사용량, 가격, 구매 방법은 문의 폼으로 물어보실 수 있습니다.",
          "You can ask about specifications, dosage, pricing and how to order through the inquiry form.",
          PRODUCT_HREF, "제품 · 구매 문의", "Product inquiry", band=False)
)
write("products.html", products, active="products.html", tank=True)

# ================================================================= ABOUT
_tl = ""
for _y, _plan, _tk, _te, _dk, _de in HISTORY:
    _label = _y if _y else t("비전", "Vision")
    _tag = f'<span class="tl-tag">{t("계획", "Plan")}</span>' if _plan else ""
    _tl += (f'        <li class="tl-i{" plan" if _plan else ""}"><p class="tl-y">{_label}{_tag}</p>'
            f'<h3>{t(_tk, _te)}</h3><p>{t(_dk, _de)}</p></li>\n')

about = (
    page_hero("회사소개", "About",
              "컬리버를 소개합니다", "About CULIVER",
              "흰다리새우 육상 양식 통합 솔루션 기업. 2024년 설립, 본사 전남 순천.",
              "An integrated-solution company for land-based whiteleg shrimp farming. Founded in 2024, headquartered in Suncheon, Jeonnam.",
              index=[("#company", "어떤 회사인가", "What CULIVER does"),
                     ("#history", "연혁", "History"), ("#overview", "회사 개요", "At a glance")])
    + f"""  <section id="company" class="sec">
    <div class="wrap">
      <div class="two two-text">
        <h2>{t('어떤 회사인가', 'What CULIVER does')}</h2>
        <div class="prose big">
          <p>{t('컬리버는 흰다리새우 육상 양식의 5대 요소(사료·미생물·수질·질병·데이터)를 표준화한 통합 솔루션 기업입니다. 2024년 설립, 본사 전남 순천.',
                'CULIVER is an integrated-solution company that standardizes the five elements of land-based whiteleg shrimp farming: feed, microbes, water, disease and data. Founded in 2024, headquartered in Suncheon, Jeonnam.')}</p>
          <p>{t('프리미엄 사료와 6종 복합 유용미생물, PCR 기반 질병 조기진단, Shrimp365 데이터 플랫폼으로 ‘감’에 의존하던 양식을 데이터 기반 표준 공정으로 바꿉니다.',
                'Premium feed, a 6-strain probiotic blend, PCR-based early disease diagnosis and the Shrimp365 data platform turn farming by feel into a data-based standard process.')}</p>
          <p class="after"><a class="tlink" href="business.html">{t('솔루션 보기', 'See the solution')}</a></p>
        </div>
      </div>
    </div>
  </section>

  <section id="history" class="sec band">
    <div class="wrap">
{sec_head('연혁', 'History',
          '실선은 지나온 해, 점선은 계획과 목표입니다. 점선 구간은 실적이 아닙니다.',
          'Solid lines are years already passed; dashed lines are plans and goals, not results.')}      <ol class="tl">
{_tl}      </ol>
    </div>
  </section>

  <section id="overview" class="sec">
    <div class="wrap">
      <div class="two two-text">
        <h2>{t('회사 개요', 'At a glance')}</h2>
        <dl class="kv kv-lg">
          <dt>{t('회사명', 'Company')}</dt><dd>{t('컬리버 · CULIVER', 'CULIVER')}</dd>
          <dt>{t('대표이사', 'CEO')}</dt><dd>{t('정석', 'Jeong Seok')}</dd>
          <dt>{t('설립', 'Founded')}</dt><dd>{t('2024년', '2024')}</dd>
          <dt>{t('사업', 'Business')}</dt><dd>{t('흰다리새우 육상 양식 통합 솔루션 (사료 · 유용미생물 · 수질 · 질병 진단 · 데이터)', 'Integrated solution for land-based whiteleg shrimp farming (feed · probiotics · water · disease diagnosis · data)')}</dd>
          <dt>{t('제품', 'Products')}</dt><dd><a href="products.html">{t('컬리버 1호 · 숨쉘 · Shrimp365', 'Culiver No.1 · SUMSHELL · Shrimp365')}</a></dd>
          <dt>{t('인증 · 실적', 'Credentials')}</dt><dd><a href="ir.html#credentials">{t('투자정보의 인증 · 실적 목록 보기', 'See the credentials list under Investors')}</a></dd>
          <dt>{t('본사', 'HQ')}</dt><dd>{t('전남 순천시', 'Suncheon, Jeonnam')}</dd>
          <dt>{t('홈페이지', 'Web')}</dt><dd>culiver.ai</dd>
          <dt>{t('연락처', 'Contact')}</dt><dd><a href="contact.html">{t('전화·이메일은 준비 중입니다. 문의 폼을 이용해 주세요', 'Phone and e-mail coming soon. Please use the inquiry form')}</a></dd>
        </dl>
      </div>
    </div>
  </section>
"""
)
write("about.html", about, active="about.html")

# ================================================================= SUSTAINABILITY
# Bare figures with their source label, plus the one material fact about
# SUMSHELL. No causal claims: the company material does not make them.
sustain = (
    page_hero("지속가능경영", "Sustainability",
              "지속가능경영", "Sustainability",
              "생존율·수질·미생물 비용 수치와, 폐굴껍데기로 만든 숨쉘을 소개합니다.",
              "The survival, water and microbial-cost figures, and SUMSHELL, which is made from waste oyster shell.",
              index=[("#figures", "관련 수치", "The figures"), ("#reuse", "굴 껍데기의 쓰임", "Where the oyster shell goes")])
    + f"""  <section id="figures" class="sec">
    <div class="wrap">
      <div class="two two-figs">
        <div>
          <h2>{t('관련 수치', 'The figures')}</h2>
{result_note()}        </div>
        <div>
{fig_rows(RESULTS)}        </div>
      </div>
    </div>
  </section>

  <section id="reuse" class="sec band">
    <div class="wrap">
      <div class="two">
        <div class="prose">
          <h2>{t('굴 껍데기는 어디에 쓰이나', 'Where the oyster shell goes')}</h2>
          <p>{t('숨쉘은 폐굴껍데기(굴패각 소성분말)로 만든 양식장 수질 pH 완충제입니다. 시험성적서를 보유하고 있으며 양산 중입니다.',
                'SUMSHELL is a pH buffer for farm water made from waste oyster shell (calcined oyster-shell powder). A test report is on file, and it is in production.')}</p>
{kv([('원료', 'Material', '굴패각 소성분말', 'Calcined oyster-shell powder'), ('용도', 'Use', '양식장 수질 pH 완충', 'Buffers pH in farm water'), ('상태', 'Status', '양산 중', 'In production')])}          <p class="after"><a class="tlink" href="products.html#sumshell">{t('제품 보기', 'See the product')}</a></p>
        </div>
        <figure class="pane pdia pdia-lg">
          <p class="sr-only" id="reuseAlt">{t(PRODUCTS[1]['ako'], PRODUCTS[1]['aen'])}</p>
          {dia_sumshell('reuseAlt')}
          <figcaption class="pane-cap lab"><span><b>{t('도식', 'Diagram')}</b>{t('축척 없음', 'Not to scale')}</span></figcaption>
        </figure>
      </div>
    </div>
  </section>

"""
)
write("sustainability.html", sustain, active="sustainability.html")

# ================================================================= IR / INVESTOR RELATIONS
# Market figures and credentials are from the company's IR deck. Revenue
# numbers are business-plan TARGETS and are labelled as such; filings are
# marked "준비 중" because none have been supplied.
_TARGETS = [("2025", 5.5, "5.5억", "₩0.55B"), ("2027", 58, "58억", "₩5.8B"), ("2030", 271, "271억", "₩27.1B"), ("2033", 730, "730억", "₩73B")]
_tg = "".join(
    f'        <li style="--w-n:{v / 730:.4f}"><span class="tg-y">{y}</span>'
    f'<span class="tg-track"><span class="tg-line" aria-hidden="true"></span><span class="tg-v">{t(ko, en)}</span></span>'
    f'<span class="sr-only">{t("매출 목표", "revenue target")}</span></li>\n' for y, v, ko, en in _TARGETS)
_cred = "".join(f'        <li><span class="no">{i:02d}</span>{t(ko, en)}</li>\n' for i, (ko, en) in enumerate(CREDENTIALS, 1))

ir = (
    page_hero("투자정보", "Investors",
              "투자정보", "Investor relations",
              "컬리버가 보는 시장, 성장 계획, 인증 현황을 안내합니다.",
              "The market CULIVER is in, its growth plan, and its credentials.",
              index=[("#market", "시장", "Market"), ("#roadmap", "성장 계획 · 매출 목표", "Growth plan · revenue targets"),
                     ("#credentials", "주요 인증 · 실적", "Certifications and milestones"),
                     ("#ir-contact", "IR 문의", "Investor inquiries")])
    + f"""  <section id="market" class="sec">
    <div class="wrap">
{sec_head('시장', 'Market',
          '국내 새우 자급률은 10%입니다. 시장의 경쟁 축은 생산량에서 지속가능성과 기술로 이동하고 있습니다.',
          "Korea's shrimp self-sufficiency is 10%. Competition in the market is shifting from volume to sustainability and technology.")}{dim_strip([
    ('<span class="t-ko">160</span><span class="t-en"><i class="pre">₩</i>160</span>', '조', 'T', '글로벌 양식 시장', 'Global aquaculture market'),
    ('10', '%', '%', '국내 새우 자급률', 'Domestic shrimp self-sufficiency'),
    ('70', '%', '%', '흰다리새우 생존율', 'Whiteleg shrimp survival rate'),
], cls=" dim-ink")}{result_note()}    </div>
  </section>

  <section id="roadmap" class="sec band">
    <div class="wrap">
{sec_head('성장 계획 · 매출 목표', 'Growth plan · revenue targets',
          '유용미생물제제와 양식 관리 솔루션을 기반으로 국내외 시장에 확장하며, IPO를 목표로 합니다. 아래 수치는 회사 사업계획상의 목표치이며 실적이 아닙니다.',
          'Building on probiotics and the farm-management solution, the company plans to expand in Korea and overseas, with an IPO as its goal. The figures below are business-plan targets, not results.')}      <ol class="tg">
{_tg}      </ol>
      <p class="note">{t('사업계획상의 매출 목표입니다. 선 길이는 목표 금액에 비례합니다.', 'Business-plan revenue targets. Line lengths are proportional to the target amounts.')}</p>
      <p class="after"><a class="tlink" href="about.html#history">{t('연혁과 계획 보기', 'See history and plans')}</a></p>
    </div>
  </section>

  <section id="credentials" class="sec">
    <div class="wrap">
      <div class="two two-text">
        <h2>{t('주요 인증 · 실적', 'Certifications and milestones')}</h2>
        <ol class="cred">
{_cred}        </ol>
      </div>
    </div>
  </section>


"""
    + ask("ir-contact", "투자 · IR 문의", "Investor inquiries",
          "투자 및 IR 관련 문의를 받습니다.", "We take investment and IR inquiries.",
          IR_HREF, "IR 문의하기", "Contact IR")
)
write("ir.html", ir, active="ir.html")

# ================================================================= NEWSROOM
_filters = "".join(
    f'<button type="button" class="nf" data-key="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t(ko, en)}</button>'
    for k, ko, en in [("all", "전체", "All"), ("보도자료", "보도자료", "Press"), ("소식", "소식", "Updates"), ("채용", "채용", "Hiring")])

newsroom = (
    page_hero("뉴스룸", "Newsroom", "소식", "News",
              "컬리버의 보도자료와 소식을 전합니다.", "Press releases and updates from CULIVER.")
    + f"""  <section class="sec">
    <div class="wrap">
      <div class="news-head">
        <h2>{t('전체 소식', 'All updates')}</h2>
        <div class="nfs" id="newsFilters" role="group" {al("분류", "Category")}>{_filters}</div>
      </div>
      <ul class="nl" id="newsList">
{news_rows()}      </ul>
      <p class="nl-empty" id="newsEmpty" hidden>{t('이 분류에는 아직 소식이 없습니다.', 'There is nothing in this category yet.')}</p>
    </div>
  </section>
"""
)
write("newsroom.html", newsroom, active="newsroom.html")

# ================================================================= CAREERS
# No job posting is published: the company has not supplied one. The page
# says so and routes hiring questions to the contact form.
careers = (
    page_hero("채용", "Careers", "채용", "Careers",
              "현재 진행 중인 채용 공고는 없습니다. 채용 문의는 문의 폼으로 받습니다.",
              "There are no open postings right now. Hiring inquiries go through the inquiry form.",
              index=[("#roles", "채용 공고", "Open positions"), ("#process", "채용 절차", "Hiring process")])
    + f"""  <section id="roles" class="sec">
    <div class="wrap">
      <div class="two two-text">
        <h2>{t('채용 공고', 'Open positions')}</h2>
        <div class="notice">
          <h3>{t('현재 진행 중인 채용 공고가 없습니다', 'There are no open postings right now')}</h3>
          <p>{t('채용 관련 문의는 문의 폼에서 유형을 ‘채용’으로 선택해 남겨 주세요.', 'For hiring questions, choose ‘Careers’ as the inquiry type on the inquiry form.')}</p>
          <a class="btn" href="{CAREERS_HREF}">{t('채용 문의하기', 'Ask about hiring')} {ARROW}</a>
        </div>
      </div>
    </div>
  </section>

  <section id="process" class="sec band">
    <div class="wrap">
{sec_head('채용 절차', 'Hiring process')}      <ol class="steps">
        <li><span class="n">1</span><h3>{t('서류 전형', 'Application')}</h3><p>{t('이력서와 자기소개서로 지원합니다.', 'Apply with a resume and cover letter.')}</p></li>
        <li><span class="n">2</span><h3>{t('실무 면접', 'Team interview')}</h3><p>{t('함께 일할 팀과 직무 역량을 확인합니다.', 'Meet the team you would work with and go over the skills the role needs.')}</p></li>
        <li><span class="n">3</span><h3>{t('최종 면접', 'Final interview')}</h3><p>{t('가치관과 성장 방향을 함께 이야기합니다.', 'We talk about values and the direction you want to grow in.')}</p></li>
        <li><span class="n">4</span><h3>{t('입사', 'Joining')}</h3><p>{t('온보딩과 함께 컬리버의 일원이 됩니다.', 'You join CULIVER, starting with onboarding.')}</p></li>
      </ol>
    </div>
  </section>
"""
)
write("careers.html", careers, active="careers.html")

# ================================================================= CONTACT
contact = (
    page_hero("문의", "Contact", "컬리버에 문의하기", "Contact CULIVER",
              "도입 상담, 사업 제휴, 투자·IR, 제품·구매, 채용 문의를 받습니다.",
              "Adoption, partnerships, investment and IR, products and purchasing, and hiring inquiries.")
    + f"""  <section class="sec">
    <div class="wrap">
      <div class="ask-grid">
        <div>
          <h2>{t('도입, 구매, 제휴, 투자 문의를 받습니다', 'Adoption, purchase, partnership and investment inquiries')}</h2>
          <dl class="kv">
            <dt>{t('회사', 'Company')}</dt><dd>{t('컬리버 · 대표이사 정석', 'CULIVER · CEO Jeong Seok')}</dd>
            <dt>{t('홈페이지', 'Web')}</dt><dd>culiver.ai</dd>
            <dt>{t('주소', 'Address')}</dt><dd>{t('전남 순천시 (상세 주소 준비 중)', 'Suncheon, Jeonnam, Korea (full address coming soon)')}</dd>
            <dt>{t('이메일 · 전화', 'Email · phone')}</dt><dd>{t('준비 중입니다. 문의 폼으로 남겨 주세요', 'Coming soon. Please use the inquiry form')}</dd>
          </dl>
        </div>
{contact_form()}      </div>
    </div>
  </section>

  <section class="sec band">
    <div class="wrap">
      <div class="two two-text">
        <h2>{t('오시는 길', 'Where we are')}</h2>
        <p class="lead">{t('전남 순천시 · 상세 주소와 지도는 준비 중입니다.', 'Suncheon, Jeonnam · Full address and map coming soon.')}</p>
      </div>
    </div>
  </section>
"""
)
write("contact.html", contact, active="contact.html")

# ================================================================= NEWS ARTICLE (dynamic)
# One template, not one file per article: content is admin-managed (see
# api/news, admin.html), so assets/js/main.js's setupArticle() fetches
# /api/news/<id> (read from the ?id= query string) and fills #articleRoot
# client-side. The build-time seed articles get thin redirect stubs below
# so old news-N.html links/bookmarks keep working.
news_detail = f"""  <section class="ph ph-slim">
    <div class="wrap">
      <nav class="crumb" {al("현재 위치", "Breadcrumb")}><a href="index.html">{t('홈', 'Home')}</a><span class="sep" aria-hidden="true">/</span><a href="newsroom.html">{t('뉴스룸', 'Newsroom')}</a><span class="sep" aria-hidden="true">/</span><span aria-current="page" id="artCrumb">{t('불러오는 중…', 'Loading…')}</span></nav>
    </div>
  </section>
  <section class="sec sec-article">
    <div class="wrap">
      <div id="articleRoot">
        <p class="js-only">{t('불러오는 중…', 'Loading…')}</p>
      </div>
      <noscript>
        <p>{t('이 페이지는 JavaScript가 필요합니다. 목록은 <a href="newsroom.html">뉴스룸</a>에서 확인하세요.', 'This page needs JavaScript. See the <a href="newsroom.html">Newsroom</a> list instead.')}</p>
      </noscript>
    </div>
  </section>
"""
write("news.html", news_detail, active="newsroom.html")

for i, n in enumerate(NEWS):
    stub_id = f"news-{i + 1}"
    stub_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="0; url=news.html?id={stub_id}">
<link rel="canonical" href="news.html?id={stub_id}">
<title>{n['title']}</title>
</head>
<body>
<p><a href="news.html?id={stub_id}">{n['title']}</a></p>
</body>
</html>
"""
    with open(os.path.join(ROOT, f"{stub_id}.html"), "w", encoding="utf-8") as f:
        f.write(stub_html)
    print("wrote", f"{stub_id}.html", f"({len(stub_html)} bytes, redirect stub)")


# admin.html is hand-written, but its stylesheet and script sit under
# /assets/ (cached as immutable for a year), so their URLs get the same
# content hash here. Nothing else in the file is touched.
_admin_path = os.path.join(ROOT, "admin.html")
with open(_admin_path, encoding="utf-8") as f:
    _admin = f.read()
_admin_new = _admin
for _a in ("assets/css/admin.css", "assets/js/admin.js"):
    _admin_new, _n = re.subn(r'(["\'])' + re.escape(_a) + r'(?:\?v=[0-9a-f]+)?\1',
                             lambda m, _a=_a: m.group(1) + asset(_a) + m.group(1), _admin_new)
    if _n != 1:
        raise SystemExit(f"admin.html: expected one reference to {_a}, found {_n}")
if _admin_new != _admin:
    with open(_admin_path, "w", encoding="utf-8") as f:
        f.write(_admin_new)
    print("updated asset hashes in admin.html")

# robots.txt and sitemap.xml. news.html (article view) and the redirect
# stubs are left out of the sitemap; the admin page and API are disallowed.
_sitemap_pages = [n for n in TITLES if n != "news.html"]
with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"  <url><loc>{page_url(n)}</loc></url>\n" for n in _sitemap_pages)
            + "</urlset>\n")
with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
    f.write(f"User-agent: *\nAllow: /\nDisallow: /admin.html\nDisallow: /api/\n\nSitemap: {SITE_URL}/sitemap.xml\n")
print("wrote sitemap.xml, robots.txt")

print("done.")
