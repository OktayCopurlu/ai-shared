# ai-shared — Central AI Configuration

Single source of truth for skills, prompts, agents, and global instructions consumed by VS Code Copilot, Codex, OpenCode, and Antigravity (`agy` CLI & App) via symlinks.

## What this is

One folder, four tools. Edit here, every agent picks it up:

- **Global instructions** — rules every conversation loads (`instructions.md`)
- **Skills** — reusable, on-demand domain behavior (`skills/`)
- **Prompts** — slash commands that orchestrate skills (`prompts/`)
- **Agents** — custom agent modes (`agents/`)
- **References** — shared checklists skills pull from (`references/`)
- **Self-evolution** — scheduled jobs that mine PR feedback, local sessions, and research (`self-evolution/`)
- **Weekly work journal** — Tuesday 09:30 private goal-linked reports in `~/oktay-goals`, including Confluence (`self-evolution/jobs/weekly-work-journal/`). Job configs support `enabled: false`; PR-feedback mining is disabled.

The journal sets `isolate_dirty_target: false` so reports stay in its local workspace even when that workspace is a dirty Git checkout. Other jobs retain automatic dirty-checkout isolation.

## Quick start

```bash
git clone <repo> ~/.ai-shared
cd ~/.ai-shared
cp .secrets.example .secrets   # fill in local credentials (gitignored)
./setup.sh                     # create all symlinks for Copilot/Codex/OpenCode/Antigravity
./validate.sh                  # catch broken symlinks, frontmatter issues, empty files
```

That's it. All four tools now read from this repo.

## Daily workflow

1. Edit files in `~/.ai-shared/` (never the symlinked copies)
2. If you added a new prompt or skill file, run `./setup.sh` to refresh per-file symlinks
3. Run `./validate.sh`
4. Commit — agents consume the update on the next conversation

**Common edits**

| You want to…                       | Edit this                                     |
| ---------------------------------- | --------------------------------------------- |
| Change a global rule for all tools | `instructions.md`                             |
| Add reusable behavior              | `skills/<name>/SKILL.md`                      |
| Add a slash command                | `prompts/<name>.prompt.md`                    |
| Add a custom agent mode            | `agents/<name>.agent.md`                      |
| Share a checklist between skills   | `references/<name>.md`                        |

## Structure

