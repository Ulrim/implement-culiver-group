/* ============================================================
   컬리버 CULIVER — interactions (progressive enhancement)
   All content lives in the generated HTML; this script only wires
   up behavior: language toggle (persisted), mobile menu, the tank
   drawing (callouts, zoom pane), news list / filter / article, and
   the inquiry form (validation, submit, query-param prefill).
   Nothing is hidden waiting for this script: if it fails, every
   page still shows its full content.
   ============================================================ */
(function () {
  'use strict';

  var LANG_KEY = 'cg_lang';
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function $(sel, ctx) { return (ctx || document).querySelector(sel); }
  function $all(sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); }
  function lang() { return document.body.getAttribute('data-lang') === 'en' ? 'en' : 'ko'; }

  /* ---------------------------------------------- LANGUAGE (persisted)
     Visible text toggles via CSS ([data-lang] hides .t-ko / .t-en).
     Strings CSS can't reach are applied here from data attributes:
     placeholders, <option> labels, aria-labels and the document title. */
  var titleLocked = false; // news.html sets its own title from the article

  function applyI18n() {
    var l = lang();
    $all('[data-ph-ko]').forEach(function (el) {
      var ph = el.getAttribute('data-ph-' + l);
      if (ph) el.placeholder = ph;
    });
    $all('option[data-ko]').forEach(function (opt) {
      var label = opt.getAttribute('data-' + l);
      if (label) opt.textContent = label;
    });
    $all('[data-al-ko]').forEach(function (el) {
      var a = el.getAttribute('data-al-' + l);
      if (a) el.setAttribute('aria-label', a);
    });
    $all('[data-set-lang]').forEach(function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-set-lang') === l ? 'true' : 'false');
    });
    if (!titleLocked) {
      var title = document.documentElement.getAttribute('data-title-' + l);
      if (title) document.title = title;
    }
  }

  function setupLang() {
    applyI18n();
    $all('[data-set-lang]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var next = btn.getAttribute('data-set-lang') === 'en' ? 'en' : 'ko';
        if (next === lang()) return;
        document.body.setAttribute('data-lang', next);
        document.documentElement.setAttribute('lang', next);
        try { localStorage.setItem(LANG_KEY, next); } catch (e) { /* storage unavailable */ }
        applyI18n();
        langListeners.forEach(function (fn) { fn(next); });
      });
    });
  }
  var langListeners = [];

  /* ---------------------------------------------- MOBILE MENU */
  function setupMenu() {
    var menu = $('#mobileMenu'), btn = $('#menuBtn');
    if (!menu || !btn) return;
    var outside = $all('.skip, main, footer');
    var header = $('#gnb');

    function setOpen(open) {
      menu.hidden = !open;
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.setAttribute('data-al-ko', open ? '메뉴 닫기' : '메뉴 열기');
      btn.setAttribute('data-al-en', open ? 'Close menu' : 'Open menu');
      btn.setAttribute('aria-label', btn.getAttribute('data-al-' + lang()));
      document.body.classList.toggle('menu-open', open);
      // keep keyboard and screen-reader focus inside header + menu while open
      outside.forEach(function (el) { if (open) el.setAttribute('inert', ''); else el.removeAttribute('inert'); });
    }
    function isOpen() { return !menu.hidden; }

    btn.addEventListener('click', function () { setOpen(!isOpen()); });
    $all('a', menu).forEach(function (a) { a.addEventListener('click', function () { setOpen(false); }); });
    document.addEventListener('keydown', function (e) {
      if (!isOpen()) return;
      if (e.key === 'Escape' || e.key === 'Esc') { setOpen(false); btn.focus(); return; }
      if (e.key !== 'Tab') return;
      // Tab stays inside the header and the open panel
      var items = $all('a[href], button:not([disabled])', header).concat($all('a[href], button:not([disabled])', menu))
        .filter(function (el) { return el.offsetWidth > 0 || el.offsetHeight > 0; });
      if (!items.length) return;
      var first = items[0], last = items[items.length - 1], at = document.activeElement;
      if (e.shiftKey && (at === first || items.indexOf(at) === -1)) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && (at === last || items.indexOf(at) === -1)) { e.preventDefault(); first.focus(); }
    });
    if (window.matchMedia) {
      var mq = window.matchMedia('(min-width: 961px)');
      var onChange = function (e) { if (e.matches && isOpen()) setOpen(false); };
      if (mq.addEventListener) mq.addEventListener('change', onChange); else if (mq.addListener) mq.addListener(onChange);
    }
  }

  /* ---------------------------------------------- TANK DRAWING
     Hero: five callouts (buttons over the drawing) and, on small screens,
     the legend list. Hover / focus / tap marks one as active; activating
     the one that is already active jumps to its explanation below.
     Zoom pane: the same drawing, its viewBox moved to the chosen part. */
  var KEYS = ['feed', 'microbe', 'water', 'disease', 'data'];
  var selectElement = null; // set by setupExplorer

  function setupHero() {
    var stage = $('#heroStage');
    if (!stage) return;
    var callouts = $all('.co[data-el]', stage), legend = $all('.legend button[data-el]', stage);
    var timer = null, idx = 0, steps = 0;

    function setActive(k) {
      stage.setAttribute('data-active', k);
      idx = KEYS.indexOf(k);
      callouts.concat(legend).forEach(function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-el') === k ? 'true' : 'false');
      });
    }
    function stop() { if (timer) { clearInterval(timer); timer = null; } }
    function go(k) {
      var target = $('#elements');
      if (selectElement) selectElement(k);
      if (target) target.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth' });
      // focus follows to the matching row, so the next Tab continues from there
      var rowBtn = $('#els .elrow[data-el="' + k + '"] .elbtn');
      if (rowBtn) { try { rowBtn.focus({ preventScroll: true }); } catch (e) { rowBtn.focus(); } }
    }

    // one unhurried pass through the five callouts, then rest on the first
    if (!reduceMotion) {
      timer = setInterval(function () {
        steps += 1;
        setActive(KEYS[(idx + 1) % KEYS.length]);
        if (steps >= KEYS.length) stop();
      }, 2800);
    }

    callouts.forEach(function (c) {
      var k = c.getAttribute('data-el'), wasActive = false;
      // mouse: hovering marks it, so a click goes on. touch: the first tap
      // marks it, a second tap goes on. keyboard: focus marks it, Enter goes on.
      c.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') { stop(); setActive(k); } });
      c.addEventListener('pointerdown', function () { wasActive = stage.getAttribute('data-active') === k; });
      c.addEventListener('focus', function () { stop(); setActive(k); });
      c.addEventListener('click', function (e) {
        stop();
        var keyboard = e.detail === 0;
        if (keyboard || wasActive) go(k); else setActive(k);
        wasActive = true;
      });
    });
    legend.forEach(function (b) {
      b.addEventListener('click', function () { stop(); setActive(b.getAttribute('data-el')); });
    });
  }

  function setupExplorer() {
    var pane = $('#pane'), svg = $('#zoomSvg'), rows = $all('#els .elrow'), allBtn = $('#paneAll');
    if (!pane || !svg || !rows.length) return;
    var caps = $all('[data-cap]', pane);
    var cur = parseBox(svg.getAttribute('viewBox')), raf = 0;
    if (allBtn) allBtn.hidden = pane.getAttribute('data-active') === 'all';

    function parseBox(s) { return String(s || '').split(/\s+/).map(Number); }
    // cubic-bezier(0.77, 0, 0.175, 1): the same curve as --ease-in-out in the stylesheet
    function easeInOut(x) {
      var x1 = 0.77, y1 = 0, x2 = 0.175, y2 = 1, t = x, i, cx, d;
      for (i = 0; i < 8; i++) {
        cx = 3 * (1 - t) * (1 - t) * t * x1 + 3 * (1 - t) * t * t * x2 + t * t * t - x;
        d = 3 * (1 - t) * (1 - t) * x1 + 6 * (1 - t) * t * (x2 - x1) + 3 * t * t * (1 - x2);
        if (Math.abs(cx) < 1e-5 || !d) break;
        t = Math.min(1, Math.max(0, t - cx / d));
      }
      return 3 * (1 - t) * (1 - t) * t * y1 + 3 * (1 - t) * t * t * y2 + t * t * t;
    }
    function animate(to) {
      if (raf) cancelAnimationFrame(raf);
      if (reduceMotion || !window.requestAnimationFrame) { cur = to.slice(); svg.setAttribute('viewBox', cur.join(' ')); return; }
      var from = cur.slice(), t0 = null, D = 500;
      raf = requestAnimationFrame(function step(now) {
        if (t0 === null) t0 = now;
        var p = Math.min(1, (now - t0) / D);
        var e = easeInOut(p);
        cur = from.map(function (v, i) { return v + (to[i] - v) * e; });
        svg.setAttribute('viewBox', cur.map(function (v) { return v.toFixed(1); }).join(' '));
        if (p < 1) raf = requestAnimationFrame(step);
      });
    }
    function select(k) {
      var box = parseBox(svg.getAttribute('data-vb-' + k));
      if (box.length !== 4 || box.some(isNaN)) { k = 'all'; box = parseBox(svg.getAttribute('data-vb-all')); }
      pane.setAttribute('data-active', k);
      animate(box);
      rows.forEach(function (r) {
        var b = $('.elbtn', r);
        if (b) b.setAttribute('aria-pressed', r.getAttribute('data-el') === k ? 'true' : 'false');
      });
      caps.forEach(function (c) { c.hidden = c.getAttribute('data-cap') !== k; });
      if (allBtn) allBtn.hidden = k === 'all';
    }
    selectElement = select;

    rows.forEach(function (r) {
      var k = r.getAttribute('data-el'), b = $('.elbtn', r);
      r.addEventListener('click', function (e) {
        if (e.target.closest && e.target.closest('a')) return;
        select(b && b.getAttribute('aria-pressed') === 'true' ? 'all' : k);
      });
    });
    if (allBtn) allBtn.addEventListener('click', function () { select('all'); });
  }

  /* ---------------------------------------------- NEWSROOM (dynamic list + filter) */
  // article text comes from the admin-managed /api/news store, not
  // build-time literals, so every field is escaped before it goes into
  // innerHTML. Photos are never put into markup strings: the list shows
  // no images, and the article cover is set through the DOM (img.src).
  function escHtml(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  var ARROW = '<svg class="arw" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4"/></svg>';

  function pair(ko, en) {
    return '<span class="t-ko">' + escHtml(ko) + '</span><span class="t-en">' + escHtml(en || ko) + '</span>';
  }
  function newsDateLabel(iso) {
    return iso && iso.length >= 7 ? iso.slice(0, 7).replace('-', '.') : (iso || '');
  }

  // same markup as tools/build_pages.py news_rows()
  function newsRowHtml(n) {
    return '<li data-tag="' + escHtml(n.tagKo) + '"><a href="news.html?id=' + encodeURIComponent(n.id) + '">' +
      '<time datetime="' + escHtml(n.date) + '">' + escHtml(newsDateLabel(n.date)) + '</time>' +
      '<span class="ntag">' + pair(n.tagKo, n.tagEn) + '</span>' +
      '<strong>' + pair(n.titleKo, n.titleEn) + '</strong>' + ARROW + '</a></li>';
  }

  var newsFilterKey = 'all';
  function applyNewsFilter() {
    var list = $('#newsList'), empty = $('#newsEmpty');
    if (!list) return;
    var shown = 0;
    $all('li', list).forEach(function (li) {
      var show = newsFilterKey === 'all' || li.getAttribute('data-tag') === newsFilterKey;
      li.hidden = !show;
      if (show) shown += 1;
    });
    if (empty) empty.hidden = shown > 0;
  }

  function loadNewsInto(container, opts) {
    if (!container || !window.fetch) return;
    var qs = opts && opts.limit ? '?limit=' + opts.limit : '';
    fetch('/api/news' + qs).then(function (r) { return r.ok ? r.json() : null; }).then(function (data) {
      if (!data || !data.ok || !data.items) return; // keep the static seed rows already in the DOM
      container.innerHTML = data.items.map(newsRowHtml).join('');
      applyNewsFilter();
    }).catch(function () {
      // offline / store not configured yet: the static seed rows stay as they are
    });
  }

  function setupNews() {
    var list = $('#newsList'), preview = $('#newsPreview');
    var btns = $all('#newsFilters .nf');

    if (list) loadNewsInto(list);
    if (preview) loadNewsInto(preview, { limit: 3 });

    btns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        newsFilterKey = btn.getAttribute('data-key');
        btns.forEach(function (b) { b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
        applyNewsFilter();
      });
    });
  }

  /* ---------------------------------------------- NEWS ARTICLE (news.html) */
  // `photo` is admin-authored free text: either a bare filename (under
  // assets/img/) or a full URL / data: URI from the upload widget.
  function photoUrl(photo) {
    if (!photo) return null;
    if (/^(https?:)?\/\//.test(photo) || photo.indexOf('data:') === 0) return photo;
    return 'assets/img/' + photo;
  }

  function setupArticle() {
    var root = $('#articleRoot');
    if (!root) return;
    var params;
    try { params = new URLSearchParams(window.location.search); } catch (e) { params = null; }
    var id = params ? params.get('id') : null;
    if (!id || !window.fetch) { renderArticleError(root); return; }

    fetch('/api/news/' + encodeURIComponent(id)).then(function (r) {
      if (!r.ok) throw new Error('not found');
      return r.json();
    }).then(function (data) {
      if (!data || !data.ok) throw new Error('bad response');
      renderArticle(root, data.article, data.prevId, data.nextId);
    }).catch(function () {
      renderArticleError(root);
    });
  }

  function setCrumb(ko, en) {
    var crumb = $('#artCrumb');
    if (crumb) crumb.innerHTML = pair(ko, en);
  }

  function renderArticleError(root) {
    // the template ships with a "불러오는 중…" placeholder; replace it so a
    // missing or unknown id does not look like it is still loading
    setCrumb('기사를 찾을 수 없습니다', 'Article not found');
    titleLocked = true;
    document.title = lang() === 'en' ? 'Article not found | CULIVER' : '기사를 찾을 수 없습니다 | 컬리버 CULIVER';
    root.innerHTML = '<div class="article">' +
      '<h1>' + pair('기사를 찾을 수 없습니다', 'Article not found') + '</h1>' +
      '<p class="after"><a class="btn" href="newsroom.html">' + pair('뉴스룸으로', 'Back to Newsroom') + ' ' + ARROW + '</a></p>' +
      '</div>';
  }

  // article title/body support 6 languages (ko/en are always present;
  // vi/th/ja/zh are filled in by hand in the admin editor and may be
  // absent per article). The in-article picker is independent of the
  // site-wide KO/EN toggle, which only switches the chrome.
  var ARTICLE_LANGS = ['ko', 'en', 'vi', 'th', 'ja', 'zh'];
  var ARTICLE_LANG_LABELS = { ko: '한국어', en: 'English', vi: 'Tiếng Việt', th: 'ภาษาไทย', ja: '日本語', zh: '中文' };

  function capLang(l) { return l.charAt(0).toUpperCase() + l.slice(1); }

  function availableArticleLangs(n) {
    return ARTICLE_LANGS.filter(function (l) {
      var t = n['title' + capLang(l)], b = n['body' + capLang(l)];
      return !!(t && String(t).trim()) && Array.isArray(b) && b.length > 0;
    });
  }

  function paintArticleLang(n, l) {
    var titleEl = $('#artTitle'), bodyEl = $('#artBody'), coverEl = $('#artCover');
    var title = n['title' + capLang(l)] || n.titleKo;
    var paras = n['body' + capLang(l)];
    if (!paras || !paras.length) paras = n.bodyKo || [];
    if (titleEl) { titleEl.textContent = title; titleEl.setAttribute('lang', l); }
    if (bodyEl) {
      bodyEl.innerHTML = paras.map(function (p) { return '<p>' + escHtml(p) + '</p>'; }).join('');
      bodyEl.setAttribute('lang', l);
    }
    if (coverEl) coverEl.alt = title;
    titleLocked = true;
    document.title = title + (l === 'ko' ? ' | 컬리버 CULIVER' : ' | CULIVER');
    // the breadcrumb follows the article language picker (6 languages),
    // not the two-language chrome toggle
    setCrumb(title, title);
    $all('.art-lang').forEach(function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-lang') === l ? 'true' : 'false');
    });
  }

  function renderArticle(root, n, prevId, nextId) {
    var langs = availableArticleLangs(n);
    var initial = langs.indexOf(lang()) !== -1 ? lang() : (langs[0] || 'ko');
    var langButtons = langs.length > 1 ? langs.map(function (l) {
      return '<button type="button" class="art-lang" data-lang="' + l + '" lang="' + l + '" aria-pressed="false">' + ARTICLE_LANG_LABELS[l] + '</button>';
    }).join('') : '';
    var prevLink = prevId
      ? '<a href="news.html?id=' + encodeURIComponent(prevId) + '">← ' + pair('이전 글', 'Previous') + '</a>'
      : '<span class="disabled">← ' + pair('이전 글', 'Previous') + '</span>';
    var nextLink = nextId
      ? '<a href="news.html?id=' + encodeURIComponent(nextId) + '">' + pair('다음 글', 'Next') + ' →</a>'
      : '<span class="disabled">' + pair('다음 글', 'Next') + ' →</span>';
    // `biz` comes from a fixed theme enum on the server; only the one
    // known page gets a link, anything else falls back to the newsroom
    var related = n.tagKo === '채용'
      ? '<li><a href="careers.html"><span class="ntag">' + pair('채용', 'Careers') + '</span><strong>' + pair('채용 페이지 보기', 'See the careers page') + '</strong>' + ARROW + '</a></li>'
      : n.biz === 'business.html'
      ? '<li><a href="business.html"><span class="ntag">' + pair('솔루션', 'Solution') + '</span><strong>' + pair('흰다리새우 육상 양식 통합 솔루션 보기', 'See the integrated solution for land-based shrimp farming') + '</strong>' + ARROW + '</a></li>'
      : '<li><a href="newsroom.html"><span class="ntag">' + pair('뉴스룸', 'Newsroom') + '</span><strong>' + pair('다른 소식 보기', 'See other news') + '</strong>' + ARROW + '</a></li>';

    root.innerHTML = '<article class="article">' +
      '<p class="art-meta"><span class="ntag">' + pair(n.tagKo, n.tagEn) + '</span>' +
      '<time datetime="' + escHtml(n.date) + '">' + escHtml(newsDateLabel(n.date)) + '</time></p>' +
      '<h1 id="artTitle"></h1>' +
      (langButtons ? '<div class="art-langs" id="artLangs" role="group" aria-label="Language / 기사 언어">' + langButtons + '</div>' : '') +
      (n.photo ? '<img class="art-cover" id="artCover" alt="">' : '') +
      '<div class="art-body" id="artBody"></div>' +
      '<ul class="nl">' + related + '</ul>' +
      '</article>' +
      '<div class="pager">' + prevLink +
      '<a href="newsroom.html">' + pair('목록', 'List') + '</a>' +
      nextLink + '</div>';

    var cover = $('#artCover');
    if (cover) cover.src = photoUrl(n.photo); // set through the DOM, never through markup

    var langsEl = $('#artLangs');
    if (langsEl) {
      langsEl.addEventListener('click', function (e) {
        var btn = e.target.closest && e.target.closest('.art-lang');
        if (btn) paintArticleLang(n, btn.getAttribute('data-lang'));
      });
    }
    paintArticleLang(n, initial);
    // the site-wide toggle also switches the article when that language exists
    langListeners.push(function (next) {
      if (langs.indexOf(next) !== -1) paintArticleLang(n, next);
    });
  }

  /* ---------------------------------------------- INQUIRY FORM
     One implementation for the home page (도입 상담) and contact.html.
     Posts JSON to /api/contact, which requires name, e-mail and message. */
  var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/; // same rule as api/contact.js
  var MSG = {
    name: { ko: '이름을 입력해 주세요.', en: 'Please enter your name.' },
    email: { ko: '회신 받을 이메일 주소를 입력해 주세요.', en: 'Please enter an email address we can reply to.' },
    emailFormat: { ko: '올바른 이메일 주소를 입력해 주세요.', en: 'Please enter a valid email address.' },
    message: { ko: '문의 내용을 입력해 주세요.', en: 'Please enter your message.' },
    network: { ko: '네트워크 오류입니다. 다시 시도해 주세요.', en: 'Network error. Please try again.' },
    sending: { ko: '보내는 중…', en: 'Sending…' }
  };

  function prefillFromQuery(form) {
    var params;
    try { params = new URLSearchParams(window.location.search); } catch (e) { return; }
    var type = params.get('type');
    // job postings pass both role_ko and role_en; show the one matching
    // the language currently active
    var role = params.get('role_' + lang()) || params.get('role_ko') || params.get('role_en');
    if (type && form.type && form.type.options) {
      var opts = Array.prototype.slice.call(form.type.options).map(function (o) { return o.value; });
      if (opts.indexOf(type) !== -1) form.type.value = type;
    }
    if (role && form.message && !form.message.value) {
      form.message.value = '[' + (lang() === 'en' ? 'Role: ' : '지원 직무: ') + role + ']\n\n';
    }
  }

  // The API answers in Korean. In English the page shows its own message
  // for the known failure cases instead of the Korean `error` text.
  function sendFailureMessage(res, l) {
    var status = res && res.status;
    if (l !== 'en') return (res && res.error) || '전송에 실패했습니다. 다시 시도해 주세요.';
    if (status === 400) return 'Please enter your name, a valid email address and a message.';
    if (status >= 500) return 'We could not send your message because of a server problem. Please try again later.';
    return 'Failed to send. Please try again.';
  }

  function setupForm() {
    $all('[data-contact]').forEach(function (wrap) {
      var form = $('[data-contact-form]', wrap), sent = $('.form-sent', wrap);
      if (!form) return;
      var submit = $('button[type="submit"]', form), errBox = $('.form-error', form), counter = $('[data-counter]', form);
      var max = form.message ? (parseInt(form.message.getAttribute('maxlength'), 10) || 4000) : 4000;

      form.setAttribute('novalidate', ''); // validation below, in the page language
      prefillFromQuery(form);

      function updateCounter() { if (counter && form.message) counter.textContent = form.message.value.length + ' / ' + max; }
      if (form.message) form.message.addEventListener('input', updateCounter);
      updateCounter();

      function fieldError(name, key) {
        var input = form[name], box = $('#cf-' + name + '-err', form);
        if (!input) return;
        if (key) {
          input.setAttribute('aria-invalid', 'true');
          if (box) { box.setAttribute('data-key', key); box.textContent = MSG[key][lang()]; box.hidden = false; }
        } else {
          input.removeAttribute('aria-invalid');
          if (box) { box.removeAttribute('data-key'); box.textContent = ''; box.hidden = true; }
        }
      }
      function validate() {
        var errors = [];
        var name = form.name.value.trim(), email = form.email.value.trim(), message = form.message.value.trim();
        if (!name) errors.push(['name', 'name']);
        if (!email) errors.push(['email', 'email']); else if (!EMAIL_RE.test(email)) errors.push(['email', 'emailFormat']);
        if (!message) errors.push(['message', 'message']);
        ['name', 'email', 'message'].forEach(function (f) { fieldError(f, null); });
        errors.forEach(function (e) { fieldError(e[0], e[1]); });
        if (errors.length) form[errors[0][0]].focus();
        return !errors.length;
      }
      ['name', 'email', 'message'].forEach(function (f) {
        if (form[f]) form[f].addEventListener('input', function () { if (form[f].getAttribute('aria-invalid')) fieldError(f, null); });
      });

      var submitHtml = submit ? submit.innerHTML : '';
      var errorFor = null; // function (lang) -> text, so a language switch can repaint it
      function setError(fn) {
        errorFor = fn || null;
        if (!errBox) return;
        errBox.textContent = errorFor ? errorFor(lang()) : '';
        errBox.hidden = !errorFor;
      }
      langListeners.push(function (l) {
        $all('.fld-err[data-key]', form).forEach(function (box) {
          box.textContent = MSG[box.getAttribute('data-key')][l];
        });
        if (errorFor && errBox) errBox.textContent = errorFor(l);
      });
      function setBusy(busy) {
        if (!submit) return;
        submit.disabled = busy;
        submit.innerHTML = busy ? '<span class="t-ko">' + MSG.sending.ko + '</span><span class="t-en">' + MSG.sending.en + '</span>' : submitHtml;
      }

      form.addEventListener('submit', function (e) {
        e.preventDefault();
        setError(null);
        if (!validate()) return;
        var l = lang(), failed = false;
        var message = form.message.value;
        // the API has no "farm" field: an optional 양식장 정보 line goes
        // at the top of the message
        var farm = form.farm && form.farm.value.trim();
        if (farm) message = '[' + (form.farm.getAttribute('data-prefix-' + l) || '양식장 정보') + '] ' + farm + '\n\n' + message;
        var data = {
          name: form.name.value,
          email: form.email.value,
          company: form.company ? form.company.value : '',
          type: form.type ? form.type.value : '',
          message: message,
          _gotcha: form._gotcha ? form._gotcha.value : ''
        };
        setBusy(true);
        fetch('/api/contact', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(data)
        }).then(function (r) {
          return r.json().catch(function () { return { ok: r.ok }; }).then(function (body) {
            body = body || {};
            body.status = r.status;
            return body;
          });
        }).then(function (res) {
          if (res && res.ok) {
            form.hidden = true;
            if (sent) { sent.hidden = false; sent.focus(); }
          } else {
            failed = true;
            setError(function (cl) { return sendFailureMessage(res, cl); });
          }
        }).catch(function () {
          failed = true;
          setError(function (cl) { return MSG.network[cl]; });
        }).then(function () {
          setBusy(false);
          // the disabled button dropped focus; put it back so the keyboard is not sent to the top
          if (failed && submit) submit.focus();
        });
      });

      var reset = $('[data-form-reset]', wrap);
      if (reset) reset.addEventListener('click', function () {
        if (sent) sent.hidden = true;
        form.hidden = false;
        setError(null);
        form.reset();
        prefillFromQuery(form);
        updateCounter();
        form.name.focus();
      });
    });
  }

  /* ---------------------------------------------- init */
  function init() {
    [setupLang, setupMenu, setupExplorer, setupHero, setupNews, setupArticle, setupForm].forEach(function (fn) {
      try { fn(); } catch (e) { if (window.console) console.error(e); }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
