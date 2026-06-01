const requestEditor = document.querySelector("#requestEditor");
const formMessage = document.querySelector("#formMessage");
const loadSampleBtn = document.querySelector("#loadSampleBtn");
const processBtn = document.querySelector("#processBtn");
const apiStatus = document.querySelector("#apiStatus");
const statusDot = document.querySelector(".status-dot");

const moneyFormatter = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0
});

const labels = {
  totalAssets: "Total Assets",
  totalLiabilities: "Total Liabilities",
  totalEquity: "Total Equity",
  cash: "Cash / Bank",
  accountsReceivable: "Accounts Receivable",
  inventory: "Inventory",
  fixedAssets: "Fixed Assets",
  otherAssets: "Other Assets",
  currentLiabilities: "Current Liabilities",
  longTermLiabilities: "Long-Term Liabilities",
  ownerEquity: "Owner Equity",
  revenue: "Revenue",
  costOfGoodsSold: "Cost of Goods Sold",
  grossProfit: "Gross Profit",
  operatingExpenses: "Operating Expenses",
  netIncome: "Net Income",
  operatingCashFlow: "Operating Cash Flow",
  investingCashFlow: "Investing Cash Flow",
  financingCashFlow: "Financing Cash Flow",
  netCashFlow: "Net Cash Flow"
};

loadSampleBtn.addEventListener("click", loadSample);
processBtn.addEventListener("click", processData);

checkApi();
loadSample();

async function checkApi() {
  try {
    const response = await fetch("/api");
    if (!response.ok) {
      throw new Error("API did not respond correctly.");
    }

    apiStatus.textContent = "Connected";
    statusDot.classList.add("ok");
    statusDot.classList.remove("bad");
  } catch {
    apiStatus.textContent = "Not reachable";
    statusDot.classList.add("bad");
    statusDot.classList.remove("ok");
  }
}

async function loadSample() {
  setMessage("Loading sample company data...");

  try {
    const response = await fetch("/api/accounting-assistant/sample");
    const sample = await readJsonResponse(response);
    requestEditor.value = JSON.stringify(sample, null, 2);
    setMessage("Sample loaded. Click Process Data to generate accounting output.");
  } catch (error) {
    setMessage(error.message, true);
  }
}

async function processData() {
  let request;

  try {
    request = JSON.parse(requestEditor.value);
  } catch {
    setMessage("The company data is not valid JSON. Check commas, quotes, and brackets.", true);
    return;
  }

  setMessage("Processing company data...");
  processBtn.disabled = true;

  try {
    const response = await fetch("/api/accounting-assistant/process", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(request)
    });

    const result = await readJsonResponse(response);
    renderResult(result);
    setMessage("Accounting review completed.");
  } catch (error) {
    setMessage(error.message, true);
  } finally {
    processBtn.disabled = false;
  }
}

async function readJsonResponse(response) {
  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed with status ${response.status}.`);
  }

  return response.json();
}

function renderResult(result) {
  renderMetrics(result);
  renderReviewSummary(result.caReviewSummary ?? []);
  renderClassifications(result.classifications ?? []);
  renderJournalEntries(result.journalEntries ?? []);
  renderStatements(result.financialStatements);
}

function renderMetrics(result) {
  const classifications = result.classifications ?? [];
  const autoApproved = classifications.filter((item) => item.reviewStatus === "AutoApproved").length;
  const needsAttention = classifications.length - autoApproved;

  setText("#companyName", result.companyName ?? "Unknown");
  setText("#transactionCount", classifications.length);
  setText("#autoApprovedCount", autoApproved);
  setText("#reviewCount", needsAttention);
}

function renderReviewSummary(summary) {
  const list = document.querySelector("#reviewSummary");
  list.innerHTML = "";

  if (summary.length === 0) {
    list.appendChild(createElement("li", "No CA review summary returned."));
    return;
  }

  summary.forEach((item) => {
    list.appendChild(createElement("li", item));
  });
}

function renderClassifications(classifications) {
  const tbody = document.querySelector("#classificationRows");
  tbody.innerHTML = "";

  if (classifications.length === 0) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.colSpan = 7;
    cell.textContent = "No classifications yet.";
    row.appendChild(cell);
    tbody.appendChild(row);
    return;
  }

  classifications.forEach((item) => {
    const row = document.createElement("tr");
    const amountClass = item.transaction.amount < 0 ? "amount negative" : "amount positive";

    row.append(
      tableCell(item.transaction.date),
      tableCell(item.transaction.description),
      tableCell(formatMoney(item.transaction.amount), amountClass),
      tableCell(item.suggestedLedger),
      tableCell(item.accountType),
      statusCell(item.reviewStatus),
      tableCell(item.reason)
    );

    tbody.appendChild(row);
  });
}

function renderJournalEntries(entries) {
  const container = document.querySelector("#journalEntries");
  container.innerHTML = "";

  if (entries.length === 0) {
    container.appendChild(createElement("p", "No journal entries yet.", "empty-state"));
    return;
  }

  entries.forEach((entry) => {
    const wrapper = document.createElement("article");
    wrapper.className = "journal-entry";

    const head = document.createElement("div");
    head.className = "journal-head";

    const title = document.createElement("div");
    title.append(
      createElement("strong", entry.narration),
      createElement("span", entry.date)
    );

    const badge = createElement("span", entry.reviewStatus, `badge ${entry.reviewStatus}`);
    head.append(title, badge);

    const lines = document.createElement("div");
    lines.className = "journal-lines";

    entry.lines.forEach((line) => {
      const journalLine = document.createElement("div");
      journalLine.className = "journal-line";
      journalLine.append(
        createElement("span", line.ledger),
        createElement("span", line.debit ? formatMoney(line.debit) : "-", "amount"),
        createElement("span", line.credit ? formatMoney(line.credit) : "-", "amount")
      );
      lines.appendChild(journalLine);
    });

    wrapper.append(head, lines);
    container.appendChild(wrapper);
  });
}

function renderStatements(statements) {
  renderStatement("#incomeStatement", statements?.incomeStatement);
  renderStatement("#balanceSheet", statements?.balanceSheet);
  renderStatement("#cashFlowStatement", statements?.cashFlowStatement);
}

function renderStatement(selector, statement) {
  const list = document.querySelector(selector);
  list.innerHTML = "";

  if (!statement) {
    list.appendChild(createElement("p", "No data yet.", "empty-state"));
    return;
  }

  Object.entries(statement).forEach(([key, value]) => {
    const row = document.createElement("div");
    const term = document.createElement("dt");
    const detail = document.createElement("dd");

    term.textContent = labels[key] ?? titleCase(key);
    detail.textContent = formatMoney(value);

    row.append(term, detail);
    list.appendChild(row);
  });
}

function statusCell(status) {
  const cell = document.createElement("td");
  cell.appendChild(createElement("span", status, `badge ${status}`));
  return cell;
}

function tableCell(text, className = "") {
  const cell = document.createElement("td");
  cell.textContent = text ?? "";

  if (className) {
    cell.className = className;
  }

  return cell;
}

function createElement(tag, text, className = "") {
  const element = document.createElement(tag);
  element.textContent = text;

  if (className) {
    element.className = className;
  }

  return element;
}

function setText(selector, value) {
  document.querySelector(selector).textContent = value;
}

function setMessage(message, isError = false) {
  formMessage.textContent = message;
  formMessage.classList.toggle("error", isError);
}

function formatMoney(value) {
  return moneyFormatter.format(Number(value ?? 0));
}

function titleCase(value) {
  return value
    .replace(/([A-Z])/g, " $1")
    .replace(/^./, (letter) => letter.toUpperCase());
}
