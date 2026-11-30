const sector = document.getElementById("sector");
const region = document.getElementById("region");
const runBtn = document.getElementById("runBtn");
const statusEl = document.getElementById("status");

async function loadRegions() {
  const response = await fetch(`/api/regions?sector=${sector.value}`);
  const regions = await response.json();
  region.innerHTML = regions.map(r => `<option value="${r}">${r}</option>`).join("");
}
sector.addEventListener("change", loadRegions);
loadRegions();

runBtn.addEventListener("click", async () => {
  runBtn.disabled = true;
  statusEl.textContent = "Training model and generating prediction...";
  try {
    const response = await fetch("/api/predict", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({sector: sector.value, region: region.value})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Prediction failed");
    document.getElementById("results").classList.remove("hidden");
    document.getElementById("resultTitle").textContent = `${data.sector} · ${data.region}`;
    document.getElementById("pressureBadge").textContent = `${data.pressure_label} pressure`;
    document.getElementById("demand").textContent = data.predicted_demand_index;
    document.getElementById("predYear").textContent = `Prediction year: ${data.prediction_year}`;
    document.getElementById("supply").textContent = data.supply_index;
    document.getElementById("pressure").textContent = `${data.pressure_percent}%`;
    document.getElementById("mae").textContent = data.mae ?? "Not available";
    document.getElementById("r2").textContent = data.r2 ?? "Not available";
    document.getElementById("factors").innerHTML = data.top_factors.map(f =>
      `<div class="factor"><span>${f.name}</span><b>${(f.importance*100).toFixed(1)}%</b></div>`
    ).join("");
    document.getElementById("notice").textContent = data.notice;
    statusEl.textContent = "Prediction generated successfully.";
  } catch (error) {
    statusEl.textContent = error.message;
  } finally {
    runBtn.disabled = false;
  }
});
