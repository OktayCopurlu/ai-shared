# Local memory for OpenCode V1

Run `~/.ai-shared/setup.sh` and restart OpenCode. The global `plugins/memory.ts` link loads this plugin across projects. It uses the plugin SDK installed in OpenCode's config directory.

Ask naturally in any language. These are examples, not commands:

| Action | Example |
| --- | --- |
| Save | Please keep my preference for short replies in mind for future chats. |
| List | What do you remember about me? |
| Replace | Change my saved reply preference to detailed explanations. |
| Delete | Forget my reply length preference. |

The plugin does not capture messages or summaries. The agent interprets explicit requests, resolves references to existing notes and calls `local_memory`. Consent is a model instruction, not a separate enforcement gate. Each note can contain up to 1000 characters.

The store is `$XDG_DATA_HOME/opencode/memory.json` (default `~/.local/share/opencode/memory.json`). All notes are included in model requests across projects. They are visible to the selected model provider. Deleting a note removes it from future injections, not existing chat history. If a write fails, check the JSON and file permissions. A stale `memory.json.lock` directory may remain after a crash; remove it only after closing all OpenCode instances.

Run `node --test plugins/opencode-memory/index.test.ts` from `~/.ai-shared` with Node 22.23 or later. Tests use isolated temporary storage.
