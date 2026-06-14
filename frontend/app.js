const API_BASE = "http://127.0.0.1:8000";

const text = {
  loading: "\u6b63\u5728\u8bf7\u6c42\u540e\u7aef...",
  backendOk: "\u540e\u7aef\u8fde\u63a5\u6210\u529f",
  docOk: "\u6280\u672f\u8d44\u6599\u5df2\u4fdd\u5b58",
  issueOk: "issue \u5df2\u521b\u5efa",
  listEmpty: "\u6682\u65e0 issue",
  askEmpty: "\u8bf7\u8f93\u5165\u95ee\u9898",
  analyzeOk: "AI \u5206\u6790\u5b8c\u6210",
  confirmOk: "\u4eba\u5de5\u786e\u8ba4\u5f52\u6863\u5b8c\u6210",
};

const LAST_ANALYSIS_ISSUE_ID_KEY = "industrial_ai_last_analysis_issue_id";

function $(id) {
  return document.getElementById(id);
}

function value(id) {
  return $(id).value.trim();
}

function showMessage(elementId, message, type = "info") {
  $(elementId).innerHTML = `<div class="message ${type}">${escapeHtml(message)}</div>`;
}

function setButtonLoading(buttonId, isLoading) {
  const button = $(buttonId);
  button.disabled = isLoading;
  button.classList.toggle("is-loading", isLoading);
}

function escapeHtml(input) {
  return String(input)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

async function requestJson(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  let data = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }

  if (!response.ok) {
    const detail = data && data.detail ? data.detail : `HTTP ${response.status}`;
    throw new Error(detail);
  }

  return data;
}

function optionalText(input) {
  const trimmed = input.trim();
  return trimmed ? trimmed : null;
}

async function checkBackend() {
  showMessage("healthResult", text.loading);

  try {
    const data = await requestJson("/health");
    showMessage("healthResult", `${text.backendOk}\nstatus: ${data.status}\napp: ${data.app}`, "success");
  } catch (error) {
    showMessage("healthResult", error.message, "error");
  }
}

function bindClick(id, handler) {
  $(id).addEventListener("click", async (event) => {
    event.preventDefault();
    await handler();
  });
}

