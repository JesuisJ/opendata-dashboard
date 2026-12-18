// Page parts that are not charts: tabs, summary cards, selectors, header text, footer, state boxes.
import { eaqiBandIndex, eaqiBandKey } from "./charts_weather.js";
import { sortedLineTotals } from "./charts_transport.js";
import { SECTION_NAMES, getSection, hasAirData } from "./data.js";
import { isDemo, renderDemoBadge } from "./demo.js";
import { clear, h, icon } from "./dom.js";
import { LANGS, format, formatDateTime, formatNumber, t } from "./i18n.js";

let focusTabNext = false;
const TAB_ICONS = { weather: "weather", transport: "train", bikes: "bike" };

// "demo-a" -> "demo_a" (translation keys use underscores). The only place this conversion is done.
export function toKey(id) {
  return id.replaceAll("-", "_");
}

export function destroyCharts(charts) {
  charts.splice(0).forEach((chart) => chart.destroy());
}

function tabButton(name, dashboard, active, onChange) {
  const selected = name === active;
  const button = h("button", { class: `tab ${name}`, role: "tab", type: "button", "aria-selected": String(selected), tabindex: selected ? "0" : "-1" },
    icon(TAB_ICONS[name], "md"), h("span", {}, t(`tab.${name}`)));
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
  const mobilityDemo = ["transport", "bikes"].some((name) => getSection(dashboard, name) && isDemo(getSection(dashboard, name)));
  if (mobilityDemo) footer.append(attributionLine("info", t("attribution.demo_mobility")));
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

function bikesCards(section) {
  const rates = Object.values(section.summary.fill_rate_mean ?? {}).filter((v) => v != null);
  const mean = rates.length ? (rates.reduce((a, b) => a + b, 0) / rates.length) * 100 : null;
  return [
    summaryCard({ hue: "bike-mech", iconId: "bike", labelKey: "summary.bikes.fill_rate", value: mean == null ? null : formatNumber(mean, 0), unit: "%",
      sub: format("bikes.fill_sub", { count: section.stations.length }), section }),
  ];
}

export function renderSummaryCards(host, sectionName, section, city) {
  const builders = { weather: () => weatherCards(section, city), transport: () => transportCards(section), bikes: () => bikesCards(section) };
  clear(host);
  builders[sectionName]().forEach((card) => host.append(card));
}

export function stateBox({ iconId, titleKey, hintKey, error = false, onRetry }) {
  const inner = h("div", {}, icon(iconId, "lg"), h("strong", {}, t(titleKey)), hintKey ? h("span", {}, t(hintKey)) : null);
  if (onRetry) {
    const retry = h("button", { class: "retry", type: "button" }, icon("retry"), h("span", {}, t("status.retry")));
    retry.addEventListener("click", onRetry);
    inner.append(h("br"), retry);
  }
  return h("div", { class: `state${error ? " error" : ""}`, role: error ? "alert" : null }, inner);
}
