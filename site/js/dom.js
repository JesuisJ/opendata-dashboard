// Small DOM helpers: element builder, icon from the inline SVG sprite, CSS variable reader.
const SVG_NS = "http://www.w3.org/2000/svg";

export function h(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (value === false || value == null) continue;
    node.setAttribute(key, value === true ? "" : value);
  }
  for (const child of children.flat()) {
    if (child == null || child === false) continue;
    node.append(child);
  }
  return node;
}

export function icon(id, size = "") {
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("class", `ico ${size}`.trim());
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  const use = document.createElementNS(SVG_NS, "use");
  use.setAttribute("href", `#i-${id}`);
  svg.append(use);
  return svg;
}

export function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

export function fontFamily() {
  return getComputedStyle(document.body).fontFamily;
}

export function clear(node) {
  node.replaceChildren();
}
