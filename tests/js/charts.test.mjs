import assert from "node:assert/strict";
import { test } from "node:test";
import { statusCounts } from "../../site/js/charts_bikes.js";
import { BANDS, countBands, eaqiBandIndex, eaqiBandKey } from "../../site/js/charts_weather.js";
import { sortedLineTotals } from "../../site/js/charts_transport.js";

test("statusCounts: uses partial_stations when present", () => {
  const summary = { stations: 100, empty_stations: 10, full_stations: 5, partial_stations: 70 };
  assert.deepEqual(statusCounts(summary), [10, 70, 5]);
});

test("statusCounts: derives the middle when partial_stations is absent", () => {
  assert.deepEqual(statusCounts({ stations: 100, empty_stations: 10, full_stations: 5 }), [10, 85, 5]);
});

test("statusCounts: derived middle never goes negative", () => {
  assert.deepEqual(statusCounts({ stations: 10, empty_stations: 8, full_stations: 8 }), [8, 0, 8]);
});

test("statusCounts: partial_stations of 0 is kept, not derived", () => {
  const summary = { stations: 100, empty_stations: 10, full_stations: 5, partial_stations: 0 };
  assert.deepEqual(statusCounts(summary), [10, 0, 5]);
});

test("eaqiBandIndex: band edges", () => {
  const cases = [[0, 0], [20, 0], [20.1, 1], [40, 1], [40.1, 2], [60, 2], [80, 3], [80.1, 4], [100, 4], [100.1, 5], [500, 5]];
  for (const [value, band] of cases) assert.equal(eaqiBandIndex(value), band, `value ${value}`);
});

test("eaqiBandKey: maps index to band name", () => {
  assert.equal(eaqiBandKey(10), "good");
  assert.equal(eaqiBandKey(150), "extremely_poor");
});

test("countBands: ignores null and undefined", () => {
  const counts = countBands([null, 10, 10, 45, undefined, 120]);
  assert.deepEqual(counts, [2, 0, 1, 0, 0, 1]);
  assert.equal(counts.length, BANDS.length);
});

test("countBands: empty and all-null input give zeros", () => {
  assert.deepEqual(countBands([]), [0, 0, 0, 0, 0, 0]);
  assert.deepEqual(countBands([null, null]), [0, 0, 0, 0, 0, 0]);
});

test("sortedLineTotals: sorts descending, ties keep file order, null last", () => {
  const section = {
    lines: [
      { id: "a", mode: "metro", code: "1" },
      { id: "b", mode: "metro", code: "2" },
      { id: "c", mode: "rer", code: "B" },
      { id: "d", mode: "rer", code: "A" },
    ],
    summary: { total_by_line: { a: 5, b: 9, c: 5 } },
  };
  const rows = sortedLineTotals(section);
  assert.deepEqual(rows.map((r) => r.total), [9, 5, 5, null]);
  assert.deepEqual(rows.map((r) => r.label.split(" ")[1]), ["2", "1", "B", "A"]);
});

test("sortedLineTotals: zero total ranks above missing", () => {
  const section = {
    lines: [{ id: "a", mode: "metro", code: "1" }, { id: "b", mode: "metro", code: "2" }],
    summary: { total_by_line: { a: 0 } },
  };
  assert.deepEqual(sortedLineTotals(section).map((r) => r.total), [0, null]);
});
