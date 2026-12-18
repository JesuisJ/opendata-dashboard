// Shared bike charts: availability small multiples and the latest snapshot.
import { baseOptions, color, dateScale, lineDataset, makeChart, nameScale, valueScale } from "./charts_common.js";
import { formatDay, formatNumber, t } from "./i18n.js";
import { toKey } from "./ui.js";

export function stationName(station) {
  return t(`bikes.station.${toKey(station.id)}`);
}

// One small-multiple cell: availability (%) of one station over the window, same 0-100 axis for all.
export function buildStationTrendChart(canvas, section, station) {
  const rates = section.summary.fill_rate_daily[station.id] ?? [];
  const data = rates.map((v) => (v == null ? null : v * 100));
  const labels = section.dates.map(formatDay);
  const scales = { x: dateScale(labels, "edges"), y: valueScale({ max: 100, ticks: 3 }) };
  const options = baseOptions({ unit: "%", scales });
  options.scales.y.ticks.stepSize = 50;
  const dataset = lineDataset({ label: stationName(station), data, hex: color("bike-mech"), area: true });
  const config = { type: "line", data: { labels, datasets: [dataset] }, options };
  return makeChart(canvas, config, section, 28);
}

function latestRow(section, station) {
  const latest = section.summary.latest[station.id] ?? {};
  const mechanical = latest.mechanical ?? null;
  const ebike = latest.ebike ?? null;
  const used = (mechanical ?? 0) + (ebike ?? 0);
  return { mechanical, ebike, empty: station.capacity - used, used, capacity: station.capacity };
}

// Stack segment: 2px gap on its left edge, rounded right end (not on the first segment).
function stackDataset(label, data, hex, rounded) {
  const radius = rounded ? { topRight: 4, bottomRight: 4 } : 0;
  const borderWidth = { left: rounded ? 2 : 0, right: 0, top: 0, bottom: 0 };
  return { label, data, backgroundColor: hex, borderColor: color("surface"), borderWidth, borderSkipped: false, borderRadius: radius };
}

export function buildLatestStackChart(canvas, section) {
  const rows = section.stations.map((s) => latestRow(section, s));
  const labels = section.stations.map(stationName);
  const scales = { x: { ...valueScale({ ticks: 4 }), stacked: true }, y: { ...nameScale(labels), stacked: true } };
  const options = baseOptions({ legend: true, horizontal: true, scales });
  options.layout.padding.right = 52;
  options.plugins.valueLabels = { mode: "all", peak: -1, datasetIndex: 2, texts: rows.map((r) => `${r.used} / ${r.capacity}`) };
  options.plugins.tooltip.callbacks.label = (c) => `${c.dataset.label}: ${formatNumber(c.parsed.x)}`;
  const datasets = [
    stackDataset(t("bikes.type.mechanical"), rows.map((r) => r.mechanical), color("bike-mech"), false),
    stackDataset(t("bikes.type.ebike"), rows.map((r) => r.ebike), color("bike-ebike"), true),
    stackDataset(t("bikes.empty_docks"), rows.map((r) => r.empty), color("track"), true),
  ];
  return makeChart(canvas, { type: "bar", data: { labels, datasets }, options }, section);
}
