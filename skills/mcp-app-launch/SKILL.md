---
name: mcp-app-launch
description: Build, connect, test and submit any app's remote MCP server to Claude (connectors, Claude Code, directory) and OpenAI (ChatGPT dev mode, plugin directory, Codex), avoiding known pitfalls.
---

# Launch a remote MCP app on Claude and OpenAI

Use this for any product (not one app) whose remote MCP server should work in, and be listed on, Claude and OpenAI surfaces. It covers four phases: **design the server**, **connect every client**, **prepare review assets**, **submit**. Each phase ends with a checklist. Most items exist because skipping them once cost a day.

Docs change often. Before submitting, re-read:
- Claude: https://claude.com/docs/connectors/building/submission, .../authentication.md, .../review-criteria.md
- OpenAI: https://developers.openai.com/plugins/deploy/submission and the Apps SDK docs

Placeholders: `<APP>` product name, `<DOMAIN>` production domain, `<DEV_DOMAIN>` staging domain, `<MCP_PATH>` MCP path.

## Ground rules (read first)

1. **Keep an endpoint inventory.** Write a table of every MCP URL, its tool list, its auth, and which client is configured to which URL. Put it in the repo docs and project memory. Most confusion came from a client silently pointing at the wrong endpoint.
2. **Prefer one public endpoint.** Add a second one only when a platform needs a frozen, reviewed tool schema or different file handling. If you add one, name it after its purpose, document the difference, and expect people (and agents) to connect to the wrong one.
3. **Verify with server logs, not with what the client says.** For every test, check which path, user agent, account/workspace and status code reached the server.
4. **The user does the human steps:** identity verification, typing passwords, OAuth Connect/Authorize clicks, file pickers, legal attestations, final Submit. Pre-fill everything else, then check the page yourself after each of their steps.
5. **Test on staging first** (`https://<DEV_DOMAIN>/<MCP_PATH>`), then production.

## Phase 1: Design the server

### Transport and auth
- Streamable HTTP over HTTPS. Unauthenticated calls return **401** with `WWW-Authenticate: Bearer resource_metadata="..."` (Claude ignores the header on a 200).
- OAuth 2.1 + PKCE S256, advertised in metadata (`code_challenge_methods_supported`).
- Support **DCR** (`registration_endpoint`) and ideally **CIMD**. Without self-registration, Codex and ChatGPT dev mode fail with "Invalid client_id", and pre-made OAuth clients go stale. Don't make users create OAuth apps by hand.
- Protected resource metadata: `resource` equals the MCP URL exactly, path included. Claude uses only the first `authorization_servers` entry.
- Redirect URIs: accept `https://claude.ai/api/mcp/auth_callback`, loopback on **any port** for both `127.0.0.1` and `localhost` (Claude Code, Codex), and whatever ChatGPT registers through DCR.
- **Token audience:** some clients (the OpenAI plugin portal) send no RFC 8707 `resource` parameter and ignore `resource`/`authorizationUrl` from the package. If you bind tokens to a resource, a token for your default resource must still work on every MCP path you list, or the scan gets a 401 ("Authorization for scanning is missing or no longer works"). Fix this server-side; package changes don't help.
- Tokens: token endpoint accepts `application/x-www-form-urlencoded`; refresh failures return `invalid_grant`; rotate refresh tokens for public (DCR) clients; answer within 10 s.
- Headless use (cron, agents): also accept a workspace-scoped **API key as a Bearer header** on the same URL. Never accept keys in the query string.
- **Account/workspace selection:** OAuth signs into whichever account is logged in in that browser. Show the account and workspace on the consent screen with a "switch" link, and ship a read-only "who am I / which workspace" tool. For automations, pin the workspace with its API key.

### Tools
- Every tool has a `title` and `readOnlyHint` or `destructiveHint` (Claude flags missing ones). Label publish/send/delete tools honestly; reviewers check.
- A few focused tools beat dozens of generic ones. Descriptions must match reality: list every supported platform or entity, the limits, and what's refused.
- Write descriptions for the **model, not the user**: say when to call the tool without being asked (for example "when the user attaches or mentions a file, open the upload UI first"). Users will never say "open the widget".
- Refusal paths: credentials are never returned; unsupported targets and missing required inputs give a clear error the model can relay.
- Add server `instructions` that summarize the workflow (which tool first, how files get in).

### Files and media (the biggest trap)
Each client hands files to tools differently. Design all three paths:

