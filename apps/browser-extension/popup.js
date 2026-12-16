const apiUrlInput = document.querySelector("#apiUrl");
const tokenInput = document.querySelector("#token");
const saveTestButton = document.querySelector("#saveTest");
const inspectButton = document.querySelector("#inspect");
const fillButton = document.querySelector("#fillDraft");
const draftInput = document.querySelector("#draftText");
const fieldSelect = document.querySelector("#editableField");
const statusNode = document.querySelector("#status");

let settings = { apiUrl: "http://127.0.0.1:8000", token: "" };
let inspectedTab = null;
let editableFields = [];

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

function updateFieldChoices(fields) {
  editableFields = fields;
  fieldSelect.replaceChildren();
  fields.forEach((field, index) => {
    const option = document.createElement("option");
    option.value = String(index);
    option.textContent = `${index + 1}. ${field.label || field.placeholder || field.description || field.tag}`;
    fieldSelect.append(option);
  });
  fieldSelect.disabled = fields.length === 0;
  fillButton.disabled = fields.length === 0;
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
  updateFieldChoices([]);
  inspectedTab = null;
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (!tab?.id || !tab.url) throw new Error("No active tab is available.");
    const pageResults = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      world: "MAIN",
      func: async () => {
        const isVisible = element => {
          const style = getComputedStyle(element);
          const rect = element.getBoundingClientRect();
          return style.visibility !== "hidden" && style.display !== "none" &&
            rect.width > 0 && rect.height > 0;
        };
        // Traverse the document and open shadow roots without reading page text or field values.
        const deepQuerySelectorAll = (root, selector) => {
          const matches = [];
          const visited = new Set();
          const visit = node => {
            if (!node || visited.has(node)) return;
            visited.add(node);
            if (!node.querySelectorAll) return;
            matches.push(...node.querySelectorAll(selector));
            for (const element of node.querySelectorAll("*")) {
              if (element.shadowRoot) visit(element.shadowRoot);
            }
          };
          visit(root);
          return [...new Set(matches)];
        };
        const editorScore = element => {
          if (!(location.hostname === "tiktok.com" || location.hostname.endsWith(".tiktok.com"))) return 0;
          let score = element.isContentEditable ? 2 : 0;
          let node = element;
          for (let depth = 0; node && depth < 6; depth += 1, node = node.parentElement || node.getRootNode()?.host) {
            const hints = ["aria-label", "placeholder", "data-placeholder", "data-testid", "id", "class", "role", "name"]
              .map(attribute => node.getAttribute?.(attribute) || "").join(" ").toLowerCase();
            if (/caption|describe|post|write|video|content|editor/.test(hints)) score += depth === 0 ? 5 : 2;
            if (/comment|search|message|chat|username|email|verification/.test(hints)) score -= 5;
          }
          return score;
        };
        const labelFor = element => {
          const aria = element.getAttribute("aria-label");
          const labelledBy = element.getAttribute("aria-labelledby");
          const label = element.labels?.[0]?.innerText;
          return String(aria || (labelledBy ? document.getElementById(labelledBy)?.innerText : "") ||
            label || element.getAttribute("name") || "").trim().slice(0, 120);
        };
        const collectEditableFields = () => {
          const candidates = deepQuerySelectorAll(document,
            'textarea, input[type="text"], input:not([type]), [contenteditable], [role="textbox"]'
          );
          return candidates.filter(element => {
            const type = (element.getAttribute("type") || "").toLowerCase();
            const description = [
              element.getAttribute("aria-label"), element.getAttribute("placeholder"),
              element.getAttribute("name"), element.id
            ].join(" ").toLowerCase();
            return isVisible(element) && !element.disabled && !element.readOnly &&
              !["password", "search", "email", "hidden"].includes(type) &&
              !/search|email|password|phone|telephone|username|user name|verification|otp|code/.test(description) &&
              (element.isContentEditable || element.tagName === "TEXTAREA" ||
                (element.tagName === "INPUT" && (type === "text" || !type)));
          }).sort((a, b) => editorScore(b) - editorScore(a)).slice(0, 20).map((element, index) => ({
            index,
            tag: element.tagName.toLowerCase(),
            role: String(element.getAttribute("role") || "").slice(0, 40),
            label: labelFor(element),
            placeholder: String(element.getAttribute("placeholder") || "").slice(0, 120),
            description: String(element.getAttribute("aria-label") || element.getAttribute("data-placeholder") || "").slice(0, 120),
            id: String(element.id || "").slice(0, 120),
            name: String(element.getAttribute("name") || "").slice(0, 120),
            contenteditable: Boolean(element.isContentEditable)
          }));
        };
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
                } catch { return null; }
              })()
            }));
          } catch (error) {
            return {
              url: location.origin, title: document.title, webmcpAvailable,
              discoveryError: String(error?.message || "WebMCP discovery failed").slice(0, 240),
              tools: [], editableFields: collectEditableFields()
            };
          }
        }
        return {
          url: location.origin, title: document.title, webmcpAvailable, tools,
          editableFields: collectEditableFields()
        };
      }
    });
    const page = pageResults?.[0]?.result;
    if (!page) throw new Error("The active page did not return inspection data.");
    const result = await apiRequest("/browser/bridge/inspect", {
      method: "POST",
      body: JSON.stringify({
        url: page.url, title: page.title, webmcp_available: page.webmcpAvailable,
        tools: page.tools, editable_fields: page.editableFields
      })
    });
    inspectedTab = { id: tab.id, origin: new URL(page.url).origin };
    updateFieldChoices(page.editableFields || []);
    const toolLabel = result.tool_count === 1 ? "1 WebMCP tool" : `${result.tool_count} WebMCP tools`;
    status(`Inspected ${new URL(page.url).hostname}: ${toolLabel}; ${result.editable_field_count} editable fields found. No field values were read.`);
  } catch (error) {
    status(error.message, true);
  } finally {
    inspectButton.disabled = false;
  }
});

