// Pages does not rebuild with the commits of the workflow, so the data comes from the repository
const DATA_URL = "https://raw.githubusercontent.com/hectorolisan/infinite-monkey-theory/main/data/";

const byId = (id) => document.getElementById(id);
const formatNumber = (value) => value.toLocaleString("es-ES", { useGrouping: "always" });
const formatDate = (value) =>
  new Date(value).toLocaleString("es-ES", { dateStyle: "medium", timeStyle: "short", timeZone: "Atlantic/Canary" });

async function load(name) {
  const response = await fetch(DATA_URL + name, { signal: AbortSignal.timeout(10_000) });
  if (!response.ok) throw new Error(`${name}: HTTP ${response.status}`);
  return response;
}

function recordItem({ prefix, keystrokes, timestamp }) {
  const item = document.createElement("li");
  const text = document.createElement("span");
  text.className = "prefix";
  text.textContent = `«${prefix}»`;
  const time = document.createElement("time");
  time.dateTime = timestamp;
  time.textContent = formatDate(timestamp);
  item.append(text, ` en la tecla ${formatNumber(keystrokes)} `, time);
  return item;
}

function render(stats, target) {
  byId("record").textContent = `${stats.best_length} de ${formatNumber(target.length)}`;
  byId("keystrokes").textContent = formatNumber(stats.total_keystrokes);
  byId("batches").textContent = formatNumber(stats.total_batches);
  byId("found").textContent = stats.best_prefix;
  byId("rest").textContent = target.slice(stats.best_length);
  byId("sample").textContent = stats.last_sample || "Todavía nada";
  byId("history").replaceChildren(...stats.history.map(recordItem).reverse());
  byId("status").textContent = stats.last_updated_utc
    ? `Última actualización: ${formatDate(stats.last_updated_utc)} (hora canaria)`
    : "El mono todavía no ha empezado";
  byId("progress").hidden = false;
}

try {
  const [stats, target] = await Promise.all([
    load("stats.json").then((response) => response.json()),
    load("target.txt").then((response) => response.text()),
  ]);
  render(stats, target.trimEnd());
} catch (error) {
  console.error(error);
  byId("status").textContent = "No se ha podido cargar el progreso. Prueba a recargar la página.";
}
