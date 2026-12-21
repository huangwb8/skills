<div align="center">
<h1>programmatic-video</h1>
<p><strong>Decide what viewers should see change. Then design, render and review it with code.</strong></p>
<p>Beta · Agent Skills · Python 3.11+ · <a href="README.md">中文</a> · <a href="README_EN.md">English</a></p>
</div>

Work with a coding agent to turn a brief or existing assets into a programmatic video project with editable sources and selective rerendering. No fixed template or generative video model is required. Use it for brand films, software demos, scientific explanations, data stories and mixed media, not standalone transcoding, slides, stills or summaries.

## Quick start

Explicitly install the beta from the repository root. Use a compatible interpreter for python throughout:

```sh
python skills/alpha/install-bensz-skills/scripts/install.py --source skills/beta --skill programmatic-video --codex
```

For Claude Code use --claude instead. Reload skills, then try:

> Use programmatic-video to make an 8-second silent film: the light in the last window flies over the rooftops and becomes sunrise. Show me the hardest transition first. Deliver landscape MP4 and editable sources.

Specify the audience, aspect ratio, duration, real assets and permissions. Let the agent choose an economical approach and art direction unless you have preferences. For precise revisions:

> Use programmatic-video to replace the two middle shots in my explainer with my experimental data. Keep uncertainty ranges, the opening, ending and narration. No uploads. Recompute affected parts only, check the cuts on both sides and list unresolved questions.

## Workflow and delivery

The agent develops a concept, visual rules and shots, tests a difficult passage, observes it, revises locally and checks the encoded output. Expect video, sources, asset rights, environment and rebuild instructions, and review notes. Ask explicitly for a storyboard, preview or audit only. Remote jobs, paid actions, downloads and publishing are not defaults.

For creative review, ask for `intent-clarity`, `visual-hierarchy` or `motion-meaning`. They examine audience understanding, attention order and causal motion using the current brief, rendered film, viewing protocol and time-coded evidence. These are advisory by default. They do not treat model self-assessment or still-frame impressions as a pass, and they do not replace the technical gate.

## Local rendering examples

Installation does not download engines. Check Python, PyYAML, FFmpeg and ffprobe with libx264 and AAC. The science film also needs Pillow ≥10.1 with FreeType and NumPy. The product film needs Playwright and a matching Chromium. Use new output directories. Run from the repository root or substitute absolute installed paths:

```sh
python skills/beta/programmatic-video/scripts/studio.py doctor .
python skills/beta/programmatic-video/assets/interference.py wave-demo
python skills/beta/programmatic-video/assets/product.py beat-demo
python skills/beta/programmatic-video/scripts/studio.py inspect wave-demo/project.json master.mp4 --sheet crossing.png --frames 110 112 120 129
```

Open master.mp4 in each directory. The first shows two pulses cancelling momentarily. The second clicks an original sequencer in a browser and includes an offline pock.html. Turn down the volume before playing. These are independent examples, not styles imposed on your work.

## Review and FAQ

- **How do I verify a film?** The [project protocol](references/project.md) covers plan, inspect, gate, dependencies and receipts. Technical acceptance requires authorized confirmation of the latest managed BSK; previews do not. See [configuration](config.yaml) and [review checklist](references/review.md). A technical pass is not a full viewing, listening session or release approval.
- **Other engines?** Yes. The [routing guide](references/engines.md) distinguishes runnable examples from drivers you write yourself. Checks target local MP4/MOV with one video and at most one audio track. Keep stems separately and mix a review copy.
- **Why a pending review?** A freeze alert might be an intentional hold. Review the interval instead of relaxing thresholds. Missing rights, tools, a render receipt or playback access also restrict acceptance.

## WHICHMODEL

2026-12-15. Based on community evidence from [Willison’s retrospective](https://simonwillison.net/2026/Dec/13/astra-is-a-beast/), [Zero Likes](https://github.com/simonw/zero-likes) and [Agent Demos](https://github.com/RezAIT00/agent-demos), not vendor rankings or matched model trials.

| Task | Prefer | Trial |
|---|---|---|
| Direction and cross-shot implementation | A coding agent with tools and sustained context | Change one shot and check its neighbors and locked sections |
| Composition and motion | A vision model able to inspect adjacent rendered frames | Ask for a reproducible, frame-specific issue |
| Mix and final review | A reviewer with audio and continuous video input, or a person | Without listening access, supply a listening checklist instead |

Start with GPT-6.3 Astra or a capable alternative. A model name does not grant tool access. Test a hard short segment before scaling the budget. Reliable comparative vendor cost and win-rate data are unavailable.
