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

// Seed articles — the two 컬리버 news items that exist in the company's
// own material, with their source wording. Keep ids, titles, tags, dates
// and photos in step with the NEWS list in tools/build_pages.py (which
// renders the static first-paint cards). No photo: the company has not
// supplied any, so the cards/articles use the photo-less design.
var SEED = [
  { id: 'news-1', theme: 'culiver', tag: 'press', date: '2025-05-01',
    titleKo: '컬리버, 복합 유용미생물제제 출시',
    titleEn: 'CULIVER launches its complex probiotic agent',
    photo: null,
    bodyKo: ['컬리버가 바실러스·락토바실러스 등 6종을 조합한 복합 유용미생물제제 ‘컬리버 1호’를 출시했습니다. 사육수 수질을 개선하고 유해균을 억제해 흰다리새우 양식의 안정성을 높입니다.',
      '회사는 복합 유용미생물 조성물 및 배합에 대한 특허 출원을 진행 중이며, 유용미생물 투입과 질병 조기진단을 결합해 생존율을 크게 끌어올리고 있습니다.'],
    bodyEn: ['CULIVER has launched ‘Culiver No.1’, a complex probiotic agent combining six strains including Bacillus and Lactobacillus. It improves rearing-water quality and suppresses harmful bacteria, making whiteleg shrimp farming more stable.',
      'The company is filing patents on the probiotic composition and blend, and is raising survival sharply by combining probiotic dosing with early disease diagnosis.'] },
  { id: 'news-2', theme: 'culiver', tag: 'updates', date: '2024-12-01',
    titleKo: '컬리버, 기업부설연구소 설립·벤처기업 확인·TIPS 선정',
    titleEn: 'CULIVER: R&D lab established, venture-firm certified, selected for TIPS',
    photo: null,
    bodyKo: ['컬리버가 기업부설연구소를 설립하고 벤처기업 확인, 전남 청년기업 인증, 정부 TIPS 프로그램 선정 등 기술 기반과 성장 동력을 확보했습니다.',
      'Shrimp365 상표와 아쿠아포닉스 특허를 확보했으며, 데이터 기반 양식 관리 플랫폼 개발을 가속하고 있습니다.'],
    bodyEn: ['CULIVER has established a corporate R&D lab and secured its technical base and growth drivers, including venture-firm certification, Jeonnam youth-enterprise certification, and selection for the government TIPS program.',
      'It has also secured the Shrimp365 trademark and an aquaponics patent, and is speeding up development of its data-based farm-management platform.'] }
];

// One-time seed migration. Earlier versions of this site seeded the store
// with six articles (ids news-1 … news-6) about a company group that no
// longer exists on the site; a store seeded back then would keep showing
// them forever, because seeding used to happen only when the list was
// empty. SEED_VERSION is stored next to the list; when the stored marker
// is older than the current version, loadAll() drops every article whose
// id is one of the legacy seed ids, inserts the current SEED, leaves all
// other (admin-authored) articles untouched and in their order, and then
// writes the marker. Bump SEED_VERSION only when SEED is replaced again.
var SEED_VERSION = 2;
var SEED_VERSION_KEY = 'news:seed-version';
var LEGACY_SEED_IDS = ['news-1', 'news-2', 'news-3', 'news-4', 'news-5', 'news-6'];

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

function migrateSeed(list) {
  var kept = list.filter(function (a) { return !a || LEGACY_SEED_IDS.indexOf(a.id) === -1; });
  return SEED.map(seedRecord).concat(kept);
}

async function loadAll() {
  var raw = await kv.kvGet(KEY);
  var list;
  if (raw == null) {
    list = [];
  } else {
    try {
      list = JSON.parse(raw);
    } catch (e) {
      return []; // unreadable store: show nothing, and do not overwrite it
    }
    if (!Array.isArray(list)) return [];
  }
  var marker = Number(await kv.kvGet(SEED_VERSION_KEY));
  if (marker >= SEED_VERSION) return list;
  // Not migrated yet (fresh store, or one seeded by an older version).
  // The result depends only on the stored list, so two requests racing
  // here write the same thing; the list is written before the marker so
  // a failure in between simply repeats the migration next time.
  var migrated = migrateSeed(list);
  await kv.kvSet(KEY, JSON.stringify(migrated));
  await kv.kvSet(SEED_VERSION_KEY, String(SEED_VERSION));
  return migrated;
}

async function saveAll(list) {
  await kv.kvSet(KEY, JSON.stringify(list));
}

function sortByDateDesc(list) {
  return list.slice().sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; });
}

function newId(existingIds) {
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
    { id: newId(all.map(function (a) { return a.id; })), createdAt: now, updatedAt: now },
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
