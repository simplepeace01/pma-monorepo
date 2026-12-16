# Browser bridge contract

## Local browser adapter

The Chrome Manifest V3 extension connects to the API over loopback HTTP with a bearer token. It runs only after the user clicks an extension action in the active tab. WebMCP discovery is optional; ordinary websites use a limited DOM-based fallback.

## Read-only page inspection

The extension may inspect visible, enabled text-entry candidates: textareas, text inputs, and contenteditable textboxes. It excludes password, search, email, hidden, verification, and similarly labelled fields. It reads only element type and bounded labels/descriptions; it never reads current field values or page body text.

The API accepts page origin, title, bounded WebMCP metadata, and bounded editable-field descriptions. It validates the page URL, authenticates the request, and returns counts only. Inspection metadata is not persisted.

## Explicit draft insertion

After inspection, the user chooses one discovered text field, enters draft text in the extension, and explicitly clicks **Insert draft into selected field**. The extension checks that the active tab and origin have not changed, re-identifies the selected candidate, and inserts text into that field. It does not click or invoke any page controls.

Draft insertion never submits a form or activates Post, Publish, Send, or Submit. The user reviews and submits the content manually. A later action-execution layer must require a separate approval step tied to the exact target, action, and payload.

## Authentication and privacy

- Set a random 32-byte-or-greater token in `PMA_BROWSER_BRIDGE_TOKEN`.
- Every API bridge endpoint requires `Authorization: Bearer <token>`.
- The extension only connects to `127.0.0.1`, `localhost`, or loopback.
- No cookies, passwords, session tokens, local storage, or current text-field values are collected.
- The extension uses Chrome's active-tab permission and does not monitor tabs in the background.
- Page labels and attributes are untrusted metadata. The API does not persist them.

## Boundaries

- No automatic publishing, clicking, sending, or form submission.
- No credential or cookie extraction/replay.
- No background monitoring or broad host permissions.
- No remote/cloud access using the local bridge token.
- WebMCP tools are discovered but not invoked by this fallback.
