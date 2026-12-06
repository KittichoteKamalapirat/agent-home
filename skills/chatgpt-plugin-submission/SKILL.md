---
name: chatgpt-plugin-submission
description: Packages an app's remote MCP server as an OpenAI plugin ZIP and takes it through the platform.openai.com/plugins submission (domain verification, OAuth connect, tool scan, review info, submit). Use when the user wants their product listed in ChatGPT's plugin or app directory, asks to build or fix the plugin ZIP, or hits an error in that portal.
---

# ChatGPT plugin submission

Getting a product into ChatGPT's directory means uploading a plugin ZIP at platform.openai.com/plugins, then clearing every blocking check before **Submit for review** works. The official guide is https://developers.openai.com/plugins/deploy/submission. Read it again before starting, because the format changes.

## Who does what

- The user does: identity verification, picking files in the upload picker, clicking **Connect / Reconnect** (the browser blocks the OAuth popup when an agent clicks it), typing the reviewer username and password, and ticking the six legal boxes in the Submit dialog. Never type a password or tick an attestation for them.
- The agent does everything else: build the ZIP, host the domain token, read server logs, fix the server, fill the non-secret form fields, and check the portal after each step.
- After each user step, check the portal yourself (reload, read the page) before telling them what's next.

## 1. Before the ZIP

- The OpenAI org needs **identity verification** (Organization settings > Verifications). Upload is blocked until it is done, and it can take a while, so start it first.
- A remote MCP server over streamable HTTP with OAuth 2.1 + PKCE (S256) and Dynamic Client Registration. Check discovery: `/.well-known/oauth-protected-resource/<path>` and `/.well-known/oauth-authorization-server/<path>` must list the authorize, token and register endpoints and the scopes.
- A **reviewer account** that signs in with username and password only: no email codes, magic links or MFA. Give it a connected test channel or sample data, so a reviewer can run every test case without any setup.
- Public privacy policy, terms and support URLs.
- A demo video uploaded as an unlisted YouTube link, showing the same flows as the test cases. Cut idle time and caption each step.
- Media test files must be real MP4s. An iPhone `.MP4` can be QuickTime inside (`ftypqt`), and ChatGPT's file ingestion may reject it. Check with `ffprobe` and remux if needed.

## 2. The ZIP

Start from [template/](template/): `plugin.json`, `mcp.json`, `skills/get-started/SKILL.md`, and `assets/logo.png` (512x512) plus `assets/icon.png` (256x256). Zip the contents at the root, not a parent folder: `zip -qr -X plugin.zip plugin.json mcp.json assets skills`.

Rules learned from upload errors:

- `mcp.json` **must** have the `$schema` line. Without it the portal says "Plugin-level test_cases require exactly one MCP server".
- Auth goes under `mcpServers.<name>.extensions["com.openai"].auth`, with `type: "oauth"`, `client.mode: "dcr"`, and both `authorizationUrl` and `tokenUrl`. Each missing field is its own upload error.
- `review.test_cases` is `{ positive: [5], negative: [3] }`. Positive cases name `tools_triggered`. Negative cases show a write tool is *not* called. Write them against the reviewer account's real data, with exact times and time zones for anything scheduled.
- Don't add undocumented keys (an extra `review.prompts` block was one). Remove anything the schema doesn't list.
- **Bump `version` on every upload.** Each upload is a new package version with its own checks. Review info and test cases carried over to the new version.
- **Category:** the allowed list isn't published. `Productivity` and `Developer Tools` are confirmed valid. `Business` was rejected as "Select a valid category". If the portal says "We couldn't confirm the selected category", that is non-blocking. Answer it by making the long description open with a plain statement of what the product is ("X is a social media scheduler…"), not by guessing a new category.
- After copying the ZIP anywhere (shared folder, the user's machine), compare md5 checksums at both ends. A stale copy cost a round of "same error" once.

## 3. Domain verification

The portal gives a token and checks `https://<domain>/.well-known/openai-apps-challenge` **at the site root**. A path under `/api` doesn't count. Serve the token from an env var through a root route on the frontend, deploy, then `curl` it before the user clicks Verify.

## 4. Connect and scan

The user clicks Connect. Then watch the server's HTTP logs for: `GET /oauth/authorize` → `POST /api/oauth/token 200` (UA `openai-connectors-oauth`) → `POST <mcp path>` (UA `openai-mcp/1.0.0`).

- **The portal sends no RFC 8707 `resource` parameter and ignores `resource` and `authorizationUrl` from the ZIP.** It reuses the client it registered first. If your server binds tokens to a resource (audience), it will issue a token for its default resource, and the MCP path answers 401. In the portal this shows as "Authorization for scanning is missing or no longer works". Fix it on the server: make that MCP path accept tokens issued for your default resource. Changing the ZIP doesn't help. After deploying, the user must click **Reconnect**. Rescan alone doesn't call the server again.
- A failed scan's message says "Results are from the last available review". Check the logs, not the message, to see whether anything reached your server.
- After a good scan the MCP card says **Configured** and lists the tools. "This new tool definition needs further review before it can be published" on each tool is normal and not blocking.

## 5. Review information and submit

- The form's steps are Countries, Reviewer credentials, Test cases, Negative test cases and Supporting content. Fill the login URL and the sign-in steps yourself. The user types the username and password, then must click **Save details**. A page reload before saving loses them. Confirm in the page that "Required information missing" is gone.
- The findings panel splits **Blocking** from non-blocking. Only blocking ones stop submission. The Submit dialog lists the non-blocking ones and warns that they may lead to rejection.
- The Submit dialog has six attestations (terms, legal compliance, no money movement, content rights, suitable for under-18s, not targeting under-13s). The user ticks them and clicks Submit.
- Only one review can be active per plugin. To change the package during review, cancel the review or wait for the decision.

## 6. After submitting

Record the submission date, version and any non-blocking findings left open, so a rejection can be matched to them. After approval, the user publishes from the same page.