fillButton.addEventListener("click", async () => {
  fillButton.disabled = true;
  try {
    if (!inspectedTab || !editableFields.length) throw new Error("Inspect a page and choose a text field first.");
    const draft = draftInput.value;
    if (!draft.trim()) throw new Error("Enter draft text before filling the selected field.");
    if (draft.length > 10000) throw new Error("Draft text must be 10,000 characters or fewer.");
    const [activeTab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (activeTab?.id !== inspectedTab.id) throw new Error("The active tab changed. Inspect the intended page again.");
    const origin = new URL(activeTab.url).origin;
    if (origin !== inspectedTab.origin) throw new Error("The page changed. Inspect it again before filling.");
    const index = Number(fieldSelect.value);
    if (!Number.isInteger(index) || !editableFields[index]) throw new Error("Choose a valid text field.");
    const results = await chrome.scripting.executeScript({
      target: { tabId: inspectedTab.id },
      world: "MAIN",
      args: [index, draft, editableFields[index]],
      func: (selectedIndex, text, expectedField) => {
        const isVisible = element => {
          const style = getComputedStyle(element);
          const rect = element.getBoundingClientRect();
          return style.visibility !== "hidden" && style.display !== "none" &&
            rect.width > 0 && rect.height > 0;
        };
        // Traverse the document and open shadow roots without reading page text or field values.
        const deepQuerySelectorAll = (root, selector) => {
          const matches = [];
          const visited = new Set();
          const visit = node => {
            if (!node || visited.has(node)) return;
            visited.add(node);
            if (!node.querySelectorAll) return;
            matches.push(...node.querySelectorAll(selector));
            for (const element of node.querySelectorAll("*")) {
              if (element.shadowRoot) visit(element.shadowRoot);
            }
          };
          visit(root);
          return [...new Set(matches)];
        };
        const editorScore = element => {
          if (!(location.hostname === "tiktok.com" || location.hostname.endsWith(".tiktok.com"))) return 0;
          let score = element.isContentEditable ? 2 : 0;
          let node = element;
          for (let depth = 0; node && depth < 6; depth += 1, node = node.parentElement || node.getRootNode()?.host) {
            const hints = ["aria-label", "placeholder", "data-placeholder", "data-testid", "id", "class", "role", "name"]
              .map(attribute => node.getAttribute?.(attribute) || "").join(" ").toLowerCase();
            if (/caption|describe|post|write|video|content|editor/.test(hints)) score += depth === 0 ? 5 : 2;
            if (/comment|search|message|chat|username|email|verification/.test(hints)) score -= 5;
          }
          return score;
        };
        const candidates = deepQuerySelectorAll(document,
          'textarea, input[type="text"], input:not([type]), [contenteditable], [role="textbox"]'
        ).filter(element => {
          const type = (element.getAttribute("type") || "").toLowerCase();
          const description = [
            element.getAttribute("aria-label"), element.getAttribute("placeholder"),
            element.getAttribute("name"), element.id
          ].join(" ").toLowerCase();
          return isVisible(element) && !element.disabled && !element.readOnly &&
            !["password", "search", "email", "hidden"].includes(type) &&
            !/search|email|password|phone|telephone|username|user name|verification|otp|code/.test(description) &&
            (element.isContentEditable || element.tagName === "TEXTAREA" ||
            (element.tagName === "INPUT" && (type === "text" || !type)));
        }).sort((a, b) => editorScore(b) - editorScore(a)).slice(0, 20);
        const target = candidates[selectedIndex];
        if (!target) throw new Error("The selected text field is no longer available. Inspect the page again.");
        const currentField = {
          tag: target.tagName.toLowerCase(),
          role: String(target.getAttribute("role") || "").slice(0, 40),
          label: (() => {
            const labelledBy = target.getAttribute("aria-labelledby");
            return String(target.getAttribute("aria-label") ||
              (labelledBy ? document.getElementById(labelledBy)?.innerText : "") ||
              target.labels?.[0]?.innerText || target.getAttribute("name") || "").trim().slice(0, 120);
          })(),
          placeholder: String(target.getAttribute("placeholder") || "").slice(0, 120),
          id: String(target.id || "").slice(0, 120),
          name: String(target.getAttribute("name") || "").slice(0, 120),
          contenteditable: Boolean(target.isContentEditable)
        };
        if (Object.keys(currentField).some(key => currentField[key] !== expectedField[key])) {
          throw new Error("The selected field changed since inspection. Inspect the page again.");
        }
        target.focus();
        if (target.isContentEditable) {
          const isTikTok = location.hostname === "tiktok.com" || location.hostname.endsWith(".tiktok.com");
          if (isTikTok) {
            const selection = window.getSelection();
            const range = document.createRange();
            range.selectNodeContents(target);
            selection.removeAllRanges();
            selection.addRange(range);
            const inserted = document.execCommand("insertText", false, text);
            if (!inserted) {
              target.replaceChildren(document.createTextNode(text));
              target.dispatchEvent(new InputEvent("input", { bubbles: true, inputType: "insertText", data: text }));
            }
          } else {
            target.textContent = text;
            target.dispatchEvent(new InputEvent("input", { bubbles: true, inputType: "insertText", data: text }));
          }
        } else {
          const prototype = target.tagName === "TEXTAREA" ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
          const setter = Object.getOwnPropertyDescriptor(prototype, "value")?.set;
          if (setter) setter.call(target, text);
          else target.value = text;
          target.dispatchEvent(new Event("input", { bubbles: true }));
          target.dispatchEvent(new Event("change", { bubbles: true }));
        }
        return { filled: true };
      }
    });
    if (!results?.[0]?.result?.filled) throw new Error("The selected field could not be filled.");
    status("Draft inserted into the selected field. It was not submitted or published.");
  } catch (error) {
    status(error.message, true);
  } finally {
    fillButton.disabled = editableFields.length === 0;
  }
});
