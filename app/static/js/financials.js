if (!isLoggedIn()) location.href = "/login";

const byId = id => document.getElementById(id);
const form = byId("lookup");
const button = form.querySelector("button");

function showReports(data) {
  byId("company").textContent = data.name + " · " + data.code;
  byId("period").textContent = data.start + " 至 " + data.end + " · " + data.items.length + " 份";
  byId("reports").innerHTML = data.items.map((item, index) => {
    const tag = data.used ? (data.used.includes(index + 1) ? "已分析" : "未纳入") : "";
    return `<li><div class="muted">${esc(item.date)}　${tag}</div>
      <a href="${esc(item.url)}" target="_blank" rel="noopener noreferrer">
        [${index + 1}] ${esc(item.title)} <span style="color:var(--primary)">PDF ↗</span>
      </a></li>`;
  }).join("");
  byId("sources").hidden = false;
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  if (button.disabled) return;
  const symbol = form.elements.code.value.trim().toUpperCase();
  if (!/^[0-9]{6}(\.(SH|SZ|BJ))?$/.test(symbol)) {
    toast("请输入六位 A 股代码", false);
    return;
  }
  const url = "/ai/financials/" + encodeURIComponent(symbol);
  button.disabled = form.elements.code.disabled = true;
  byId("sources").hidden = true;
  byId("analysis").hidden = false;
  byId("answer").textContent = "";
  const status = byId("status");
  status.textContent = "正在检索巨潮资讯…";
  try {
    const data = await api(url);
    showReports(data);
    if (!data.items.length) {
      status.textContent = "近一年未找到中文定期报告，未调用模型。";
      return;
    }
    status.textContent = "正在提取 PDF 数据并调用 DeepSeek，可先阅读上方原文…";
    const result = await api(url, {method: "POST"});
    showReports(result);
    status.textContent = "本次分析依据 " + result.used.length + " 份财报节选，编号对应上方原文。";
    byId("answer").textContent = result.report;
  } catch (error) {
    status.textContent = error.message;
  } finally {
    button.disabled = form.elements.code.disabled = false;
  }
});
