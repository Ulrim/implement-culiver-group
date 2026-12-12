/* ============================================================
   News article storage — a single JSON array kept under one KV key.
   Traffic on a company newsroom is low and single-admin, so one
   read-modify-write per mutation is simpler than per-article keys or
   indexes and needs no locking.
   ============================================================ */
var kv = require('./kv');

var KEY = 'news:list';

// Admin picks a THEME instead of hand-authoring hex/gradient CSS, so
// admin-authored articles match the palette in tools/build_pages.py.
// `biz` is the page the "about" card under an article links to
// (assets/js/main.js BIZ_INFO); null falls back to the careers card.
//   culiver — company / product / technology news (brand blue)
//   group   — neutral notice theme (hiring, general notices). The key is
//             kept as `group` only so already-stored articles keep working.
// Articles stored before the site became 컬리버-only may carry a theme
// key that no longer exists; withPublicFields() renders those with the
// neutral theme instead of failing, and validateInput() no longer accepts
// the old keys for new or edited articles.
var DEFAULT_THEME = 'group';
var THEMES = {
  culiver: { color: '#0E4E78', chipbg: 'rgba(14,78,120,.08)',
    overlay: 'linear-gradient(150deg,rgba(14,78,120,.32),rgba(10,44,70,.55))',
    cover: 'linear-gradient(150deg,rgba(14,78,120,.5),rgba(10,44,70,.7))',
    biz: 'business.html', labelKo: '컬리버', labelEn: 'CULIVER' },
  group: { color: '#0B2438', chipbg: 'rgba(11,36,56,.08)',
    overlay: 'linear-gradient(150deg,rgba(11,36,56,.34),rgba(8,24,38,.6))',
    cover: 'linear-gradient(150deg,rgba(11,36,56,.55),rgba(8,24,38,.75))',
    biz: null, labelKo: '공지', labelEn: 'Notice' }
};

function hasTheme(key) {
  return typeof key === 'string' && Object.prototype.hasOwnProperty.call(THEMES, key);
}

var TAGS = {
  press: { ko: '보도자료', en: 'Press' },
  updates: { ko: '소식', en: 'Updates' },
  hiring: { ko: '채용', en: 'Hiring' }
};

// ko/en are written at build time and must always exist; vi/th/ja/zh are
// filled in by hand in the admin editor (no machine translation), so an
// article may legitimately have some or none of them yet.
var REQUIRED_LANGS = ['ko', 'en'];
var OPTIONAL_LANGS = ['vi', 'th', 'ja', 'zh'];
var LANGS = REQUIRED_LANGS.concat(OPTIONAL_LANGS);

function langKey(prefix, lang) {
  return prefix + lang.charAt(0).toUpperCase() + lang.slice(1);
}