```
~/.ai-shared/
├── instructions.md       # Global rules (verification, decisions, quality)
├── skills/               # Reusable domain skills (loaded on demand)
│   ├── a11y-audit/             # Build & review UI for accessibility
│   ├── amplitude-analytics/    # Query Amplitude analytics data
│   ├── atlassian-mcp/          # Jira + Confluence via MCP
│   ├── applying-coding-style/  # Personal code writing standards
│   ├── contentful/             # Read Contentful CMS (MCP + CLI)
│   ├── debugging/              # 5-step bug triage workflow
│   ├── documentation/          # ADRs, READMEs, technical docs
│   ├── figma-mcp/              # Read Figma designs via MCP before browser fallback
│   ├── git-workflow/           # Full git & PR pipeline
│   ├── github/                 # GitHub operations via `gh` CLI
│   ├── google-drive/           # Fetch Google Sheets/Docs
│   ├── jira-ticket/            # Write, review, update tickets
│   ├── manual-qa/              # Plan and execute manual QA from ticket and diff
│   ├── playwright-mcp/         # Browser automation via Playwright
│   ├── reviewing-code/         # 4-layer heuristic code review
│   ├── security-hardening/     # OWASP, auth, secrets, dependencies
│   ├── skill-evolution/        # Learn, stage, codify reusable skills
│   ├── structuring-prs/        # One PR vs a stack: plan multi-PR work or split a big PR
│   ├── test-driven-development/ # Test-driven development cycle
│   └── validating-ui/          # Browser-level UI validation
├── self-evolution/       # Internal research automation and run history
│   ├── policy.md               # Shared source registry, scoring, dedupe
│   ├── runner.sh               # Automation runner
│   └── jobs/
│       ├── self-evolution-from-pr-feedback/ # Weekly on-frontend PR feedback mining
│       │   ├── command.md          # Autonomous PR feedback self-evolution workflow
│       │   ├── job.json            # Disabled; Tuesday 09:30 scheduler + model config
│       │   └── run-log.jsonl       # Run history and dedupe state
│       ├── self-evolution-from-copilot-sessions/ # Local Copilot session mining
│       │   ├── command.md          # Privacy-safe session self-evolution workflow
│       │   ├── job.json            # Tue/Thu/Sat 09:30 scheduler + model config
│       │   └── run-log.jsonl       # Watermark and run history
│       ├── research/
│       │   ├── command.md      # Autonomous research workflow
│       │   ├── job.json        # Scheduler + model config
│       │   ├── rotation.json   # Day-by-day focus rotation
│       │   ├── run-log.jsonl   # Run history and dedupe state
│       │   └── modes/          # Internal research playbooks, not top-level skills
│       │       ├── copilot-and-agents.md
│       │       ├── release-watch.md
│       │       ├── research-digest.md
│       │       └── tool-evaluator.md
│       └── research-pr-triage/
│           ├── command.md      # Conservative open research PR cleanup
│           ├── job.json        # Daily 15:00 scheduler + model config
│           └── run-log.jsonl   # PR triage decisions
├── prompts/              # Slash-command prompts (development lifecycle & coaching)
│   ├── grill-me.prompt.md          # Define — alignment interview before spec
│   ├── devils-advocate.prompt.md   # Define — adversarial stress-test for proposals and architecture
│   ├── spec.prompt.md              # Define — clarify what to build
│   ├── project-design.prompt.md    # Design — project/epic-level technical design (not per-ticket)
│   ├── pipeline.prompt.md          # Contract — canonical phase order for ticket delivery
│   ├── pip.prompt.md               # Automation — start experimental delivery pipeline in background
│   ├── implementation.prompt.md    # Build — implement a ticket
│   ├── investigation.prompt.md     # Analyze — time-boxed spike/research workflow
│   ├── goal-setter.prompt.md       # Coaching — On Digital Product OKRs and grade-aligned goals
│   ├── opencode-monthly-cost-report.prompt.md # Report — monthly OpenCode costs by project
│   ├── pr.prompt.md                # Ship — commit, push, create PR
│   ├── address-review.prompt.md    # Ship — triage review comments
│   ├── review-pr.prompt.md         # Review — full PR review against ticket
│   ├── test.prompt.md              # Test — run or write tests
│   ├── refine-ticket.prompt.md     # Define — pre-refinement review
│   └── update-project-page.prompt.md # Ship — update Confluence
├── references/           # Shared checklists (referenced by skills)
│   ├── accessibility-checklist.md
│   ├── cognitive-debt.md
│   ├── manual-qa-checklist.md
│   ├── on-frontend-urls.md
│   ├── performance-checklist.md
│   ├── refactoring-patterns.md
│   ├── search-first.md
│   ├── security-checklist.md
│   ├── testing-patterns.md
│   └── work-shaping.md
├── docs/                 # Contributor documentation
│   ├── context-audit.md        # ai-shared-only content hygiene guide
│   └── skill-anatomy.md        # Format spec for writing skills
```

## Content Layers

The physical folders are organized by primitive (`skills`, `prompts`, `agents`, `references`). The content itself has different scopes. Keep those scopes explicit so the shared core does not quietly fill with one-off workflows.

| Layer | What belongs here | Current examples | Maintenance rule |
| --- | --- | --- | --- |
| Core | Cross-repo rules, reusable workflows, reusable tool adapters, and checklists that should work beyond one team or project. | `instructions.md`, most `skills/*`, `docs/skill-anatomy.md`, shared references such as `testing-patterns.md` and `security-checklist.md` | Keep small and evergreen. Prefer skills/references over expanding global instructions. |
| Team-specific | Workflows tied to On, DSC, on-frontend, internal hosts, board IDs, preview auth, or team reporting habits. | `prompts/goal-setter.prompt.md`, `references/on-frontend-urls.md`, `self-evolution/jobs/self-evolution-from-pr-feedback/` | Make the scope obvious in the description/body. Keep hardcoded IDs visible, dated, and easy to audit. |
| Automation | Scheduled or autonomous jobs that maintain this repo or mine feedback. | `self-evolution/runner.sh`, `self-evolution/jobs/research/`, `self-evolution/jobs/self-evolution-from-pr-feedback/`, `self-evolution/jobs/self-evolution-from-copilot-sessions/` | Log outcomes, isolate worktrees, and keep generated evidence out of always-loaded context. |

