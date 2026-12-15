# Architecture scaffold

This document records the intended boundaries, not a completed implementation.

## Runtime shape

`apps/api` is the local PMA backend. User-facing clients (initially Telegram and the Chrome extension) communicate with the backend through explicit, versioned interfaces.

The backend coordinates domain logic in `core/` and delegates external work to integrations and execution packages. n8n remains an orchestration/integration option; core business rules should remain testable outside n8n.

## Browser execution boundary

`packages/browser-bridge` defines the boundary between PMA and browser sessions. The extension in `apps/browser-extension` is the initial local Chrome adapter. Its first slice supports authenticated local connection and user-triggered, read-only active-tab/WebMCP inspection; it does not invoke page tools or automate publishing.

Platform execution should be routed by capability:
1. Official platform API where it is available and suitable.
2. Website-provided WebMCP tools where the site exposes them.
3. Controlled browser interaction where structured tools are unavailable.
4. Human handoff where the requested action cannot safely or reliably be automated.

WebMCP availability must be detected at runtime; do not assume a platform exposes it. The extension consumes website-provided tools; it must not pretend to create tools on behalf of a website.

## Deployment direction

The first target is a Windows local deployment. Keep browser-provider and transport boundaries explicit so a future cloud-managed browser can be added without rewriting domain workflows.

## Safety defaults

- Publishing requires explicit approval by default.
- Authentication is performed by the user in the browser or through supported official authorization flows.
- Do not export, scrape, or replay session cookies.
- Validate messages crossing the extension/backend boundary.
- Treat page content and tool results as untrusted input.
