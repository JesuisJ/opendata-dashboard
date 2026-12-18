// DEMO rule: anything that is not exactly demo === false is treated as DEMO (safe default).
import { SECTION_NAMES, getSection, isSectionUsable } from "./data.js";
import { cssVar, fontFamily, h } from "./dom.js";
import { format, formatList, t } from "./i18n.js";

let bannerClosed = false;

export function isDemo(section) {
  return section?.demo !== false;
}

export function listDemoSections(dashboard) {
  return SECTION_NAMES.filter((name) => {
    const section = getSection(dashboard, name);
    return isSectionUsable(name, section) && isDemo(section);
  });
}

export function renderDemoBadge(parent, section) {
  if (isDemo(section)) parent.append(h("span", { class: "badge" }, t("demo.badge")));
}

// Shows or hides the global banner. Closing hides only the banner (badges and watermarks stay).
export function renderDemoBanner(dashboard) {
  const banner = document.getElementById("demo-banner");
  const demoNames = dashboard ? listDemoSections(dashboard) : [];
  const usable = dashboard ? SECTION_NAMES.filter((n) => isSectionUsable(n, getSection(dashboard, n))) : [];
  banner.hidden = bannerClosed || demoNames.length === 0;
  if (demoNames.length === 0) return;
  const text = demoNames.length === usable.length
    ? t("demo.banner.all")
    : format("demo.banner.partial", { sources: formatList(demoNames.map((n) => t(`source.${n}`))) });
  document.getElementById("demo-banner-text").textContent = text;
}

// Closed state lives only in memory: it survives tab and language changes, not a page reload.
export function initBannerClose() {
  document.getElementById("demo-banner-close").addEventListener("click", () => {
    bannerClosed = true;
    document.getElementById("demo-banner").hidden = true;
  });
}

// Chart.js plugin: translucent DEMO behind the data. Registered only on DEMO charts.
export const demoWatermarkPlugin = {
  id: "demoWatermark",
  beforeDatasetsDraw(chart, _args, options) {
    const area = chart.chartArea;
    if (!area) return;
    const size = options?.fontSize ?? Math.round((area.bottom - area.top) / 3);
    const ctx = chart.ctx;
    ctx.save();
    ctx.translate((area.left + area.right) / 2, (area.top + area.bottom) / 2);
    ctx.rotate((-18 * Math.PI) / 180);
    ctx.font = `900 ${size}px ${fontFamily()}`;
    ctx.fillStyle = cssVar("--watermark");
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(t("demo.watermark"), 0, 0);
    ctx.restore();
  },
};