## Content Hygiene

Use this when adding or simplifying content, not just when adding/removing files.

| Content smell | Prefer |
| --- | --- |
| Same instruction repeated in multiple prompts | Move the rule into a skill or reference and link to it. |
| Long prompt that teaches reusable behavior | Extract the behavior into a skill; keep the prompt as orchestration. |
| Hardcoded team/project IDs without scope | Mark the file as team-specific and include the source of truth/date. |
| Personal facts mixed with generic writing process | Split stable process rules from personal source material. |
| Mermaid graph updated for every tiny file | Keep the graph high-level; update the structure table for inventory. |
| Always-on global rule for a rare task | Move it to an on-demand skill, prompt, or reference. |

When content feels heavy, first decide whether the problem is scope, duplication, or staleness. Delete only after the rule, workflow, or source of truth has a better home or is no longer used.

## Symlinks

All tools point back here. **Never edit the symlinked copies — always edit the source in `~/.ai-shared/`.**

| Source (ai-shared)    | Symlink target                                         | Tool            | Notes                                                                                                                         |
| --------------------- | ------------------------------------------------------ | --------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `instructions.md`     | `~/.github/copilot-instructions.md`                    | VS Code Copilot | Auto-loaded every conversation                                                                                                |
| `instructions.md`     | `~/.codex/instructions.md`                             | Codex           | Auto-loaded every conversation                                                                                                |
| `instructions.md`     | `~/.config/opencode/AGENTS.md`                         | OpenCode        | Global rules file; OpenCode reads `AGENTS.md` not `instructions.md`                                                           |
| `instructions.md`     | `~/.gemini/config/AGENTS.md`                           | Antigravity     | Global always-on rules for `agy` CLI and Antigravity App (coexists with `~/.gemini/GEMINI.md`)                                |
| `skills/`             | `~/.copilot/skills/`                                   | VS Code Copilot | Directory symlink; skills loaded on demand via `<skills>` block                                                               |
| `skills/*`            | `~/.codex/skills/*` (per-skill symlinks)               | Codex           | Requires per-skill symlinks; no directory symlink support                                                                     |
| `skills/`             | `~/.config/opencode/skills/`                           | OpenCode        | Directory symlink; on-demand loading                                                                                          |
| `skills/`             | `~/.gemini/config/skills/`                             | Antigravity     | Directory symlink; loaded on demand and exposed as `/<skill>` slash commands in `agy` CLI and App                             |
| `agents/`             | `~/.copilot/agents/`                                   | VS Code Copilot | Directory symlink (when `agents/` exists); Codex does not support custom agents                                               |
| `agents/`             | _(not symlinked)_                                      | OpenCode        | **Not compatible** — OpenCode agents require different frontmatter (`mode`, `model`, `permission` object) and `.md` extension |
| `agents/`             | `~/.gemini/config/agents/`                             | Antigravity     | Directory symlink (when `agents/` exists); available in `/agents` and `agy --agent <name>`                                    |
| `prompts/`            | `~/Library/Application Support/Code/User/prompts/`     | VS Code Copilot | Slash-command prompts; VS Code reads from its own user data folder                                                            |
| `prompts/`            | `~/.codex/prompts/`                                    | Codex           | Slash-command prompts                                                                                                         |
| `prompts/*.prompt.md` | `~/.config/opencode/commands/*.md` (per-file)          | OpenCode        | Renamed symlinks; `implementation.prompt.md` → `/implementation`                                                              |
| `prompts/*.prompt.md` | `~/.gemini/antigravity-cli/skills/<name>/SKILL.md`     | Antigravity CLI | Per-prompt skill symlinks exposed as `/<name>` slash commands (skips `grill-me` built-in and `opencode-monthly-cost-report`)  |
| `references/`         | `~/.copilot/references/`                               | VS Code Copilot | Directory symlink; shared checklists                                                                                          |
| `references/`         | `~/.codex/references/`                                 | Codex           | Directory symlink; shared checklists                                                                                          |
| `references/`         | `~/.config/opencode/references/`                       | OpenCode        | Directory symlink; shared checklists                                                                                          |
| `references/`         | `~/.gemini/config/references/`                         | Antigravity     | Directory symlink; shared checklists                                                                                          |

## Rules for agents

