// "View as table" blocks and chart aria summaries. DOM only: rows come from the same data the charts use.
import { statusCounts } from "./charts_bikes.js";
import { sortedLineTotals } from "./charts_transport.js";
import { BANDS, countBands } from "./charts_weather.js";
import { renderDemoBadge } from "./demo.js";
import { h } from "./dom.js";
import { modeSeries, modeShares, otherSeries } from "./mobility_stats.js";
import { format, formatDateTime, formatFullDay, formatNumber, t, weekdayNames } from "./i18n.js";

function numberCell(value, digits = 1) {
  if (value == null) return h("td", { class: "none", "aria-label": t("status.no_value") }, "–");
  return h("td", {}, formatNumber(value, digits));
}

function textCell(text) {
  return h("th", { scope: "row" }, text);
}

function buildTable(titleKey, section, headers, rows) {
  const caption = h("caption", {}, t(titleKey));
  renderDemoBadge(caption, section);
  const head = h("tr", {}, headers.map((text, i) => h("th", { scope: "col", class: i ? "num" : "" }, text)));
  return h("table", {}, caption, h("thead", {}, head), h("tbody", {}, rows.map((cells) => h("tr", {}, cells))));
}

// Collapsed <details> holding the table. The summary carries the DEMO badge too.
export function tableDetails({ titleKey, section, headers, rows }) {
  const summary = h("summary", {}, h("span", {}, t("table.show")));
  renderDemoBadge(summary, section);
  const wrap = h("div", { class: "table-wrap" }, buildTable(titleKey, section, headers, rows));
  return h("details", { class: "chart-table" }, summary, wrap);
}

function dayRows(dates, ...columns) {
  return dates.map((day, i) => [textCell(formatFullDay(day)), ...columns.map((col) => numberCell(col[i]))]);
}

export function temperatureTable(section, city) {
  const { temp_max_c: max, temp_min_c: min } = city.series;
  return { headers: [t("table.date"), `${t("chart.temperature.max")} (°C)`, `${t("chart.temperature.min")} (°C)`], rows: dayRows(city.dates, max, min) };
}

export function precipTable(section, city) {
  return { headers: [t("table.date"), t("table.precip")], rows: dayRows(city.dates, city.series.precip_mm) };
}

export function pm25Table(section, city) {
  return { headers: [t("table.date"), t("table.pm25")], rows: dayRows(city.dates, city.series.pm25_mean) };
}

export function eaqiTable(section, city) {
  const counts = countBands(city.series.eaqi_max);
  const rows = BANDS.map((key, i) => [textCell(t(`eaqi.band.${key}`)), numberCell(counts[i], 0)]);
  return { headers: [t("table.band"), t("table.days")], rows };
}

export function lineTotalsTable(section) {
  const rows = sortedLineTotals(section).map((r) => [textCell(r.label), numberCell(r.total, 0)]);
  return { headers: [t("table.line"), t("chart.transport_by_line.axis")], rows };
}

export function weekdayTable(section) {
  const names = weekdayNames();
  const rows = section.summary.weekday_mean.map((v, i) => [textCell(names[i]), numberCell(v)]);
  return { headers: [t("table.weekday"), t("chart.transport_weekday.axis")], rows };
}

export function dailyTotalTable(section) {
  return { headers: [t("table.date"), t("chart.transport_daily.axis")], rows: dayRows(section.dates, section.summary.daily_total) };
}

function emptyDocks(station) {
  if (typeof station.docks === "number") return station.docks;
  return Math.max(station.capacity - station.mechanical - station.ebike, 0);
}

export function topStationsTable(section) {
  const rows = section.top_stations.map((s) => [
    textCell(s.name), numberCell(s.mechanical, 0), numberCell(s.ebike, 0), numberCell(emptyDocks(s), 0), numberCell(s.capacity, 0),
  ]);
  const headers = [t("table.station"), t("bikes.type.mechanical"), t("bikes.type.ebike"), t("bikes.empty_docks"), t("table.capacity")];
  return { headers, rows };
}

export function statusTable(section) {
  const counts = statusCounts(section.summary);
  const rows = ["empty", "partial", "full"].map((k, i) => [textCell(t(`bikes.status.${k}`)), numberCell(counts[i], 0)]);
  return { headers: [t("table.status"), t("chart.bikes_status.axis")], rows };
}

export function bikesTrendTable(section) {
  const rows = section.records.map((r) => [textCell(formatFullDay(r.date)), numberCell(r.bikes, 0), numberCell(r.mechanical, 0), numberCell(r.ebike, 0)]);
  return { headers: [t("table.date"), t("history.bikes_total"), t("bikes.type.mechanical"), t("bikes.type.ebike")], rows };
}

export function stationsTrendTable(section) {
  const rows = section.records.map((r) => [textCell(formatFullDay(r.date)), numberCell(r.empty_stations, 0), numberCell(r.full_stations, 0)]);
  return { headers: [t("table.date"), t("bikes.status.empty"), t("bikes.status.full")], rows };
}

// aria-label texts for the canvas: title plus a short summary of what it covers.
export function periodLabel(titleKey, dates) {
  const range = format("chart.period", { from: formatFullDay(dates[0]), to: formatFullDay(dates[dates.length - 1]) });
  return `${t(titleKey)}. ${range}`;
}

export function countLabel(titleKey, count) {
  return `${t(titleKey)}. ${format("chart.aria.items", { count: formatNumber(count, 0) })}`;
}

export function stationsLabel(titleKey, count, asOf) {
  return `${t(titleKey)}. ${format("chart.aria.stations", { count: formatNumber(count, 0), datetime: formatDateTime(asOf) })}`;
}

export function mobilityDailyTable(section) {
  const cols = [modeSeries(section, "cars"), modeSeries(section, "bikes"), modeSeries(section, "motorbikes"), otherSeries(section)];
  const names = ["cars", "bikes", "motorbikes", "other"].map((m) => t(`mobility.mode.${m}`));
  return { headers: [t("table.date"), ...names], rows: section.dates.map((day, i) => [textCell(formatFullDay(day)), ...cols.map((col) => numberCell(col[i], 0))]) };
}

export function mobilityShareTable(section) {
  const rows = modeShares(section).map((r) => [textCell(t(`mobility.mode.${r.mode}`)), h("td", {}, r.share == null ? "–" : formatNumber(r.share, 1, true)), numberCell(r.total, 0)]);
  return { headers: [t("table.mode"), t("table.share"), t("table.total")], rows };
}
