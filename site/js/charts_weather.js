// Weather and air-quality charts.
import { baseOptions, color, dateScale, highlightGradient, lineDataset, makeChart, nameScale, peakIndex, valueScale } from "./charts_common.js";
import { formatDay, formatNumber, t } from "./i18n.js";

export const BANDS = ["good", "fair", "moderate", "poor", "very_poor", "extremely_poor"];

// Band edges (0-20, 20-40, 40-60, 60-80, 80-100, over 100) are confirmed from the Open-Meteo docs (implementation-design 4-1).
export function eaqiBandIndex(value) {
  if (value > 100) return 5;
  return Math.min(4, Math.floor(Math.max(0, value - 1e-9) / 20));
}

export function countBands(values) {
  const counts = BANDS.map(() => 0);
  values.filter((v) => v != null).forEach((v) => counts[eaqiBandIndex(v)]++);
  return counts;
}

export function eaqiBandKey(value) {
  return BANDS[eaqiBandIndex(value)];
}

function dayLabels(city) {
  return city.dates.map(formatDay);
}

export function buildTemperatureChart(canvas, section, city) {
  const labels = dayLabels(city);
  const options = baseOptions({ legend: true, unit: "°C", scales: { x: dateScale(labels), y: valueScale({ suffix: "°" }) } });
  options.layout.padding.right = 44;
  options.plugins.endLabels = { texts: [t("chart.temperature.max"), t("chart.temperature.min")] };
  const datasets = [
    lineDataset({ label: t("chart.temperature.max"), data: city.series.temp_max_c, hex: color("temp-max") }),
    lineDataset({ label: t("chart.temperature.min"), data: city.series.temp_min_c, hex: color("temp-min") }),
  ];
  return makeChart(canvas, { type: "line", data: { labels, datasets }, options }, section);
}

export function buildPrecipChart(canvas, section, city) {
  const values = city.series.precip_mm;
  const peak = peakIndex(values);
  const labels = dayLabels(city);
  const options = baseOptions({ unit: "mm", scales: { x: dateScale(labels), y: valueScale() } });
  options.plugins.valueLabels = { mode: "peak", peak, texts: values.map((v) => (v == null ? null : formatNumber(v))) };
  const dataset = {
    label: t("chart.precip.title"),
    data: values,
    borderRadius: 4,
    backgroundColor: color("precip-soft"),
    gradient: highlightGradient(color("precip"), color("precip-soft"), peak, false),
  };
  return makeChart(canvas, { type: "bar", data: { labels, datasets: [dataset] }, options }, section);
}

export function buildPm25Chart(canvas, section, city) {
  const labels = dayLabels(city);
  const options = baseOptions({ unit: "µg/m³", scales: { x: dateScale(labels), y: valueScale() } });
  const dataset = lineDataset({ label: "PM2.5", data: city.series.pm25_mean, hex: color("air"), area: true });
  return makeChart(canvas, { type: "line", data: { labels, datasets: [dataset] }, options }, section);
}

export function buildEaqiChart(canvas, section, city) {
  const counts = countBands(city.series.eaqi_max);
  const labels = BANDS.map((key) => t(`eaqi.band.${key}`));
  const options = baseOptions({ unit: "", horizontal: true, scales: { x: valueScale({ ticks: 6 }), y: nameScale(labels) } });
  options.plugins.valueLabels = { mode: "all", peak: -1, texts: counts.map(String) };
  options.plugins.tooltip.callbacks.label = (c) => `${c.label}: ${formatNumber(c.parsed.x)}`;
  const dataset = {
    label: t("chart.eaqi.title"),
    data: counts,
    borderRadius: 4,
    backgroundColor: BANDS.map((_key, i) => color(`eaqi-${i + 1}`)),
  };
  return makeChart(canvas, { type: "bar", data: { labels, datasets: [dataset] }, options }, section);
}
