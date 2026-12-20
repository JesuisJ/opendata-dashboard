// Language selection, string lookup, placeholder substitution, Intl formatting.
export const LANGS = ["en", "fr", "ko"];
const BASE = "en";
let current = BASE;
let strings = {};
let base = {};

export function detectLanguage(search = location.search, navLang = navigator.language) {
  const fromUrl = new URLSearchParams(search).get("lang");
  if (LANGS.includes(fromUrl)) return fromUrl;
  const short = (navLang || BASE).slice(0, 2).toLowerCase();
  return LANGS.includes(short) ? short : BASE;
}

async function fetchStrings(lang) {
  const response = await fetch(`i18n/${lang}.json`);
  if (!response.ok) throw new Error(`locale ${lang}: HTTP ${response.status}`);
  return response.json();
}

// Loads English as the fallback first, then the wanted language. Returns the language actually in use.
export async function loadLocale(lang) {
  if (!Object.keys(base).length) base = await fetchStrings(BASE);
  try {
    strings = lang === BASE ? base : await fetchStrings(lang);
    current = lang;
  } catch {
    strings = base;
    current = BASE;
  }
  document.documentElement.lang = current;
  return current;
}

export function getLang() {
  return current;
}

export function t(key) {
  return strings[key] ?? base[key] ?? key;
}

// Picks "<key>.one" when the current language has it and the count's plural category is "one".
// Only the current language is checked, so a missing form never falls back to English text.
function pluralKey(key, count) {
  if (typeof count !== "number") return key;
  const oneKey = `${key}.one`;
  const hasOne = oneKey in strings;
  return hasOne && new Intl.PluralRules(current).select(count) === "one" ? oneKey : key;
}

// A numeric params.count selects the plural form and is shown localized (no decimals).
export function format(key, params = {}) {
  const values = typeof params.count === "number" ? { ...params, count: formatNumber(params.count, 0) } : params;
  return t(pluralKey(key, params.count)).replace(/\{(\w+)\}/g, (match, name) => (name in values ? values[name] : match));
}

export function applyTranslations(root = document) {
  root.querySelectorAll("[data-i18n]").forEach((node) => {
    node.textContent = t(node.dataset.i18n);
  });
  root.querySelectorAll("[data-i18n-aria-label]").forEach((node) => {
    node.setAttribute("aria-label", t(node.dataset.i18nAriaLabel));
  });
  root.querySelectorAll("[data-i18n-content]").forEach((node) => {
    node.setAttribute("content", t(node.dataset.i18nContent));
  });
}

export function formatNumber(value, digits = 1, fixed = false) {
  return new Intl.NumberFormat(current, {
    maximumFractionDigits: digits,
    minimumFractionDigits: fixed ? digits : 0,
  }).format(value);
}

export function formatDay(isoDate) {
  const date = new Date(`${isoDate.slice(0, 10)}T00:00:00Z`);
  return new Intl.DateTimeFormat(current, { day: "numeric", month: "short", timeZone: "UTC" }).format(date);
}

export function formatFullDay(isoDate) {
  const date = new Date(`${isoDate.slice(0, 10)}T00:00:00Z`);
  return new Intl.DateTimeFormat(current, { dateStyle: "medium", timeZone: "UTC" }).format(date);
}

export function formatDateTime(isoTimestamp) {
  return new Intl.DateTimeFormat(current, { dateStyle: "medium", timeStyle: "short", timeZone: "UTC" }).format(
    new Date(isoTimestamp),
  );
}

export function formatList(items) {
  return new Intl.ListFormat(current, { style: "long", type: "conjunction" }).format(items);
}

// Monday-first short weekday names. 2026-11-16 is a Monday (UTC).
export function weekdayNames() {
  const formatter = new Intl.DateTimeFormat(current, { weekday: "short", timeZone: "UTC" });
  return Array.from({ length: 7 }, (_, i) => formatter.format(new Date(Date.UTC(2026, 10, 16 + i))));
}
