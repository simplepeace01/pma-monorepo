# Browser bridge contract

## First local transport

The first Chrome adapter talks to the API over loopback HTTP. The API accepts requests only from Chrome extension origins and requires a bearer token configured as `PMA_BROWSER_BRIDGE_TOKEN`. The extension rejects non-loopback API URLs.

The extension does not run in the background against every site. It uses Chrome's `activeTab` permission and injects a read-only inspection function into the current tab only after a user click.

## Inspection payload

`POST /browser/bridge/inspect` accepts:

- `url`: the page origin only (not its path, query string, or fragment).
- `title`: page title.
- `webmcp_available`: whether a supported WebMCP discovery interface exists.
- `tools`: up to 12 page-provided tool summaries with bounded names/descriptions and JSON schemas.
- `discovery_error`: optional bounded discovery error.

The API validates the payload, does not persist it, and returns only an acknowledgement and tool count. Page metadata and WebMCP schemas are untrusted input.

## Authentication

- Set a random 32-byte-or-greater token in `PMA_BROWSER_BRIDGE_TOKEN`.
- Every bridge endpoint requires `Authorization: Bearer <token>`.
- Missing server configuration disables the bridge.
- CORS accepts Chrome extension origins only; it does not allow arbitrary web pages.
- The extension stores the token in Chrome local extension storage. This is a local convenience, not a hardware-backed secret vault.

## Explicit non-goals of this slice

- No cookie, password, session-token, or browser-profile extraction.
- No background tab monitoring or broad host permissions.
- No WebMCP tool invocation.
- No DOM clicking, form filling, or publication.
- No remote/cloud connection using the local token.

Tool execution requires a separate approval-bound design: tool metadata must be revalidated, inputs schema-validated, mutating actions identified, and approval tied to the exact action and payload.
