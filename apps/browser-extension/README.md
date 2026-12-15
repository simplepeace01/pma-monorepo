# PMA Browser Bridge (Chrome Manifest V3)

This extension is the local, user-controlled connection between PMA and the active Chrome tab. It is intentionally limited to explicit, user-initiated inspection in this first version.

## Current capabilities

- Connects to the PMA API on `127.0.0.1:8000` or `localhost:8000`.
- Uses a shared bridge token to authenticate requests to the local API.
- Inspects only the active tab after the user clicks **Inspect this tab**.
- Detects the page's WebMCP interface (`document.modelContext`, with a legacy navigator fallback) and reads tool names, descriptions, and input schemas when exposed.
- Sends only the URL, page title, WebMCP availability, and bounded tool metadata to PMA.
- Does not read page text, cookies, passwords, local storage, or session tokens.
- Does not execute discovered tools, click page controls, fill forms, or publish content.

## Requirements

- Chrome with Manifest V3 extension support.
- PMA API running locally on port 8000.
- A bridge token configured in the API environment.

## Configure the local API

Generate a strong random token in PowerShell:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Put the generated value in the root `.env` file:

```dotenv
PMA_BROWSER_BRIDGE_TOKEN=your_generated_64_character_hex_token
```

Restart the API after changing `.env`. Do not commit or share the token.

## Load the extension in Chrome

1. Open `chrome://extensions`.
2. Turn on **Developer mode**.
3. Choose **Load unpacked**.
4. Select the repository folder `apps/browser-extension`.
5. Open the PMA Browser Bridge extension.
6. Keep the API URL as `http://127.0.0.1:8000`.
7. Paste the same token from `.env` and choose **Save and test connection**.
8. Open a website in a normal tab, then click **Inspect this tab** in the extension.

The extension asks for access to the active tab only when you invoke inspection. It does not request broad access to all websites.

## WebMCP notes

WebMCP support is experimental and browser-version dependent. Chrome's WebMCP API has evolved from `navigator.modelContext` to `document.modelContext`; this extension checks the current document API first and uses the older location only as a compatibility fallback. A page must expose a discoverable `getTools()` interface for structured discovery to succeed. A page without WebMCP is reported as such; it is not silently treated as WebMCP-enabled.

## Security and limitations

- Keep the API bound to loopback. Do not expose port 8000 to your LAN or the public internet.
- The bridge token is stored in Chrome extension local storage. Anyone with access to the local browser profile and extension storage may be able to retrieve it; protect the Windows account and profile.
- The API accepts extension-origin requests only and authenticates every bridge request.
- Inspection is read-only. Tool invocation and browser fallback automation are deliberately not enabled yet.
- Page-provided tool names, descriptions, and schemas are untrusted data. PMA must validate them again before any future invocation.
- This is a local bridge. A future cloud browser provider will need a separate transport and session-isolation design; it must not reuse this local token model.