- **Creating/updating skills, prompts, or agents**: always write to `~/.ai-shared/...` — symlinks propagate automatically.
- **Adding a new prompt**: create `~/.ai-shared/prompts/<name>.prompt.md` (with `description:` frontmatter), then run `./setup.sh` so OpenCode and Antigravity CLI per-command symlinks are refreshed.
- **Adding a new skill**: create `~/.ai-shared/skills/<name>/SKILL.md`, then run `./setup.sh` so Codex per-skill symlinks are refreshed.
- **Adding a new agent**: create `~/.ai-shared/agents/<name>.agent.md`; Copilot and Antigravity pick it up through their `agents` directory symlinks.
- **Global instructions**: edit `~/.ai-shared/instructions.md` — all tools pick up changes.
- This folder is git-tracked. Commit changes to preserve them.

## Skill authoring checklist

There are two skill families in this repo:

1. **Workflow skills** — process-heavy skills like `debugging`, `reviewing-code`, `test-driven-development`, `git-workflow`
2. **Tool skills** — tool-adapter skills like `contentful`, `playwright-mcp`, `atlassian-mcp`

Every skill SKILL.md must have:

1. **YAML frontmatter** with `name` and `description` (description includes trigger phrases)
2. **An H1 title**
3. **At least one substantive H2 section** — for example `When to Use`, `Procedure`, `Tool Selection`, `Rules`, or `Guardrails`
4. **Clear activation guidance** — either an explicit `When to Use` section or equivalent trigger language in the description/body

Workflow skills should usually also have:

1. **Common Rationalizations**
2. **Red Flags**
3. **Verification**
4. **See Also**

Tool skills may use a leaner format when that is clearer. For those, `Tool Selection`, `Procedure`, `Rules`, and mutation guardrails are often more useful than forcing the full workflow template.

See [docs/skill-anatomy.md](docs/skill-anatomy.md) for the full format spec, including when guidance belongs in always-on instructions, prompt files, skills, or agents.

## Secrets

This repo is **public**. Never commit credentials, tokens, or passwords directly in skill/agent/prompt files.

Secrets are stored in a local `.secrets` file in `~/.ai-shared/.secrets`, which is gitignored. This is the shared AI config repo, not the target project workspace. Skills should reference this path explicitly so agents do not look for secrets in the app repo they are currently editing.

**After cloning, create your own `.secrets` file:**

```bash
cp .secrets.example .secrets
# Edit .secrets with your actual values
```

Format (`KEY=VALUE`, one per line):

```
STAGING_USER=...
STAGING_PASS=...
```

When writing or updating skills that need credentials, reference `~/.ai-shared/.secrets` with variable names — never hardcode values.

## Validation

Run `./validate.sh` after making changes to catch broken symlinks, missing frontmatter, minimum skill structure issues, empty files, and duplicate names.

When you add a new prompt or skill, run:

```bash
./setup.sh
./validate.sh
```

## Architecture

<details>
<summary><strong>Core dependency graph</strong> — how prompts, skills, agents, and references connect</summary>

This graph is a relationship map, not the exhaustive inventory. Keep it focused on stable, reusable flows and update the `Structure` and `Content Layers` sections for file-level additions or scope changes. Add a node here only when a file introduces a new relationship that future maintainers need to understand.