// The 6 seed articles — written into KV on first read so the admin panel
// starts non-empty and can edit/delete them like any other article.
// Keep ids, titles, tags, dates and photos in step with the NEWS list in
// tools/build_pages.py (which renders the static first-paint cards).
// Content comes from the company's own material. That material gives only
// the YEAR for news-1, news-4 and news-6; their month (-01) is a
// placeholder until the company confirms the actual date.
var SEED = [
  { id: 'news-1', theme: 'culiver', tag: 'press', date: '2026-01-01',
    titleKo: '컬리버, 양식 관리 플랫폼 Shrimp365 출시',
    titleEn: 'CULIVER launches the Shrimp365 farm-management platform',
    photo: 'hero.jpg',
    bodyKo: ['컬리버가 흰다리새우 양식 관리 플랫폼 Shrimp365를 출시했습니다. 수질과 생육 데이터를 기반으로 양식장을 관리하는 AI 통합관리 플랫폼(SaaS)이며, 웹과 앱으로 이용할 수 있습니다.',
      '수온·pH·용존산소 등 수질을 매일 3회 측정해 기록하고, 주간 리포트로 문제를 조기에 파악하도록 돕습니다.',
      '컬리버는 플랫폼 출시와 함께 국내외 시장 확장을 시작했습니다.'],
    bodyEn: ['CULIVER has launched Shrimp365, its farm-management platform for whiteleg shrimp. It is an AI-based SaaS platform that manages a farm from water and growth data, available on web and app.',
      'Water quality (temperature, pH, dissolved oxygen and more) is measured and logged three times a day, and a weekly report helps catch problems early.',
      'With the launch, CULIVER has begun expanding in Korea and overseas.'] },
  { id: 'news-2', theme: 'culiver', tag: 'press', date: '2025-05-01',
    titleKo: '컬리버, 복합 유용미생물제제 출시',
    titleEn: 'CULIVER launches its complex probiotic agent',
    photo: 'news-1.jpg',
    bodyKo: ['컬리버가 바실러스·락토바실러스 등 6종을 조합한 복합 유용미생물제제 ‘컬리버 1호’를 출시했습니다. 사육수 수질을 개선하고 유해균을 억제해 흰다리새우 양식의 안정성을 높입니다.',
      '회사는 복합 유용미생물 조성물 및 배합에 대한 특허 출원을 진행 중이며, 유용미생물 투입과 질병 조기진단을 결합해 생존율을 크게 끌어올리고 있습니다.'],
    bodyEn: ['CULIVER has launched ‘Culiver No.1’, a complex probiotic agent combining six strains including Bacillus and Lactobacillus. It improves rearing-water quality and suppresses harmful bacteria, making whiteleg shrimp farming more stable.',
      'The company is filing patents on the probiotic composition and blend, and is raising survival sharply by combining probiotic dosing with early disease diagnosis.'] },
  { id: 'news-3', theme: 'group', tag: 'hiring', date: '2025-01-01',
    titleKo: '컬리버 신입·경력 채용',
    titleEn: 'CULIVER is hiring',
    photo: null,
    bodyKo: ['컬리버가 양식 생산·관리 분야에서 함께 일할 신입·경력 인재를 찾습니다.',
      '자세한 직무 내용과 지원 방법은 채용 페이지에서 확인하실 수 있습니다.'],
    bodyEn: ['CULIVER is looking for new graduates and experienced people to work in aquaculture production and management.',
      'See the careers page for role details and how to apply.'] },
  { id: 'news-4', theme: 'culiver', tag: 'updates', date: '2025-01-01',
    titleKo: '컬리버, 양식 관리 플랫폼 개발 착수',
    titleEn: 'CULIVER begins developing its farm-management platform',
    photo: null,
    bodyKo: ['컬리버가 흰다리새우 양식 관리 플랫폼 개발에 착수했습니다. 수질과 생육 데이터를 기록하고 주간 리포트로 확인하는 서비스를 목표로 합니다.',
      '플랫폼 이름은 2024년에 상표를 확보한 Shrimp365입니다.'],
    bodyEn: ['CULIVER has begun developing a farm-management platform for whiteleg shrimp. The goal is a service that logs water and growth data and reports it weekly.',
      'The platform carries the Shrimp365 name, a trademark the company secured in 2024.'] },
  { id: 'news-5', theme: 'culiver', tag: 'updates', date: '2024-12-01',
    titleKo: '컬리버, 기업부설연구소 설립·벤처기업 확인·TIPS 선정',
    titleEn: 'CULIVER: R&D lab established, venture-firm certified, selected for TIPS',
    photo: null,
    bodyKo: ['컬리버가 기업부설연구소를 설립하고 벤처기업 확인, 전남 청년기업 인증, 정부 TIPS 프로그램 선정 등 기술 기반과 성장 동력을 확보했습니다.',
      'Shrimp365 상표와 아쿠아포닉스 특허를 확보했으며, 데이터 기반 양식 관리 플랫폼 개발을 가속하고 있습니다.'],
    bodyEn: ['CULIVER has established a corporate R&D lab and secured venture-firm certification, Jeonnam youth-enterprise certification, and selection for the government TIPS program.',
      'It has also secured the Shrimp365 trademark and an aquaponics patent, and is speeding up development of its data-based farm-management platform.'] },
  { id: 'news-6', theme: 'culiver', tag: 'updates', date: '2024-01-01',
    titleKo: '컬리버 법인 설립',
    titleEn: 'CULIVER incorporated',
    photo: 'biz-culiver.jpg',
    bodyKo: ['컬리버가 법인을 설립했습니다. 흰다리새우 육상 양식에 필요한 사료·미생물·수질·질병·데이터 관리를 통합 솔루션으로 제공하는 것을 목표로 합니다.',
      '본사는 전남 순천시에 있으며, 대표이사는 정석입니다.'],
    bodyEn: ['CULIVER has been incorporated. Its goal is to provide the feed, microbes, water, disease and data management that land-based whiteleg shrimp farming needs as one integrated solution.',
      'The company is headquartered in Suncheon, Jeonnam, and its CEO is Jeong Seok.'] }
];

