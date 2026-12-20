import assert from "node:assert/strict";
import { test } from "node:test";
import {
  bikesPer100Cars, dayTotal, latestIndex, missingDates, modeShares, otherSeries,
} from "../../site/js/mobility_stats.js";

function section() {
  return {
    dates: ["2026-12-01", "2026-12-02", "2026-12-03"],
    modes: ["bikes", "cars", "scooters", "buses"],
    series: { bikes: [10, null, 30], cars: [20, null, 60], scooters: [1, null, 2], buses: [null, null, 3] },
    flagged_days: [{ date: "2026-12-03", total: 95, reference: 300 }],
  };
}

test("dayTotal: sums present values and keeps an empty day null", () => {
  assert.equal(dayTotal(section(), 0), 31);
  assert.equal(dayTotal(section(), 1), null);
});

test("otherSeries: sums the other modes and never turns a gap into zero", () => {
  assert.deepEqual(otherSeries(section()), [1, null, 5]);
});

test("latestIndex: newest day with data, -1 when none", () => {
  assert.equal(latestIndex(section()), 2);
  const empty = { dates: ["d"], modes: ["bikes"], series: { bikes: [null] } };
  assert.equal(latestIndex(empty), -1);
});

test("bikesPer100Cars: ratio, null on a gap or zero cars", () => {
  assert.equal(bikesPer100Cars(section(), 0), 50);
  assert.equal(bikesPer100Cars(section(), 1), null);
  const zeroCars = { ...section(), series: { ...section().series, cars: [0, null, 60] } };
  assert.equal(bikesPer100Cars(zeroCars, 0), null);
});

test("modeShares: biggest first and shares add up to 100", () => {
  const shares = modeShares(section());
  assert.deepEqual(shares.map((row) => row.mode), ["cars", "bikes", "scooters", "buses"]);
  const sum = shares.reduce((acc, row) => acc + row.share, 0);
  assert.ok(Math.abs(sum - 100) < 1e-9);
});

test("missingDates: empty days and flagged days, sorted and unique", () => {
  assert.deepEqual(missingDates(section()), ["2026-12-02", "2026-12-03"]);
});