```mermaid
graph LR
  %% ── Styles ──────────────────────────────────────────
  classDef prompt fill:#6366f1,stroke:#4f46e5,color:#fff
  classDef skill fill:#10b981,stroke:#059669,color:#fff
  classDef agent fill:#f59e0b,stroke:#d97706,color:#fff
  classDef ref fill:#94a3b8,stroke:#64748b,color:#fff
  classDef core fill:#ef4444,stroke:#dc2626,color:#fff

  %% ── Core ────────────────────────────────────────────
  INST[instructions.md]:::core

  %% ── Prompts (development lifecycle) ─────────────────
  P_GRILL[/grill-me/]:::prompt
  P_SPEC[/spec/]:::prompt
  P_REFINE[/refine-ticket/]:::prompt
  P_PROJDESIGN[/project-design/]:::prompt
  P_IMPL[/implementation/]:::prompt
  P_INV[/investigation/]:::prompt
  P_TEST[/test/]:::prompt
  P_PR[/pr/]:::prompt
  P_REVIEW[/address-review/]:::prompt
  P_REVIEWPR[/review-pr/]:::prompt
  P_UPDATE[/update-project-page/]:::prompt

  %% ── Skills ──────────────────────────────────────────
  S_STYLE([applying-coding-style]):::skill
  S_REVIEW([reviewing-code]):::skill
  S_GIT([git-workflow]):::skill
  S_DEBUG([debugging]):::skill
  S_TDD([test-driven-development]):::skill
  S_A11Y([a11y-audit]):::skill
  S_UIVAL([validating-ui]):::skill
  S_SEC([security-hardening]):::skill
  S_DOC([documentation]):::skill
  S_JIRA([jira-ticket]):::skill
  S_MQA([manual-qa]):::skill
  S_EVOLVE([skill-evolution]):::skill
  S_FIGMA([figma-mcp]):::skill
  S_PW([playwright-mcp]):::skill
  S_AMP([amplitude-analytics]):::skill
  S_ATLAS([atlassian-mcp]):::skill
  S_GH([github]):::skill
  S_CTF([contentful]):::skill
  S_GDRIVE([google-drive]):::skill

  %% ── References ──────────────────────────────────────
  R_TEST[\testing-patterns\]:::ref
  R_A11Y[\accessibility-checklist\]:::ref
  R_PERF[\performance-checklist\]:::ref
  R_SEC[\security-checklist\]:::ref
  R_SEARCH[\search-first\]:::ref
  R_COG[\cognitive-debt\]:::ref
  R_ON[\on-frontend-urls\]:::ref
  R_REFAC[\refactoring-patterns\]:::ref
  R_WORK[\work-shaping\]:::ref
  R_MQA[\manual-qa-checklist\]:::ref

  %% ── Prompt → Skill / Reference ─────────────────────
  P_GRILL --> R_WORK
  P_SPEC -. optional .-> P_GRILL
  P_SPEC -. See Also .-> P_PROJDESIGN
  P_SPEC -. See Also .-> P_REFINE
  P_SPEC -. See Also .-> S_JIRA
  P_SPEC --> R_WORK
  P_REFINE --> S_JIRA
  P_REFINE --> S_ATLAS
  P_PROJDESIGN --> S_ATLAS
  P_PROJDESIGN --> R_WORK
  P_INV --> R_SEARCH
  P_IMPL --> S_STYLE
  P_IMPL --> S_ATLAS
  P_IMPL --> S_LINK
  P_IMPL --> S_A11Y
  P_IMPL --> S_UIVAL
  P_IMPL --> S_MQA
  P_IMPL --> R_SEARCH
  P_IMPL --> R_WORK
  P_TEST --> S_TDD
  P_TEST --> S_STYLE
  P_TEST --> R_TEST
  P_PR --> S_GIT
  P_PR --> S_EVOLVE
  P_REVIEW --> S_REVIEW
  P_REVIEW --> S_GH
  P_REVIEW --> S_EVOLVE
  P_REVIEWPR --> S_REVIEW
  P_REVIEWPR --> S_UIVAL
  P_REVIEWPR --> S_MQA
  P_REVIEWPR --> S_ATLAS
  P_REVIEWPR --> S_GH
  P_REVIEWPR --> S_PW
  P_REVIEWPR -. optional .-> S_A11Y
  P_UPDATE --> S_ATLAS

  %% ── Skill → Skill ──────────────────────────────────
  S_REVIEW --> S_STYLE
  S_GIT --> S_REVIEW
  S_GIT --> S_STYLE
  S_GIT -. See Also .-> S_DEBUG
  S_DEBUG -. See Also .-> S_REVIEW
  S_DEBUG -. See Also .-> R_TEST
  S_DEBUG -. See Also .-> R_COG
  S_TDD -. See Also .-> S_DEBUG
  S_TDD -. See Also .-> S_STYLE
  S_TDD -. See Also .-> R_TEST
  S_UIVAL -. See Also .-> S_A11Y
  S_UIVAL -. See Also .-> S_PW
  S_UIVAL -. See Also .-> S_AMP
  S_UIVAL -. See Also .-> S_FIGMA
  S_UIVAL -. See Also .-> R_PERF
  S_MQA --> S_UIVAL
  S_MQA --> S_PW
  S_MQA -. See Also .-> S_A11Y
  S_MQA --> R_MQA
  S_LINK --> S_ATLAS
  S_LINK --> S_GDRIVE
  S_LINK --> S_FIGMA
  S_LINK -. browser fallback .-> S_PW
  S_LINK -. environment URLs .-> R_ON
  S_FIGMA -. See Also .-> S_PW
  S_A11Y -. See Also .-> S_REVIEW
  S_A11Y -. See Also .-> S_UIVAL
  S_A11Y -. See Also .-> R_A11Y
  S_REVIEW -. See Also .-> R_A11Y
  S_REVIEW -. See Also .-> R_COG
  S_REVIEW -. See Also .-> R_PERF
  S_STYLE -. See Also .-> R_TEST
  S_STYLE -. See Also .-> R_REFAC
  S_SEC -. See Also .-> S_REVIEW
  S_SEC -. See Also .-> R_SEC
  S_DOC -. See Also .-> S_STYLE
  S_DOC -. See Also .-> S_JIRA
  S_DOC -. See Also .-> S_GIT
  S_EVOLVE -. See Also .-> S_STYLE
  S_EVOLVE -. See Also .-> R_COG
```

