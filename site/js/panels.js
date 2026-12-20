// Builds the content of one tab: panel head, cards, chart cards. Wires data to charts.
import { buildDailyChart, buildShareChart } from "./charts_mobility.js";
import { buildStatusChart, buildTopStationsChart } from "./charts_bikes.js";
import { buildBikesTrendChart, buildStationsTrendChart } from "./charts_history.js";
import { buildDailyTotalChart, buildLineTotalsChart, buildWeekdayChart } from "./charts_transport.js";
import { buildEaqiChart, buildPm25Chart, buildPrecipChart, buildTemperatureChart } from "./charts_weather.js";
import { getSection, hasAirData, isSectionUsable, pickCity } from "./data.js";
import { renderDemoBadge, isDemo } from "./demo.js";
import { clear, h, icon } from "./dom.js";
import { format, formatDateTime, formatDay, formatList, formatNumber, t } from "./i18n.js";
import { missingDates } from "./mobility_stats.js";
import { bikesTrendTable, mobilityDailyTable, mobilityShareTable, dailyTotalTable, countLabel, eaqiTable, lineTotalsTable, periodLabel, pm25Table, precipTable, statusTable, stationsTrendTable, stationsLabel, tableDetails, temperatureTable, topStationsTable, weekdayTable } from "./tables.js";
import { renderCitySelector, renderSummaryCards, stateBox, tabLabel } from "./ui.js";

const SECTION_ICON = { weather: "weather", transport: "train", bikes: "bike", mobility: "traffic" };

function panelHead(name, section, scopeIcon, scopeText) {
  const title = h("h2", {}, icon(SECTION_ICON[name], "md"), h("span", {}, tabLabel(name, section)));
  renderDemoBadge(title, section);
  const scope = h("span", { class: "scope" }, icon(scopeIcon), h("span", {}, scopeText));
  return h("div", { class: `panel-head sec-${name}` }, title, scope);
}

// Chart card with a canvas. Returns { figure, canvas }.
// `label` is the canvas aria-label; `table` is { headers, rows } for the "View as table" block.
function chartCard({ titleKey, unit, section, wide = false, size = "", legend = null, label = null, table = null }) {
  const title = h("h3", {}, h("span", {}, t(titleKey)));
  renderDemoBadge(title, section);
  const canvas = h("canvas", { role: "img", "aria-label": label ?? t(titleKey) });
  const figure = h("figure", { class: `chart${wide ? " wide" : ""}` }, title, unit ? h("div", { class: "unit" }, unit) : null, legend, h("div", { class: `plot ${size}`.trim() }, canvas));
  if (table) figure.append(tableDetails({ titleKey, section, ...table }));
  return { figure, canvas };
}

function emptyAirCard(titleKey, section, wide) {
  const title = h("h3", {}, h("span", {}, t(titleKey)));
  renderDemoBadge(title, section);
  const box = stateBox({ iconId: "empty", titleKey: "status.no_air", hintKey: "status.no_air_hint" });
  return h("figure", { class: `chart${wide ? " wide" : ""}` }, title, h("div", { class: "unit" }, "\u00a0"), box);
}

function weatherCharts(section, city, charts) {
  const grid = h("div", { class: "grid" });
  const add = (card, build) => { grid.append(card.figure); charts.push(build(card.canvas, section, city)); };
  const days = (key) => ({ label: periodLabel(key, city.dates) });
  add(chartCard({ titleKey: "chart.temperature.title", unit: "°C", section, wide: true, size: "tall", ...days("chart.temperature.title"), table: temperatureTable(section, city) }), buildTemperatureChart);
  add(chartCard({ titleKey: "chart.precip.title", unit: "mm", section, ...days("chart.precip.title"), table: precipTable(section, city) }), buildPrecipChart);
  if (!hasAirData(city)) {
    grid.append(emptyAirCard("chart.pm25.title", section, false), emptyAirCard("chart.eaqi.title", section, true));
    return grid;
  }
  add(chartCard({ titleKey: "chart.pm25.title", unit: "µg/m³", section, ...days("chart.pm25.title"), table: pm25Table(section, city) }), buildPm25Chart);
  const eaqiLabel = periodLabel("chart.eaqi.title", city.dates);
  const eaqi = chartCard({ titleKey: "chart.eaqi.title", unit: t("chart.eaqi.axis"), section, wide: true, label: eaqiLabel, table: eaqiTable(section, city) });
  eaqi.figure.append(h("figcaption", {}, t("chart.eaqi.note")));
  add(eaqi, buildEaqiChart);
  return grid;
}

function renderWeather(host, dashboard, ctx) {
  const section = getSection(dashboard, "weather");
  const city = pickCity(section, ctx.cityId);
  ctx.cityId = city.id;
  const demo = isDemo(section);
  host.append(panelHead("weather", section, demo ? "info" : "source", t(demo ? "weather.scope_demo" : "weather.scope")));
  const cities = h("div", { class: "cities", role: "group", "aria-label": t("nav.cities") });
  renderCitySelector(cities, section.cities, city.id, ctx.onCity);
  const cards = h("div", { class: "cards" });
  renderSummaryCards(cards, "weather", section, city);
  host.append(cities, cards, weatherCharts(section, city, ctx.charts));
}