| Client | How a user's file reaches your tool |
|---|---|
| ChatGPT | Mark file inputs with `openai/fileParams` in tool `_meta`; ChatGPT passes a short-lived download URL. Check the Apps SDK docs for the current shape. |
| Claude.ai / Desktop | Chat attachments **never reach MCP tools**. Use an MCP App (`ui://` resource) upload widget that uploads straight to your backend with a short-lived ticket. Accept that a file attached in chat must be dropped into the widget again. |
| Claude Code / Codex (shell) | A tool returns a presigned upload URL pinned to type and size; the agent PUTs the bytes. Widgets do **not** render here. |
| Anything | Upload from a public URL. |

- Sniff file type from magic bytes, not the extension. An iPhone ".MP4" can be QuickTime inside (`ftyp qt`). Either accept it or say clearly what's accepted; ChatGPT ingestion has rejected non-MP4 video.
- Reject wrong types and files still processing. Never delete a user's existing library file because its URL was passed in.
- Pin the file-type library version and keep an end-to-end ingestion test. A major bump (`file-type` removing `fromBuffer`) once broke all media ingestion in production without any test failing.

**Phase 1 checklist**
- [ ] 401 + `resource_metadata`, PKCE S256, DCR (and CIMD) work; discovery checked with curl
- [ ] Tokens for the default resource accepted on every listed MCP path
- [ ] Loopback redirects on any port; claude.ai callback allowed
- [ ] API-key Bearer works on the same URL for headless agents
- [ ] Consent screen shows account and workspace; a whoami tool exists
- [ ] Every tool: title, hint annotation, accurate description, refusal paths
- [ ] File input works via fileParams (ChatGPT), upload widget (Claude.ai), presigned URL (shell agents)
- [ ] Endpoint inventory written down

## Phase 2: Connect and test every client

Run the same scripted prompts on each client with a **test account**, and confirm each call in the server logs.

- **MCP Inspector**: list tools, call each one.
- **Claude.ai**: Settings → Connectors → Add custom connector → URL → sign in. The only place (with ChatGPT) where widgets render.
- **Claude Code**: `claude mcp add --scope user --transport http <name> <URL>`, then `/mcp` → `<name>` → Authenticate.
- **Codex**: `codex mcp add <name> --url <URL>` then `codex mcp login <name>`. For automations, use `~/.codex/config.toml`:
  ```toml
  [mcp_servers.<name>]
  url = "<URL>"
  http_headers = { Authorization = "Bearer <WORKSPACE_API_KEY>" }
  ```
  then `codex mcp logout <name>` to drop a stale OAuth login. Back up the config first. Editing a user's agent config needs their OK in their own words.
- **ChatGPT developer mode**: add a custom app/plugin with the URL (Streamable HTTP, OAuth). Chat mode and Work mode keep separate MCP lists, and an existing plugin's URL can't be edited: uninstall and re-add.
- Name staging and production entries differently (`<app>-dev`, `<app>`).

**Phase 2 checklist**
- [ ] Every tool called on every client; logs show the intended URL and the intended account/workspace
- [ ] File upload tested on each path, including a real phone video
- [ ] Widgets tested in Claude.ai and ChatGPT; non-widget path tested in Claude Code/Codex
- [ ] Nothing left published or scheduled by tests (use drafts, delete test posts)

## Phase 3: Review assets

- **Public pages, not behind login:** docs/setup page for each client, privacy policy, terms, support contact. Check with a logged-out curl; a docs URL that redirects to sign-in fails review.
- **Icon:** square, opaque background. A transparent logo is invisible on dark backgrounds, and some directories pull the site favicon, so fix the favicon too.
- **Reviewer account:** email + password only (no MFA, email codes or magic links), seeded with safe throwaway data or channels so reviewers can run every test case. Reviewers really run write tools, so keep it away from real accounts. Never paste its password into chat; the user types it into the portal.
- **Test cases:** written against that account's real data, with exact times and time zones.
- **Demo video:** one clean run of the test cases on the reviewed endpoint and the reviewer account. Record only the app window (⌘⇧5 → Record Selected Window). Agent-driven recording is fragile (multiple monitors, system file pickers, approval cards, popups), so let the user drive or attach files when needed. Trim idle time, caption each step, upload as unlisted YouTube. Clean up anything the demo scheduled.
- **MCP App screenshots (Claude):** 3–5 PNGs, at least 1000 px wide, cropped to the app response, prompt text given separately.

## Phase 4a: Submit to the Claude directory

