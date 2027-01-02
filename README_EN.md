<div align="center">

# Bensz Agent Skills

**Turn Agent Skills from files into systems.**

A reusable Skill collection, development pipeline, and tools for checking and tracing Skill execution, built on the [Agent Skills Open Standard](https://agentskills.io).

[![Agent Skills](https://img.shields.io/badge/Agent_Skills-Open_Standard-7c3aed?style=flat-square)](https://agentskills.io)
[![Hosts](https://img.shields.io/badge/Hosts-Claude_Code_%C2%B7_Codex_%C2%B7_Cursor-2563eb?style=flat-square)](#compatibility-and-boundaries)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-Python_3.8%2B-0ea5e9?style=flat-square)](#compatibility-and-boundaries)
[![License](https://img.shields.io/badge/License-MIT-10b981?style=flat-square)](LICENSE)

[Quick start](#get-started-in-30-seconds) · [Skill map](#skill-map) · [Kernel](#kernel) · [Skill identity and strict installation](#skill-identity-and-strict-installation) · [中文](README.md)

</div>

Pick a task from the [Skill map](#skill-map) or follow the [quick start](#get-started-in-30-seconds) to install all production Skills. Maintainers can use Bensz Skill Kernel (BSK, `bensz-skill-kernel`) to record steps, check results, and trace failures.

![Without BSK / With BSK: Skills, but better.](docs/assets/bsk-without-with.jpg)

## What the project is building

The repository has three parts:

- **Reusable general Skills**: automated testing, multi-agent collaboration, parallel workspaces, prompt optimization, research plotting, Git operations, installation, documentation, and bug feedback.
- **A Skill development and maintenance pipeline**: a shared lifecycle from development → testing → documentation → installation → use → feedback → iteration.
- **Skill execution and checking tools**: `bensz-skill-kernel` is evolving support for task stages, automated checks, workspaces, evidence, event ledgers, audit, and replayable execution records.

The independent Bensz Skill Identity (**BSI**, `bensz-skill-identity`) adds signed releases, file verification, explicit trust, and exact dependency locks, with a strict release entry in the installer. BSI and Bensz Skill Kernel (**BSK**) are both by Bensz Conan, with the commands `bsi` and `bsk`, respectively. The Python packages are released separately; BSI does not depend on BSK or router.

These tools do not try to turn Skills into traditional programs. They make important stages, checks, and evidence in complex agent workflows explicit and easier to trace.

## Why this project exists

As Skill collections and workflows grow, a longer `SKILL.md` cannot by itself answer whether a Skill triggered correctly, skipped a step, regressed after a change, remained traceable during collaboration, recorded the right checks, or clearly located a failure. This project therefore moves from writing individual Skills toward building and maintaining them as a system.

## Design principles

- Open standards first, without binding the project to one platform.
- Separate Skills and shared tools: domain workflows stay in Skills; shared execution, checking, and record-keeping stay in the Kernel.
- Explicit state over implicit guesses, checking over default trust, and replayability over opacity.
- Progressive enhancement: keep ordinary Skills simple and use stronger execution and checking features only when needed.

## Get started in 30 seconds

Install production Skills from `skills/alpha` without cloning (Python 3.8+ and network access required):

```bash
python3 -c "import urllib.request; exec(urllib.request.urlopen('https://raw.githubusercontent.com/huangwb8/skills/main/skills/alpha/install-bensz-skills/scripts/bootstrap_install.py').read())" --source general
```

After cloning, use Python 3.11+ to install production Skills for Codex:

```bash
python3 skills/alpha/install-bensz-skills/scripts/install.py --codex
```

The installer copies Skills to `~/.codex/skills/` and `~/.claude/skills/` by default. Add `--skill git-commit` to install one Skill. `skills/beta/` is processed only with an explicit `--source`.

After installation, start a new Codex or Claude Code session and try:

```text
Use humanization to polish the text below. Return only the revised text and preserve its meaning, facts, and formatting.
[Paste the original text]
```

Expect the revised text in the response. See the [humanization guide](skills/alpha/humanization/README_EN.md) for parameters and protection rules.

## What this repository provides

- **Installable Skills**: `skills/alpha/`; each directory has a user-facing `README.md` and an AI-facing `SKILL.md`.
- **Development pipeline**: initialization, prompt optimization, documentation, critical testing, multi-agent work, Git release, and bug reporting.
- **Task execution kernel**: `packages/bensz-skill-kernel/` provides the `bsk` CLI to manage task stages, run checks, save evidence, record events, and replay execution records.
- **Skill release identity library**: `packages/bensz-skill-identity/` provides Python APIs and the `bsi` CLI to check signatures, actual files, and local trust policy, with recoverable strict installation.
- **Auditable collaboration**: task artifacts live under `.bensz-api/`; contribution records live in `docs/contribution.bac`.

## Skill map

The current `skills/alpha/` source contains 18 production Skills:

| Area | Skills |
| --- | --- |
| Initialization and docs | `init-project` · `write-readme` |
| Testing and collaboration | `auto-test-code` · `auto-test-skill` · `auto-test-project` · `awesome-code` · `parallel-vibe` |
| BenszAPI services | `benszapi-app` |
| Prompts and creation | `better-prompt` · `auto-draw-plot` · `compact-bensz-skills` · `humanization` |
| Installation and release | `install-bensz-skills` · `git-commit` · `git-pr-review` · `git-publish-release` |
| Governance | `bensz-collect-bugs` · `verifier-state-architect` |

Read a Skill's `README.md` for triggers, minimal prompts, inputs/outputs, and FAQ. Maintainers should also read `SKILL.md`, `config.yaml`, and `CHANGELOG.md`.

Start with these entry points for common tasks:

| Your task | Entry point and current behavior |
| --- | --- |
| Polish existing articles, emails, reports, academic or technical text | [humanization](skills/alpha/humanization/README_EN.md): adapts to the register while preserving facts, intent, and formatting; the main agent revises the draft; three sub-agents review semantic safety and defensive framing in parallel via parallel-vibe; each proposition requires all three judgements, at least two passing votes, and resolved substantive objections; after review passes, an eligible Codex provider runs one final polish through the Bensz Responses API, the complete polished draft is delivered by default, and the reviewed draft is delivered when the call fails or the returned draft is incomplete |
| Set up AI collaboration rules for a project | [init-project](skills/alpha/init-project/README.md): generates project instructions and documentation, initializing `docs/` and `docs/plans/`; integrates BAC contribution recording and Codex/Claude Code input-capture hooks by default, with `auto`, `manual`, and `off` capture modes |
| Ask the BenszAPI Agent for a second opinion or submit and download an image | [benszapi-app](skills/alpha/benszapi-app/README_EN.md) can reuse your Codex connection to BenszAPI. Run `check` to verify access to the model catalog. Web research is off by default for Chat and Agent. Inference and image generation may incur charges. |
| Create research illustrations, roadmaps, or mechanism diagrams | [auto-draw-plot](skills/alpha/auto-draw-plot/README.md) plans prompts and generates or iterates on images. When a visual reference would help, it selects examples from five source repositories by category, keyword, and design dimension. Local design notes are available offline. |
| Organize multiple agents | [awesome-code](skills/alpha/awesome-code/README.md) handles planning and review; [parallel-vibe](skills/alpha/parallel-vibe/README.md) executes serial or parallel tasks |

`humanization` accepts the legacy name `nsfc-humanization` and now supports general prose editing. By default, `init-project` does not create a root-level `skills/` directory.

`humanization` allows up to five external review rounds. If the fifth round still fails, it delivers the last draft with an explanation of its unapproved status. The dedicated review targets empty disclaimers and imagined rebuttals while preserving necessary qualifications; writing quality still needs author evaluation.

After review passes, when the active Codex provider uses an HTTPS address on `benszresearch.com` or one of its subdomains, the revised draft gets one more polish through the Bensz Responses API with a fixed template stored in the Skill: papers and grant applications use the academic prompt, while other text uses the general, technical, professional, or creative prompt according to its genre. A complete polished draft, once obtained, is mandatorily delivered as the official text, with only definite formatting errors fixable; the reviewed draft is kept as a reference. When the call fails, returns empty content, or is visibly truncated, the reviewed draft is delivered with a brief reason. Diagnosis-only requests, texts kept as they are, and local-only processing skip this step.

### Beta Skills

- [bensz-rmd-rules](skills/beta/bensz-rmd-rules/README_EN.md) uses `targets` for formal computation and incremental rebuilds, locks the R environment with `renv`, and delivers results in paper-style Rmd/HTML reports. Reports have a structured abstract, show the code that produced the main figures and key tables, and explain preset judgments and evidence limits in the main text. Multi-report deliveries use a three-level reading order, and `--detail` adds a searchable per-unit appendix. Paper figures are reviewed at display size and delivered by default under `reports/papers/` as a vector PDF, a 300 ppi PNG, and a Chinese companion note for each full figure. The Skill also supports developing, validating, and comparing clinical prediction models based on the outcome type, clinical goal, and available data.
- [conjecture-solver](skills/beta/conjecture-solver/README_EN.md) turns research intuitions into testable conjectures and works on proving, refuting, or evaluating them. For mathematics, it uses compilation feedback from Lean 4, Lake, and Mathlib from the first round. For engineering and empirical work, it uses program verification or data checks. Resumed work can reuse verified evidence, failed approaches, and open subgoals.
- [programmatic-video](skills/beta/programmatic-video/README_EN.md) decides what the audience should see change, then designs, renders, and partially re-renders reproducible video projects in code; it follows an engineering protocol for test shots, review, and acceptance, and ships one technical Verifier plus three advisory creative Verifiers. It fits brand shorts, software demos, scientific explainers, and data storytelling without a video generation model.

From the repository root, explicitly select `skills/beta` to install a beta Skill for Codex:

```bash
python3 skills/alpha/install-bensz-skills/scripts/install.py --source skills/beta --skill bensz-rmd-rules --codex
python3 skills/alpha/install-bensz-skills/scripts/install.py --source skills/beta --skill conjecture-solver --codex
python3 skills/alpha/install-bensz-skills/scripts/install.py --source skills/beta --skill programmatic-video --codex
```

## Installation

### Remote bootstrap

`bootstrap_install.py` uses only the Python standard library and supports Python 3.8+. It is the repository's only bootstrap/emergency entry point compatible with Python 3.8, 3.9, and 3.10; this compatibility does not extend to the full local installer or the Kernel. Its default sources are defined in `skills/alpha/install-bensz-skills/config.yaml`:

| Source | Contents |
| --- | --- |
| `general` | This repository's `skills/alpha` |
| `research` | Research Skills from `huangwb8/ChineseResearchLaTeX` |
| `anthropic-docs` | Document Skills from `anthropics/skills` |

Common options:

```bash
# Preview installation differences without writing Skill installation directories
python3 -c "import urllib.request; exec(urllib.request.urlopen('https://raw.githubusercontent.com/huangwb8/skills/main/skills/alpha/install-bensz-skills/scripts/bootstrap_install.py').read())" --check

# Install to Codex or Claude Code only
python3 -c "import urllib.request; exec(urllib.request.urlopen('https://raw.githubusercontent.com/huangwb8/skills/main/skills/alpha/install-bensz-skills/scripts/bootstrap_install.py').read())" --codex
python3 -c "import urllib.request; exec(urllib.request.urlopen('https://raw.githubusercontent.com/huangwb8/skills/main/skills/alpha/install-bensz-skills/scripts/bootstrap_install.py').read())" --claude

# Create or update the shared benszapi Conda runtime and BSK
python3 -c "import urllib.request; exec(urllib.request.urlopen('https://raw.githubusercontent.com/huangwb8/skills/main/skills/alpha/install-bensz-skills/scripts/bootstrap_install.py').read())" --ensure-runtime
```

### Local installation and development

The full local installer and the repository's standard development environment require Python 3.11+. It supports `--source`, `--skill`, `--force`, and `--legacy-source`:

```bash
git clone https://github.com/huangwb8/skills.git
cd skills
python3 skills/alpha/install-bensz-skills/scripts/install.py
python3 skills/alpha/install-bensz-skills/scripts/install.py --skill write-readme
```

Install manifests, MD5 records, and remote caches live under `~/.bensz-skills/installation/`. Beta Skills are never mixed into the default source.

### Updating installed Skills

The local installer ships a silent incremental update entry: `--silent-update` maintains the shared benszapi Conda runtime and refreshes installed Skills once the 72-hour TTL has expired. It cannot be combined with install/check/filter options. For remote installations, use the fast version checker instead: it reads remote versions concurrently and invokes the remote installer only when the remote version is newer or missing locally, with options such as `--check-only`, `--skill`, and `--source-contains`.

```bash
# Silent incremental update (runs once the TTL has expired)
python3 skills/alpha/install-bensz-skills/scripts/install.py --silent-update

# Explicitly create or update the managed runtime; use --runtime-status for a read-only check
python3 skills/alpha/install-bensz-skills/scripts/install.py --ensure-runtime

# Check remote version drift only, without installing
python3 skills/alpha/install-bensz-skills/scripts/update_remote_skills.py --check-only
```

## Kernel

`bensz-skill-kernel` is currently released as `2.1.6`. It requires Python 3.11+ and only needs PyYAML plus the Python standard library to run. For ordinary use, the installer manages it in `~/.bensz-skills/envs/benszapi` and exposes `~/.bensz-skills/bin/bsk`; this avoids project-Python, PATH, and shell-activation ambiguity.

It provides the `bsk` command for managing task stages and layered run identities, authorizing in-stage actions, running checks, saving evidence, and replaying execution records. Ordinary users can start with the commands above; State, Verifier, and Workspace are internal concepts mainly useful to maintainers. See [`docs/state-id-naming.md`](docs/state-id-naming.md), [`docs/verifier-id-naming.md`](docs/verifier-id-naming.md), [`docs/state-identity-protocol.md`](docs/state-identity-protocol.md), and [`packages/bensz-skill-kernel/README.md`](packages/bensz-skill-kernel/README.md) for details.

Version 2.1.4 added business-evidence hash and reference bindings. Version 2.1.5 makes `bsk state transition` consume the source Gate explicitly and exposes read-only Gate/result/transition binding queries. Version 2.1.6 lets the first State identity of an atomic `workspace initialize` enter the declared domain initial State directly. Historical unbound events remain readable but do not gain strict-completion status.

Source development still uses the repository's isolated environment:

```bash
python3 -m venv .bensz-api/.venv
.bensz-api/.venv/bin/python -m pip install -e packages/bensz-skill-kernel
.bensz-api/.venv/bin/bsk --version
.bensz-api/.venv/bin/bsk verifier list
```

Common entry points:

```bash
BSK="$HOME/.bensz-skills/bin/bsk"
"$BSK" capabilities
"$BSK" state list
"$BSK" verifier list --tag citation
"$BSK" workspace init . --description citation-review
"$BSK" workspace status .bensz-api/task-YYYYMMDD-HHMM-citation-review
```

## Skill identity and strict installation

Bensz Skill Identity (BSI, `bensz-skill-identity`) 1.0.2 requires Python 3.11+, PyYAML, and cryptography. It combines a root public-key fingerprint with a stable `skill_key` to identify a Skill, signs its complete file inventory with Ed25519, verifies it against explicit administrator trust and bounded revocation information, and locks exact dependencies.

```bash
python3 -m pip install "bensz-skill-identity==1.0.2"
bsi capabilities
```

The capability query returns `assurance: files_verified`, `strict_install: true`, and `host_binding: false`, without keys or trust files. Publishers preparing signed releases can initialize a local identity:

```bash
bsi init
```

The default `~/.bensz-skills/config/` layout holds configuration and two independent Ed25519 private keys. Repeated calls validate and reuse the identity; conflicts or partial key material are rejected. Secure the keys and configuration and keep them out of Git. Initialization does not establish trust, sign releases, or install Skills. See the [publisher initialization guide](packages/bensz-skill-identity/README.md#初始化发布者) for custom directories and recovery.

Once a signed release and an administrator trust policy are available, preview strict installation:

```bash
python3 skills/alpha/install-bensz-skills/scripts/install.py --release ./release --trust-store ./trust.json --codex --dry-run
```

After reviewing the preview, remove `--dry-run` to install. Signed releases and ordinary source installation have separate entries; the standard bootstrap command does not establish a signature or trust for each Skill. Strict installation retains signed evidence and security revision state outside the content directory. Future updates to managed directories must use the strict entry; historical clients and direct file writes remain outside this guard's enforcement.

Try strict installation in a separate temporary directory first; see `bsi install --target` in the package guide. When a mixed directory contains strictly managed entries, the fast updater currently rejects an unfiltered update as a whole. Use `--skill` to select other unmanaged entries explicitly.

Current assurance covers file verification. Host loading, tool execution binding, and router integration have not been implemented. See the [Identity package guide](packages/bensz-skill-identity/README.md) for API usage, release building, recovery, and exit codes, the [identity protocol](docs/skill-identity-protocol.md) for the contract, and the [capability report](docs/skill-identity-host-capability.md) for actual host evidence.

## Layout and workspaces

```text
skills/alpha/                  # Publishable, default-installed Skills
skills/beta/                   # Candidate Skills; explicit source required
packages/bensz-skill-kernel/   # Independent Python kernel package
packages/bensz-skill-identity/ # Independent signed-release and file-identity package
docs/                          # Current docs, tutorials, and design records
tests/                         # Repository entry-point and cross-package tests
tmp/                           # Test reports and temporary artifacts
.bensz-api/                    # AI task workspaces and tool caches
```

Each logical task that writes files uses one `.bensz-api/task-{yyyymmdd-hhmm}-{description}/`. Final READMEs, source, and plans remain in their normal project locations.

## Development and verification

```bash
# Root tests (cache is written to .bensz-api)
python3 -m pytest

# Check bilingual README headings, fences, links, and command tokens
python3 skills/alpha/write-readme/scripts/check_readme_pair.py README.md README_EN.md

# Report normalized-structure findings for all alpha/beta Skills
python3 tests/check_skill_structure.py --mode report

# Inspect the BAC contribution ledger
bac --root . --bac-file docs/contribution.bac inspect
```

When changing a Skill, keep `SKILL.md`, `config.yaml`, README, and CHANGELOG aligned. Record important repository changes under `[Unreleased]` in `CHANGELOG.md` first.

## Compatibility and boundaries

- Skill files follow the open standard; actual triggering depends on host support for Skill directories.
- Repository development, the full local installer, and the Kernel require Python 3.11+; only the remote bootstrap retains Python 3.8+ compatibility for bootstrap/emergency installation.
- Kernel process timeouts, I/O limits, and fail-closed options are not a container or OS sandbox. Run untrusted code in an isolated environment.
- Remote installation requires GitHub access. On network failure, use the local installer or an existing cache and check the exit status.

## Contributing and license

Read [`AGENTS.md`](AGENTS.md) and [`CLAUDE.md`](CLAUDE.md) first. Ordinary pull requests are not currently accepted without prior discussion; contact [huangwb8](https://github.com/huangwb8) before contributing.

This project is licensed under MIT; see [`LICENSE`](LICENSE).

## More resources

These links cover releases, result checking, task stages, and Skill installation. Choose the one that matches your goal.

- [`CHANGELOG.md`](CHANGELOG.md): This is the project's release log, covering new features, fixes, and important changes; start here to see what changed recently.
- [Gitee mirror](https://gitee.com/huangwb8/skills): If GitHub is inconvenient to access, you can also get this project from the Gitee mirror.
- [`docs/bsk-tutorial.md`](docs/bsk-tutorial.md): This is the main `bsk` tutorial, introducing State, Verifier, Gate, and Contract Pack with plain-language examples, Mermaid diagrams, and their end-to-end collaboration.
- [`skills/alpha/install-bensz-skills/README.md`](skills/alpha/install-bensz-skills/README.md): This is the Skill installer's user guide, covering installation methods, options, and common usage; follow it when you are ready to install a Skill.
- [`docs/templates/skill-body.md`](docs/templates/skill-body.md): The four-section body skeleton for creating or modifying a Skill.
- [`docs/templates/verifier-body.md`](docs/templates/verifier-body.md): The five-section lightweight skeleton for writing or modifying a `VERIFIER.md` contract, covering the verification target, inputs and evidence, execution, output and verdicts, and failure boundaries.
- [`docs/templates/skill-common-constraints.md`](docs/templates/skill-common-constraints.md): The shared long-form constraints for workspaces, BAC, privacy, and defect reporting.
