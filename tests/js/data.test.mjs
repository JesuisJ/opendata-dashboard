import assert from "node:assert/strict";
import { test } from "node:test";
import { getSection, hasAirData, isSectionUsable, isStale, pickCity } from "../../site/js/data.js";

const HOUR = 3600 * 1000;
const NOW = Date.parse("2026-12-20T12:00:00Z");

test("isStale: exactly 36 hours is not stale", () => {
  assert.equal(isStale("2026-12-19T00:00:00Z", NOW), false);
});

test("isStale: one millisecond over 36 hours is stale", () => {
  assert.equal(isStale(new Date(NOW - 36 * HOUR - 1).toISOString(), NOW), true);
});

test("isStale: fresh timestamp is not stale", () => {
  assert.equal(isStale(new Date(NOW - HOUR).toISOString(), NOW), false);
});

test("isStale: invalid or missing values are not stale", () => {
  for (const bad of ["not a date", "", undefined, null]) assert.equal(isStale(bad, NOW), false);
});

test("isStale: custom maxHours", () => {
  assert.equal(isStale(new Date(NOW - 3 * HOUR).toISOString(), NOW, 2), true);
  assert.equal(isStale(new Date(NOW - 2 * HOUR).toISOString(), NOW, 2), false);
});

test("getSection: returns object sections only", () => {
  const dash = { sections: { weather: { a: 1 }, bikes: "x", transport: null } };
  assert.deepEqual(getSection(dash, "weather"), { a: 1 });
  assert.equal(getSection(dash, "bikes"), null);
  assert.equal(getSection(dash, "transport"), null);
  assert.equal(getSection(null, "weather"), null);
  assert.equal(getSection({}, "weather"), null);
});

test("isSectionUsable: weather needs a non-empty cities array", () => {
  assert.equal(isSectionUsable("weather", { cities: [{ id: "paris" }] }), true);
  assert.equal(isSectionUsable("weather", { cities: [] }), false);
  assert.equal(isSectionUsable("weather", { cities: "x" }), false);
  assert.equal(isSectionUsable("weather", {}), false);
  assert.equal(isSectionUsable("weather", null), false);
});

test("isSectionUsable: transport needs all four keys", () => {
  const ok = { dates: [], lines: [], series: {}, summary: {} };
  assert.equal(isSectionUsable("transport", ok), true);
  const { summary: _drop, ...missing } = ok;
  assert.equal(isSectionUsable("transport", missing), false);
});

test("isSectionUsable: bikes needs top_stations array and summary.stations", () => {
  const ok = { as_of: "x", summary: { stations: 0 }, top_stations: [] };
  assert.equal(isSectionUsable("bikes", ok), true);
  assert.equal(isSectionUsable("bikes", { ...ok, summary: {} }), false);
  assert.equal(isSectionUsable("bikes", { ...ok, top_stations: null }), false);
});

test("pickCity: finds by id, falls back to first", () => {
  const weather = { cities: [{ id: "paris" }, { id: "seoul" }] };
  assert.equal(pickCity(weather, "seoul").id, "seoul");
  assert.equal(pickCity(weather, "nowhere").id, "paris");
  assert.equal(pickCity(weather, undefined).id, "paris");
});

test("hasAirData: true only when some value is non-null", () => {
  assert.equal(hasAirData({ series: { pm25_mean: [null, null], eaqi_max: [null] } }), false);
  assert.equal(hasAirData({ series: { pm25_mean: [null], eaqi_max: [0] } }), true);
  assert.equal(hasAirData({ series: {} }), false);
  assert.equal(hasAirData({}), false);
});
