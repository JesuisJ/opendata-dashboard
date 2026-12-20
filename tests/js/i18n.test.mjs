import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { detectLanguage, format, formatDay, formatList, formatNumber, getLang, loadLocale, t, weekdayNames } from "../../site/js/i18n.js";
import { tabLabel } from "../../site/js/ui.js";

const readLocale = (lang) => JSON.parse(readFileSync(new URL(`../../site/i18n/${lang}.json`, import.meta.url)));

// Minimal browser stubs: loadLocale reads i18n/<lang>.json via fetch and sets document.documentElement.lang.
globalThis.document = { documentElement: {} };
globalThis.fetch = async (url) => {
  const lang = /i18n\/(\w+)\.json/.exec(url)?.[1];
  try {
    return { ok: true, json: async () => readLocale(lang) };
  } catch {
    return { ok: false, status: 404 };
  }
};

test("detectLanguage: URL param wins, then navigator, then English", () => {
  assert.equal(detectLanguage("?lang=ko", "fr-FR"), "ko");
  assert.equal(detectLanguage("?lang=xx", "fr-FR"), "fr");
  assert.equal(detectLanguage("", "KO-kr"), "ko");
  assert.equal(detectLanguage("", "de-DE"), "en");
  assert.equal(detectLanguage("", ""), "en");
});

test("loadLocale: unknown language falls back to English", async () => {
  assert.equal(await loadLocale("zz"), "en");
  assert.equal(getLang(), "en");
  assert.equal(document.documentElement.lang, "en");
});

test("t: returns the key itself when no translation exists", async () => {
  await loadLocale("en");
  assert.equal(t("no.such.key"), "no.such.key");
});

test("format: fills placeholders", async () => {
  await loadLocale("en");
  const out = format("chart.period", { from: "A", to: "B" });
  assert.equal(out, "Covers A to B");
});

test("format: missing placeholder stays as written", async () => {
  await loadLocale("en");
  assert.equal(format("chart.period", { from: "A" }), "Covers A to {to}");
  assert.equal(format("chart.period"), "Covers {from} to {to}");
});

test("format: falsy values (0, empty string) are substituted", async () => {
  await loadLocale("en");
  assert.equal(format("chart.period", { from: 0, to: "" }), "Covers 0 to ");
});

test("every locale has the same keys as English", () => {
  const en = Object.keys(readLocale("en")).sort();
  for (const lang of ["fr", "ko"]) assert.deepEqual(Object.keys(readLocale(lang)).sort(), en, lang);
});

test("formatNumber: digits and fixed", async () => {
  await loadLocale("en");
  assert.equal(formatNumber(1234.567), "1,234.6");
  assert.equal(formatNumber(2, 1, true), "2.0");
  assert.equal(formatNumber(2.04, 0), "2");
});

test("formatDay: English short day, UTC date only", async () => {
  await loadLocale("en");
  assert.equal(formatDay("2026-12-20T23:59:59Z"), "Dec 20");
});

test("formatList and weekdayNames", async () => {
  await loadLocale("en");
  assert.equal(formatList(["a", "b", "c"]), "a, b, and c");
  const days = weekdayNames();
  assert.equal(days.length, 7);
  assert.equal(days[0], "Mon");
});

test("tabLabel: bikes uses Velib name only for real data (demo === false)", async () => {
  await loadLocale("en");
  assert.equal(tabLabel("bikes", { demo: false }), "Vélib' bikes");
  assert.equal(tabLabel("bikes", { demo: true }), "Shared bikes");
  assert.equal(tabLabel("bikes", null), "Shared bikes");
  assert.equal(tabLabel("weather", { demo: false }), "Weather & air quality");
});
