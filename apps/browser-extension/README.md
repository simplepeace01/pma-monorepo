# PMA Browser Bridge (Chrome Manifest V3)

This extension is a local, user-controlled connection between PMA and the active Chrome tab.

## Current capabilities

- Connects to the PMA API on `127.0.0.1:8000` or `localhost:8000`.
- Inspects the active tab only after you click **Inspect this tab**.
- Discovers WebMCP tools when a page exposes the interface.
- For ordinary websites, identifies visible, enabled text-entry fields using a DOM-based fallback.
- Traverses open shadow roots when inspecting custom editors, including TikTok's more complex composer UI.
- On TikTok, prioritizes likely caption/post editors using bounded accessibility and element-attribute hints; the generic detector remains available as a fallback.
- Uses a rich-text insertion path for TikTok contenteditable editors, while retaining the existing insertion behavior for sites such as X.
- Shows field labels and descriptions, but never reads the text already inside fields.
- Lets you choose a discovered field and explicitly insert draft text into it.
- Never submits a form or clicks Post, Publish, Send, or Submit.
- Excludes password, search, email, hidden, and likely verification fields.
- Does not read cookies, passwords, local storage, or session tokens.

## Requirements and setup

1. Run the PMA API locally and configure `PMA_BROWSER_BRIDGE_TOKEN` in the repository root `.env`.
2. Restart the API after changing the token.
3. Open `chrome://extensions`, enable **Developer mode**, choose **Load unpacked**, and select `apps/browser-extension`.
4. Open the extension, keep the API URL as `http://127.0.0.1:8000`, enter the same bridge token, and choose **Save and test connection**.
5. Open a website in a normal Chrome tab and click **Inspect this tab**.
6. If text fields are found, choose the intended field, enter your draft, and click **Insert draft into selected field**.
7. Review the content on the website yourself. Submit or publish it manually.

## Security boundaries

- The extension asks for access to the active tab only when you invoke inspection.
- Inspection reads visible field metadata, not field values or page body text.
- Shadow-DOM traversal is limited to open shadow roots. Cross-origin iframe editors and closed shadow roots are not inspected.
- TikTok's editor changes over time; detection is heuristic and must be verified by the user before inserting a draft.
- Draft insertion is a user-initiated action, restricted to a field found during the latest inspection of the same tab and origin.
- Insertion does not submit or publish.
- The local bridge token is stored in Chrome extension local storage, which is not a hardware-backed secret vault.
- Keep the API bound to loopback. Do not expose port 8000 to your LAN or the public internet.
- Future cloud browser support needs a separate transport and session-isolation design; it must not reuse this local token model.
