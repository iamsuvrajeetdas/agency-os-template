# Agency OS — Lead Generation Funnels for Coaches & Trainers

## What This Is

A complete AI-powered agency operating system. It takes a client from intake call to live Meta Ads + Landing Page + Organic Instagram Content in under 6 days.

**Stack:** Claude Code + Google Sheets + Canva + your checkout platform
**Services:** Meta Ads + Landing Pages + 25 Monthly Posts + Reel Scripts
**Niche:** Indian Coaches & Trainers
**Model:** Draft → Approve → Execute (AI generates, team reviews, nothing is auto-published)

---

## How it works

```mermaid
flowchart LR
  I[Intake form] --> B[Brand brief]
  B --> R[Review]
  R --> C[Ad creatives]
  R --> L[Landing page]
  R --> O[Organic posts]
  C --> M[Meta ads setup]
  L --> M
  M --> X[Launch]
  X --> Z[Optimization]
```

Each step is a set of prompts that Claude runs. The team reviews every output before anything goes live.

---

## Folder Structure

```
/agency-os
│
├── /config
│   └── niche-knowledge.md          ← Market knowledge injected into every prompt
│
├── /prompts
│   ├── /brand-brief
│   │   ├── 01-positioning-personas.md
│   │   ├── 02-tone-messaging-angles.md
│   │   ├── 03-visual-direction.md
│   │   └── 04-compile-qa.md
│   │
│   ├── /creatives
│   │   ├── 01-angle-selection.md
│   │   ├── 02-copy-generation.md
│   │   └── 03-image-direction.md
│   │
│   ├── /landing-page
│   │   ├── 01-lp-strategy.md
│   │   ├── 02-section-copy.md
│   │   └── 03-html-generation.md
│   │
│   ├── /organic
│   │   ├── 01-content-calendar-posts.md
│   │   └── 02-reel-scripts.md
│   │
│   ├── /meta-setup
│   │   └── 01-campaign-setup-guide.md
│   │
│   └── /optimization
│       └── 01-weekly-optimization.md
│
├── /templates
│   ├── intake-form-fields.csv       ← Import into Google Sheets Tab 1
│   ├── master-tracking-sheet.csv    ← Import into Google Sheets Tab 2
│   └── weekly-performance-tracker.csv ← Import into Google Sheets Tab 3
│
├── /clients                         ← created by the tool, one folder per client
│
└── README.md                        ← This file
```

---

## Quick Start (Day 1)

### Step 1: Set Up Google Sheets
1. Create a new Google Sheet called "Agency OS Master"
2. Create 4 tabs: "Client Intake", "Master Tracker", "Performance Tracker", "Team Tasks"
3. Import the CSV templates from `/templates` into the first 3 tabs

### Step 2: Share the Team Playbook
1. Read this README
2. Share it with your team
3. Make sure everyone reads Sections 1-4 before the first client call

### Step 3: First Client Call
1. Open the "Client Intake" tab during the call
2. Fill every required field
3. Mark the status as "Ready for Brief"

### Step 4: Run the Brand Brief Agent
1. Open Claude Code
2. Copy the client's intake data
3. Open `/prompts/brand-brief/01-positioning-personas.md`
4. Replace the template variables with the client's actual data
5. Also inject the contents of `/config/niche-knowledge.md` where indicated
6. Run each prompt in sequence (01 → 02 → 03 → 04)
7. Save the final compiled brief to `/clients/[client-name]/brand-brief.md`

### Step 5: Team Reviews the Brief
1. Read the brief carefully
2. Edit anything that doesn't match the client
3. Mark "Brief Approved" in the Master Tracker

### Step 6: Run Remaining Agents
With the approved brief, run (in any order):
- Ad Creatives prompt chain → save to `/clients/[client-name]/creatives.md`
- Landing Page prompt chain → save to `/clients/[client-name]/landing-page.html`
- Organic Content prompt chain → save to `/clients/[client-name]/organic-plan.md`
- Meta Setup Guide → save to `/clients/[client-name]/meta-guide.md`

### Step 7: Team Executes
- Build Canva creatives from the image direction briefs
- Deploy the landing page (add pixel, your checkout platform link, real images)
- Set up Meta campaign following the setup guide
- Start posting organic content per the calendar

