// Paris traffic disruption charts.
import { baseOptions, color, dateScale, highlightGradient, lineDataset, makeChart, nameScale, peakIndex, valueScale } from "./charts_common.js";
import { formatDay, formatNumber, t, weekdayNames } from "./i18n.js";

// "Metro 13", "RER B": mode name is translated, the code is not.
export function lineLabel(line) {
  return `${t(`transport.mode.${line.mode}`)} ${line.code}`;
}

// Lines sorted by 30-day total, most disrupted first (ties keep file order).
export function sortedLineTotals(section) {
  return section.lines
    .map((line) => ({ label: lineLabel(line), total: section.summary.total_by_line[line.id] ?? null }))
    .sort((a, b) => (b.total ?? -1) - (a.total ?? -1));
}

export function buildLineTotalsChart(canvas, section) {
  const rows = sortedLineTotals(section);
  const labels = rows.map((r) => r.label);
  const values = rows.map((r) => r.total);
  const options = baseOptions({ horizontal: true, scales: { x: valueScale({ ticks: 4 }), y: nameScale(labels) } });
  options.plugins.valueLabels = { mode: "all", peak: 0, texts: values.map((v) => (v == null ? null : String(v))) };
  options.plugins.tooltip.callbacks.label = (c) => `${c.label}: ${formatNumber(c.parsed.x)}`;
  const dataset = {
    label: t("chart.transport_by_line.axis"),
    data: values,
    borderRadius: 4,
    backgroundColor: color("transport-soft"),
    gradient: highlightGradient(color("transport"), color("transport-soft"), 0, true),
  };
  return makeChart(canvas, { type: "bar", data: { labels, datasets: [dataset] }, options }, section);
}

export function buildWeekdayChart(canvas, section) {
  const values = section.summary.weekday_mean;
  const labels = weekdayNames();
  const peak = peakIndex(values);
  const options = baseOptions({ scales: { x: dateScale(labels, "all"), y: valueScale() } });
  options.plugins.valueLabels = { mode: "peak", peak, texts: values.map((v) => (v == null ? null : formatNumber(v))) };
  const dataset = {
    label: t("chart.transport_weekday.axis"),
    data: values,
    borderRadius: 4,
    backgroundColor: color("transport-soft"),
    gradient: highlightGradient(color("transport"), color("transport-soft"), peak, false),
  };
  return makeChart(canvas, { type: "bar", data: { labels, datasets: [dataset] }, options }, section);
}

export function buildDailyTotalChart(canvas, section) {
  const labels = section.dates.map(formatDay);
  const options = baseOptions({ scales: { x: dateScale(labels), y: valueScale() } });
  const dataset = lineDataset({ label: t("chart.transport_daily.axis"), data: section.summary.daily_total, hex: color("transport"), area: true });
  return makeChart(canvas, { type: "line", data: { labels, datasets: [dataset] }, options }, section);
}
