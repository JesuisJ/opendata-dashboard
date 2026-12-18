// Shared bike charts for one current snapshot: top stations by bikes, and station status counts.
import { baseOptions, color, makeChart, nameScale, valueScale } from "./charts_common.js";
import { formatNumber, t } from "./i18n.js";

function topRow(station) {
  const used = station.mechanical + station.ebike;
  const free = typeof station.docks === "number" ? station.docks : Math.max(station.capacity - used, 0);
  return { ...station, used, empty: free };
}

// Stack segment: 2px gap on its left edge, rounded right end (not on the first segment).
function stackDataset(label, data, hex, rounded) {
  const radius = rounded ? { topRight: 4, bottomRight: 4 } : 0;
  const borderWidth = { left: rounded ? 2 : 0, right: 0, top: 0, bottom: 0 };
  return { label, data, backgroundColor: hex, borderColor: color("surface"), borderWidth, borderSkipped: false, borderRadius: radius };
}

export function buildTopStationsChart(canvas, section) {
  const rows = section.top_stations.map(topRow);
  const labels = rows.map((r) => r.name);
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

// Station counts: no bike / some bikes / no free dock.
export function statusCounts(summary) {
  const { stations, empty_stations: empty, full_stations: full, partial_stations: partial } = summary;
  const middle = typeof partial === "number" ? partial : Math.max(stations - empty - full, 0);
  return [empty, middle, full];
}

export function buildStatusChart(canvas, section) {
  const counts = statusCounts(section.summary);
  const labels = ["empty", "partial", "full"].map((k) => t(`bikes.status.${k}`));
  const scales = { x: valueScale({ ticks: 4 }), y: nameScale(labels) };
  const options = baseOptions({ horizontal: true, scales });
  options.layout.padding.right = 52;
  options.plugins.valueLabels = { mode: "all", peak: -1, texts: counts.map((n) => formatNumber(n, 0)) };
  const hues = [color("track"), color("bike-mech"), color("bike-ebike")];
  const dataset = { label: t("chart.bikes_status.axis"), data: counts, backgroundColor: hues, borderRadius: 4, borderSkipped: false };
  return makeChart(canvas, { type: "bar", data: { labels, datasets: [dataset] }, options }, section);
}
