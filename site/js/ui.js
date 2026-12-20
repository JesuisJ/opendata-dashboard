// Page parts that are not charts: tabs, summary cards, selectors, header text, footer, state boxes.
import { eaqiBandIndex, eaqiBandKey } from "./charts_weather.js";
import { sortedLineTotals } from "./charts_transport.js";
import { SECTION_NAMES, getSection, hasAirData, isStale } from "./data.js";
import { bikesPer100Cars, dayTotal, latestIndex } from "./mobility_stats.js";
import { isDemo, renderDemoBadge } from "./demo.js";
import { clear, h, icon } from "./dom.js";
import { LANGS, format, formatDateTime, formatFullDay, formatNumber, t } from "./i18n.js";

let focusTabNext = false;
const TAB_ICONS = { weather: "weather", transport: "train", bikes: "bike", mobility: "traffic" };

export function destroyCharts(charts) {
  charts.splice(0).forEach((chart) => chart.destroy());
}

// Tab and panel title. Real Vélib' data names the service; DEMO bikes keep the generic name.
export function tabLabel(name, section) {
  return t(name === "bikes" && section?.demo === false ? "tab.bikes_live" : `tab.${name}`);
}

function tabButton(name, dashboard, active, onChange) {
  const selected = name === active;
  const button = h("button", { class: `tab ${name}`, role: "tab", type: "button", "aria-selected": String(selected), tabindex: selected ? "0" : "-1" },
    icon(TAB_ICONS[name], "md"), h("span", {}, tabLabel(name, getSection(dashboard, name))));
  renderDemoBadge(button, getSection(dashboard, name));
  button.addEventListener("click", () => onChange(name));
  return button;
}

function moveTabFocus(event, active, onChange) {
  const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
  let index = SECTION_NAMES.indexOf(active);
  if (event.key === "Home") index = 0;
  else if (event.key === "End") index = SECTION_NAMES.length - 1;
  else if (step) index = (index + step + SECTION_NAMES.length) % SECTION_NAMES.length;
  else return;
  event.preventDefault();
  focusTabNext = true;
  onChange(SECTION_NAMES[index]);
}

export function renderTabs(dashboard, active, onChange) {
  const list = document.getElementById("tablist");
  clear(list);
  list.onkeydown = (event) => moveTabFocus(event, active, onChange);
  SECTION_NAMES.forEach((name) => list.append(tabButton(name, dashboard, active, onChange)));
  if (focusTabNext) list.querySelector('[aria-selected="true"]').focus();
  focusTabNext = false;
}

export function renderLanguageSelector(active, onPick) {
  const group = document.getElementById("lang");
  clear(group);
  LANGS.forEach((lang) => {
    const button = h("button", { type: "button", "aria-pressed": String(lang === active), lang }, lang.toUpperCase());
    button.addEventListener("click", () => onPick(lang));
    group.append(button);
  });
}

export function renderCitySelector(host, cities, selectedId, onPick) {
  clear(host);
  host.append(icon("pin", "md"));
  cities.forEach((city) => {
    const chip = h("button", { class: "chip", type: "button", "aria-pressed": String(city.id === selectedId) }, t(`city.${city.id}`));
    chip.addEventListener("click", () => onPick(city.id));
    host.append(chip);
  });
}

export function renderUpdatedAt(dashboard) {
  const node = document.getElementById("updated");
  node.textContent = dashboard
    ? format("app.updated", { datetime: formatDateTime(dashboard.generated_at), days: dashboard.window_days })
    : "";
  node.parentElement.hidden = !dashboard;
  renderStaleWarning(dashboard);
}

const STALE_HOURS = 36;

// Warning next to the updated line when the data is older than STALE_HOURS.
function renderStaleWarning(dashboard) {
  const box = document.getElementById("stale");
  const stale = Boolean(dashboard) && isStale(dashboard.generated_at, Date.now(), STALE_HOURS);
  box.hidden = !stale;
  document.getElementById("stale-text").textContent = stale ? format("status.stale", { hours: STALE_HOURS }) : "";
}

function attributionLine(iconId, text) {
  return h("p", {}, icon(iconId), h("span", {}, text));
}

// Footer: weather source (or a DEMO note when weather is a sample) and the DEMO note for traffic and bikes.
export function renderAttribution(dashboard) {
  const footer = document.getElementById("attribution");
  clear(footer);
  if (!dashboard) return;
  const weather = getSection(dashboard, "weather");
  if (weather) {
    footer.append(isDemo(weather) ? attributionLine("info", t("attribution.demo_weather")) : attributionLine("source", t("attribution.weather")));
  }
  const transport = getSection(dashboard, "transport");
  if (transport && isDemo(transport)) footer.append(attributionLine("info", t("attribution.demo_mobility")));
  const bikes = getSection(dashboard, "bikes");
  if (bikes) footer.append(isDemo(bikes) ? attributionLine("info", t("attribution.demo_bikes")) : attributionLine("source", t("attribution.bikes")));
  const mobility = getSection(dashboard, "mobility");
  if (mobility) footer.append(isDemo(mobility) ? attributionLine("info", t("attribution.demo_mobility_counts")) : attributionLine("source", t("attribution.mobility")));
}