At claude.ai/directory/manage → Submit new → MCP connector (paid plan). Steps: Connection, Tools (synced; fix flagged annotations on the server), Listing (name, one-liner, description, 1–5 categories, docs, privacy, support, icon, permanent slug), Use cases, Company, Authentication (DCR/CIMD needs nothing; or enter an Anthropic-held client), Data handling, Test & launch (only confirm self-testing if every tool was run in Claude), Compliance (7 attestations: the user ticks them), Review and submit.
Submissions are auto-scanned and listed as Community by default; the user may need to click Publish afterwards. Watch status in the portal.

## Phase 4b: Submit to the ChatGPT plugin directory

1. **Identity verification first** (platform.openai.com → Organization settings → Verifications). Upload is blocked until it's done and it can take a while.
2. **Build the ZIP** (files at the ZIP root, not inside a folder): `plugin.json`, `mcp.json` with its `$schema` line, `skills/<name>/SKILL.md`, logo. Exactly one remote MCP server. Learned rules:
   - Missing `$schema` in mcp.json shows as "Plugin-level test_cases require exactly one MCP server".
   - Auth under `mcpServers.<name>.extensions["com.openai"].auth`: `type: "oauth"`, `authorizationUrl`, `tokenUrl`, `client.mode: "dcr"` (with `registrationUrl`) or `"cimd"`. Each missing field is its own error. No API keys or headers in public submissions.
   - `review.test_cases`: 5 positive (`prompt`, `tools_triggered`, `expected_behavior`) and 3 negative; `demo_recording_url`; `publication.release_notes`. No undocumented keys, no credentials.
   - Category: the list isn't published. "Productivity" and "Developer Tools" work; "Business" was rejected. "Couldn't confirm the selected category" is non-blocking: fix it by opening the long description with what the product is.
   - **Bump `version` on every upload.** After copying the ZIP anywhere, compare checksums at both ends; a stale copy in Downloads cost several rounds.
3. **Domain verification:** serve the token as plain text at `https://<DOMAIN>/.well-known/openai-apps-challenge` at the **site root** (a route under `/api` doesn't count; make sure it doesn't redirect to login). Serve it from an env var so setting it needs no code deploy. curl it before clicking Verify.
4. **Connect and scan:** the user clicks Connect/Reconnect (the popup is blocked when an agent clicks). Watch logs for authorize → token 200 → MCP POST 200. A scan 401 is usually token audience (Phase 1). After a server fix the user must **Reconnect**; Rescan alone doesn't call the server. "New tool definition needs further review" is normal.
5. **Review information:** fill login URL and sign-in steps; the user types credentials and clicks **Save details** before any reload. Confirm "Required information missing" is gone.
6. **Submit:** only blocking findings stop it. The user ticks the attestations and submits.

## After submitting

- **Freeze the reviewed surface.** Only one review can be active; changing the reviewed endpoint's tools mid-review risks rejection. Ship new tools to the public endpoint and plan the next version.
- Record per platform: submission date, version, endpoint, open non-blocking findings, reviewer account. Update the endpoint inventory.
- After approval, the user publishes. Then retest from the public listing with a fresh account.
- Reviewed tool sets can lag behind the public one; tell users (and their automations) which URL has which tools.

## Pitfall index (symptom → cause)

| Symptom | Cause / fix |
|---|---|
| "Invalid client_id" in Codex or ChatGPT | Endpoint lacks DCR or the client holds a stale pre-registered ID. Add DCR, recreate the client entry. |
| Scan says authorization missing; server logs 401 | Token audience mismatch; accept default-resource tokens on that path, then Reconnect. |
| "Channel/entity not found" though it exists | Client signed into another account/workspace. Check logs, use the whoami tool, use a workspace API key. |
| Tool missing in an agent | Agent configured on the other endpoint. Check the inventory and logs. |
| Upload fails in ChatGPT ("storage server could not be reached") | Plugin is on the endpoint whose upload tool needs a shell PUT; use the fileParams endpoint. |
| "Only MP4…" error | QuickTime file named .MP4. Remux or accept .mov. |
| User attached an image in Claude, tool never got it | Expected. Open the upload widget; make tool descriptions trigger it. |
| Widget never appears | Client can't render MCP Apps (Codex, Claude Code). Use presigned upload. |
| Blank icon in listing | Transparent logo or favicon; use an opaque square. |
| Domain verify fails | Token not at site root, or root redirects to login. |
| "Same error" after a fix | Stale ZIP copy uploaded. Compare checksums, bump version. |
| Media ingestion broke after a deploy | Dependency major bump; pin it and keep an end-to-end ingestion test. |