function renderTransport(host, dashboard, ctx) {
  const section = getSection(dashboard, "transport");
  host.append(panelHead("transport", section, "info", t("transport.scope")));
  const cards = h("div", { class: "cards" });
  renderSummaryCards(cards, "transport", section);
  const grid = h("div", { class: "grid" });
  const parts = [
    [{ titleKey: "chart.transport_by_line.title", unit: t("chart.transport_by_line.axis"), label: countLabel("chart.transport_by_line.title", section.lines.length), table: lineTotalsTable(section) }, buildLineTotalsChart],
    [{ titleKey: "chart.transport_weekday.title", unit: t("chart.transport_weekday.axis"), label: periodLabel("chart.transport_weekday.title", section.dates), table: weekdayTable(section) }, buildWeekdayChart],
    [{ titleKey: "chart.transport_daily.title", unit: t("chart.transport_daily.axis"), wide: true, label: periodLabel("chart.transport_daily.title", section.dates), table: dailyTotalTable(section) }, buildDailyTotalChart],
  ];
  parts.forEach(([spec, build]) => {
    const card = chartCard({ ...spec, section, size: spec.wide ? "" : "tall" });
    grid.append(card.figure);
    ctx.charts.push(build(card.canvas, section));
  });
  host.append(cards, grid);
}

function bikesScope(section) {
  return section.demo === false ? t("bikes.scope") : t("bikes.scope_demo");
}

function emptyHistoryCard(titleKey, section, days) {
  const title = h("h3", {}, h("span", {}, t(titleKey)));
  renderDemoBadge(title, section);
  const box = stateBox({ iconId: "empty", titleText: format("history.building", { days: formatNumber(days, 0) }) });
  return h("figure", { class: "chart wide" }, title, box);
}

// Two history cards below the snapshot charts. No section: nothing. Fewer than 2 days: notice boxes.
function historyCards(dashboard, ctx) {
  const section = getSection(dashboard, "bikes_history");
  if (!section || !Array.isArray(section.records)) return [];
  const days = section.records.length;
  const titles = ["history.bikes.title", "history.stations.title"];
  if (days < 2) return titles.map((key) => emptyHistoryCard(key, section, days));
  const label = (key) => ({ label: periodLabel(key, section.records.map((r) => r.date)) });
  const trend = chartCard({ titleKey: titles[0], unit: t("history.bikes.unit"), section, wide: true, ...label(titles[0]), table: bikesTrendTable(section) });
  const stations = chartCard({ titleKey: titles[1], unit: t("chart.bikes_status.axis"), section, wide: true, ...label(titles[1]), table: stationsTrendTable(section) });
  ctx.charts.push(buildBikesTrendChart(trend.canvas, section), buildStationsTrendChart(stations.canvas, section));
  return [trend.figure, stations.figure];
}

function renderBikes(host, dashboard, ctx) {
  const section = getSection(dashboard, "bikes");
  host.append(panelHead("bikes", section, section.demo === false ? "source" : "info", bikesScope(section)));
  const cards = h("div", { class: "cards" });
  renderSummaryCards(cards, "bikes", section);
  const unit = format("bikes.top_unit", { datetime: formatDateTime(section.as_of) });
  const topLabel = stationsLabel("chart.bikes_top.title", section.top_stations.length, section.as_of);
  const top = chartCard({ titleKey: "chart.bikes_top.title", unit, section, wide: true, size: "tall", label: topLabel, table: topStationsTable(section) });
  const statusLabel = countLabel("chart.bikes_status.title", 3);
  const status = chartCard({ titleKey: "chart.bikes_status.title", unit: t("chart.bikes_status.axis"), section, wide: true, label: statusLabel, table: statusTable(section) });
  ctx.charts.push(buildTopStationsChart(top.canvas, section), buildStatusChart(status.canvas, section));
  const note = h("p", { class: "note" }, format("bikes.excluded_note", { count: formatNumber(section.excluded_stations ?? 0, 0) }));
  host.append(cards, h("div", { class: "grid" }, top.figure, status.figure, ...historyCards(dashboard, ctx)), note);
}

// Short note listing days with no data or flagged as incomplete. Nothing to say: null.
function mobilityNote(section) {
  const dates = missingDates(section);
  return dates.length ? h("p", { class: "note" }, icon("warn"), h("span", {}, format("mobility.gaps_note", { dates: formatList(dates.map(formatDay)) }))) : null;
}

function renderMobility(host, dashboard, ctx) {
  const section = getSection(dashboard, "mobility");
  host.append(panelHead("mobility", section, section.demo === false ? "source" : "info", t(section.demo === false ? "mobility.scope" : "mobility.scope_demo")));
  const cards = h("div", { class: "cards" });
  renderSummaryCards(cards, "mobility", section);
  const daily = chartCard({ titleKey: "chart.mobility_daily.title", unit: t("chart.mobility_daily.axis"), section, wide: true, size: "tall", label: periodLabel("chart.mobility_daily.title", section.dates), table: mobilityDailyTable(section) });
  daily.figure.append(h("figcaption", {}, t("mobility.other_hint")));
  const share = chartCard({ titleKey: "chart.mobility_share.title", unit: t("chart.mobility_share.axis"), section, wide: true, size: "tall", label: countLabel("chart.mobility_share.title", section.modes.length), table: mobilityShareTable(section) });
  ctx.charts.push(buildDailyChart(daily.canvas, section), buildShareChart(share.canvas, section));
  host.append(cards, h("div", { class: "grid" }, daily.figure, share.figure), mobilityNote(section));
}

const RENDERERS = { weather: renderWeather, transport: renderTransport, bikes: renderBikes, mobility: renderMobility };

// ctx: { cityId, onCity, charts }. A section that is missing or fails to draw becomes an "unavailable" box.
export function renderPanel(host, name, dashboard, ctx) {
  clear(host);
  const section = getSection(dashboard, name);
  if (isSectionUsable(name, section)) {
    try {
      RENDERERS[name](host, dashboard, ctx);
      return;
    } catch (error) {
      ctx.charts.splice(0).forEach((chart) => chart.destroy());
      clear(host);
      console.error(`panel ${name} failed`, error);
    }
  }
  host.append(stateBox({ iconId: "empty", titleKey: "status.section_unavailable" }));
}