async function createDocument() {
  showMessage("docResult", text.loading);

  const payload = {
    title: value("docTitle"),
    source: optionalText($("docSource").value),
    category: optionalText($("docCategory").value),
    content: value("docContent"),
  };

  try {
    const data = await requestJson("/documents", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    showMessage(
      "docResult",
      `${text.docOk}\ndocument id: ${data.document.id}\nchunks_count: ${data.chunks_count}`,
      "success",
    );
  } catch (error) {
    showMessage("docResult", error.message, "error");
  }
}

async function askRag() {
  const question = value("ragQuestion");
  const topK = Number($("ragTopK").value || 3);

  if (!question) {
    showMessage("ragResult", text.askEmpty, "error");
    return;
  }

  showMessage("ragResult", text.loading);

  try {
    const data = await requestJson("/rag/ask", {
      method: "POST",
      body: JSON.stringify({ question, top_k: topK }),
    });

    const sourcesHtml = data.sources
      .map((source, index) => {
        return `
          <div class="source-item">
            <div class="source-meta">
              #${index + 1}
              source: ${escapeHtml(source.source || "-")}
              | category: ${escapeHtml(source.category || "-")}
              | score: ${Number(source.score).toFixed(4)}
            </div>
            <p class="source-text">${escapeHtml(source.text)}</p>
          </div>
        `;
      })
      .join("");

    $("ragResult").innerHTML = `
      <div class="message success">${escapeHtml(data.answer)}</div>
      ${sourcesHtml}
    `;
  } catch (error) {
    showMessage("ragResult", error.message, "error");
  }
}

async function createIssue() {
  showMessage("issueCreateResult", text.loading);

  const payload = {
    title: value("issueTitle"),
    description: value("issueDescription"),
    category: optionalText($("issueCategory").value),
  };

  try {
    const data = await requestJson("/issues", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    showMessage("issueCreateResult", `${text.issueOk}\nissue id: ${data.id}\nstatus: ${data.status}`, "success");
    await refreshIssues();
  } catch (error) {
    showMessage("issueCreateResult", error.message, "error");
  }
}

async function refreshIssues() {
  $("issueList").innerHTML = `<div class="message info">${text.loading}</div>`;

  try {
    const issues = await requestJson("/issues");

    if (!issues.length) {
      $("issueList").innerHTML = `<div class="message info">${text.listEmpty}</div>`;
      return;
    }

    $("issueList").innerHTML = issues
      .map((issue) => {
        return `
          <div class="issue-item">
            <div class="issue-meta">
              id: ${issue.id} | category: ${escapeHtml(issue.category || "-")} | status: ${escapeHtml(issue.status)}
            </div>
            <strong>${escapeHtml(issue.title)}</strong>
          </div>
        `;
      })
      .join("");
  } catch (error) {
    showMessage("issueList", error.message, "error");
  }
}

function renderAnalysis(issue) {
  sessionStorage.setItem(LAST_ANALYSIS_ISSUE_ID_KEY, String(issue.id));

  $("analysisResult").innerHTML = `
    <div class="message success">${text.analyzeOk}</div>
    <div class="analysis-card">
      <div class="source-meta">issue id: ${issue.id} | status: ${escapeHtml(issue.status)}</div>
      <div class="analysis-field">
        <strong>ai_summary</strong>
        <p>${escapeHtml(issue.ai_summary || "No ai_summary returned")}</p>
      </div>
      <div class="analysis-field">
        <strong>ai_possible_causes</strong>
        <p>${escapeHtml(issue.ai_possible_causes || "No ai_possible_causes returned")}</p>
      </div>
      <div class="analysis-field">
        <strong>ai_suggestions</strong>
        <p>${escapeHtml(issue.ai_suggestions || "No ai_suggestions returned")}</p>
      </div>
      <div class="analysis-field">
        <strong>risk_notice</strong>
        <p>${escapeHtml(issue.risk_notice || "No risk_notice returned")}</p>
      </div>
    </div>
  `;
}

async function analyzeIssue() {
  const issueId = value("analysisIssueId");
  if (!issueId) {
    showMessage("analysisResult", "issue_id cannot be empty", "error");
    return;
  }

  showMessage("analysisResult", text.loading);
  setButtonLoading("analyzeIssueBtn", true);

  try {
    const analyzedIssue = await requestJson(`/issues/${issueId}/analyze`, {
      method: "POST",
      body: JSON.stringify({}),
    });
    const issue = await requestJson(`/issues/${issueId}`);
    console.log("Analyze response:", analyzedIssue);
    console.log("Latest issue:", issue);
    renderAnalysis(issue);
    await refreshIssues();
  } catch (error) {
    await showAnalysisErrorWithFallback(issueId, error.message);
  } finally {
    setButtonLoading("analyzeIssueBtn", false);
  }
}

async function loadAnalysisByIssueId() {
  const issueId = value("analysisIssueId");
  if (!issueId) {
    showMessage("analysisResult", "issue_id cannot be empty", "error");
    return;
  }

  showMessage("analysisResult", text.loading);

  try {
    const issue = await requestJson(`/issues/${issueId}`);
    renderAnalysis(issue);
  } catch (error) {
    showMessage("analysisResult", error.message, "error");
  }
}

async function showAnalysisErrorWithFallback(issueId, errorMessage) {
  try {
    const issue = await requestJson(`/issues/${issueId}`);
    if (
      issue.ai_summary ||
      issue.ai_possible_causes ||
      issue.ai_suggestions ||
      issue.risk_notice
    ) {
      renderAnalysis(issue);
      $("analysisResult").insertAdjacentHTML(
        "afterbegin",
        `<div class="message error">${escapeHtml(errorMessage)}</div>`,
      );
      return;
    }
  } catch {
    // Keep the original error message if the fallback lookup also fails.
  }

  showMessage("analysisResult", errorMessage, "error");
}

async function loadLastAnalysisResult() {
  const issueId = sessionStorage.getItem(LAST_ANALYSIS_ISSUE_ID_KEY);
  if (!issueId) {
    return;
  }

  try {
    const issue = await requestJson(`/issues/${issueId}`);
    if (
      issue.ai_summary ||
      issue.ai_possible_causes ||
      issue.ai_suggestions ||
      issue.risk_notice
    ) {
      $("analysisIssueId").value = issueId;
      renderAnalysis(issue);
    }
  } catch {
    sessionStorage.removeItem(LAST_ANALYSIS_ISSUE_ID_KEY);
  }
}

async function confirmIssue() {
  const issueId = value("analysisIssueId");
  const humanConfirmedResult = value("confirmedResult");

  if (!issueId) {
    showMessage("confirmResult", "issue_id cannot be empty", "error");
    return;
  }

  if (!humanConfirmedResult) {
    showMessage("confirmResult", "human_confirmed_result cannot be empty", "error");
    return;
  }

  showMessage("confirmResult", text.loading);

  try {
    const issue = await requestJson(`/issues/${issueId}/confirm`, {
      method: "POST",
      body: JSON.stringify({ human_confirmed_result: humanConfirmedResult }),
    });

    showMessage(
      "confirmResult",
      `${text.confirmOk}\nstatus: ${issue.status}\nhuman_confirmed_result: ${issue.human_confirmed_result}`,
      "success",
    );
    await refreshIssues();
  } catch (error) {
    showMessage("confirmResult", error.message, "error");
  }
}

bindClick("healthBtn", checkBackend);
bindClick("createDocBtn", createDocument);
bindClick("askRagBtn", askRag);
bindClick("createIssueBtn", createIssue);
bindClick("refreshIssuesBtn", refreshIssues);
bindClick("analyzeIssueBtn", analyzeIssue);
bindClick("loadAnalysisBtn", loadAnalysisByIssueId);
bindClick("confirmIssueBtn", confirmIssue);

refreshIssues();
loadLastAnalysisResult();
