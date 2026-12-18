// 30-day bikes history: total bikes line, and empty / full stations lines (two scales, two charts).
import { baseOptions, color, dateScale, lineDataset, makeChart, valueScale } from "./charts_common.js";
import { format, formatDateTime, formatDay, formatNumber, t } from "./i18n.js";

// Tooltip footer: the exact feed time of the hovered day.
function asOfFooter(records) {
  return (items) => format("history.as_of", { datetime: formatDateTime(records[items[0].dataIndex].as_of) });
}

function historyOptions(section, legend) {
  const labels = section.records.map((r) => formatDay(r.date));
  const options = baseOptions({ legend, scales: { x: dateScale(labels), y: valueScale() } });
  options.plugins.tooltip.callbacks.footer = asOfFooter(section.records);
  return { labels, options };
}

function series(section, field, labelKey, hex) {
  const data = section.records.map((r) => r[field]);
  return lineDataset({ label: t(labelKey), data, hex });
}

export function buildBikesTrendChart(canvas, section) {
  const { labels, options } = historyOptions(section, false);
  const total = series(section, "bikes", "history.bikes_total", color("sec-bikes"));
  options.plugins.tooltip.callbacks.label = (c) => `${c.dataset.label}: ${formatNumber(c.parsed.y, 0)}`;
  return makeChart(canvas, { type: "line", data: { labels, datasets: [total] }, options }, section);
}

export function buildStationsTrendChart(canvas, section) {
  const { labels, options } = historyOptions(section, true);
  const datasets = [
    series(section, "empty_stations", "bikes.status.empty", color("transport")),
    series(section, "full_stations", "bikes.status.full", color("sec-bikes")),
  ];
  options.plugins.tooltip.callbacks.label = (c) => `${c.dataset.label}: ${formatNumber(c.parsed.y, 0)}`;
  return makeChart(canvas, { type: "line", data: { labels, datasets }, options }, section);
}
