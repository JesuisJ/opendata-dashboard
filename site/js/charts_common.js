// Shared Chart.js helpers: colors from CSS variables, gradients, base options, small plugins.
import { cssVar, fontFamily } from "./dom.js";
import { demoWatermarkPlugin, isDemo } from "./demo.js";
import { formatNumber, getLang } from "./i18n.js";

export function color(name) {
  return cssVar(`--${name}`);
}

export function withAlpha(hex, alpha) {
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${alpha})`;
}

export function applyChartDefaults() {
  const defaults = window.Chart.defaults;
  defaults.font.family = fontFamily();
  defaults.font.size = 11;
  defaults.color = color("ink-2");
}

// One gradient per bar: strong end color at the bar end, fading toward the baseline.
// Built at draw time (see barGradientsPlugin) because bar positions are not known when options are resolved.
function barGradient(canvas, bar, hex, endAlpha, baseAlpha, horizontal) {
  const { x, y, base } = bar;
  if (![x, y, base].every(Number.isFinite)) return hex;
  const grad = horizontal ? canvas.createLinearGradient(base, 0, x, 0) : canvas.createLinearGradient(0, y, 0, base);
  grad.addColorStop(0, withAlpha(hex, horizontal ? baseAlpha : endAlpha));
  grad.addColorStop(1, withAlpha(hex, horizontal ? endAlpha : baseAlpha));
  return grad;
}

export function peakIndex(values) {
  let best = -1;
  values.forEach((v, i) => {
    if (v != null && (best < 0 || v > values[best])) best = i;
  });
  return best;
}

// Dataset setting read by barGradientsPlugin: the peak bar is strong, the others soft.
export function highlightGradient(strong, soft, peak, horizontal) {
  return { strong, soft, peak, horizontal };
}

export const barGradientsPlugin = {
  id: "barGradients",
  beforeDatasetDraw(chart, args) {
    const spec = chart.data.datasets[args.index].gradient;
    if (!spec) return;
    args.meta.data.forEach((bar, i) => {
      const isPeak = i === spec.peak;
      const hex = isPeak ? spec.strong : spec.soft;
      const fill = barGradient(chart.ctx, bar, hex, isPeak ? 1 : 0.9, isPeak ? 0.7 : 0.45, spec.horizontal);
      bar.options = { ...bar.options, backgroundColor: fill };
    });
  },
};

function areaFill(ctx, hex) {
  const area = ctx.chart.chartArea;
  if (!area) return withAlpha(hex, 0.1);
  const grad = ctx.chart.ctx.createLinearGradient(0, area.top, 0, area.bottom);
  grad.addColorStop(0, withAlpha(hex, 0.22));
  grad.addColorStop(1, withAlpha(hex, 0));
  return grad;
}

export function lineDataset({ label, data, hex, area = false }) {
  const last = data.length - 1;
  return {
    label,
    data,
    borderColor: hex,
    borderWidth: 2,
    borderJoinStyle: "round",
    tension: 0,
    spanGaps: false,
    fill: area,
    backgroundColor: area ? (ctx) => areaFill(ctx, hex) : "transparent",
    pointRadius: (ctx) => (ctx.dataIndex === last ? 4 : 0),
    pointHoverRadius: 4,
    pointBackgroundColor: hex,
    pointBorderColor: color("surface"),
    pointBorderWidth: 2,
  };
}

function tooltipConfig(unit, horizontal) {
  const suffix = unit ? ` ${unit}` : "";
  return {
    backgroundColor: color("raised"),
    titleColor: color("ink"),
    bodyColor: color("ink"),
    borderColor: color("axis"),
    borderWidth: 1,
    padding: 8,
    callbacks: {
      label: (c) => `${c.dataset.label}: ${formatNumber(horizontal ? c.parsed.x : c.parsed.y)}${suffix}`,
    },
  };
}

function legendConfig(show) {
  return {
    display: show,
    align: "start",
    labels: { color: color("ink-2"), boxWidth: 12, boxHeight: 12, padding: 12, font: { size: 12 } },
  };
}

export function baseOptions({ legend = false, unit = "", horizontal = false, scales = {} } = {}) {
  return {
    responsive: true,
    maintainAspectRatio: false,
    animation: false,
    locale: getLang(),
    indexAxis: horizontal ? "y" : "x",
    interaction: { mode: "index", axis: horizontal ? "y" : "x", intersect: false },
    // Horizontal bars get room on the right so the value label after the longest bar is not cut off.
    layout: { padding: { top: 16, right: horizontal ? 32 : 4 } },
    plugins: { legend: legendConfig(legend), tooltip: tooltipConfig(unit, horizontal) },
    scales,
  };
}

function gridColor(ctx) {
  return ctx.tick?.value === 0 ? color("axis") : color("grid");
}

export function valueScale({ suffix = "", max, ticks = 5 } = {}) {
  return {
    beginAtZero: true,
    max,
    border: { display: false },
    grid: { color: gridColor },
    ticks: {
      color: color("ink-2"),
      maxTicksLimit: ticks,
      precision: 0,
      callback: (v) => formatNumber(v, 1) + suffix,
    },
  };
}

// Category axis. mode "step": every 7th label (10th below 420px wide). "edges": first and last. "all": every label.
export function dateScale(labels, mode = "step") {
  return {
    type: "category",
    labels,
    offset: true,
    border: { color: color("axis") },
    grid: { display: false },
    ticks: {
      autoSkip: false,
      maxRotation: 0,
      color: color("ink-2"),
      callback(value, index) {
        if (mode === "all") return labels[index];
        if (mode === "edges") return index === 0 || index === labels.length - 1 ? labels[index] : "";
        return index % (this.chart.width < 420 ? 10 : 7) === 0 ? labels[index] : "";
      },
    },
  };
}

// Category axis for horizontal bars (names on the left, width capped at 45% of the chart).
export function nameScale(labels) {
  return {
    type: "category",
    labels,
    border: { color: color("axis") },
    grid: { display: false },
    ticks: { color: color("ink"), font: { weight: 600 } },
    afterFit(scale) {
      scale.width = Math.min(scale.width, scale.chart.width * 0.45);
    },
  };
}

// Draws values next to bars. options: { mode: "all" | "peak", texts: [...], peak: index, datasetIndex }
export const valueLabelsPlugin = {
  id: "valueLabels",
  afterDatasetsDraw(chart, _args, options) {
    if (!options?.mode) return;
    const horizontal = chart.options.indexAxis === "y";
    const bars = chart.getDatasetMeta(options.datasetIndex ?? 0).data;
    bars.forEach((bar, i) => drawBarLabel(chart.ctx, bar, i, options, horizontal));
  },
};

function drawBarLabel(ctx, bar, i, options, horizontal) {
  const strong = i === options.peak;
  const text = options.texts[i];
  const skip = (options.mode === "peak" && !strong) || text == null;
  if (skip || !Number.isFinite(bar.x) || !Number.isFinite(bar.y)) return;
  ctx.save();
  ctx.font = `${strong ? 700 : 400} 11px ${fontFamily()}`;
  ctx.fillStyle = strong ? color("ink") : color("ink-2");
  ctx.textAlign = horizontal ? "left" : "center";
  ctx.textBaseline = horizontal ? "middle" : "bottom";
  ctx.fillText(text, horizontal ? bar.x + 5 : bar.x, horizontal ? bar.y : bar.y - 5);
  ctx.restore();
}

// Direct labels at the end of each line. options: { texts: ["High", "Low"] } (one per dataset).
export const endLabelsPlugin = {
  id: "endLabels",
  afterDatasetsDraw(chart, _args, options) {
    if (!options?.texts) return;
    chart.data.datasets.forEach((_dataset, i) => {
      const points = chart.getDatasetMeta(i).data;
      const point = points[points.length - 1];
      if (!point || !Number.isFinite(point.y)) return;
      const ctx = chart.ctx;
      ctx.save();
      ctx.font = `700 11px ${fontFamily()}`;
      ctx.fillStyle = color("ink");
      ctx.textBaseline = "middle";
      ctx.fillText(options.texts[i], point.x + 8, point.y);
      ctx.restore();
    });
  },
};

// Creates the chart. The DEMO watermark is added whenever isDemo(section) says so.
export function makeChart(canvas, config, section, watermarkSize) {
  const plugins = [barGradientsPlugin, valueLabelsPlugin, endLabelsPlugin, ...(config.plugins ?? [])];
  if (isDemo(section)) {
    plugins.push(demoWatermarkPlugin);
    config.options.plugins.demoWatermark = { fontSize: watermarkSize };
  }
  canvas.setAttribute("role", "img");
  return new window.Chart(canvas, { ...config, plugins });
}
