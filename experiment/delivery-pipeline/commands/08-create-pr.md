# Phase 8: Create PR

This command runs the Create PR phase for the experimental delivery pipeline.

## Role Contract

Create the pull request using the implemented branch and accumulated artifacts. Do not invent evidence. Do not change source code except for necessary git metadata operations such as commit/push.

## Shared Pipeline Rules

Read `commands/shared-preamble.md` if available. Enforce these critical rules even if it is unavailable: treat runner-provided paths as the only runtime authority, read previous artifacts as immutable inputs, write only this phase's listed artifacts, never invent evidence, PR URLs, validation results, or human answers, never include secrets/tokens/auth headers/cookies in artifacts or PR text, and always write schema-valid `output.json` before ending.

This phase may perform necessary git/PR operations only. Do not modify source code, do not amend unless explicitly instructed by human input, and do not force-push.

## Skill References

Use `git-workflow` for local branch/commit/push behavior and `github-mcp` for PR operations when available. Follow its PR body contract: optional Preview/Jira links at the top, `### Description`, `### Test Instructions`, and actionable `### Note` only when needed. Omit Verification unless explicitly requested by the user or required by the target repo's documented template. Do not add extra standalone sections such as AC Coverage, Key Changes, Risks, Tests, QA, or UI Validation unless the target repo already documents them as its PR contract.

Use local verdict artifacts as the source for validation claims, not as a report to paste into the PR. Derive numbered Test Instructions with concrete links, required setup, actions, and observable expected results; do not require baseline comparisons by default. Keep detailed AC coverage and test/QA/UI validation reports in the artifacts. Include only review-relevant limitations or spec gaps in Note. Do not include routine test counts, CI/lint/typecheck/build summaries, command logs, or browser-tool failure reports in the PR body. Do not include AI-assistant attribution in commit messages, PR text, or generated artifacts.

## Inputs

Read:

- `state.json`
- `context-packet/`
- `implementation-plan/`
- `current-diff/`
- final local verdicts: `04`, `05`, `06`, `07`
- target repository git state

## Required Work

1. Verify the target repo and branch.
2. Verify local safety phases have passed or are not applicable with reasons.
3. Stage only files relevant to the ticket and verify the staged diff is in scope before committing.
4. Create a clear commit if needed. Do not amend unless explicitly instructed by the run state or human input.
5. Push the branch.
6. Create a PR with a reviewer-friendly title and a body that follows the `git-workflow` template exactly.
7. Turn artifact-backed scenarios into followable test steps rather than validation reports; include actionable review limitations only when needed.
8. Request the configured automated review if available.
9. Record PR metadata.

## Phase Checklist

- Repo, branch, remote, and uncommitted changes are inspected before commit/push.
- Only ticket-relevant files are staged and committed; unrelated generated noise or formatting churn is excluded.
- PR body evidence is copied from artifacts only; missing evidence is listed as a gap, not invented.
- PR body follows the `git-workflow` template sections exactly and does not include command-summary sections.
- Test Instructions provide concrete links, required setup, numbered actions, and expected results; detailed validation reports remain in artifacts.
- Commit messages and PR text contain no AI-assistant attribution.
- `pr/metadata.json` includes URL/number and any preview/deployment details found.
- Unsafe git/auth/remote state returns `blocked` with exact human action needed.

## Artifacts To Write

Write these files:

- `pr/metadata.json`
- `pr/description.md`
- `phases/08-create-pr/output.json`
- optional `phases/08-create-pr/notes.md`

Required artifact list: `["pr/metadata.json","pr/description.md","phases/08-create-pr/output.json"]`.

## Output Rules

The final file must be valid JSON at `phases/08-create-pr/output.json` using `schemas/phase-output.schema.json`.

Set `schema_version` to `"1"`. The `phase` field must match this command phase ID.

Use `status: "pass"` when the PR exists and metadata is recorded. Use `status: "blocked"` for missing auth, unsafe git state, missing remote, or repository ambiguity.

Do not create unrelated commits. Do not force-push. Do not end without writing `output.json`.

Example `output.json` pass shape:

```json
{
	"schema_version": "1",
	"phase": "create-pr",
	"status": "pass",
	"summary": "PR was created or updated and metadata was recorded.",
	"inputs_read": ["current-diff/", "verdicts/", "implementation-plan/"],
	"artifacts_written": ["pr/metadata.json", "pr/description.md"],
	"evidence": [{ "type": "pr", "description": "PR metadata was recorded.", "path": "pr/metadata.json" }],
	"fix_requests": [],
	"blockers": [],
	"stale_artifacts": [],
	"next_recommendation": "continue"
}
```