function withPublicFields(a) {
  // unknown / retired theme keys (old stored data) render as the neutral theme
  var themeKey = hasTheme(a.theme) ? a.theme : DEFAULT_THEME;
  var theme = THEMES[themeKey];
  var tag = TAGS[a.tag] || TAGS.updates;
  var out = {
    id: a.id,
    theme: themeKey,
    tag: a.tag,
    tagKo: tag.ko, tagEn: tag.en,
    date: a.date,
    photo: a.photo || null,
    color: theme.color, chipbg: theme.chipbg, overlay: theme.overlay, cover: theme.cover,
    biz: theme.biz, themeLabelKo: theme.labelKo, themeLabelEn: theme.labelEn,
    published: a.published !== false,
    createdAt: a.createdAt, updatedAt: a.updatedAt
  };
  // always return all 6 languages' keys (empty string/array if that
  // language hasn't been filled in yet) so callers never have to guard
  // against a missing key, only against an empty value
  LANGS.forEach(function (lang) {
    var tk = langKey('title', lang), bk = langKey('body', lang);
    out[tk] = a[tk] || '';
    out[bk] = Array.isArray(a[bk]) ? a[bk] : [];
  });
  return out;
}

function seedRecord(s) {
  var now = 1750000000000; // fixed epoch for seed data; real writes stamp Date.now() at call time
  return Object.assign({ published: true, createdAt: now, updatedAt: now }, s);
}

async function loadAll() {
  var raw = await kv.kvGet(KEY);
  if (raw == null) {
    var seeded = SEED.map(seedRecord);
    await kv.kvSet(KEY, JSON.stringify(seeded));
    return seeded;
  }
  try {
    return JSON.parse(raw);
  } catch (e) {
    return [];
  }
}

async function saveAll(list) {
  await kv.kvSet(KEY, JSON.stringify(list));
}

function sortByDateDesc(list) {
  return list.slice().sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; });
}

function slugify(titleKo, existingIds) {
  var base = 'news-' + Date.now().toString(36);
  var id = base, n = 1;
  while (existingIds.indexOf(id) !== -1) { id = base + '-' + n; n++; }
  return id;
}

async function list(opts) {
  opts = opts || {};
  var all = sortByDateDesc(await loadAll());
  var visible = opts.includeDrafts ? all : all.filter(function (a) { return a.published !== false; });
  var limited = typeof opts.limit === 'number' ? visible.slice(0, opts.limit) : visible;
  return limited.map(withPublicFields);
}

async function getWithNeighbors(id, opts) {
  opts = opts || {};
  var all = sortByDateDesc(await loadAll());
  var visible = opts.includeDrafts ? all : all.filter(function (a) { return a.published !== false; });
  var idx = visible.findIndex(function (a) { return a.id === id; });
  if (idx === -1) return null;
  return {
    article: withPublicFields(visible[idx]),
    prevId: idx < visible.length - 1 ? visible[idx + 1].id : null, // older
    nextId: idx > 0 ? visible[idx - 1].id : null // newer
  };
}

