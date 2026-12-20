// Mobility charts: daily lines (cars, bikes, motorbikes, other modes) and 30-day share bars.
import { baseOptions, color, dateScale, highlightGradient, lineDataset, makeChart, nameScale, valueScale } from "./charts_common.js";
import { formatDay, formatNumber, t } from "./i18n.js";
import { modeSeries, modeShares, otherSeries } from "./mobility_stats.js";

// Lines drawn in the daily chart: label key, data, CSS colour name.
export function dailyLines(section) {
  return [
    { key: "mobility.mode.cars", data: modeSeries(section, "cars"), hue: "c-coral" },
    { key: "mobility.mode.bikes", data: modeSeries(section, "bikes"), hue: "c-teal" },
    { key: "mobility.mode.motorbikes", data: modeSeries(section, "motorbikes"), hue: "c-blue" },
    { key: "mobility.mode.other", data: otherSeries(section), hue: "c-lavender" },
  ];
}

// Dots on the last day and on days isolated between gaps (a lone point would otherwise be invisible).
function showDot(data) {
  return (ctx) => {
    const i = ctx.dataIndex;
    return i === data.length - 1 || (data[i] != null && data[i - 1] == null && data[i + 1] == null) ? 4 : 0;
  };
}

function lineFor(line) {
  const dataset = lineDataset({ label: t(line.key), data: line.data, hex: color(line.hue) });
  dataset.pointRadius = showDot(line.data);
  return dataset;
}

export function buildDailyChart(canvas, section) {
  const labels = section.dates.map(formatDay);
  const options = baseOptions({ legend: true, scales: { x: dateScale(labels), y: valueScale() } });
  options.plugins.tooltip.callbacks.label = (c) => `${c.dataset.label}: ${c.parsed.y == null ? "–" : formatNumber(c.parsed.y, 0)}`;
  const datasets = dailyLines(section).map(lineFor);
  return makeChart(canvas, { type: "line", data: { labels, datasets }, options }, section);
}

export function buildShareChart(canvas, section) {
  const rows = modeShares(section);
  const labels = rows.map((r) => t(`mobility.mode.${r.mode}`));
  const values = rows.map((r) => r.share);
  const top = Math.max(0, ...values.filter((v) => v != null));
  const options = baseOptions({ horizontal: true, scales: { x: valueScale({ ticks: 4, suffix: "%", max: Math.ceil((top * 1.2) / 10) * 10 || undefined }), y: nameScale(labels) } });
  options.plugins.valueLabels = { mode: "all", peak: 0, texts: values.map((v) => (v == null ? null : `${formatNumber(v, 1, true)}%`)) };
  options.plugins.tooltip.callbacks.label = (c) => `${c.label}: ${formatNumber(c.parsed.x, 1, true)}%`;
  const dataset = {
    label: t("chart.mobility_share.axis"),
    data: values,
    borderRadius: 4,
    backgroundColor: color("c-rose-soft"),
    gradient: highlightGradient(color("sec-mobility"), color("c-rose-soft"), 0, true),
  };
  return makeChart(canvas, { type: "bar", data: { labels, datasets: [dataset] }, options }, section);
}
