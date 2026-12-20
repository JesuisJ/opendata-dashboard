// Wires everything in order. No logic of its own beyond state.
import { applyChartDefaults } from "./charts_common.js";
import { SECTION_NAMES, loadDashboard } from "./data.js";
import { initBannerClose, renderDemoBanner } from "./demo.js";
import { clear } from "./dom.js";
import { applyTranslations, detectLanguage, loadLocale } from "./i18n.js";
import { renderPanel } from "./panels.js";
import { destroyCharts, renderAttribution, renderLanguageSelector, renderTabs, renderUpdatedAt, stateBox } from "./ui.js";

const DATA_URL = "data/dashboard.json";
// Local preview only (`--demo` output). Its sections are all marked DEMO on screen.
// The published _site/ has no demo file, so a missing real file shows the error state.
const DEMO_DATA_URL = "data/demo/dashboard.json";
const state = { lang: "en", dashboard: null, cityId: null, charts: [] };

function tabFromHash() {
  const name = location.hash.slice(1);
  return SECTION_NAMES.includes(name) ? name : "weather";
}

function showLoadError() {
  const host = document.getElementById("content");
  clear(host);
  host.append(stateBox({ iconId: "error", titleKey: "status.load_error", hintKey: "status.load_error_hint", error: true, onRetry: start }));
  renderDemoBanner(null);
  clear(document.getElementById("tablist"));
  renderUpdatedAt(null);
  renderAttribution(null);
}

function renderAll() {
  destroyCharts(state.charts);
  const tab = tabFromHash();
  const ctx = { cityId: state.cityId, charts: state.charts, onCity: (id) => { state.cityId = id; renderAll(); } };
  renderUpdatedAt(state.dashboard);
  renderDemoBanner(state.dashboard);
  renderTabs(state.dashboard, tab, (name) => { location.hash = name; });
  renderPanel(document.getElementById("content"), tab, state.dashboard, ctx);
  state.cityId = ctx.cityId;
  renderAttribution(state.dashboard);
}

function render() {
  document.getElementById("content").removeAttribute("aria-busy");
  applyTranslations(document);
  renderLanguageSelector(state.lang, setLanguage);
  if (state.dashboard) renderAll();
  else showLoadError();
}

async function setLanguage(lang) {
  state.lang = await loadLocale(lang);
  const url = new URL(location.href);
  url.searchParams.set("lang", state.lang);
  history.replaceState(null, "", url);
  render();
}

async function loadDemoOrNull() {
  try {
    return await loadDashboard(DEMO_DATA_URL);
  } catch {
    return null;
  }
}

async function start() {
  try {
    state.dashboard = await loadDashboard(DATA_URL);
  } catch {
    state.dashboard = await loadDemoOrNull();
  }
  render();
}

export async function init() {
  state.lang = await loadLocale(detectLanguage());
  applyChartDefaults();
  initBannerClose();
  addEventListener("hashchange", () => state.dashboard && renderAll());
  addEventListener("pagehide", () => destroyCharts(state.charts));
  await start();
}

init();