function validateInput(body) {
  var errors = [];
  if (!body || typeof body !== 'object') return ['Invalid payload'];
  REQUIRED_LANGS.forEach(function (lang) {
    var tk = langKey('title', lang), bk = langKey('body', lang);
    if (!body[tk] || !String(body[tk]).trim()) errors.push(tk + ' is required');
    // check against the EFFECTIVE (trimmed, blank-line-filtered) content,
    // not the raw array — otherwise e.g. bodyKo: ['   '] passes here as
    // "non-empty" but sanitizeRecord's identical trim+filter collapses it
    // to [], silently saving a "required" language with no body
    var bodyArr = Array.isArray(body[bk]) ? body[bk].filter(function (p) { return p != null && String(p).trim(); }) : [];
    if (!bodyArr.length) errors.push(bk + ' must be a non-empty array');
  });
  OPTIONAL_LANGS.forEach(function (lang) {
    var tk = langKey('title', lang), bk = langKey('body', lang);
    if (body[tk] != null && typeof body[tk] !== 'string') errors.push(tk + ' must be a string');
    if (body[bk] != null && !Array.isArray(body[bk])) errors.push(bk + ' must be an array');
  });
  if (!hasTheme(body.theme)) errors.push('theme must be one of ' + Object.keys(THEMES).join(', '));
  if (!TAGS[body.tag]) errors.push('tag must be one of ' + Object.keys(TAGS).join(', '));
  if (!body.date || !/^\d{4}-\d{2}-\d{2}$/.test(body.date)) errors.push('date must be YYYY-MM-DD');
  return errors;
}

// photo is either a short URL (real Blob store / hand-pasted link) or,
// when BLOB_READ_WRITE_TOKEN isn't configured yet, a full base64 data:
// URI from api/_lib/blob.js's fallback (see its own comment) — a 4MB
// image (api/admin/upload.js's own cap) base64-encodes to ~5.6M
// characters, so the cap here must clear that, not just a normal URL.
var PHOTO_MAX_CHARS = 6000000;
var PARAGRAPH_MAX_CHARS = 2000;

function sanitizeRecord(body) {
  var out = {
    theme: body.theme,
    tag: body.tag,
    date: body.date,
    photo: body.photo ? String(body.photo).trim().slice(0, PHOTO_MAX_CHARS) : null,
    published: body.published !== false
  };
  LANGS.forEach(function (lang) {
    var tk = langKey('title', lang), bk = langKey('body', lang);
    out[tk] = body[tk] ? String(body[tk]).trim().slice(0, 200) : '';
    out[bk] = Array.isArray(body[bk])
      ? body[bk].map(function (p) { return String(p).trim().slice(0, PARAGRAPH_MAX_CHARS); }).filter(Boolean).slice(0, 40)
      : [];
  });
  return out;
}

async function create(body) {
  var errors = validateInput(body);
  if (errors.length) return { error: errors.join('; ') };
  var all = await loadAll();
  var now = Date.now();
  var record = Object.assign(
    { id: slugify(body.titleKo, all.map(function (a) { return a.id; })), createdAt: now, updatedAt: now },
    sanitizeRecord(body)
  );
  all.push(record);
  await saveAll(all);
  return { article: withPublicFields(record) };
}

async function update(id, body) {
  var errors = validateInput(body);
  if (errors.length) return { error: errors.join('; ') };
  var all = await loadAll();
  var idx = all.findIndex(function (a) { return a.id === id; });
  if (idx === -1) return { notFound: true };
  var record = Object.assign({}, all[idx], sanitizeRecord(body), { updatedAt: Date.now() });
  all[idx] = record;
  await saveAll(all);
  return { article: withPublicFields(record) };
}

async function remove(id) {
  var all = await loadAll();
  var next = all.filter(function (a) { return a.id !== id; });
  if (next.length === all.length) return { notFound: true };
  await saveAll(next);
  return { ok: true };
}

module.exports = {
  THEMES: THEMES, TAGS: TAGS,
  LANGS: LANGS, REQUIRED_LANGS: REQUIRED_LANGS, OPTIONAL_LANGS: OPTIONAL_LANGS,
  list: list, getWithNeighbors: getWithNeighbors,
  create: create, update: update, remove: remove
};
