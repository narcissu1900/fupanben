if (!isLoggedIn()) location.href = "/login";

const byId = (id) => document.getElementById(id);
const form = byId("lookup");
const button = form.querySelector("button");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (button.disabled) return;
  button.disabled = form.elements.symbol.disabled = form.elements.days.disabled = true;
  byId("facts-card").hidden = true;
  byId("analysis").hidden = false;
  byId("answer").textContent = "";
  const status = byId("status");
  status.textContent = "正在获取指数数据并计算指标…";
  try {
    const data = await api("/ai/market-analysis", {
      method: "POST",
      body: JSON.stringify({
        symbol: form.elements.symbol.value,
        days: parseInt(form.elements.days.value, 10),
      }),
    });
    const rows = Object.entries(data.facts || {})
      .filter(([, v]) => v !== null && v !== undefined)
      .map(([k, v]) => `<tr><th>${esc(k)}</th><td>${esc(String(v))}</td></tr>`)
      .join("");
    byId("facts").innerHTML = rows;
    byId("range").textContent = data.index + " · " + (data.facts["数据区间"] || "");
    byId("facts-card").hidden = false;
    status.textContent = "DeepSeek 研判已生成。";
    byId("answer").textContent = data.report;
  } catch (error) {
    status.textContent = error.message;
  } finally {
    button.disabled = form.elements.symbol.disabled = form.elements.days.disabled = false;
  }
});
