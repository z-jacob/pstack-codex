---
name: make-bot-ui
description: "Build a local button UI for an existing webhook or a mock. No hosted routine provisioning."
---

# Build a local UI for an existing webhook

For a network-free prototype open the bundled [button simulator](tools/mock.html) locally. It shows the JSON contract and simulated outcomes. Never enter secrets. Use a real endpoint only with a separate authorized server integration.

This port supports a user-provided webhook contract. It cannot provision a Grok Bot routine, collect credentials through a chat card, or configure network access automatically.

1. Confirm the button actions, required fields, endpoint ownership, and authorization method. If a working endpoint is unavailable, use a local mock and label it as such.
2. Keep the destination fixed in server configuration. Read credentials from a server-side secret store or an environment variable. Never paste keys in chat, expose them in the page, or log authorization headers.
3. Bind to loopback by default. Accept only the intended same-origin requests and validate the allowed action and fields. Send the specified JSON from the server with a bounded timeout. Do not automatically retry side effects.
4. Test with a mock for valid requests, invalid input, timeout, and server failure. Confirm the browser sees no credentials. Only test the live webhook or expose the service to peers when authorized. Report which checks used the mock.
