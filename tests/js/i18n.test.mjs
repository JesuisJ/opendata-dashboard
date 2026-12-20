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

const baseKeys = (lang) => Object.keys(readLocale(lang)).filter((k) => !k.endsWith(".one")).sort();
const placeholders = (text) => (text.match(/\{\w+\}/g) ?? []).sort();

test("every locale has the same base keys as English", () => {
  for (const lang of ["fr", "ko"]) assert.deepEqual(baseKeys(lang), baseKeys("en"), lang);
});

test("every .one key has a base key with the same placeholders", () => {
  for (const lang of ["en", "fr", "ko"]) {
    const data = readLocale(lang);
    for (const key of Object.keys(data).filter((k) => k.endsWith(".one"))) {
      const baseKey = key.slice(0, -4);
      assert.ok(baseKey in data, `${lang}: ${key} has no base key`);
      assert.deepEqual(placeholders(data[key]), placeholders(data[baseKey]), `${lang}: ${key}`);
    }
  }
});

test("format: English plural (1 singular, 2 plural, 1000 localized)", async () => {
  await loadLocale("en");
  assert.equal(format("chart.aria.items", { count: 1 }), "1 category");
  assert.equal(format("chart.aria.items", { count: 2 }), "2 categories");
  assert.equal(format("chart.aria.items", { count: 1000 }), "1,000 categories");
});

test("format: French treats 0 and 1 as singular", async () => {
  await loadLocale("fr");
  assert.equal(format("transport.top_count", { count: 0 }), "0 perturbation");
  assert.equal(format("transport.top_count", { count: 1 }), "1 perturbation");
  assert.equal(format("transport.top_count", { count: 2 }), "2 perturbations");
});

test("format: Korean has no plural form", async () => {
  await loadLocale("ko");
  assert.equal(format("transport.top_count", { count: 1 }), "장애 1건");
});

test("format: key without .one keeps the old behaviour; string count never picks .one", async () => {
  await loadLocale("en");
  assert.equal(format("bikes.share_sub", { count: 1, total: "12" }), "1 of 12 stations");
  assert.equal(format("chart.aria.items", { count: "1" }), "1 categories");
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
