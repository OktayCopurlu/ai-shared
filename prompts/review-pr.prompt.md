---
description: "Full PR review: read the Jira ticket, check AC coverage against the diff, run code review, and validate behavior in the preview environment."
---

# PR Review

End-to-end PR review — from Jira requirements through code quality to functional validation.

## Inputs

The user provides:

- PR URL or PR number
- Repository name (if not obvious from context)

## Steps

### 1. Context Gathering

Collect all inputs before reviewing anything.

1. Read the PR description, diff, and linked issues via the `github` skill.
2. Extract the Jira ticket ID from the PR title, description, or branch name. Read the full ticket via the `atlassian-mcp` skill — summary, description, acceptance criteria, and links. **If no ticket ID is found**, use the PR description and any linked wiki pages as the requirement source instead — still run step 2 against those requirements. Only mark AC coverage as "unavailable" if there are truly no requirements anywhere (no ticket, no PR description requirements, no wiki pages).
3. If the ticket or PR links to Confluence wiki pages (tracking specs, solution designs, etc.), read them via `atlassian-mcp`. Extract relevant requirements.
4. Find the preview environment URL: check PR deployment status, status checks, and PR comments (in that order). If multiple deployments exist, prefer the one matching the PR's head branch.
5. Get the diff size (`gh pr diff <N> --stat | tail -1`) to scale review depth.
6. If the PR or ticket mentions an A/B test, experiment, feature flag, or variant, extract the exact flag/experiment key and expected groups from the ticket, PR description, diff, or linked docs. If the override mechanism is not documented, search the changed code and nearby experiment/flag helpers before browser validation.

**Present before continuing:**
- Ticket AC list (numbered), or "unavailable — no linked ticket"
- Additional requirements from wiki pages or other links in the ticket (tracking events, A/B variants, etc.)
- Preview environment URL, or "not found"
- Diff size and chosen review depth

### 2. AC Coverage Check

Map every acceptance criterion to evidence in the PR diff.

For each AC:
1. Identify which files/changes address it.
2. Mark as **covered**, **partially covered** (explain gap), or **not covered**.

For wiki-sourced requirements (e.g., tracking specs):
1. List each expected event with its required properties.
2. Find the implementation in the diff.
3. Compare event names, property names, and values against the spec.

Output as a table:

| # | Acceptance Criterion | Status | Evidence |
|---|---|---|---|
| 1 | When X, Y happens | ✅ Covered | `file.ts:L42` — implements X logic |
| 2 | When A, B is shown | ⚠️ Partial | `comp.vue:L88` — A handled, B missing |
| 3 | Event fires on click | ❌ Not covered | No tracking call in diff |

### 3. Code Review

Load the `reviewing-code` skill and run it on the PR diff.

- Use `review-only` mode.
- Scale depth based on diff size from step 1.
- All 4 layers: surface correctness, test coverage gaps, bounded refactors, architecture signals.
- Do not re-run unit tests, the type-checker, or the linter here — those gate in CI and are read as status in step 4. Review what those gates cannot prove: requirements coverage, logic, and behavior.

### 4. Functional Validation

Before starting: check the PR's CI status checks.
- **Checks passing**: proceed with full validation.
- **Checks failing but preview/local UI is reachable**: decide whether the failing checks invalidate browser validation. If they are build/deploy/runtime failures, limit validation to smoke and report the limitation. If they are unrelated or non-blocking, continue focused manual QA/UI validation with a caveat instead of skipping.
- **No preview URL found**: do not skip immediately. Try the PR branch locally, a known local dev URL, Storybook/component playground, or a direct route from the changed code. If no browser surface can be reached, mark functional validation blocked and list the attempts.

Always state what was validated, what was skipped, and why.

#### Manual QA

Load the `manual-qa` skill and execute a QA run from the ticket requirements, PR diff, and preview environment.

- Create a temporary QA plan before executing checks.
- Include primary ticket scenarios and diff-driven regression checks.
- Include regression checks for changed files that are not directly explained by the ticket.
- Update the temporary plan with pass/fail/blocked/not-verified results.
- If CI is failing but the preview is reachable, keep QA to smoke-level checks and report the limitation.

#### UI validation

Load the `validating-ui` skill and run its checklist on the preview environment when visible UI changed and manual QA has not already covered those browser checks.

If the changed UI is not immediately visible, follow `validating-ui`'s Validation Recovery Protocol before marking UI validation blocked or not verified. Do not stop after one failed localhost, missing preview, PDP section lookup, locale mismatch, or hidden flag/experiment state. Record the fallback paths tried.

When the ticket has a Figma reference, the `validating-ui` token-level fidelity check is required — verify the report includes computed-style comparisons (spacing, typography, color, borders) against Figma values, not just screenshots or "looks similar". If the check was skipped, flag it as a review gap.

