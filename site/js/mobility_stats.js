// Pure calculations for the Mobility tab (no DOM, no Chart.js). Null days stay null: never zero.
export const OTHER_MODES = ["scooters", "vans", "heavy", "buses"];

function valueAt(section, mode, index) {
  const value = section.series?.[mode]?.[index];
  return typeof value === "number" ? value : null;
}

// Sum of the non-null values, or null when every value is null.
function sumOrNull(values) {
  const present = values.filter((v) => v != null);
  return present.length ? present.reduce((a, b) => a + b, 0) : null;
}

export function dayTotal(section, index) {
  return sumOrNull(section.modes.map((mode) => valueAt(section, mode, index)));
}

// "Other modes" line: scooters + vans + heavy + buses, per day.
export function otherSeries(section) {
  return section.dates.map((_day, i) => sumOrNull(OTHER_MODES.map((mode) => valueAt(section, mode, i))));
}

export function modeSeries(section, mode) {
  return section.dates.map((_day, i) => valueAt(section, mode, i));
}

// Index of the newest day that has any data, or -1.
export function latestIndex(section) {
  for (let i = section.dates.length - 1; i >= 0; i -= 1) {
    if (dayTotal(section, i) != null) return i;
  }
  return -1;
}

// Bikes per 100 cars on one day; null when either is missing or cars is zero.
export function bikesPer100Cars(section, index) {
  const bikes = valueAt(section, "bikes", index);
  const cars = valueAt(section, "cars", index);
  return bikes == null || !cars ? null : (bikes / cars) * 100;
}

// 30-day totals and shares (%) per mode, biggest first.
export function modeShares(section) {
  const totals = section.modes.map((mode) => ({ mode, total: sumOrNull(modeSeries(section, mode)) ?? 0 }));
  const all = totals.reduce((sum, row) => sum + row.total, 0);
  return totals
    .map((row) => ({ ...row, share: all > 0 ? (row.total / all) * 100 : null }))
    .sort((a, b) => b.total - a.total);
}

// Sorted unique dates with no data at all, plus dates the pipeline flagged as incomplete.
export function missingDates(section) {
  const empty = section.dates.filter((_day, i) => dayTotal(section, i) == null);
  const flagged = (section.flagged_days ?? []).map((f) => f.date).filter((d) => typeof d === "string");
  return [...new Set([...empty, ...flagged])].sort();
}
