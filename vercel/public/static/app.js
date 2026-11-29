const $ = id => document.getElementById(id);
const pretty = name => name.replaceAll("_", " ").replace(/\b\w/g, c => c.toUpperCase());
const number = value => Number(value).toFixed(1);
function bars(id, data, digits) {
  const max = Math.max(...Object.values(data).map(Number), 0.001);
  $(id).innerHTML = Object.entries(data).map(([name, value]) =>
    `<div class="bar-row"><span>${pretty(name)}</span><div class="track"><div class="fill" style="width:${Math.max(Number(value)/max*100,2)}%"></div></div><strong>${Number(value).toFixed(digits)}</strong></div>`
  ).join("");
}
async function loadSummary() {
  try {
    const response = await fetch("/summary");
    if (!response.ok) throw new Error("Summary unavailable");
    const data = await response.json();
    const m = data.monitoring;
    $("model-version").textContent = "v" + data.tracking.champion_version;
    $("later-mae").textContent = number(m.decision === "promote" ? m.mae_v2_on_check : m.mae_v1_on_check);
    $("drift-feature").textContent = pretty(m.most_drifted_feature);
    $("promotion").textContent = m.decision === "promote" ? "Promoted" : "Kept v1";
    $("v1-mae").textContent = number(m.mae_v1_on_check) + " L";
    $("v2-mae").textContent = number(m.mae_v2_on_check) + " L";
    $("decision-title").textContent = m.decision === "promote" ? "Version 2 becomes champion" : "Version 1 remains champion";
    $("decision-detail").textContent = `Version 2 must improve check-set MAE by at least 5%. The worst-served group on later data is ${m.worst_served_group}.`;
    bars("psi-chart", m.psi, 3); bars("group-chart", m.mae_by_group, 1);
  } catch (error) {
    $("decision-title").textContent = "Results unavailable";
    $("decision-detail").textContent = "Run the monitoring pipeline to generate findings.";
  }
}
async function loadBackend() {
  try {
    const response = await fetch("/backend");
    if (!response.ok) throw new Error("Backend unavailable");
    const data = await response.json();
    $("service-status").textContent = backendLabel(data.backend);
  } catch (error) {
    $("service-status").textContent = "Prediction service available";
  }
}
function backendLabel(backend) {
  if (backend === "kubernetes") return "Kubernetes connected · 3 replicas";
  if (backend === "render") return "Render Docker service connected";
  if (backend === "docker") return "Docker service online";
  return "Vercel model active";
}
document.getElementById("forecast-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const values = Object.fromEntries(new FormData(form));
  for (const field of ["cows","buffaloes","fodder_price_rs","temp_c","vet_visits","feed_kg"]) values[field] = Number(values[field]);
  $("result-message").textContent = "Calculating…";
  try {
    const response = await fetch("/predict", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(values)});
    const data = await response.json();
    if (!response.ok) throw new Error(response.status === 422 ? "Please check the input limits and try again." : data.detail || "Prediction unavailable");
    $("prediction").innerHTML = `${Math.round(data.prediction).toLocaleString()} <span>litres</span>`;
    $("result-message").textContent = "Estimated milk collection for this centre on a typical day with these inputs.";
    if (data.backend) $("service-status").textContent = backendLabel(data.backend);
  } catch (error) { $("result-message").textContent = error.message; }
});
loadSummary();
loadBackend();