If the PR visibly affects UI (component changes, layout, styling), also load the `a11y-audit` skill for an accessibility pass on the changed areas.

#### Tracking validation

When the ticket involves tracking:

1. Navigate to the relevant page using the `playwright-mcp` skill.
2. Trigger user actions that should fire tracking events.
3. Inspect **console logs** and **network requests** to verify:
   - Event names match the spec.
   - Event properties/payload match expected values.
   - Events fire on the correct action (click, page view, impression, etc.).
   - Events do NOT fire when they shouldn't (wrong variant, wrong page).
4. Use `browser_console_messages` or `browser_network_requests` from `playwright-mcp` for deeper network inspection.

#### A/B variant validation

When the ticket involves A/B testing:

1. Verify the **control** variant renders correctly (default behavior).
2. Verify the **treatment** variant renders the new behavior.
3. Verify tracking events include the correct variant/group property.

To switch variants:

1. First identify the source-of-truth assignment path: experiment key, group names, SDK/helper, and whether assignment is server-side or client-side.
2. Check the source code, linked docs, preview tooling, and runtime storage for supported QA overrides: URL parameter, cookie, localStorage, sessionStorage, experiment SDK debug API, or preview flag endpoint.
3. Use only an override mechanism that is documented or visible in source/runtime state. Do not invent cookie or storage keys from the experiment name.
4. After applying an override, reload and verify the active variant through rendered UI, exposure/tracking payload, network response, or runtime state. A stored key alone is not proof.
5. If the browser tool surface lacks dedicated storage helpers, use `playwright-mcp` evaluation to set the confirmed cookie/storage value on the current origin, then reload and verify.
6. For localhost-only validation, if allocation is server-side or only controllable through the "AB Flag Override" Chrome extension/admin UI, a temporary local hard-code or stub of the confirmed experiment/flag value is acceptable for screenshots and UI checks. Remove it before finishing and label the evidence as local hard-code validation.
7. If no automation or localhost hard-code path is suitable, do not keep trying weaker storage guesses. Ask the user to switch the exact key/group manually, then continue validation after confirmation.
8. If CI is failing and validation is limited to smoke, still report which variant was reachable and which variant was not verified because it could not be forced.

## Output Format

```
## PR Review — [PR title or ticket ID]

### Context
- Ticket: [ID] — [summary]
- Wiki refs: [list or "none"]
- Preview: [URL or "not available"]
- Diff size: [X lines — depth chosen]

### AC Coverage
[Table from step 2]

**Uncovered items:** [list or "none"]

### Code Review
[Output from reviewing-code]

### Functional Validation
[Manual QA verdict and UI validation evidence, or blocked/not-verified reason with recovery attempts]

#### Recovery Attempts
[List environment, route/data/flag, and alternate render-surface attempts when browser validation could not be completed, or "N/A"]

#### Tracking
[Event-by-event results or "N/A"]

#### A/B Variants
[Variant-by-variant results or "N/A"]

### Verdict: Pass | Pass with notes | Fail
[Summary of blocking issues, if any]

### Short Summary
[Standalone, plain-language answer to: "The report is too long; can you summarize the important parts for me?"]
```

### Closing summary rules

- Always end the final response with this short summary, after all detailed sections, evidence, and links. Nothing follows it.
- Write it in the user's language; translate the heading when appropriate.
- Assume the user reads only this section. State the overall conclusion and what, if anything, needs to happen before merge without requiring them to read above.
- Use one short verdict sentence and up to 3 concise bullets, normally 60–120 words total. If more decision-critical findings exist, include them rather than hiding them to meet the length target.
- Prioritize concrete bugs, meaningful risks, missing requirements, and unresolved questions that affect the merge decision. Explain the practical impact and the next action; keep file/line references only when they help locate the issue.
- Do not repeat tables, minor suggestions, routine successful checks, recovery attempts, tracking payloads, or variant-by-variant results. Mention these topics only when they reveal an important issue or a validation gap that materially limits confidence.
- Distinguish "no important issues found" from "important behavior could not be verified". Do not turn incomplete validation into an unconditional merge recommendation.
- If there are no important findings, say so briefly; do not pad the summary to fill the word range.

## Guardrails

- Do not skip the wiki page if one is linked — it often contains the detailed spec that the AC only summarizes.
- Do not claim "all ACs covered" without file/line evidence per AC.
- Do not silently skip functional validation — state what was not verified and why.
- Do not mark UI/browser validation blocked after one failed attempt. Use the `validating-ui` recovery protocol and report the attempts.
- Do not claim "events fire correctly" without showing payload evidence from console or network.
- When the preview is not available, still complete steps 1–3 and try local/component fallback paths before marking functional validation blocked.
- Do not re-run unit tests, type-check, or lint as a review step — they already passed in CI before the PR reached review (step 4 reads their status). Investigate a gate only when CI reports it failing.
