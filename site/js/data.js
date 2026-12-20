// Reads dashboard.json and picks sections / cities. No calculation here.
export const SECTION_NAMES = ["weather", "transport", "bikes", "mobility"];

const REQUIRED_KEYS = {
  weather: ["cities"],
  transport: ["dates", "lines", "series", "summary"],
  bikes: ["as_of", "summary", "top_stations"],
  mobility: ["dates", "modes", "series"],
};

export async function loadDashboard(url) {
  const response = await fetch(url, { cache: "no-cache" });
  if (!response.ok) throw new Error(`dashboard: HTTP ${response.status}`);
  const data = await response.json();
  if (!data || typeof data !== "object" || typeof data.sections !== "object") {
    throw new Error("dashboard: unexpected structure");
  }
  return data;
}

// True when generatedAt is a valid timestamp older than maxHours. Invalid or missing: false.
export function isStale(generatedAt, nowMs = Date.now(), maxHours = 36) {
  const generatedMs = Date.parse(generatedAt);
  if (Number.isNaN(generatedMs)) return false;
  return nowMs - generatedMs > maxHours * 3600 * 1000;
}

export function getSection(dashboard, name) {
  const section = dashboard?.sections?.[name];
  return section && typeof section === "object" ? section : null;
}

// True when the section has the keys the page needs to draw it.
export function isSectionUsable(name, section) {
  if (!section) return false;
  const hasKeys = REQUIRED_KEYS[name].every((key) => section[key] != null);
  if (name === "weather") return hasKeys && Array.isArray(section.cities) && section.cities.length > 0;
  if (name === "bikes") return hasKeys && Array.isArray(section.top_stations) && section.summary.stations != null;
  if (name === "mobility") return hasKeys && Array.isArray(section.dates) && section.dates.length > 0 && Array.isArray(section.modes);
  return hasKeys;
}

export function pickCity(weather, cityId) {
  return weather.cities.find((city) => city.id === cityId) ?? weather.cities[0];
}

// A city has air data when at least one PM2.5 or EAQI value is not null.
export function hasAirData(city) {
  const values = [...(city.series?.pm25_mean ?? []), ...(city.series?.eaqi_max ?? [])];
  return values.some((value) => value != null);
}