function summaryCard({ hue, iconId, labelKey, value, unit = "", sub = null, swatch = null, section }) {
  const top = h("div", { class: "top" }, h("span", { class: "tile" }, icon(iconId, "md")));
  renderDemoBadge(top, section);
  const valueNode = value == null
    ? h("div", { class: "value none", "aria-label": t("status.no_value") }, "–")
    : h("div", { class: "value" }, value, unit ? h("small", {}, unit) : null);
  const subNode = sub ? h("div", { class: "sub" }, swatch ? h("span", { class: "swatch", style: `background:var(--${swatch})` }) : null, sub) : null;
  return h("div", { class: "card", style: `--hue:var(--${hue})` }, top, h("div", { class: "label" }, t(labelKey)), valueNode, subNode);
}

function fixed(value, digits = 1) {
  return value == null ? null : formatNumber(value, digits, true);
}

function weatherCards(section, city) {
  const s = city.summary;
  const air = hasAirData(city);
  const band = air && s.eaqi_max != null ? eaqiBandIndex(s.eaqi_max) : null;
  return [
    summaryCard({ hue: "temp-max", iconId: "temp-up", labelKey: "summary.temp_max_mean", value: fixed(s.temp_max_mean_c), unit: "°C", section }),
    summaryCard({ hue: "temp-min", iconId: "temp-down", labelKey: "summary.temp_min_mean", value: fixed(s.temp_min_mean_c), unit: "°C", section }),
    summaryCard({ hue: "precip", iconId: "drop", labelKey: "summary.precip_total", value: fixed(s.precip_total_mm), unit: "mm", section }),
    summaryCard({ hue: "air", iconId: "particles", labelKey: "summary.pm25_mean", value: air ? fixed(s.pm25_mean) : null, unit: "µg/m³", section }),
    summaryCard({ hue: "air", iconId: "gauge", labelKey: "summary.eaqi_max", value: air && s.eaqi_max != null ? formatNumber(s.eaqi_max, 0) : null,
      sub: band == null ? null : t(`eaqi.band.${eaqiBandKey(s.eaqi_max)}`), swatch: band == null ? null : `eaqi-${band + 1}`, section }),
  ];
}

function transportCards(section) {
  const top = sortedLineTotals(section)[0];
  return [
    summaryCard({ hue: "transport", iconId: "train", labelKey: "summary.transport.total", value: section.summary.total == null ? null : formatNumber(section.summary.total, 0), section }),
    summaryCard({ hue: "transport", iconId: "route", labelKey: "summary.transport.top_line", value: top?.total == null ? null : top.label,
      sub: top?.total == null ? null : format("transport.top_count", { count: formatNumber(top.total, 0) }), section }),
  ];
}

function percent(count, total) {
  return total > 0 ? formatNumber((count / total) * 100, 0) : null;
}

function bikesCards(section) {
  const s = section.summary;
  const share = (count) => format("bikes.share_sub", { count: formatNumber(count, 0), total: formatNumber(s.stations, 0) });
  return [
    summaryCard({ hue: "bike-mech", iconId: "bike", labelKey: "summary.bikes.total", value: formatNumber(s.bikes, 0),
      sub: format("bikes.total_sub", { mechanical: formatNumber(s.mechanical, 0), ebike: formatNumber(s.ebike, 0) }), section }),
    summaryCard({ hue: "bike-ebike", iconId: "bike", labelKey: "summary.bikes.ebike_share", value: percent(s.ebike, s.bikes), unit: "%", section }),
    summaryCard({ hue: "bike-mech", iconId: "bike", labelKey: "summary.bikes.empty_share", value: percent(s.empty_stations, s.stations), unit: "%", sub: share(s.empty_stations), section }),
    summaryCard({ hue: "bike-mech", iconId: "bike", labelKey: "summary.bikes.full_share", value: percent(s.full_stations, s.stations), unit: "%", sub: share(s.full_stations), section }),
  ];
}

function mobilityCards(section) {
  const i = latestIndex(section);
  const total = i < 0 ? null : dayTotal(section, i);
  const bikes = i < 0 ? null : section.series.bikes?.[i] ?? null;
  const ratio = i < 0 ? null : bikesPer100Cars(section, i);
  const sub = i < 0 ? null : format("mobility.card_date", { date: formatFullDay(section.dates[i]) });
  const card = (iconId, labelKey, value) => summaryCard({ hue: "sec-mobility", iconId, labelKey, value: value == null ? null : formatNumber(value, 0), sub, section });
  return [card("traffic", "summary.mobility.total", total), card("bike", "summary.mobility.bikes", bikes), card("route", "summary.mobility.ratio", ratio)];
}

export function renderSummaryCards(host, sectionName, section, city) {
  const builders = { weather: () => weatherCards(section, city), transport: () => transportCards(section), bikes: () => bikesCards(section), mobility: () => mobilityCards(section) };
  clear(host);
  builders[sectionName]().forEach((card) => host.append(card));
}

export function stateBox({ iconId, titleKey, titleText, hintKey, error = false, onRetry }) {
  const inner = h("div", {}, icon(iconId, "lg"), h("strong", {}, titleText ?? t(titleKey)), hintKey ? h("span", {}, t(hintKey)) : null);
  if (onRetry) {
    const retry = h("button", { class: "retry", type: "button" }, icon("retry"), h("span", {}, t("status.retry")));
    retry.addEventListener("click", onRetry);
    inner.append(h("br"), retry);
  }
  return h("div", { class: `state${error ? " error" : ""}`, role: error ? "alert" : null }, inner);
}