**Legend:** <span style="color:#ef4444">■</span> Core · <span style="color:#6366f1">■</span> Prompts · <span style="color:#10b981">■</span> Skills · <span style="color:#f59e0b">■</span> Agents · <span style="color:#94a3b8">■</span> References — solid arrows = loads/uses, dashed arrows = See Also

</details>

<details>
<summary><strong>Frequent flow trees</strong> — `/implementation`, `/review-pr`, `reviewing-code`, `/address-review`</summary>

These trees show the practical dependency chain for the prompts and skills used most often. Solid edges are part of the normal path; dashed edges are conditional branches based on ticket/PR shape, UI impact, or review mode.

### `/implementation`

```mermaid
flowchart TD
  classDef prompt fill:#6366f1,stroke:#4f46e5,color:#fff
  classDef skill fill:#10b981,stroke:#059669,color:#fff
  classDef ref fill:#94a3b8,stroke:#64748b,color:#fff
  classDef action fill:#e5e7eb,stroke:#9ca3af,color:#111827

  Impl["prompt: /implementation"]:::prompt
  Jira["read Jira ticket"]:::action
  Context["open linked context"]:::action
  Code["implement code changes"]:::action
  Gates["quality gates"]:::action
  CrossCheck["cross-check AC + full contract"]:::action
  QA["manual/browser QA"]:::action

  Impl --> Jira --> Atlas["skill: atlassian-mcp"]:::skill
  Impl --> Context --> Figma["skill: figma-mcp"]:::skill
  Context --> GDrive["skill: google-drive"]:::skill
  Context --> Pw["skill: playwright-mcp"]:::skill
  Context --> OnUrls["ref: on-frontend-urls.md"]:::ref
  Impl --> Code --> Style["skill: applying-coding-style"]:::skill
  Code -. UI discovery .-> Search["ref: search-first.md"]:::ref
  Code -. forms/dialogs/menus/focus .-> A11y["skill: a11y-audit"]:::skill
  Code -. large or underspecified .-> Work["ref: work-shaping.md"]:::ref
  Impl --> Gates --> Style
  Impl --> CrossCheck
  CrossCheck -. spec gap .-> PRNote["surface in PR description"]:::action
  Impl -. medium/risky/user-facing .-> QA --> MQA["skill: manual-qa"]:::skill
  MQA --> MQARef["ref: manual-qa-checklist.md"]:::ref
  MQA --> Pw
  QA -. visible UI impact .-> UIVal["skill: validating-ui"]:::skill
  UIVal --> A11y
  UIVal --> Pw
  UIVal --> Amp["skill: amplitude-analytics"]:::skill
  UIVal --> Figma
  UIVal --> Perf["ref: performance-checklist.md"]:::ref
```

### `/review-pr`

