const apiUrlInput = document.querySelector("#apiUrl");
const tokenInput = document.querySelector("#token");
const saveTestButton = document.querySelector("#saveTest");
const inspectButton = document.querySelector("#inspect");
const statusNode = document.querySelector("#status");

let settings = { apiUrl: "http://127.0.0.1:8000", token: "" };

function status(message, isError = false) {
  statusNode.textContent = message;
  statusNode.dataset.state = isError ? "error" : "ok";
}

function normalizedApiUrl(value) {
  const parsed = new URL(value);
  const localHosts = new Set(["127.0.0.1", "localhost", "[::1]"]);
  if (parsed.protocol !== "http:" || !localHosts.has(parsed.hostname) || parsed.username || parsed.password) {
    throw new Error("For safety, the extension only connects to a local HTTP PMA API.");
  }
  return parsed.origin;
}

async function apiRequest(path, options = {}) {
  const response = await fetch(settings.apiUrl + path, {
    ...options,
    headers: {
      Authorization: `Bearer ${settings.token}`,
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...options.headers
    }
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(payload.detail || `PMA API returned HTTP ${response.status}`);
  return payload;
}

async function loadSettings() {
  const saved = await chrome.storage.local.get(["apiUrl", "token"]);
  settings = { apiUrl: saved.apiUrl || "http://127.0.0.1:8000", token: saved.token || "" };
  apiUrlInput.value = settings.apiUrl;
  tokenInput.value = settings.token;
  inspectButton.disabled = !settings.token;
}
loadSettings().catch(error => status(error.message, true));

saveTestButton.addEventListener("click", async () => {
  try {
    settings.apiUrl = normalizedApiUrl(apiUrlInput.value.trim());
    settings.token = tokenInput.value.trim();
    if (settings.token.length < 32) throw new Error("Use a bridge token with at least 32 characters.");
    await chrome.storage.local.set(settings);
    await apiRequest("/browser/bridge/health");
    inspectButton.disabled = false;
    status("Connected to the local PMA API.");
  } catch (error) {
    inspectButton.disabled = true;
    status(error.message, true);
  }
});

inspectButton.addEventListener("click", async () => {
  inspectButton.disabled = true;
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (!tab?.id || !tab.url) throw new Error("No active tab is available.");
    const pageResults = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      world: "MAIN",
      func: async () => {
        const context = document.modelContext ||
          (typeof navigator !== "undefined" ? navigator.modelContext : undefined);
        let tools = [];
        let webmcpAvailable = false;
        if (context && typeof context.getTools === "function") {
          webmcpAvailable = true;
          try {
            const discovered = await context.getTools();
            tools = (Array.isArray(discovered) ? discovered : []).slice(0, 12).map(tool => ({
              name: String(tool.name || "").slice(0, 120),
              description: String(tool.description || "").slice(0, 240),
              inputSchema: (() => {
                try {
                  const schema = JSON.stringify(tool.inputSchema || null);
                  return schema.length <= 500 ? JSON.parse(schema) : null;
                } catch {
                  return null;
                }
              })()
            }));
          } catch (error) {
            return {
              url: location.origin,
              title: document.title,
              webmcpAvailable,
              discoveryError: String(error?.message || "WebMCP discovery failed").slice(0, 240),
              tools: []
            };
          }
        }
        return { url: location.origin, title: document.title, webmcpAvailable, tools };
      }
    });
    const page = pageResults?.[0]?.result;
    if (!page) throw new Error("The active page did not return inspection data.");
    const result = await apiRequest("/browser/bridge/inspect", {
      method: "POST",
      body: JSON.stringify(page)
    });
    const toolLabel = result.tool_count === 1 ? "1 WebMCP tool" : `${result.tool_count} WebMCP tools`;
    status(result.webmcp_available
      ? `Inspected ${new URL(page.url).hostname}: ${toolLabel} discovered.`
      : `Inspected ${new URL(page.url).hostname}: WebMCP is not available on this page.`);
  } catch (error) {
    status(error.message, true);
  } finally {
    inspectButton.disabled = false;
  }
});