### Step 8: Go Live
- Final review of entire funnel (ad → LP → checkout)
- Launch the campaign
- Begin daily monitoring

### Step 9: Weekly Optimization (Every Monday)
- Team logs performance data in the Performance Tracker sheet (Sunday)
- Run the optimization agent with the week's data (Monday morning)
- Team executes the recommended changes

---

## How to Use the Prompts with Claude Code

Each prompt file has:
1. **System Prompt** — Set this as the system context in Claude
2. **Context Injection** — Where to paste the niche-knowledge.md contents
3. **User Prompt Template** — Fill in the `{variables}` with actual client data
4. **Output Format** — What the AI should produce

### Running a Prompt Chain

For brand brief generation (example):

```
1. Open Claude Code
2. Set the system prompt from 01-positioning-personas.md
3. Fill in all {variables} with client intake data
4. Inject niche-knowledge.md content where marked
5. Run → get output
6. Use that output as input for 02-tone-messaging-angles.md
7. Continue through 03 and 04
8. Save final output from 04 as the client's brand brief
```

The same pattern applies to all modules.

---

## Adding a New Client

1. Add a new row in the Client Intake sheet
2. Add a new row in the Master Tracker sheet
3. Create a new folder: `/clients/[client-name]/`
4. Create a subfolder: `/clients/[client-name]/performance/`
5. Run the full pipeline
6. All outputs get saved to the client's folder

---

## Scaling Notes

- Each client is completely isolated — own data, own folder, own outputs
- The Google Sheet scales to 50+ clients easily
- The prompt chains are reusable — same prompts, different inputs
- The niche-knowledge.md file should be updated monthly with new learnings from real campaigns
- As you collect performance data, add winning patterns to niche-knowledge.md

---

## Internal Automation Tool (New)

To automate the baseline flow while keeping your existing structure, use:

`scripts/agency_os_tool.py`

### What it does

- Reads intake from JSON/CSV and normalizes all fields
- Runs intake quality gates (readiness score + hard blockers)
- Creates a client workspace under `/clients/[client-slug]/`
- Compiles all prompt chains into `/prompts-ready/` with client data injected
- Auto-injects upstream outputs into downstream prompts when available
- Tracks step status in `status/pipeline-state.json`

### Quick start

```bash
cd agency-os
python3 scripts/agency_os_tool.py init --intake templates/sample-intake.json
python3 scripts/agency_os_tool.py status --client sample_coach
```

### Typical workflow

```bash
# 1) Generate workspace + prompts
python3 scripts/agency_os_tool.py init --intake path/to/client-intake.json

# 2) After saving each module output into clients/<slug>/outputs/...
python3 scripts/agency_os_tool.py refresh --client <slug>

# 3) Mark progress
python3 scripts/agency_os_tool.py mark --client <slug> --step brand_brief --state completed
```

See each generated client folder's `status/runbook.md` for exact file-level sequence.

### Run As A Local Platform (Browser UI)

If you want to operate this as a platform (instead of only CLI), start the local dashboard:

```bash
cd agency-os
python3 platform/app.py --host 127.0.0.1 --port 8080
```

Open `http://127.0.0.1:8080` and use:
- **Create Client Workspace** (runs `init`)
- **Refresh Prompts** (runs `refresh`)
- **Update Step** (runs `mark`)
- Built-in file viewer for `status/`, `inputs/`, and compiled `prompts-ready/`

Simple way to use the platform:
1. Create workspace from intake.
2. Open client and run prompt files in order.
3. Refresh prompts and update step status after each module.

Or launch with one command:

```bash
cd agency-os
./scripts/run_platform.sh
```

---

## What to Improve Over Time

1. **Niche Knowledge Base** — Add real campaign data, winning hooks, CPL benchmarks per sub-niche
2. **LP Templates** — Build 3-4 proven HTML templates instead of generating from scratch each time
3. **Prompt Refinement** — Track which prompts produce output the team uses as-is vs. heavily edits. Refine the ones with high edit rates.
4. **Automation** — Eventually connect Google Sheets → Claude API → auto-generate briefs when a row is marked ready. But start manual first.
