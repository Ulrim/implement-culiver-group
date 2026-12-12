#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Static page generator for the 컬리버 (CULIVER) company site.

Emits the homepage, the company sub-pages (회사소개, 솔루션, 제품,
지속가능경영, 투자정보, 뉴스룸, 채용, 문의) and the job-posting detail
page, all sharing one header, footer, and mobile menu so the chrome stays
consistent. Output is plain static HTML; the site needs no build step to
run. This script is only a dev convenience for keeping shared markup DRY.

    python3 tools/build_pages.py

Content rule: company facts on these pages come from the company's own
IR deck / product database. Anything that was never supplied (phone,
e-mail, street address, registration number, ...) is shown as "준비 중"
and routed to the contact form. Do not fill those in by guessing.

Color note: BRAND (#0E4E78) is the CULIVER blue; it clears WCAG AA 4.5:1
as text on the light backgrounds, so it is used for tags, chips, and
metric values. TIDE_INK / TIDE / GREEN are the supporting palette steps
from assets/css/style.css used to tell neighbouring figures apart.
"""
import os
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FONTS = (
    '  <link rel="preconnect" href="https://cdn.jsdelivr.net">\n'
    '  <link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.css">\n'
    # Archivo at expanded width (wdth=125) — the Latin display face. Korean
    # display glyphs fall through to Gothic A1 (a solid, confident gothic that
    # pairs with Archivo's industrial grotesque); body Korean stays Pretendard.
    '  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@125,500;125,600;125,700;125,800&family=Gothic+A1:wght@500;600;700;800;900&display=swap">\n'
)

# tiny inline script placed immediately after <body> opens (before any
# visible markup is parsed) so a returning English-preferring visitor's
# language choice applies before first paint, with no flash of Korean.
LANG_RESTORE_SCRIPT = (
    "<script>(function(){try{var l=localStorage.getItem('cg_lang');"
    "if(l==='en'){document.body.setAttribute('data-lang','en');"
    "document.documentElement.setAttribute('lang','en');}}catch(e){}})();</script>\n"
)

BRAND = "#0E4E78"
TIDE_INK = "#14606E"
TIDE = "#1B6E7D"
GREEN = "#3E7C4F"
ABYSS = "#06202B"
CHIP_BG = "rgba(14,78,120,.08)"
DEEP_GRADIENT = "linear-gradient(160deg,#041821,#0A2C46 60%,#0E4E78 130%)"

NAV = [
    ("about.html", "회사소개", "About"),
    ("business.html", "솔루션", "Solution"),
    ("products.html", "제품", "Products"),
    ("sustainability.html", "지속가능경영", "Sustainability"),
    ("ir.html", "투자정보", "IR"),
    ("newsroom.html", "뉴스룸", "Newsroom"),
    ("careers.html", "채용", "Careers"),
]

# Contact is deliberately NOT in NAV — it renders as a distinct primary
# CTA button (the site's main conversion path: partnership/investment/
# purchase inquiries), not a peer text link.
CONTACT_CTA = ("contact.html", "문의", "Contact")

# jump-links into the (long, single-page) About / Solution pages
ABOUT_SECTIONS = [
    ("about.html", "인사말", "Greeting"),
    ("about.html#history", "연혁", "History"),
    ("about.html#overview", "회사 개요", "Overview"),
]
SOLUTION_SECTIONS = [
    ("business.html#problem", "폐사 원인", "Why shrimp die"),
    ("business.html#elements", "다섯 가지 요소", "Five elements"),
    ("business.html#process", "운영 순서", "Daily routine"),
    ("business.html#results", "측정 결과", "Results"),
    ("business.html#adoption", "도입 절차", "Getting started"),
]

# top-level items that open a dropdown panel of section jump-links.
# label = (ko, en) heading; items = [(href, ko, en)]; all = optional
# (href, ko, en) "see all" link shown at the panel foot.
DROPDOWNS = {
    "about.html": dict(label=("회사", "COMPANY"), items=ABOUT_SECTIONS, all=None),
    "business.html": dict(label=("솔루션", "SOLUTION"), items=SOLUTION_SECTIONS,
                          all=("products.html", "제품 보기", "See products")),
}


def head(title, desc):
    return (
        "<!DOCTYPE html>\n"
        '<html lang="ko" class="no-js">\n'
        "<head>\n"
        '  <meta charset="utf-8">\n'
        '  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"  <title>{title}</title>\n"
        f'  <meta name="description" content="{desc}">\n'
        "  <script>document.documentElement.className = 'js';</script>\n"
        + FONTS +
        '  <link rel="stylesheet" href="assets/css/style.css">\n'
        "</head>\n"
    )


def _drop_panel(drop):
    """Render a labelled dropdown panel (heading + items + optional 'see all')."""
    lko, len_ = drop["label"]
    out = (
        f'            <span class="nav-drop-head"><span class="t-ko">{lko}</span>'
        f'<span class="t-en">{len_}</span></span>\n'
    )
    for ih, iko, ien in drop["items"]:
        out += (
            f'            <a href="{ih}"><span class="nm t-ko">{iko}</span>'
            f'<span class="en t-en">{ien}</span></a>\n'
        )
    if drop.get("all"):
        ah, ako, aen = drop["all"]
        out += (
            f'            <a href="{ah}" class="nav-drop-all"><span class="t-ko">{ako}</span>'
            f'<span class="t-en">{aen}</span> →</a>\n'
        )
    return out


def header(active):
    links = ""
    for href, ko, en in NAV:
        cur = "current" if href == active else ""
        if href in DROPDOWNS:
            links += (
                '        <div class="nav-item-drop">\n'
                f'          <a href="{href}" class="nav-drop-toggle {cur}" aria-haspopup="true" aria-expanded="false">'
                f'<span class="t-ko">{ko}</span><span class="t-en">{en}</span><span class="car" aria-hidden="true">▾</span></a>\n'
                '          <div class="nav-drop-panel">\n'
                + _drop_panel(DROPDOWNS[href]) +
                "          </div>\n"
                "        </div>\n"
            )
        else:
            links += (
                f'        <a href="{href}" class="{cur}">'
                f'<span class="t-ko">{ko}</span><span class="t-en">{en}</span></a>\n'
            )
    ch, cko, cen = CONTACT_CTA
    cta_cur = " current" if ch == active else ""
    return (
        '  <div class="progress" id="progress"></div>\n\n'
        '  <header class="gnb" id="gnb">\n'
        '    <a href="index.html" class="brand">\n'
        '      <span class="brand-mark">CULIVER</span>\n'
        '      <span class="brand-sub">컬리버</span>\n'
        "    </a>\n"
        "    <nav>\n"
        '      <div class="nav-links" id="navLinks">\n'
        + links +
        "      </div>\n"
        f'      <a href="{ch}" class="nav-cta{cta_cur}"><span class="t-ko">{cko}</span><span class="t-en">{cen}</span></a>\n'
        '      <button class="lang-toggle" id="langToggle">EN</button>\n'
        '      <button class="hamburger" id="hamburger" aria-label="Open menu" aria-expanded="false" aria-controls="mobileMenu">☰</button>\n'
        "    </nav>\n"
        "  </header>\n"
    )


def mobile_menu():
    # Contact rides along at the end of the mobile list (it's the CTA on
    # desktop; on mobile it stays a first-class row so the path is still
    # one tap away).
    mob = NAV + [CONTACT_CTA]
    items = ""
    for i, (href, ko, en) in enumerate(mob, 1):
        cta = " mm-cta" if href == CONTACT_CTA[0] else ""
        items += (
            f'      <a href="{href}" class="mm-link{cta}"><span class="mm-no">{i:02d}</span>'
            f'<span class="mm-label"><span class="t-ko">{ko}</span><span class="t-en">{en}</span></span></a>\n'
        )
    return (
        '  <div class="mobile-menu" id="mobileMenu">\n'
        "    <nav>\n" + items + "    </nav>\n"
        "  </div>\n"
    )


FOOTER = """  <footer class="footer">
    <div class="wrap">
      <div class="footer-top">
        <div class="footer-brand">
          <div class="mark"><span class="m">CULIVER</span><span class="s">컬리버</span></div>
          <p class="t-ko">흰다리새우 육상 양식 통합 솔루션</p>
          <p class="t-en">An integrated solution for land-based whiteleg shrimp farming</p>
        </div>
        <div class="footer-cols">
          <div class="footer-col">
            <span class="head">SOLUTION</span>
            <a href="business.html"><span class="t-ko">솔루션</span><span class="t-en">Solution</span></a>
            <a href="products.html"><span class="t-ko">제품</span><span class="t-en">Products</span></a>
            <a href="sustainability.html"><span class="t-ko">지속가능경영</span><span class="t-en">Sustainability</span></a>
          </div>
          <div class="footer-col">
            <span class="head">COMPANY</span>
            <a href="about.html"><span class="t-ko">회사소개</span><span class="t-en">About</span></a>
            <a href="about.html#history"><span class="t-ko">연혁</span><span class="t-en">History</span></a>
            <a href="ir.html"><span class="t-ko">투자정보</span><span class="t-en">IR</span></a>
            <a href="newsroom.html"><span class="t-ko">뉴스룸</span><span class="t-en">Newsroom</span></a>
            <a href="careers.html"><span class="t-ko">채용</span><span class="t-en">Careers</span></a>
          </div>
          <div class="footer-col">
            <span class="head">CONTACT</span>
            <a href="contact.html"><span class="t-ko">문의하기</span><span class="t-en">Contact</span></a>
            <a href="https://culiver.ai" target="_blank" rel="noopener">culiver.ai</a>
            <span class="plain"><span class="t-ko">전남 순천시</span><span class="t-en">Suncheon, Jeonnam</span></span>
          </div>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© 2026 CULIVER. All rights reserved.</span>
        <span class="t-ko">컬리버 · 대표이사 정석 · 전남 순천시</span>
        <span class="t-en">CULIVER · CEO Jeong Seok · Suncheon, Jeonnam, Korea</span>
      </div>
    </div>
  </footer>

  <button class="to-top" id="toTop" aria-label="top">↑</button>

  <script src="assets/js/main.js"></script>
</body>
</html>
"""


def page_hero(eyebrow, title_ko, title_en, sub_ko, sub_en, crumbs, bg=None, heading_level="h1", cta_html=""):
    """crumbs: list of (href_or_None, ko, en) between Home and current.
    The LAST crumb is always rendered as plain text with aria-current="page"
    (never a self-link to the current page), regardless of whether an href
    is supplied for it."""
    parts = ['<a href="index.html"><span class="t-ko">홈</span><span class="t-en">Home</span></a>']
    n = len(crumbs)
    for i, (href, ko, en) in enumerate(crumbs):
        parts.append('<span class="sep">/</span>')
        is_last = (i == n - 1)
        if href and not is_last:
            parts.append(f'<a href="{href}"><span class="t-ko">{ko}</span><span class="t-en">{en}</span></a>')
        else:
            parts.append(f'<span aria-current="page"><span class="t-ko">{ko}</span><span class="t-en">{en}</span></span>')
    style = f' style="background:{bg}"' if bg else ""
    return f"""  <section class="page-hero"{style}>
    <div class="inner">
      <nav class="breadcrumb" aria-label="Breadcrumb">{''.join(parts)}</nav>
      <p class="eyebrow">{eyebrow}</p>
      <{heading_level}><span class="t-ko">{title_ko}</span><span class="t-en">{title_en}</span></{heading_level}>
      <p class="sub"><span class="t-ko">{sub_ko}</span><span class="t-en">{sub_en}</span></p>
      {cta_html}
    </div>
  </section>
"""


def t(ko, en):
    """One bilingual inline pair."""
    return f'<span class="t-ko">{ko}</span><span class="t-en">{en}</span>'


# ------------------------------------------------------------------ data
# The five things a land-based whiteleg-shrimp farm has to manage; CULIVER
# supplies all five together. (no, ko, en, short ko, short en, long ko, long en)
ELEMENTS = [
    ("01", "사료", "Feed",
     "흰다리새우용 프리미엄 사료를 공급합니다.",
     "Premium feed for whiteleg shrimp.",
     "흰다리새우용 프리미엄 사료를 공급합니다. 사료는 나머지 네 가지 관리와 한 묶음으로 제공됩니다.",
     "Premium feed for whiteleg shrimp, supplied together with the other four elements."),
    ("02", "미생물", "Microbes",
     "바실러스·락토바실러스 등 6종을 조합한 유용미생물로 수질을 개선하고 유해균을 억제합니다.",
     "A 6-strain probiotic blend (Bacillus, Lactobacillus and more) improves water quality and suppresses harmful bacteria.",
     "바실러스·락토바실러스 등 6종을 조합한 복합 유용미생물 ‘컬리버 1호’를 사육수에 넣어 수질을 개선하고 유해균을 억제합니다.",
     "‘Culiver No.1’, a 6-strain probiotic blend (Bacillus, Lactobacillus and more), is dosed into the rearing water to improve water quality and suppress harmful bacteria."),
    ("03", "수질", "Water quality",
     "수온·pH·용존산소를 매일 3회 측정하고, pH 완충제 숨쉘을 함께 씁니다.",
     "Temperature, pH and dissolved oxygen are measured three times a day, with the SUMSHELL pH buffer.",
     "수온·pH·용존산소를 매일 3회 측정합니다. pH는 굴 패각 소성분말로 만든 완충제 ‘숨쉘’로 관리합니다.",
     "Temperature, pH and dissolved oxygen are measured three times a day. pH is managed with SUMSHELL, a buffer made from calcined oyster-shell powder."),
    ("04", "질병", "Disease",
     "PCR 검사를 주 1회 실시해 급성간췌장괴사병·흰반점바이러스 등을 조기에 찾습니다.",
     "Weekly PCR tests catch AHPND, white-spot virus and other diseases early.",
     "PCR 검사를 주 1회 실시해 급성간췌장괴사병·흰반점바이러스 등을 조기에 진단하고 바로 대응합니다.",
     "Weekly PCR tests diagnose AHPND, white-spot virus and other diseases early, so the farm can respond right away."),
    ("05", "데이터", "Data",
     "측정값과 생육 기록을 Shrimp365에 모아 주간 리포트로 확인합니다.",
     "Measurements and growth records go into Shrimp365 and come back as a weekly report.",
     "수질 측정값과 생육 기록을 Shrimp365에 모으고, 주간 리포트로 문제를 조기에 파악합니다.",
     "Water measurements and growth records are collected in Shrimp365, and a weekly report surfaces problems early."),
]

# core technology — carried over from the company's IR material
FEATURES = [
    ("복합 유용미생물", "Complex probiotics",
     "바실러스·락토바실러스 등 6종을 조합한 유용미생물로 수질을 개선하고 유해균을 억제합니다. 조성물·배합 특허 출원을 진행 중입니다.",
     "A 6-strain blend (Bacillus, Lactobacillus and more) improves water quality and suppresses harmful bacteria. Composition and blend patents are pending."),
    ("질병 조기진단", "Early diagnostics",
     "PCR 검사로 급성간췌장괴사병·흰반점바이러스 등을 주 1회 조기 진단해, 조기 대응 시 생존율을 크게 끌어올립니다.",
     "Weekly PCR screening for AHPND, white-spot virus and more. Responding early raises survival sharply."),
    ("수질 · 데이터 관리", "Water &amp; data",
     "수온·pH·용존산소 등 수질을 매일 3회 측정하고 주간 리포트로 문제를 조기에 파악하는 Shrimp365 플랫폼을 운영합니다.",
     "Water is measured three times a day and summarized in weekly reports on the Shrimp365 platform, so problems are caught early."),
]

PRODUCTS = [
    dict(nko="컬리버 1호", nen="Culiver No.1",
         tko="미생물제제", ten="Microbial agent", status="양산중", statusen="In production",
         dko="바실러스 등 유익균을 복합 조성한 새우양식용 미생물제제입니다. 사육수 수질을 개선하고 유해균을 억제하는 데 씁니다.",
         den="A complex beneficial-microbe agent for shrimp farming, used to improve rearing-water quality and suppress harmful bacteria.",
         points=[("바실러스·락토바실러스 등 6종 조합", "6 strains incl. Bacillus and Lactobacillus"),
                 ("사육수 수질 개선 · 유해균 억제", "Improves rearing water, suppresses harmful bacteria"),
                 ("조성물 · 배합 특허 출원 중", "Composition and blend patents pending")]),
    dict(nko="숨쉘 (SUMSHELL)", nen="SUMSHELL",
         tko="수질 관리", ten="Water care", status="양산중", statusen="In production",
         dko="폐굴껍데기를 소성한 분말(굴패각 소성분말)로 만든 양식장 수질 pH 완충제입니다.",
         den="A pH buffer for farm water made from calcined waste oyster-shell powder.",
         points=[("원료: 굴패각 소성분말", "Made from calcined oyster-shell powder"),
                 ("용도: 양식장 수질 pH 완충", "Buffers pH in farm water"),
                 ("시험성적서 보유", "Test report on file")]),
    dict(nko="Shrimp365", nen="Shrimp365",
         tko="AI · SW", ten="AI · SW", status="운영중", statusen="Live",
         dko="수질·생육 데이터를 기반으로 새우 양식장을 관리하는 AI 통합관리 플랫폼(SaaS)입니다.",
         den="An AI-based SaaS platform for managing shrimp farms from water and growth data.",
         points=[("웹 · 앱으로 이용", "Runs on web and app"),
                 ("수질 측정값 · 생육 데이터 기록", "Records water measurements and growth data"),
                 ("주간 리포트 제공", "Weekly reports")]),
]

# measured results (company data): (count value or None, literal, suffix ko, suffix en, label ko, label en, color)
RESULTS = [
    (70, "%", "%", "흰다리새우 생존율", "Shrimp survival rate", BRAND),
    (7, "일", " days", "수질 정상화 기간", "Water recovery time", TIDE_INK),
    (65, "%", "%", "미생물 비용 절감", "Lower microbial cost", TIDE),
    (6, "종", " strains", "복합 유용미생물", "Probiotic strains", GREEN),
]

# The six seed articles. This list drives (a) the static first-paint /
# no-JS news cards and (b) the news-N.html redirect stubs. Article bodies
# live only in api/_lib/news-store.js (SEED) — keep id order (news-1 = first
# entry), titles, tags, dates and photos identical in both places.
# Dates: history gives only the YEAR for news-1, news-4 and news-6; their
# month is a January placeholder until the company confirms it.
_OV = "linear-gradient(150deg,rgba(14,78,120,.32),rgba(10,44,70,.55))"
_OV_NOTICE = "linear-gradient(150deg,rgba(11,36,56,.34),rgba(8,24,38,.6))"
NEWS = [
    dict(tagko="보도자료", tagen="Press", date="2026.01", photo="hero.jpg", overlay=_OV, color=BRAND, chipbg=CHIP_BG,
         title="컬리버, 양식 관리 플랫폼 Shrimp365 출시",
         titleen="CULIVER launches the Shrimp365 farm-management platform"),
    dict(tagko="보도자료", tagen="Press", date="2025.05", photo="news-1.jpg", overlay=_OV, color=BRAND, chipbg=CHIP_BG,
         title="컬리버, 복합 유용미생물제제 출시",
         titleen="CULIVER launches its complex probiotic agent"),
    dict(tagko="채용", tagen="Hiring", date="2025.01", photo=None, overlay=_OV_NOTICE, color="#0B2438", chipbg="rgba(11,36,56,.08)",
         title="컬리버 신입·경력 채용",
         titleen="CULIVER is hiring"),
    dict(tagko="소식", tagen="Updates", date="2025.01", photo=None, overlay=_OV, color=BRAND, chipbg=CHIP_BG,
         title="컬리버, 양식 관리 플랫폼 개발 착수",
         titleen="CULIVER begins developing its farm-management platform"),
    dict(tagko="소식", tagen="Updates", date="2024.12", photo=None, overlay=_OV, color=BRAND, chipbg=CHIP_BG,
         title="컬리버, 기업부설연구소 설립·벤처기업 확인·TIPS 선정",
         titleen="CULIVER: R&amp;D lab established, venture-firm certified, selected for TIPS"),
    dict(tagko="소식", tagen="Updates", date="2024.01", photo="biz-culiver.jpg", overlay=_OV, color=BRAND, chipbg=CHIP_BG,
         title="컬리버 법인 설립",
         titleen="CULIVER incorporated"),
]

ROLES = [
    dict(slug="culiver", biz="business.html", color=BRAND,
         role_ko="양식 생산·관리 매니저", role_en="Aquaculture Production Manager",
         team_ko="컬리버", team_en="CULIVER",
         loc_ko="전남 순천", loc_en="Suncheon, Jeonnam",
         type_ko="정규직", type_en="Full-time",
         duties=[("복합 유용미생물 투입·사육수 수질 관리", "Manage probiotic dosing and rearing-water quality"),
                 ("생산 일정·입식·출하 관리", "Plan production, stocking, and harvest"),
                 ("Shrimp365 데이터 기반 사육 관리", "Run data-driven husbandry with Shrimp365")],
         quals=[("수산·생물 관련 전공 또는 양식 경력", "Degree in fisheries/biology or aquaculture experience"),
                ("데이터 기반 생산 관리에 대한 이해", "Understanding of data-driven production"),
                ("현장 근무 가능자", "Willing to work on-site")],
         plus=[("흰다리새우 양식 경험", "Whiteleg shrimp farming experience"),
               ("관련 자격증 보유", "Relevant certifications")]),
]

VALUES = f"""      <div class="values reveal">
        <div class="value">
          <span class="value-no" style="color:{BRAND}">01</span>
          <div class="value-body">
            <h3>{t('현장에서 확인합니다', 'We check it on the farm')}</h3>
            <p class="t-ko">양식장에서 직접 측정하고 확인한 결과를 기준으로 일합니다.</p>
            <p class="t-en">We work from what we have measured and seen on the farm ourselves.</p>
          </div>
        </div>
        <div class="value">
          <span class="value-no" style="color:{TIDE_INK}">02</span>
          <div class="value-body">
            <h3>{t('기록으로 판단합니다', 'We decide from records')}</h3>
            <p class="t-ko">수질, 생육, 검사 결과를 기록하고 그 값을 보고 판단합니다.</p>
            <p class="t-en">Water quality, growth and test results are recorded, and decisions are made from those numbers.</p>
          </div>
        </div>
        <div class="value">
          <span class="value-no" style="color:{GREEN}">03</span>
          <div class="value-body">
            <h3>{t('절차를 표준으로 만듭니다', 'We turn practice into a standard')}</h3>
            <p class="t-ko">사료, 미생물, 수질, 질병 관리를 정해진 절차로 만들어 누가 운영해도 같은 기준으로 기를 수 있게 합니다.</p>
            <p class="t-en">Feed, microbes, water and disease care are written into set procedures, so any operator can farm to the same standard.</p>
          </div>
        </div>
      </div>
"""

# From the company's IR material. The 2027+ and 비전 entries are plans,
# not results, and are worded as such.
HISTORY_BLOCK = f"""      <div class="hist-years reveal" id="histYears">
        <button class="hist-year active" data-i="0" data-color="{BRAND}" data-tko="컬리버 법인설립 · 연구 기반 마련" data-ten="CULIVER incorporated"
          data-dko="컬리버 법인을 설립하고 기업부설연구소·벤처기업 확인·전남 청년기업 인증과 함께 Shrimp365 상표, 아쿠아포닉스 특허 등 기술 기반을 마련했습니다."
          data-den="CULIVER was incorporated, establishing an R&amp;D lab, venture-firm certification, and the Shrimp365 trademark and aquaponics patent."
          style="background:{BRAND};border-color:{BRAND}">2024</button>
        <button class="hist-year" data-i="1" data-color="{TIDE_INK}" data-tko="복합 유용미생물 출시 · TIPS 선정" data-ten="Probiotics launch · TIPS"
          data-dko="복합 유용미생물제제를 출시하고 양식 관리 플랫폼 개발에 착수했습니다. TIPS 선정 등 초기 투자를 유치했습니다."
          data-den="Launched the complex-probiotic agent, began developing the farm-management platform, and was selected for TIPS.">2025</button>
        <button class="hist-year" data-i="2" data-color="{TIDE}" data-tko="양식 관리 플랫폼 출시" data-ten="Platform launch"
          data-dko="Shrimp365 양식 관리 플랫폼을 출시하고 국내외 시장 확장을 시작했습니다."
          data-den="Launched the Shrimp365 farm-management platform and began domestic and overseas expansion.">2026</button>
        <button class="hist-year" data-i="3" data-color="{GREEN}" data-tko="동남아 진출 · 사업 확장 (계획)" data-ten="SEA expansion (plan)"
          data-dko="베트남 등 동남아 시장과 국내 양어(뱀장어 등) 시장으로 확장하고, 양식 기술·관리 플랫폼을 고도화할 계획입니다."
          data-den="Plan: expand into Southeast Asia (Vietnam and more) and domestic fish farming such as eel, while advancing the platform."
          style="">2027+</button>
        <button class="hist-year" data-i="4" data-color="{ABYSS}" data-tko="농·축산업 확장 · IPO 목표" data-ten="Agri expansion · IPO goal"
          data-dko="유용미생물제제 제조시설과 인공지능 기반 솔루션을 확장하고, 농·축산업 시장 진출과 IPO를 목표로 합니다."
          data-den="Goal: scale probiotic manufacturing and AI solutions, enter agriculture and livestock, and go public."
          style="">{t('비전', 'Vision')}</button>
      </div>
      <div class="hist-detail">
        <div class="hist-big" id="histBig" style="color:{BRAND}">2024</div>
        <div class="hist-text">
          <h3 id="histTitle"><span class="t-ko">컬리버 법인설립 · 연구 기반 마련</span><span class="t-en">CULIVER incorporated</span></h3>
          <p class="t-ko" id="histDescKo">컬리버 법인을 설립하고 기업부설연구소·벤처기업 확인·전남 청년기업 인증과 함께 Shrimp365 상표, 아쿠아포닉스 특허 등 기술 기반을 마련했습니다.</p>
          <p class="t-en" id="histDescEn">CULIVER was incorporated, establishing an R&amp;D lab, venture-firm certification, and the Shrimp365 trademark and aquaponics patent.</p>
        </div>
      </div>
"""

FORM_BLOCK = """      <div class="form-wrap reveal" id="formWrap">
        <form class="form" id="contactForm">
          <input type="text" name="_gotcha" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
          <div class="form-row">
            <label>
              <span class="lbl"><span class="t-ko">이름</span><span class="t-en">Name</span></span>
              <input name="name" placeholder="홍길동" data-ph-ko="홍길동" data-ph-en="e.g. John Doe" required autocomplete="name">
            </label>
            <label>
              <span class="lbl"><span class="t-ko">이메일</span><span class="t-en">Email</span></span>
              <input type="email" name="email" placeholder="you@example.com" required autocomplete="email">
            </label>
          </div>
          <div class="form-row">
            <label>
              <span class="lbl"><span class="t-ko">회사·소속</span><span class="t-en">Company</span></span>
              <input name="company" placeholder="회사명 / 소속" data-ph-ko="회사명 / 소속" data-ph-en="e.g. your company" autocomplete="organization">
            </label>
            <label>
              <span class="lbl"><span class="t-ko">문의 유형</span><span class="t-en">Inquiry type</span></span>
              <!-- native <option> can't hold t-ko/t-en spans; value stays the
                   fixed Korean string (matched elsewhere, e.g. prefillFromQuery),
                   main.js swaps the displayed label from data-ko/data-en -->
              <select name="type">
                <option value="사업 제휴" data-ko="사업 제휴" data-en="Business partnership">사업 제휴</option>
                <option value="투자 · IR" data-ko="투자 · IR" data-en="Investment · IR">투자 · IR</option>
                <option value="제품 · 구매" data-ko="제품 · 구매" data-en="Product · Purchase">제품 · 구매</option>
                <option value="채용" data-ko="채용" data-en="Careers">채용</option>
                <option value="기타" data-ko="기타" data-en="Other">기타</option>
              </select>
            </label>
          </div>
          <label>
            <span class="lbl-row">
              <span class="lbl"><span class="t-ko">내용</span><span class="t-en">Message</span></span>
              <span class="counter" id="msgCounter">0 / 4000</span>
            </span>
            <textarea name="message" rows="4" maxlength="4000" placeholder="문의 내용을 입력하세요" data-ph-ko="문의 내용을 입력하세요" data-ph-en="Enter your message" required></textarea>
          </label>
          <button type="submit" class="form-submit"><span class="t-ko">문의 보내기</span><span class="t-en">Send inquiry</span></button>
          <p class="form-error" id="formError" role="alert" hidden></p>
        </form>
        <div class="form-sent" id="formSent">
          <span class="check">✓</span>
          <h3 class="t-ko">문의가 접수되었습니다</h3>
          <h3 class="t-en">Your inquiry has been received</h3>
          <p class="t-ko">빠른 시일 내에 담당자가 연락드리겠습니다.</p>
          <p class="t-en">Our team will get back to you shortly.</p>
          <button class="form-reset" id="formReset"><span class="t-ko">새 문의 작성</span><span class="t-en">New inquiry</span></button>
        </div>
      </div>
"""

CONTACT_INFO = """      <div class="reveal">
        <p class="eyebrow on-dark">CONTACT</p>
        <h2 class="h2 t-ko">도입, 구매, 제휴,<br>투자 문의를 받습니다</h2>
        <h2 class="h2 t-en">Adoption, purchase, partnership<br>and investment inquiries</h2>
        <div class="contact-info">
          <div class="kv"><span class="kv-k"><span class="t-ko">회사</span><span class="t-en">COMPANY</span></span><span class="kv-v"><span class="t-ko">컬리버 · 대표이사 정석</span><span class="t-en">CULIVER · CEO Jeong Seok</span></span></div>
          <div class="kv"><span class="kv-k">WEB</span><span class="kv-v">culiver.ai</span></div>
          <div class="kv">
            <span class="kv-k"><span class="t-ko">주소</span><span class="t-en">ADDRESS</span></span>
            <span class="addr t-ko">전남 순천시 (상세 주소 준비 중)</span>
            <span class="addr t-en">Suncheon, Jeonnam, Korea (full address coming soon)</span>
          </div>
          <div class="kv"><span class="kv-k">EMAIL · TEL</span><span class="kv-v"><span class="t-ko">준비 중입니다. 옆의 문의 폼으로 남겨 주세요</span><span class="t-en">Coming soon. Please use the inquiry form</span></span></div>
        </div>
      </div>
"""


def element_tiles(long=False):
    out = ""
    for no, ko, en, sko, sen, lko, len_ in ELEMENTS:
        dko, den = (lko, len_) if long else (sko, sen)
        out += f"""        <article class="tile">
          <div class="tile-body">
            <span class="tile-no">{no}</span>
            <h3 class="t-ko">{ko}</h3><h3 class="t-en">{en}</h3>
            <p class="t-ko">{dko}</p>
            <p class="t-en">{den}</p>
          </div>
        </article>
"""
    return out


def product_cards(points=False):
    out = ""
    for p in PRODUCTS:
        pts = ""
        if points:
            pts = '          <ul class="ticks">\n' + "".join(
                f"            <li>{t(ko, en)}</li>\n" for ko, en in p["points"]) + "          </ul>\n"
        out += f"""        <div class="product">
          <div class="product-top">
            <span class="product-cat" style="color:{BRAND}">{t(p['tko'], p['ten'])}</span>
            <span class="product-status">{t(p['status'], p['statusen'])}</span>
          </div>
          <h3>{t(p['nko'], p['nen'])}</h3>
          <p>{t(p['dko'], p['den'])}</p>
{pts}        </div>
"""
    return out


def result_metrics():
    out = ""
    for val, sko, sen, lko, len_, color in RESULTS:
        suffix = sko if sko == sen else t(sko, sen)
        out += (f'        <div class="metric"><span class="v" style="color:{color}"><span data-count="{val}">0</span>{suffix}</span>'
                f'<span class="l">{t(lko, len_)}</span></div>\n')
    return out


def result_stats():
    out = ""
    for val, sko, sen, lko, len_, _color in RESULTS:
        suffix = sko if sko == sen else t(sko, sen)
        out += (f'      <div class="stat"><div class="stat-num"><span class="val" data-count="{val}">{val}</span>'
                f'<span class="suffix">{suffix}</span></div><span class="stat-label">{t(lko, len_)}</span></div>\n')
    return out


def news_cards(limit=None):
    """Server-rendered seed snapshot used as (a) the no-JS fallback and
    (b) instant first paint before assets/js/main.js's setupNews() fetches
    /api/news and replaces this with the live, admin-managed list — so
    admin edits/deletes/new posts show up for JS users, while no-JS
    visitors still see a working (if static) newsroom."""
    out = ""
    for i, n in enumerate(NEWS[:limit]):
        bg = n["overlay"] + (f",url('assets/img/{n['photo']}')" if n["photo"] else "")
        out += f"""        <a href="news.html?id=news-{i+1}" class="news-card" data-tag="{n['tagko']}">
          <div class="news-photo" role="img" aria-label="{n['title']} 관련 이미지" style="background-image:{bg}"></div>
          <div class="news-body">
            <div class="news-meta"><span class="news-tag" style="color:{n['color']};background:{n['chipbg']}"><span class="t-ko">{n['tagko']}</span><span class="t-en">{n['tagen']}</span></span><span class="news-date">{n['date']}</span></div>
            <h3><span class="t-ko">{n['title']}</span><span class="t-en">{n['titleen']}</span></h3>
            <span class="news-arrow">→</span>
          </div>
        </a>
"""
    return out


def roles_list():
    out = ""
    for r in ROLES:
        out += f"""        <a href="careers-{r['slug']}.html" class="role">
          <span class="role-title"><span class="t-ko">{r['role_ko']}</span><span class="t-en">{r['role_en']}</span></span>
          <span class="role-team" style="color:{r['color']}"><span class="t-ko">{r['team_ko']}</span><span class="t-en">{r['team_en']}</span></span>
          <span class="role-loc"><span class="t-ko">{r['loc_ko']}</span><span class="t-en">{r['loc_en']}</span></span>
          <span class="role-type"><span class="t-ko">{r['type_ko']}</span><span class="t-en">{r['type_en']}</span> →</span>
        </a>
"""
    return out


RESULT_NOTE_KO = "컬리버가 자체적으로 측정한 수치입니다. 양식장 조건에 따라 결과는 달라질 수 있습니다."
RESULT_NOTE_EN = "These are CULIVER's own measurements. Results can differ with each farm's conditions."


def ask_row(ko="이 내용으로 상담 문의하기", en="Ask us about this", href="contact.html"):
    """Contact link that closes an explanatory section (there is no phone
    number to show, so every explanation ends at the inquiry form)."""
    return f'      <div class="ask-row reveal"><a class="more-link" href="{href}">{t(ko, en)} →</a></div>\n'


# Every answer below restates a fact used elsewhere on the site; questions
# whose answer the company has not supplied (price, lead time) say so.
FAQ = [
    ("어떤 질병을 검사하나요?", "Which diseases do you test for?",
     "PCR 검사로 급성간췌장괴사병, 흰반점바이러스 등을 주 1회 검사합니다. 증상이 눈에 보이기 전에 찾아서 대응하기 위한 검사입니다.",
     "A weekly PCR test screens for AHPND, white-spot virus and other diseases. The point is to find them and respond before symptoms are visible."),
    ("수질은 무엇을, 얼마나 자주 재나요?", "What do you measure in the water, and how often?",
     "수온, pH, 용존산소 등을 매일 3회 측정합니다. 측정값은 Shrimp365에 기록되고 주간 리포트로 정리됩니다.",
     "Temperature, pH, dissolved oxygen and more, three times a day. The readings are logged in Shrimp365 and summarized in a weekly report."),
    ("미생물제제에는 어떤 균이 들어 있나요?", "What is in the microbial agent?",
     "컬리버 1호는 바실러스, 락토바실러스 등 6종을 조합한 복합 유용미생물제제입니다. 조성물과 배합에 대한 특허 출원을 진행 중입니다.",
     "Culiver No.1 is a complex probiotic agent combining six strains including Bacillus and Lactobacillus. Patents on the composition and blend are pending."),
    ("숨쉘은 무엇으로 만들고 어디에 쓰나요?", "What is SUMSHELL made of, and what is it for?",
     "폐굴껍데기를 소성한 분말로 만든 pH 완충제입니다. 양식장 물의 pH가 크게 흔들리지 않게 하는 데 쓰며, 시험성적서를 보유하고 있습니다.",
     "It is a pH buffer made from calcined waste oyster shell, used to keep the pH of farm water from swinging. A test report is on file."),
    ("Shrimp365는 어떻게 이용하나요?", "How do I use Shrimp365?",
     "웹과 앱으로 이용하는 서비스(SaaS)입니다. 수질 측정값과 생육 데이터를 기록하고 주간 리포트를 받아 봅니다.",
     "It is a service (SaaS) used on web and app. You log water readings and growth data and receive a weekly report."),
    ("가격과 도입 기간은 어떻게 되나요?", "What does it cost, and how long does adoption take?",
     "가격과 도입에 걸리는 기간은 홈페이지에 공개하지 않고 있습니다. 문의 폼으로 양식장 상황을 알려 주시면 담당자가 안내해 드립니다.",
     "Pricing and lead time are not published on this site. Tell us about your farm through the inquiry form and we will explain."),
]


def faq_block():
    out = '      <div class="faq reveal">\n'
    for qko, qen, ako, aen in FAQ:
        out += f"        <details><summary>{t(qko, qen)}</summary><p>{t(ako, aen)}</p></details>\n"
    return out + "      </div>\n"


def cta_band(hko, hen, pko, pen, href, bko, ben, bg="bg-paper"):
    return f"""  <section class="section {bg}">
    <div class="wrap reveal">
      <div class="cta-band">
        <div>
          <h2>{t(hko, hen)}</h2>
          <p>{t(pko, pen)}</p>
        </div>
        <a class="btn btn-primary" href="{href}">{t(bko, ben)} →</a>
      </div>
    </div>
  </section>
"""


def write(name, body, active=None, subpage=True):
    cls = ' class="subpage"' if subpage else ""
    title, desc = TITLES.get(name, (name, ""))
    html = (
        head(title, desc)
        + f'<body data-lang="ko"{cls}>\n'
        + LANG_RESTORE_SCRIPT
        + "\n"
        + header(active if subpage else None)
        + mobile_menu()
        + body
        + FOOTER
    )
    with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", name, f"({len(html)} bytes)")


SITE = "컬리버 CULIVER"
TITLES = {
    "index.html": (f"흰다리새우 육상 양식, 사료부터 데이터까지 — {SITE}",
                   "컬리버(CULIVER)는 흰다리새우 육상 양식에 필요한 사료·유용미생물·수질 관리·질병 진단·데이터 플랫폼을 함께 제공합니다. 생존율 70%."),
    "about.html": (f"회사소개 About — {SITE}", "컬리버(CULIVER)의 인사말, 연혁, 회사 개요를 소개합니다. 대표이사 정석, 2024년 설립, 전남 순천시."),
    "business.html": (f"흰다리새우 육상 양식 통합 솔루션 — {SITE}", "사료·미생물·수질·질병·데이터 다섯 가지를 하나로 묶은 컬리버의 흰다리새우 육상 양식 통합 솔루션."),
    "products.html": (f"새우 양식 미생물제제 · pH 완충제 · 관리 플랫폼 — {SITE}", "미생물제제 컬리버 1호, 굴 패각으로 만든 pH 완충제 숨쉘, 양식 관리 플랫폼 Shrimp365."),
    "sustainability.html": (f"지속가능경영 Sustainability — {SITE}", "폐사를 줄이고, 투입물을 측정값에 맞춰 쓰고, 버려지던 굴 껍데기를 원료로 쓰는 컬리버의 방식."),
    "ir.html": (f"투자정보 IR — {SITE}", "컬리버(CULIVER)의 시장, 성장 계획과 매출 목표, 인증 현황, IR 문의 안내."),
    "newsroom.html": (f"뉴스룸 Newsroom — {SITE}", "컬리버(CULIVER)의 보도자료·소식·채용 소식을 전합니다."),
    "news.html": (f"뉴스룸 Newsroom — {SITE}", "컬리버(CULIVER)의 보도자료·소식·채용 소식을 전합니다."),
    "careers.html": (f"채용 Careers — {SITE}", "컬리버(CULIVER)에서 함께 일할 사람을 찾습니다. 인재상·채용 절차·공고 안내."),
    "contact.html": (f"문의 Contact — {SITE}", "사업 제휴, 투자·IR, 제품·구매, 채용 등 컬리버(CULIVER)에 문의하세요."),
}
for _r in ROLES:
    TITLES[f"careers-{_r['slug']}.html"] = (f"{_r['role_ko']} 채용 — {SITE}", f"{_r['team_ko']} {_r['role_ko']} 채용 공고")

# ================================================================= HOME
home = f"""  <section id="top" class="hero">
    <div class="hero-glow"></div>
    <div class="hero-inner">
      <p class="hero-eyebrow">CULIVER · SHRIMP FARMING SOLUTION</p>
      <h1 class="t-ko">흰다리새우 육상 양식,<br>사료부터 데이터까지 한 번에</h1>
      <h1 class="t-en">Land-based shrimp farming,<br>from feed to data in one system</h1>
      <p class="hero-lead t-ko">컬리버는 흰다리새우 육상 양식장에 사료, 유용미생물, 수질 관리, 질병 진단, 데이터 플랫폼을 함께 제공하는 회사입니다. 컬리버가 자체 측정한 생존율은 70%입니다.</p>
      <p class="hero-lead t-en">CULIVER supplies land-based whiteleg shrimp farms with feed, probiotics, water-quality management, disease diagnostics and a data platform as one package. Survival rate in CULIVER's own measurements: 70%.</p>
      <div class="hero-cta">
        <a href="business.html" class="btn btn-primary">{t('솔루션 보기', 'See the solution')}<span>→</span></a>
        <a href="products.html" class="btn btn-ghost">{t('제품 보기', 'See products')}</a>
      </div>
    </div>
    <div class="scroll-hint"><span>SCROLL</span><span class="bar"></span></div>
  </section>

  <section class="stats" aria-label="핵심 지표">
    <div class="wrap stats-grid reveal">
{result_stats()}    </div>
  </section>

  <section class="section bg-paper">
    <div class="wrap">
      <div class="section-head-row reveal">
        <div>
          <p class="eyebrow">SOLUTION</p>
          <h2 class="h2 t-ko">흰다리새우는 왜 폐사하고,<br>어떻게 줄이나</h2>
          <h2 class="h2 t-en">Why whiteleg shrimp die,<br>and how to lose fewer</h2>
        </div>
        <a class="more-link" href="business.html">{t('솔루션 자세히 보기', 'More on the solution')} →</a>
      </div>
      <p class="section-lead reveal">{t('폐사는 사육수의 수질이 흔들리거나 급성간췌장괴사병, 흰반점바이러스 같은 질병이 돌 때 생기고, 늦게 발견할수록 커집니다. 컬리버는 이를 다섯 가지 요소로 나눠 관리합니다. 사료부터 데이터 플랫폼까지 한 회사에서 제공합니다.',
        'Losses come when the rearing water swings or when diseases such as AHPND and white-spot virus spread, and they grow the later they are found. CULIVER manages this through five elements, and one company supplies all of them, from feed to the data platform.')}</p>
      <div class="tile-grid cols-5 reveal-stagger">
{element_tiles()}      </div>
    </div>
  </section>

  <section class="section tall bg-card">
    <div class="wrap">
      <div class="section-head-row reveal">
        <div>
          <p class="eyebrow">PRODUCTS</p>
          <h2 class="h2 t-ko">어떤 제품을 쓰나</h2>
          <h2 class="h2 t-en">Which products are used</h2>
        </div>
        <a class="more-link" href="products.html">{t('제품 자세히 보기', 'More on products')} →</a>
      </div>
      <div class="product-grid reveal-stagger">
{product_cards()}      </div>
    </div>
  </section>

  <section class="section tall bg-paper">
    <div class="wrap split reveal">
      <div class="split-text">
        <p class="eyebrow">DATA · SHRIMP365</p>
        <h2 class="h2 t-ko">수질과 질병은<br>어떻게 관리하나</h2>
        <h2 class="h2 t-en">How water and disease<br>are managed</h2>
        <p class="t-ko">수온, pH, 용존산소를 매일 3회 측정하고 PCR 검사를 주 1회 합니다. 측정값과 생육 기록은 Shrimp365에 쌓이고 주간 리포트로 정리되어, 문제가 커지기 전에 확인하고 대응할 수 있습니다.</p>
        <p class="t-en">Temperature, pH and dissolved oxygen are measured three times a day, and PCR tests run weekly. The readings and growth records build up in Shrimp365 and come back as a weekly report, so problems are seen and handled before they grow.</p>
        <ol class="split-steps">
          <li>{t('사료 · 유용미생물 투입', 'Feed and probiotics')}</li>
          <li>{t('수질 측정 (매일 3회)', 'Water checks (3× a day)')}</li>
          <li>{t('PCR 검사 (주 1회)', 'PCR test (weekly)')}</li>
          <li>{t('Shrimp365 기록', 'Logged in Shrimp365')}</li>
          <li>{t('주간 리포트', 'Weekly report')}</li>
          <li>{t('조기 대응', 'Early response')}</li>
        </ol>
        <p class="split-note">{t('자체 측정 결과', 'Our own measurements')} · {t('생존율 70% · 수질 정상화 7일 · 미생물 비용 65% 절감', '70% survival · water recovery in 7 days · 65% lower microbial cost')}</p>
        <a class="more-link" href="business.html#process">{t('운영 순서 자세히 보기', 'See the routine step by step')} →</a>
      </div>
      <div class="split-img" style="background-image:url('assets/img/biz-culiver.jpg')" role="img" aria-label="흰다리새우"></div>
    </div>
  </section>

  <section class="section tall bg-card">
    <div class="wrap">
      <div class="section-head-row reveal">
        <div>
          <p class="eyebrow">NEWSROOM</p>
          <h2 class="h2 t-ko">소식</h2>
          <h2 class="h2 t-en">News</h2>
        </div>
        <a class="more-link" href="newsroom.html">{t('뉴스룸 전체 보기', 'All news')} →</a>
      </div>
      <div class="news-grid reveal" id="newsPreview">
{news_cards(3)}      </div>
    </div>
  </section>

""" + cta_band("우리 양식장에도 적용할 수 있을까", "Could this work on my farm?",
               "양식장 상황을 문의 폼으로 알려 주시면 담당자가 연락드립니다.", "Tell us about your farm on the inquiry form and we will get back to you.",
               "contact.html", "문의하기", "Contact", bg="bg-card")
write("index.html", home, active=None, subpage=False)

# ================================================================= ABOUT
about = (
    page_hero("ABOUT CULIVER", "컬리버를 소개합니다", "About CULIVER",
              "흰다리새우 육상 양식에 필요한 사료·미생물·수질·질병·데이터 관리를 함께 제공하는 회사입니다.",
              "We supply the feed, microbes, water, disease and data management that land-based whiteleg shrimp farming needs.",
              [("about.html", "회사소개", "About")])
    + """  <section class="section bg-paper">
    <div class="wrap">
      <div class="greeting reveal">
        <div class="portrait"><span>CULIVER</span></div>
        <div class="body">
          <p class="t-ko">홈페이지를 찾아 주셔서 감사합니다. 컬리버는 2024년 전남 순천에서 시작한 회사입니다. 흰다리새우 육상 양식에 필요한 사료, 유용미생물, 수질 관리, 질병 진단, 데이터 관리를 한 묶음으로 제공합니다.</p>
          <p class="t-ko">새우 양식은 오랫동안 경험과 감에 의존해 왔습니다. 저희는 수질을 매일 측정하고, 질병을 매주 검사하고, 그 기록을 Shrimp365에 남깁니다. 누가 운영하더라도 같은 기준으로 새우를 기를 수 있게 하는 것이 목표입니다. 현장에서 확인한 결과를 숫자로 보여 드리겠습니다.</p>
          <p class="t-en">Thank you for visiting. CULIVER started in 2024 in Suncheon, Jeonnam. We supply the feed, probiotics, water-quality management, disease diagnostics and data management that land-based whiteleg shrimp farming needs, as one package.</p>
          <p class="t-en">Shrimp farming has long depended on experience and feel. We measure the water every day, test for disease every week, and keep the record in Shrimp365. Our aim is that any operator can raise shrimp to the same standard. We will show what we find on the farm in numbers.</p>
          <div class="sign"><b>컬리버 대표이사 정석</b><span class="t-ko">Jeong Seok · 대표이사</span><span class="t-en">Jeong Seok · CEO, CULIVER</span></div>
        </div>
      </div>
    </div>
  </section>

  <section class="section tall bg-card">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">HOW WE WORK</p>
        <h2 class="h2 t-ko">일하는 방식</h2>
        <h2 class="h2 t-en">How we work</h2>
      </div>
      <div class="about-grid">
        <div></div>
"""
    + VALUES
    + """      </div>
    </div>
  </section>

  <section id="history" class="section tall bg-paper">
    <div class="wrap">
      <div class="hist-head reveal">
        <p class="eyebrow">HISTORY</p>
        <h2 class="h2 t-ko">연혁</h2>
        <h2 class="h2 t-en">History</h2>
      </div>
"""
    + HISTORY_BLOCK
    + """    </div>
  </section>

  <section id="overview" class="section tall bg-card">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">COMPANY OVERVIEW</p>
        <h2 class="h2 t-ko">회사 개요</h2>
        <h2 class="h2 t-en">At a glance</h2>
      </div>
      <dl class="overview reveal">
        <div class="row"><dt><span class="t-ko">회사명</span><span class="t-en">Company</span></dt><dd>컬리버 · CULIVER</dd></div>
        <div class="row"><dt><span class="t-ko">대표이사</span><span class="t-en">CEO</span></dt><dd><span class="t-ko">정석</span><span class="t-en">Jeong Seok</span></dd></div>
        <div class="row"><dt><span class="t-ko">설립</span><span class="t-en">Founded</span></dt><dd><span class="t-ko">2024년</span><span class="t-en">2024</span></dd></div>
        <div class="row"><dt><span class="t-ko">사업</span><span class="t-en">Business</span></dt><dd><span class="t-ko">흰다리새우 육상 양식 통합 솔루션 (사료 · 유용미생물 · 수질 · 질병 진단 · 데이터)</span><span class="t-en">Integrated solution for land-based whiteleg shrimp farming (feed · probiotics · water · diagnostics · data)</span></dd></div>
        <div class="row"><dt><span class="t-ko">제품</span><span class="t-en">Products</span></dt><dd><a href="products.html"><span class="t-ko">컬리버 1호 · 숨쉘 · Shrimp365</span><span class="t-en">Culiver No.1 · SUMSHELL · Shrimp365</span></a></dd></div>
        <div class="row"><dt><span class="t-ko">인증</span><span class="t-en">Credentials</span></dt><dd><span class="t-ko">TIPS 선정 · 기업부설연구소 · 벤처기업확인 · 전남 청년기업 인증</span><span class="t-en">TIPS · corporate R&amp;D lab · venture firm · Jeonnam youth enterprise</span></dd></div>
        <div class="row"><dt><span class="t-ko">본사</span><span class="t-en">HQ</span></dt><dd><span class="t-ko">전남 순천시</span><span class="t-en">Suncheon, Jeonnam</span></dd></div>
        <div class="row"><dt><span class="t-ko">홈페이지</span><span class="t-en">Web</span></dt><dd>culiver.ai</dd></div>
        <div class="row"><dt><span class="t-ko">연락처</span><span class="t-en">Contact</span></dt><dd><a href="contact.html"><span class="t-ko">전화·이메일은 준비 중입니다. 문의 폼을 이용해 주세요</span><span class="t-en">Phone and e-mail coming soon. Please use the inquiry form</span></a></dd></div>
      </dl>
    </div>
  </section>
"""
)
write("about.html", about, active="about.html")

# ================================================================= SOLUTION (business.html)
feature_cards = "".join(
    f"""        <div class="feature">
          <span class="k">{i+1:02d}</span>
          <h3>{t(fko, fen)}</h3>
          <p>{t(dko, den)}</p>
        </div>
""" for i, (fko, fen, dko, den) in enumerate(FEATURES))

business = (
    page_hero("SOLUTION", "흰다리새우 육상 양식 통합 솔루션", "An integrated solution for land-based shrimp farming",
              "폐사가 왜 생기는지, 다섯 가지 요소가 각각 무엇을 하는지, 도입은 어떤 순서로 하는지 설명합니다.",
              "Why losses happen, what each of the five elements does, and the order in which a farm adopts them.",
              [("business.html", "솔루션", "Solution")], bg=DEEP_GRADIENT)
    + f"""  <section id="problem" class="section bg-paper">
    <div class="wrap split reveal">
      <div class="split-text">
        <p class="eyebrow">WHY</p>
        <h2 class="h2 t-ko">흰다리새우는<br>왜 폐사할까</h2>
        <h2 class="h2 t-en">Why do whiteleg<br>shrimp die?</h2>
        <p class="t-ko">컬리버가 관리하는 폐사 원인은 크게 두 가지입니다. 하나는 사육수의 수질이 흔들리는 것이고, 다른 하나는 급성간췌장괴사병, 흰반점바이러스 같은 질병입니다. 둘 다 늦게 발견할수록 피해가 커지는데, 현장에서는 오랫동안 운영자의 경험과 감으로 판단해 왔습니다.</p>
        <p class="t-ko">그래서 컬리버는 흰다리새우 육상 양식의 5대 요소(사료·미생물·수질·질병·데이터)를 표준화했습니다. 유용미생물로 수질을 잡고, 매일 3회 측정으로 변화를 확인하고, 주 1회 PCR 검사로 질병을 조기에 찾습니다. 사료부터 데이터 플랫폼까지 한 회사에서 제공합니다.</p>
        <p class="t-en">CULIVER manages two main causes of loss. One is the rearing water swinging out of range. The other is disease, such as AHPND and white-spot virus. Both do more damage the later they are found, yet farms have long relied on the operator's experience and feel to judge them.</p>
        <p class="t-en">So CULIVER standardized the five elements of land-based whiteleg shrimp farming: feed, microbes, water, disease and data. Probiotics steady the water, readings three times a day show changes, and a weekly PCR test finds disease early. One company supplies all of it, from feed to the data platform.</p>
        <a class="more-link" href="contact.html">{t('우리 양식장 상황으로 상담하기', 'Talk through your farm with us')} →</a>
      </div>
      <div class="split-img" style="background-image:url('assets/img/hero.jpg')" role="img" aria-label="양식장 전경"></div>
    </div>
  </section>

  <section id="elements" class="section tall bg-card">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">FIVE ELEMENTS</p>
        <h2 class="h2 t-ko">요소마다 무엇을 하나</h2>
        <h2 class="h2 t-en">What each element does</h2>
        <p class="lead">{t('사료, 미생물, 수질, 질병, 데이터. 각 요소가 양식장에서 맡는 일을 적었습니다.', 'Feed, microbes, water, disease and data. Here is the job each one does on the farm.')}</p>
      </div>
      <div class="tile-grid cols-5 reveal-stagger">
{element_tiles(long=True)}      </div>
    </div>
  </section>

  <section id="tech" class="section tall bg-paper">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">TECHNOLOGY</p>
        <h2 class="h2 t-ko">어떤 기술로 관리하나</h2>
        <h2 class="h2 t-en">The technology behind it</h2>
      </div>
      <div class="feature-grid reveal-stagger">
{feature_cards}      </div>
    </div>
  </section>

  <section id="process" class="section tall bg-card">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">HOW IT WORKS</p>
        <h2 class="h2 t-ko">어떤 순서로 운영하나</h2>
        <h2 class="h2 t-en">The routine on the farm</h2>
      </div>
      <div class="steps reveal">
        <div class="step"><div class="n">1</div><h3>{t('사료 · 미생물 투입', 'Feed and probiotics')}</h3><p>{t('프리미엄 사료를 주고, 복합 유용미생물 ‘컬리버 1호’를 사육수에 넣습니다.', 'Premium feed goes in, and the ‘Culiver No.1’ probiotic blend is dosed into the rearing water.')}</p></div>
        <div class="step"><div class="n">2</div><h3>{t('수질 측정', 'Water checks')}</h3><p>{t('수온·pH·용존산소를 매일 3회 측정합니다. pH는 숨쉘로 완충합니다.', 'Temperature, pH and dissolved oxygen are measured three times a day. SUMSHELL buffers the pH.')}</p></div>
        <div class="step"><div class="n">3</div><h3>{t('질병 검사', 'Disease tests')}</h3><p>{t('PCR 검사를 주 1회 실시해 급성간췌장괴사병·흰반점바이러스 등을 조기에 찾습니다.', 'A weekly PCR test catches AHPND, white-spot virus and other diseases early.')}</p></div>
        <div class="step"><div class="n">4</div><h3>{t('기록 · 리포트', 'Record and report')}</h3><p>{t('측정값과 생육 데이터를 Shrimp365에 기록하고, 주간 리포트에서 문제가 보이면 바로 대응합니다.', 'Readings and growth data are logged in Shrimp365. When the weekly report shows a problem, the farm responds right away.')}</p></div>
      </div>
    </div>
  </section>

  <section id="results" class="section tall bg-paper">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">RESULTS</p>
        <h2 class="h2 t-ko">도입하면 무엇이 달라지나</h2>
        <h2 class="h2 t-en">What changes after adoption</h2>
        <p class="lead">{t(RESULT_NOTE_KO, RESULT_NOTE_EN)}</p>
      </div>
      <div class="metrics bento-metrics reveal-stagger">
{result_metrics()}      </div>
{ask_row()}    </div>
  </section>

  <section id="adoption" class="section tall bg-card">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">GETTING STARTED</p>
        <h2 class="h2 t-ko">도입 절차는 어떻게 되나</h2>
        <h2 class="h2 t-en">How adoption works</h2>
        <p class="lead">{t('아래 순서로 진행합니다. 단계별 소요 기간과 비용은 양식장마다 달라 상담에서 안내합니다.', 'It goes in the order below. How long each step takes and what it costs differ by farm, so we explain that in the consultation.')}</p>
      </div>
      <div class="steps reveal">
        <div class="step"><div class="n">1</div><h3>{t('문의', 'Inquiry')}</h3><p>{t('문의 폼에 양식장 상황과 궁금한 점을 적어 보내 주세요.', "Send us your farm's situation and your questions through the inquiry form.")}</p></div>
        <div class="step"><div class="n">2</div><h3>{t('상담', 'Consultation')}</h3><p>{t('담당자가 연락드려 현재 운영 방식을 듣고, 다섯 가지 요소 중 무엇이 필요한지 함께 확인합니다.', 'We contact you, hear how the farm runs now, and work out together which of the five elements you need.')}</p></div>
        <div class="step"><div class="n">3</div><h3>{t('공급 · 적용', 'Supply and start')}</h3><p>{t('사료, 컬리버 1호, 숨쉘을 공급하고 수질 측정과 PCR 검사, Shrimp365 기록을 시작합니다.', 'We supply feed, Culiver No.1 and SUMSHELL, and start the water checks, PCR tests and Shrimp365 logging.')}</p></div>
        <div class="step"><div class="n">4</div><h3>{t('주간 점검', 'Weekly review')}</h3><p>{t('주간 리포트로 수질과 생육을 확인하고, 문제가 보이면 조기에 대응합니다.', 'The weekly report shows water and growth, and problems are handled early.')}</p></div>
      </div>
{ask_row('도입 상담 문의하기', 'Ask about adoption')}    </div>
  </section>

  <section id="faq" class="section tall bg-paper">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">FAQ</p>
        <h2 class="h2 t-ko">자주 묻는 질문</h2>
        <h2 class="h2 t-en">Frequently asked questions</h2>
      </div>
{faq_block()}{ask_row('다른 질문 문의하기', 'Ask another question')}    </div>
  </section>

  <section class="section tall bg-card">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">RELATED</p>
        <h2 class="h2 t-ko">함께 보면 좋은 내용</h2>
        <h2 class="h2 t-en">Related</h2>
      </div>
      <div class="related-grid reveal-stagger">
        <a class="related-card" href="products.html">
          <span class="ic">📦</span>
          <span class="body"><span class="kicker">{t('제품', 'PRODUCTS')}</span><span class="title">{t('컬리버 1호 · 숨쉘 · Shrimp365', 'Culiver No.1 · SUMSHELL · Shrimp365')}</span></span>
        </a>
        <a class="related-card" href="news.html?id=news-1">
          <span class="ic">📰</span>
          <span class="body"><span class="kicker">{t('최근 소식', 'LATEST NEWS')}</span><span class="title">{t(NEWS[0]['title'], NEWS[0]['titleen'])}</span></span>
        </a>
        <a class="related-card" href="careers-culiver.html">
          <span class="ic">💼</span>
          <span class="body"><span class="kicker">{t('채용', 'CAREERS')}</span><span class="title">{t(ROLES[0]['role_ko'], ROLES[0]['role_en'])}</span></span>
        </a>
      </div>
    </div>
  </section>

"""
    + cta_band("우리 양식장에도 적용할 수 있을까", "Could this work on my farm?",
               "양식장 규모와 현재 상황을 알려 주시면 상담해 드립니다.", "Tell us your farm's size and situation and we will talk it through.",
               "contact.html", "도입 문의", "Ask about adoption")
)
write("business.html", business, active="business.html")

# ================================================================= PRODUCTS
product_contact = "contact.html?" + urllib.parse.urlencode({"type": "제품 · 구매"})
products = (
    page_hero("PRODUCTS", "제품", "Products",
              "미생물제제 컬리버 1호, pH 완충제 숨쉘, 양식 관리 플랫폼 Shrimp365.",
              "Culiver No.1 microbial agent, SUMSHELL pH buffer, and the Shrimp365 farm-management platform.",
              [("products.html", "제품", "Products")], bg=DEEP_GRADIENT)
    + f"""  <section class="section bg-paper">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">LINEUP</p>
        <h2 class="h2 t-ko">어떤 제품이 있나</h2>
        <h2 class="h2 t-en">The products</h2>
        <p class="lead">{t('사육수에 넣는 미생물제제, pH를 잡는 완충제, 기록과 리포트를 맡는 플랫폼입니다. 컬리버 1호와 숨쉘은 양산 중이고 Shrimp365는 운영 중입니다.', 'A microbial agent for the rearing water, a buffer that steadies pH, and a platform for records and reports. Culiver No.1 and SUMSHELL are in production, and Shrimp365 is live.')}</p>
      </div>
      <div class="product-grid product-grid-lg reveal-stagger">
{product_cards(points=True)}      </div>
      <p class="fine-note reveal">{t('규격, 사용량, 가격, 구매 방법은 홈페이지에 공개하지 않고 있습니다. 문의 폼으로 남겨 주시면 안내해 드립니다.', 'Specifications, dosage, pricing and how to order are not published on this site. Send us a message through the inquiry form and we will explain.')} <a href="{product_contact}">{t('제품 문의하기', 'Ask about a product')} →</a></p>
    </div>
  </section>

  <section class="section tall bg-card">
    <div class="wrap split reveal">
      <div class="split-text">
        <p class="eyebrow">IN USE</p>
        <h2 class="h2 t-ko">세 제품은 양식장에서<br>어떻게 함께 쓰나</h2>
        <h2 class="h2 t-en">How the three work<br>together on the farm</h2>
        <p class="t-ko">컬리버 1호를 사육수에 넣으면 유익균이 수질을 개선하고 유해균을 억제합니다. 숨쉘은 그 물의 pH가 크게 흔들리지 않게 완충합니다. 매일 3회 측정한 수질과 생육 기록은 Shrimp365에 남고, 주간 리포트에서 문제가 보이면 조기에 대응합니다.</p>
        <p class="t-en">Dosed into the rearing water, Culiver No.1's beneficial bacteria improve the water and suppress harmful ones. SUMSHELL buffers that water so its pH does not swing. Water readings taken three times a day and growth records stay in Shrimp365, and when the weekly report shows a problem it is handled early.</p>
        <ol class="split-steps">
          <li>{t('컬리버 1호 · 사육수에 투입', 'Culiver No.1 · into the water')}</li>
          <li>{t('숨쉘 · pH 완충', 'SUMSHELL · pH buffering')}</li>
          <li>{t('Shrimp365 · 측정값 기록', 'Shrimp365 · log readings')}</li>
          <li>{t('Shrimp365 · 주간 리포트', 'Shrimp365 · weekly report')}</li>
        </ol>
        <a class="more-link" href="business.html#process">{t('운영 순서 자세히 보기', 'See the routine step by step')} →</a>
      </div>
      <div class="split-img" style="background-image:url('assets/img/biz-culiver.jpg')" role="img" aria-label="흰다리새우"></div>
    </div>
  </section>

"""
    + cta_band("제품은 어떻게 구매하나", "How to buy",
               "필요한 제품과 양식장 규모를 문의 폼으로 알려 주시면 담당자가 안내해 드립니다.", "Tell us which product you need and the size of your farm on the inquiry form, and we will explain how to order.",
               product_contact, "문의하기", "Contact")
)
write("products.html", products, active="products.html")

# ================================================================= SUSTAINABILITY
# Only claims that the company's own figures support: fewer losses, inputs
# used according to measurements, and oyster shell reused as SUMSHELL.
sustain = (
    page_hero("SUSTAINABILITY", "지속가능경영", "Sustainability",
              "폐사를 줄이고, 투입물을 측정값에 맞춰 쓰고, 버려지던 굴 껍데기를 원료로 씁니다.",
              "Fewer losses, inputs used according to measurements, and discarded oyster shell put to use as a raw material.",
              [("sustainability.html", "지속가능경영", "Sustainability")])
    + f"""  <section class="section esg">
    <div class="esg-glow"></div>
    <div class="wrap esg-inner">
      <div class="reveal">
        <p class="eyebrow on-dark">ENVIRONMENT</p>
        <div class="esg-head">
          <h2 class="h2 t-ko">양식 방식에서 줄이는 것들</h2>
          <h2 class="h2 t-en">What the method cuts down</h2>
          <p class="sub t-ko">별도의 캠페인은 없습니다. 솔루션이 작동하는 방식에서 나오는 효과만 적었습니다.</p>
          <p class="sub t-en">No separate campaign here. These are simply the effects of how the solution works.</p>
        </div>
      </div>
      <div class="esg-grid reveal">
        <div class="esg-card">
          <span class="label">01 — LOSSES</span>
          <h3>{t('폐사를 줄입니다', 'Fewer losses')}</h3>
          <p class="t-ko">유용미생물로 유해균을 억제하고 PCR 검사로 질병을 조기에 찾습니다. 생존율은 70%입니다. 죽어서 버려지는 새우와 거기에 들어간 사료가 줄어듭니다.</p>
          <p class="t-en">Probiotics suppress harmful bacteria and PCR tests find disease early. Survival is 70%, which means fewer dead shrimp and less feed lost with them.</p>
        </div>
        <div class="esg-card">
          <span class="label">02 — INPUTS</span>
          <h3>{t('측정값에 맞춰 투입합니다', 'Inputs follow the readings')}</h3>
          <p class="t-ko">수질을 매일 3회 측정하고 그 값을 보고 관리합니다. 미생물 비용은 65% 줄었고, 나빠진 수질은 7일 안에 정상으로 돌아왔습니다.</p>
          <p class="t-en">Water is measured three times a day and managed from those numbers. Microbial cost fell 65%, and degraded water returned to normal within 7 days.</p>
        </div>
        <div class="esg-card">
          <span class="label">03 — REUSE</span>
          <h3>{t('굴 껍데기를 원료로 씁니다', 'Oyster shell as a raw material')}</h3>
          <p class="t-ko">숨쉘은 폐굴껍데기를 소성한 분말로 만든 pH 완충제입니다. 버려지던 껍데기가 양식장 수질 관리에 쓰입니다.</p>
          <p class="t-en">SUMSHELL is a pH buffer made from calcined waste oyster shell. Shell that used to be thrown away now helps manage farm water.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="section tall bg-paper">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">FIGURES</p>
        <h2 class="h2 t-ko">관련 수치</h2>
        <h2 class="h2 t-en">The numbers behind it</h2>
        <p class="lead">{t(RESULT_NOTE_KO, RESULT_NOTE_EN)}</p>
      </div>
      <div class="metrics bento-metrics reveal-stagger">
{result_metrics()}      </div>
    </div>
  </section>

  <section class="section tall bg-card">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">REPORTS</p>
        <h2 class="h2 t-ko">지속가능경영 자료</h2>
        <h2 class="h2 t-en">Reports</h2>
        <p class="lead">{t('지속가능경영 보고서는 준비 중입니다. 필요한 자료가 있으면 문의해 주세요.', 'A sustainability report is in preparation. If you need specific material, please ask.')}</p>
      </div>
      <div class="report-row reveal">
        <span class="btn-outline is-disabled" aria-disabled="true">{t('📄 지속가능경영 보고서 (준비 중)', '📄 Sustainability report (coming soon)')}</span>
        <a class="btn-outline" href="contact.html">{t('문의하기', 'Contact us')} →</a>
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
ir_contact = "contact.html?" + urllib.parse.urlencode({"type": "투자 · IR"})
_chip = f'style="background:{CHIP_BG};color:{BRAND}"'
_creds = [("TIPS 선정", "TIPS program"), ("기업부설연구소", "Corporate R&amp;D lab"), ("벤처기업확인", "Venture-firm certification"),
          ("전남 청년기업 인증", "Jeonnam youth enterprise"), ("순천대 강소지역기업", "Suncheon Nat'l Univ. regional enterprise"),
          ("청창사 ‘우수’ 졸업", "Youth Startup Academy, ‘excellent’ graduate"), ("Shrimp365 상표", "Shrimp365 trademark"),
          ("아쿠아포닉스 특허", "Aquaponics patent"), ("복합 유용미생물 특허 출원 중", "Probiotic patents pending")]
cred_chips = "".join(f'        <span class="chip" {_chip}>{t(ko, en)}</span>\n' for ko, en in _creds)

ir = (
    page_hero("INVESTOR RELATIONS", "투자정보", "Investor Relations",
              "컬리버가 보는 시장, 성장 계획, 인증 현황을 안내합니다.",
              "The market CULIVER is in, its growth plan, and its credentials.",
              [("ir.html", "투자정보", "IR")])
    + f"""  <section class="section tall bg-paper">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">MARKET</p>
        <h2 class="h2 t-ko">시장</h2>
        <h2 class="h2 t-en">Market</h2>
        <p class="lead">{t('국내 새우 자급률은 10%입니다. 생산하면 팔리는 시장이고, 경쟁의 기준은 생산량에서 지속가능성과 기술로 옮겨 가고 있습니다.',
                          "Korea produces only 10% of the shrimp it consumes. Supply is the constraint, and competition is moving from volume to sustainability and technology.")}</p>
      </div>
      <div class="metrics bento-metrics reveal-stagger">
        <div class="metric"><span class="v" style="color:{BRAND}">{t('160조', '₩160T')}</span><span class="l">{t('글로벌 양식 시장', 'Global aquaculture market')}</span></div>
        <div class="metric"><span class="v" style="color:{TIDE_INK}"><span data-count="10">0</span>%</span><span class="l">{t('국내 새우 자급률', 'Domestic shrimp self-sufficiency')}</span></div>
        <div class="metric"><span class="v" style="color:{TIDE}"><span data-count="70">0</span>%</span><span class="l">{t('흰다리새우 생존율', 'Shrimp survival rate')}</span></div>
        <div class="metric"><span class="v" style="color:{GREEN}"><span data-count="3">0</span>{t('개', '')}</span><span class="l">{t('양산 · 운영 중인 제품', 'Products in production or live')}</span></div>
      </div>
    </div>
  </section>

  <section class="section tall bg-card">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">ROADMAP</p>
        <h2 class="h2 t-ko">성장 계획 · 매출 목표</h2>
        <h2 class="h2 t-en">Growth plan · revenue targets</h2>
        <p class="lead">{t('유용미생물제제와 양식 관리 솔루션으로 국내외 시장을 넓히고 IPO를 목표로 합니다. 아래 수치는 회사 사업계획상의 목표치이며 실적이 아닙니다.',
                          "We plan to grow in Korea and overseas with probiotics and the farm-management solution, aiming for an IPO. The figures below are business-plan targets, not results.")}</p>
      </div>
      <div class="metrics bento-metrics reveal-stagger">
        <div class="metric"><span class="v" style="color:{BRAND}">{t('5.5억', '₩0.55B')}</span><span class="l">{t('2025 매출 목표', '2025 revenue target')}</span></div>
        <div class="metric"><span class="v" style="color:{TIDE_INK}">{t('58억', '₩5.8B')}</span><span class="l">{t('2027 매출 목표', '2027 revenue target')}</span></div>
        <div class="metric"><span class="v" style="color:{TIDE}">{t('271억', '₩27.1B')}</span><span class="l">{t('2030 매출 목표', '2030 revenue target')}</span></div>
        <div class="metric"><span class="v" style="color:{GREEN}">{t('730억', '₩73B')}</span><span class="l">{t('2033 매출 목표', '2033 revenue target')}</span></div>
      </div>
      <div class="steps reveal" style="margin-top:32px">
        <div class="step"><div class="n">1</div><h3>2026</h3><p>{t('Shrimp365 양식 관리 플랫폼을 출시하고 국내외 시장 확장을 시작했습니다.', 'Launched the Shrimp365 platform and began expanding in Korea and overseas.')}</p></div>
        <div class="step"><div class="n">2</div><h3>{t('2027 이후 (계획)', '2027 onward (plan)')}</h3><p>{t('베트남 등 동남아 시장과 국내 양어(뱀장어 등) 시장으로 확장하고 플랫폼을 고도화합니다.', 'Expand into Southeast Asia (Vietnam and more) and domestic fish farming such as eel, and advance the platform.')}</p></div>
        <div class="step"><div class="n">3</div><h3>{t('장기 목표', 'Long-term goal')}</h3><p>{t('유용미생물제제 제조시설과 인공지능 기반 솔루션을 확장하고, 농·축산업 시장 진출과 IPO를 목표로 합니다.', 'Scale probiotic manufacturing and AI solutions, enter agriculture and livestock, and go public.')}</p></div>
      </div>
    </div>
  </section>

  <section class="section tall bg-paper">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">CREDENTIALS</p>
        <h2 class="h2 t-ko">주요 인증 · 실적</h2>
        <h2 class="h2 t-en">Certifications &amp; milestones</h2>
      </div>
      <div class="chips reveal-stagger" style="gap:10px">
{cred_chips}      </div>
      <div class="report-row reveal" style="margin-top:32px">
        <span class="btn-outline is-disabled" aria-disabled="true">{t('📄 감사보고서 (준비 중)', '📄 Audit report (coming soon)')}</span>
        <span class="btn-outline is-disabled" aria-disabled="true">{t('📄 IR 자료 (준비 중)', '📄 IR deck (coming soon)')}</span>
      </div>
    </div>
  </section>

"""
    + cta_band("투자 · IR 문의", "Investor inquiries",
               "투자 및 IR 관련 문의를 받습니다.", "We welcome investment and IR inquiries.",
               ir_contact, "IR 문의하기", "Contact IR", bg="bg-card")
)
write("ir.html", ir, active="ir.html")

# ================================================================= NEWSROOM
newsroom = (
    page_hero("NEWSROOM", "소식", "News",
              "컬리버의 보도자료·소식·채용 소식을 전합니다.",
              "Press releases, updates and hiring news from CULIVER.",
              [("newsroom.html", "뉴스룸", "Newsroom")])
    + """  <section class="section bg-paper">
    <div class="wrap">
      <div class="news-head reveal">
        <div>
          <p class="eyebrow">LATEST</p>
          <h2 class="h2 t-ko">전체 소식</h2>
          <h2 class="h2 t-en">All updates</h2>
        </div>
        <div class="news-filters" id="newsFilters">
          <button class="news-filter active" data-key="all"><span class="t-ko">전체</span><span class="t-en">All</span></button>
          <button class="news-filter" data-key="보도자료"><span class="t-ko">보도자료</span><span class="t-en">Press</span></button>
          <button class="news-filter" data-key="소식"><span class="t-ko">소식</span><span class="t-en">Updates</span></button>
          <button class="news-filter" data-key="채용"><span class="t-ko">채용</span><span class="t-en">Hiring</span></button>
        </div>
      </div>
      <div class="news-grid reveal" id="newsList">
"""
    + news_cards()
    + """      </div>
    </div>
  </section>
"""
)
write("newsroom.html", newsroom, active="newsroom.html")

# ================================================================= CAREERS
careers = (
    page_hero("CAREERS", "함께 일할 사람을 찾습니다", "Join the team",
              "양식 현장과 연구소에서 함께 일할 사람을 찾고 있습니다.",
              "We are looking for people to work with us on the farm and in the lab.",
              [("careers.html", "채용", "Careers")],
              cta_html='<a class="careers-hero-cta" href="#roles"><span class="t-ko">채용 공고 보기</span><span class="t-en">View openings</span> ↓</a>')
    + f"""  <section class="section bg-paper">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">TALENT</p>
        <h2 class="h2 t-ko">이런 분을 찾습니다</h2>
        <h2 class="h2 t-en">Who we look for</h2>
      </div>
      <div class="values reveal">
        <div class="value"><span class="value-no" style="color:{BRAND}">01</span><div class="value-body"><h3>{t('현장을 아는 사람', 'Grounded in the field')}</h3><p class="t-ko">데이터와 현장을 함께 보고, 실제 생산에서 생기는 문제를 해결하는 사람.</p><p class="t-en">Someone who reads both the data and the farm, and solves real production problems.</p></div></div>
        <div class="value"><span class="value-no" style="color:{TIDE_INK}">02</span><div class="value-body"><h3>{t('기록하는 사람', 'Someone who keeps records')}</h3><p class="t-ko">측정하고 기록한 값으로 판단하고, 그 과정을 동료와 나누는 사람.</p><p class="t-en">Someone who decides from measured, recorded values and shares the reasoning with colleagues.</p></div></div>
        <div class="value"><span class="value-no" style="color:{GREEN}">03</span><div class="value-body"><h3>{t('함께 자라는 사람', 'Someone who grows with others')}</h3><p class="t-ko">동료와 양식 현장과 함께 성장하는 것을 즐기는 사람.</p><p class="t-en">Someone who enjoys growing together with colleagues and the farms we work with.</p></div></div>
      </div>
    </div>
  </section>

  <section class="section tall bg-card">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">HOW WE HIRE</p>
        <h2 class="h2 t-ko">채용 절차</h2>
        <h2 class="h2 t-en">Hiring process</h2>
      </div>
      <div class="steps reveal">
        <div class="step"><div class="n">1</div><h3>{t('서류 전형', 'Application')}</h3><p>{t('이력서와 자기소개서로 지원해 주세요.', 'Apply with your resume and cover letter.')}</p></div>
        <div class="step"><div class="n">2</div><h3>{t('실무 면접', 'Team interview')}</h3><p>{t('함께 일할 팀과 직무 역량을 확인합니다.', "Meet the team you'll work with.")}</p></div>
        <div class="step"><div class="n">3</div><h3>{t('최종 면접', 'Final interview')}</h3><p>{t('가치관과 성장 방향을 함께 이야기합니다.', 'We talk about values and where you want to grow.')}</p></div>
        <div class="step"><div class="n">4</div><h3>{t('입사', 'Onboarding')}</h3><p>{t('온보딩과 함께 컬리버의 일원이 됩니다.', 'Join CULIVER with an onboarding period.')}</p></div>
      </div>
    </div>
  </section>

  <section id="roles" class="section tall bg-paper">
    <div class="wrap">
      <div class="section-head-row reveal">
        <div>
          <p class="eyebrow">OPEN ROLES</p>
          <h2 class="h2 t-ko">채용 공고</h2>
          <h2 class="h2 t-en">Open positions</h2>
        </div>
      </div>
      <div class="roles reveal-stagger">
{roles_list()}      </div>
      <p class="fine-note reveal">{t('근무 조건과 복리후생 안내는 준비 중입니다. 궁금한 점은 문의 폼으로 남겨 주세요.', 'Working conditions and benefits will be posted soon. For questions, please use the inquiry form.')}</p>
    </div>
  </section>

"""
    + cta_band("지금 지원하세요", "Apply now",
               "관심 있는 포지션이 있다면 언제든 문의해 주세요.", "Interested in a role? Reach out any time.",
               "contact.html?" + urllib.parse.urlencode({"type": "채용"}), "지원 · 문의", "Apply / Contact", bg="bg-card")
)
write("careers.html", careers, active="careers.html")

# ================================================================= CONTACT
contact = (
    page_hero("CONTACT", "컬리버에 문의하기", "Contact CULIVER",
              "사업 제휴, 투자·IR, 제품·구매, 채용 등 무엇이든 문의해 주세요.",
              "Partnerships, investment, products and purchasing, hiring. Reach out about anything.",
              [("contact.html", "문의", "Contact")])
    + """  <section class="section contact">
    <div class="wrap contact-grid">
"""
    + CONTACT_INFO
    + FORM_BLOCK
    + """    </div>
  </section>

  <section class="section tall bg-paper">
    <div class="wrap">
      <div class="section-intro reveal">
        <p class="eyebrow">LOCATION</p>
        <h2 class="h2 t-ko">오시는 길</h2>
        <h2 class="h2 t-en">Where we are</h2>
      </div>
      <div class="map reveal"><span class="t-ko">전남 순천시 · 상세 주소와 지도는 준비 중입니다. 방문 전에 문의 폼으로 연락해 주세요.</span><span class="t-en">Suncheon, Jeonnam · Full address and map coming soon. Please contact us through the form before visiting.</span></div>
    </div>
  </section>
"""
)
write("contact.html", contact, active="contact.html")

# ================================================================= NEWS ARTICLE (dynamic)
# One template, not one file per article: content is admin-managed (see
# api/news, admin.html), so assets/js/main.js's setupArticle() fetches
# /api/news/<id> (read from the ?id= query string) and fills #articleRoot
# client-side. The 6 build-time seed articles get thin redirect stubs
# below so any old news-N.html links/bookmarks keep working.
news_detail = (
    page_hero("NEWSROOM", "소식", "News",
              "보도자료·소식·채용 소식을 전합니다.", "Press, updates, and hiring news.",
              [("newsroom.html", "뉴스룸", "Newsroom"), (None, "불러오는 중...", "Loading…")],
              heading_level="h2")
    + """  <section class="section bg-paper">
    <div class="wrap">
      <div id="articleRoot">
        <p><span class="t-ko">불러오는 중…</span><span class="t-en">Loading…</span></p>
      </div>
      <noscript>
        <p><span class="t-ko">이 페이지는 JavaScript가 필요합니다. 목록은 </span><span class="t-en">This page needs JavaScript. See the </span><a href="newsroom.html"><span class="t-ko">뉴스룸</span><span class="t-en">Newsroom</span></a><span class="t-ko">에서 확인하세요.</span><span class="t-en"> list instead.</span></p>
      </noscript>
    </div>
  </section>
"""
)
write("news.html", news_detail, active="newsroom.html")

for i, n in enumerate(NEWS):
    idx = i + 1
    stub_id = f"news-{idx}"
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

# ================================================================= ROLE DETAIL PAGES
for r in ROLES:
    duties = "".join(f'            <li><span class="t-ko">{ko}</span><span class="t-en">{en}</span></li>\n' for ko, en in r["duties"])
    quals = "".join(f'            <li><span class="t-ko">{ko}</span><span class="t-en">{en}</span></li>\n' for ko, en in r["quals"])
    plus = "".join(f'            <li><span class="t-ko">{ko}</span><span class="t-en">{en}</span></li>\n' for ko, en in r["plus"])
    # pass both languages; the static site can't know the visitor's current
    # language at build time, so main.js's prefillFromQuery() picks whichever
    # matches the persisted data-lang when contact.html actually loads.
    apply_href = "contact.html?" + urllib.parse.urlencode({
        "type": "채용",
        "role_ko": f"{r['team_ko']} {r['role_ko']}",
        "role_en": f"{r['team_en']} {r['role_en']}",
    })

    body = (
        page_hero("CAREERS", r["role_ko"], r["role_en"],
                  f"{r['team_ko']} · {r['loc_ko']} · {r['type_ko']}", f"{r['team_en']} · {r['loc_en']} · {r['type_en']}",
                  [("careers.html", "채용", "Careers"), (None, r["role_ko"], r["role_en"])])
        + f"""  <section class="section bg-paper">
    <div class="wrap">
      <div class="job-grid">
        <div class="reveal">
          <div class="job-block">
            <h2><span class="t-ko">담당 업무</span><span class="t-en">Responsibilities</span></h2>
            <ul class="ticks">
{duties}            </ul>
          </div>
          <div class="job-block">
            <h2><span class="t-ko">자격 요건</span><span class="t-en">Requirements</span></h2>
            <ul class="ticks">
{quals}            </ul>
          </div>
          <div class="job-block">
            <h2><span class="t-ko">우대 사항</span><span class="t-en">Nice to have</span></h2>
            <ul class="ticks">
{plus}            </ul>
          </div>
          <p class="note" style="font-size:13px;color:var(--text-3)"><span class="t-ko">※ 본 공고는 예시입니다. 실제 채용 내용으로 교체하세요.</span><span class="t-en">※ Example posting — replace with a real job description.</span></p>
        </div>
        <aside class="job-aside reveal">
          <div class="meta"><span class="k">TEAM</span><a class="v" href="{r['biz']}" style="color:{r['color']}"><span class="t-ko">{r['team_ko']}</span><span class="t-en">{r['team_en']}</span></a></div>
          <div class="meta"><span class="k">LOCATION</span><span class="v"><span class="t-ko">{r['loc_ko']}</span><span class="t-en">{r['loc_en']}</span></span></div>
          <div class="meta"><span class="k">TYPE</span><span class="v"><span class="t-ko">{r['type_ko']}</span><span class="t-en">{r['type_en']}</span></span></div>
          <a class="btn btn-primary" href="{apply_href}"><span class="t-ko">지원 · 문의</span><span class="t-en">Apply</span> →</a>
          <a class="more-link" href="careers.html" style="margin-top:0"><span class="t-ko">← 전체 공고</span><span class="t-en">← All roles</span></a>
        </aside>
      </div>
    </div>
  </section>
"""
    )
    write(f"careers-{r['slug']}.html", body, active="careers.html")

print("done.")