```mermaid
flowchart TD
  classDef prompt fill:#6366f1,stroke:#4f46e5,color:#fff
  classDef skill fill:#10b981,stroke:#059669,color:#fff
  classDef ref fill:#94a3b8,stroke:#64748b,color:#fff
  classDef action fill:#e5e7eb,stroke:#9ca3af,color:#111827

  ReviewPr["prompt: /review-pr"]:::prompt
  Context["context gathering"]:::action
  Coverage["AC coverage check"]:::action
  CodeReview["code review"]:::action
  Validation["functional validation"]:::action
  Verdict["review verdict"]:::action

  ReviewPr --> Context --> GH["skill: github"]:::skill
  Context --> Atlas["skill: atlassian-mcp"]:::skill
  Context --> Preview["preview URL + CI state"]:::action
  ReviewPr --> Coverage
  ReviewPr --> CodeReview --> Reviewing["skill: reviewing-code"]:::skill
  Reviewing --> Style["skill: applying-coding-style"]:::skill
  Reviewing --> TestRef["ref: testing-patterns.md"]:::ref
  Reviewing --> SecRef["ref: security-checklist.md"]:::ref
  Reviewing --> A11yRef["ref: accessibility-checklist.md"]:::ref
  Reviewing --> PerfRef["ref: performance-checklist.md"]:::ref
  Reviewing --> CogRef["ref: cognitive-debt.md"]:::ref
  ReviewPr --> Validation --> MQA["skill: manual-qa"]:::skill
  MQA --> MQARef["ref: manual-qa-checklist.md"]:::ref
  Validation -. visible UI change .-> UIVal["skill: validating-ui"]:::skill
  UIVal --> A11y["skill: a11y-audit"]:::skill
  UIVal --> Pw["skill: playwright-mcp"]:::skill
  UIVal --> Amp["skill: amplitude-analytics"]:::skill
  UIVal --> Figma["skill: figma-mcp"]:::skill
  Validation -. tracking or A/B .-> Pw
  ReviewPr --> Verdict
```

### `reviewing-code`

```mermaid
flowchart TD
  classDef skill fill:#10b981,stroke:#059669,color:#fff
  classDef ref fill:#94a3b8,stroke:#64748b,color:#fff
  classDef action fill:#e5e7eb,stroke:#9ca3af,color:#111827

  Reviewing["skill: reviewing-code"]:::skill
  Mode["choose review-only or self-review"]:::action
  L1["layer 1: surface correctness"]:::action
  L2["layer 2: test coverage gaps"]:::action
  L3["layer 3: bounded refactors"]:::action
  L4["layer 4: architecture signals"]:::action
  Output["findings first, ordered by severity"]:::action

  Reviewing --> Mode
  Reviewing --> L1 --> Style["skill: applying-coding-style"]:::skill
  Reviewing --> L2 --> TestRef["ref: testing-patterns.md"]:::ref
  L2 -. self-review gap fix .-> TDD["skill: test-driven-development"]:::skill
  Reviewing --> L3
  Reviewing --> L4
  L4 --> A11yRef["ref: accessibility-checklist.md"]:::ref
  L4 --> PerfRef["ref: performance-checklist.md"]:::ref
  Reviewing -. bug found .-> Debug["skill: debugging"]:::skill
  Reviewing --> SecRef["ref: security-checklist.md"]:::ref
  Reviewing --> CogRef["ref: cognitive-debt.md"]:::ref
  Reviewing --> Output
```

### `/address-review`

```mermaid
flowchart TD
  classDef prompt fill:#6366f1,stroke:#4f46e5,color:#fff
  classDef skill fill:#10b981,stroke:#059669,color:#fff
  classDef action fill:#e5e7eb,stroke:#9ca3af,color:#111827

  Address["prompt: /address-review"]:::prompt
  Fetch["fetch Copilot review comments"]:::action
  Triage["evaluate each comment in code context"]:::action
  FixOrDismiss["fix valid comments or dismiss invalid ones"]:::action
  ExtraReview["additional full PR review pass"]:::action
  Gates["quality gates if code changed"]:::action
  Push["commit + push triage updates"]:::action
  Reviewers["assign human reviewers"]:::action
  Evolution["capture reusable learning"]:::action

  Address --> Fetch --> GH["skill: github"]:::skill
  Address --> Triage
  Triage --> FixOrDismiss
  Address --> ExtraReview --> Reviewing["skill: reviewing-code"]:::skill
  Reviewing --> Style["skill: applying-coding-style"]:::skill
  Address --> Gates
  Address --> Push
  Address --> Reviewers --> GH
  Address --> Evolution --> SkillEvolution["skill: skill-evolution"]:::skill
```

</details>
