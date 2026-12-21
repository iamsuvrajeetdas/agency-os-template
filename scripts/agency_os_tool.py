#!/usr/bin/env python3
"""Agency OS internal automation CLI.

This tool keeps the existing Agency OS structure but automates the repetitive
parts:
1) intake normalization + quality gates
2) client folder bootstrap
3) prompt compilation with data/context injection
4) lightweight pipeline status tracking
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PROMPTS_DIR = ROOT / "prompts"
CONFIG_DIR = ROOT / "config"
CLIENTS_DIR = ROOT / "clients"
NICHE_FILE = CONFIG_DIR / "niche-knowledge.md"

PROMPT_ORDER = [
    "brand-brief/01-positioning-personas.md",
    "brand-brief/02-tone-messaging-angles.md",
    "brand-brief/03-visual-direction.md",
    "brand-brief/04-compile-qa.md",
    "creatives/01-angle-selection.md",
    "creatives/02-copy-generation.md",
    "creatives/03-image-direction.md",
    "landing-page/01-lp-strategy.md",
    "landing-page/02-section-copy.md",
    "landing-page/03-html-generation.md",
    "organic/01-content-calendar-posts.md",
    "organic/02-reel-scripts.md",
    "meta-setup/01-campaign-setup-guide.md",
    "optimization/01-weekly-optimization.md",
]

PIPELINE_STEPS = [
    ("intake", "Client intake + quality gate"),
    ("brand_brief", "Brand brief prompt chain"),
    ("brand_brief_review", "Brand brief review + approval"),
    ("creatives", "Ad creatives prompt chain"),
    ("landing_page", "Landing page prompt chain"),
    ("organic", "Organic content prompt chain"),
    ("meta_setup", "Meta setup guide generation"),
    ("execution", "Canva build + LP deploy + QA"),
    ("launch", "Meta campaign launch"),
    ("optimization", "Weekly optimization cycle"),
]

KEY_ALIASES = {
    "client_name": ["Client Name"],
    "brand_name": ["Brand/Business Name", "Brand Name", "Business Name"],
    "niche": ["Niche"],
    "sub_niche": ["Sub-niche", "Sub Niche"],
    "years_in_business": ["Years in Business"],
    "instagram_followers": ["Instagram Followers (approx)"],
    "email_list_size": ["Email List Size (approx)"],
    "city": ["City/Location", "City"],
    "offer_type": ["What Are They Selling?", "Offer Type"],
    "offer_name": ["Offer Name"],
    "price": ["Price (INR)", "Offer Price"],
    "duration": ["Offer Duration", "Duration"],
    "checkout_url": ["Checkout Page URL", "Checkout URL"],
    "transformation_promise": ["Transformation Promise (one line)"],
    "objections": ["Top 3 Objections Buyers Have"],
    "ideal_buyer": ["Ideal Buyer Description"],
    "pain_point": ["Buyer's Biggest Pain Point"],
    "tried_before": ["What Buyer Has Tried Before"],
    "desired_state": ["Buyer's Desired State"],
    "geo_targeting": ["Geographic Targeting"],
    "specific_cities": ["Specific Cities (if applicable)"],
    "perception_goals": ["Brand Perception Goals"],
    "common_phrases": ["Phrases Client Uses Often"],
    "words_to_avoid": ["Words/Phrases to Avoid"],
    "competitors": ["Competitor/Aspirational References (URLs)"],
    "drive_link": ["Google Drive Folder Link"],
    "video_testimonials": ["Has Video Testimonials?"],
    "written_testimonials": ["Has Written Testimonials/Screenshots?"],
    "headshot": ["Has Professional Headshot?"],
    "image_count": ["Number of Usable Images (estimate)"],
    "daily_budget": ["Daily Ad Budget (INR)"],
    "bm_status": ["Meta Business Manager Set Up?"],
    "ad_experience": ["Has Run Meta Ads Before?"],
    "ad_history": ["What Worked/Didn't (if applicable)"],
    "pixel_status": ["Meta Pixel Installed?"],
    "posting_status": ["Currently Posting on Instagram?"],
    "willing_to_film": ["Willing to Film Raw Video for Reels?"],
    "content_style": ["Content Style Preference"],
    "requested_topics": ["Topics to Cover"],
    "topics_to_avoid": ["Topics to Avoid"],
    "call_notes": ["Call Summary Notes"],
    "owner": ["Team Member Who Conducted Call", "Owner"],
    "priority_level": ["Priority Level"],
    "target_go_live_date": ["Target Go-Live Date"],
}

DEFAULTS = {
    "week_number": "1",
    "audience_1_name": "Core Interest Audience",
    "audience_2_name": "Problem Aware Audience",
    "audience_3_name": "Test Audience",
    "age_range": "22-45",
    "gender": "All",
    "interest_list — be specific with meta interest names": "[Fill after angle selection]",
    "exclude existing customers if custom audience exists": "Exclude existing leads/customers if audience is available",
    "creative_numbers from testing matrix": "1-8",
    "recommended_cta": "Learn More",
    "amount": "[calc from daily budget]",
    "reason": "[set after testing matrix review]",
    "angle_name": "[selected angle]",
    "creative_name": "[creative-name]",
    "format": "Image / Carousel / Video",
    "ad_set_1": "Ad Set 1",
    "ad_set_2": "Ad Set 2",
    "ad_set_3": "Ad Set 3",
    "target_leads": "20",
    "target_cpl": "350",
}

REQUIRED_FIELDS = [
    "client_name",
    "brand_name",
    "niche",
    "sub_niche",
    "offer_type",
    "offer_name",
    "price",
    "duration",
    "checkout_url",
    "transformation_promise",
    "objections",
    "ideal_buyer",
    "pain_point",
    "desired_state",
    "geo_targeting",
    "daily_budget",
    "video_testimonials",
    "written_testimonials",
    "headshot",
    "image_count",
    "willing_to_film",
    "content_style",
    "call_notes",
]


def normalize_key(value: str) -> str:
    return re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", value.lower())).strip("_")


def slugify(value: str) -> str:
    slug = normalize_key(value).strip("_")
    return slug or "client"


def safe_int(raw: str) -> int | None:
    if raw is None:
        return None
    cleaned = re.sub(r"[^\d]", "", str(raw))
    if not cleaned:
        return None
    try:
        return int(cleaned)
    except ValueError:
        return None


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_intake_file(path: Path, client_name_filter: str | None) -> dict[str, str]:
    suffix = path.suffix.lower()
    if suffix == ".json":
        payload = read_json(path)
        if isinstance(payload, list):
            if not payload:
                raise ValueError("Intake JSON list is empty.")
            if client_name_filter:
                target = client_name_filter.strip().lower()
                for row in payload:
                    if str(row.get("client_name", row.get("Client Name", ""))).strip().lower() == target:
                        return {str(k): str(v) for k, v in row.items()}
                raise ValueError(f"Client '{client_name_filter}' not found in JSON list.")
            return {str(k): str(v) for k, v in payload[0].items()}
        if isinstance(payload, dict):
            return {str(k): str(v) for k, v in payload.items()}
        raise ValueError("JSON intake must be an object or a list of objects.")

    if suffix == ".csv":
        with path.open(newline="", encoding="utf-8-sig") as handle:
            rows = list(csv.DictReader(handle))
        if not rows:
            raise ValueError("Intake CSV has no rows.")
        if client_name_filter:
            target = client_name_filter.strip().lower()
            for row in rows:
                client_name = str(row.get("Client Name", "")).strip().lower()
                if client_name == target:
                    return {str(k): str(v) for k, v in row.items()}
            raise ValueError(f"Client '{client_name_filter}' not found in CSV.")
        for row in rows:
            if sum(1 for val in row.values() if str(val).strip()) >= 6:
                return {str(k): str(v) for k, v in row.items()}
        return {str(k): str(v) for k, v in rows[0].items()}

    raise ValueError("Unsupported intake file type. Use .json or .csv.")


def canonicalize_intake(raw: dict[str, str]) -> dict[str, str]:
    normalized_source = {normalize_key(k): str(v).strip() for k, v in raw.items()}
    intake: dict[str, str] = {}

    for canonical, aliases in KEY_ALIASES.items():
        candidates = [canonical, *aliases]
        value = ""
        for candidate in candidates:
            candidate_key = normalize_key(candidate)
            if candidate_key in normalized_source and normalized_source[candidate_key]:
                value = normalized_source[candidate_key]
                break
        intake[canonical] = value

    for key in REQUIRED_FIELDS:
        intake.setdefault(key, "")
    return intake


def derive_fields(intake: dict[str, str]) -> dict[str, str]:
    derived = dict(intake)
    image_count_int = safe_int(derived.get("image_count", "")) or 0

    derived["asset_summary"] = derived.get("asset_summary", "").strip() or (
        f"Drive: {derived.get('drive_link', 'N/A')} | "
        f"Usable images: {image_count_int} | "
        f"Headshot: {derived.get('headshot', 'N/A')} | "
        f"Video testimonials: {derived.get('video_testimonials', 'N/A')} | "
        f"Written testimonials: {derived.get('written_testimonials', 'N/A')}"
    )
    derived["email_list_size"] = derived.get("email_list_size") or "Not provided"
    derived["common_phrases"] = derived.get("common_phrases") or "Not provided"
    derived["words_to_avoid"] = derived.get("words_to_avoid") or "Not provided"
    derived["competitors"] = derived.get("competitors") or "Not provided"
    derived["ad_history"] = derived.get("ad_history") or "Not provided"
    derived["requested_topics"] = derived.get("requested_topics") or "Open topic mix"
    derived["topics_to_avoid"] = derived.get("topics_to_avoid") or "None specified"
    derived["locations"] = derived.get("specific_cities") or derived.get("geo_targeting") or "All India"
    derived["landing_page_url"] = "[INSERT_DEPLOYED_LANDING_PAGE_URL]"
    derived["campaign_name"] = f"{derived.get('brand_name', 'Brand')} - Lead Gen - Launch V1"
    derived["week_number"] = derived.get("week_number") or DEFAULTS["week_number"]
    derived["date"] = dt.date.today().isoformat()

    for key, value in DEFAULTS.items():
        derived.setdefault(key, value)
        if not derived[key]:
            derived[key] = value
    return derived


def validate_intake(intake: dict[str, str]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    for field in REQUIRED_FIELDS:
        if not intake.get(field, "").strip():
            errors.append(f"Missing required field: {field}")

    checkout_url = intake.get("checkout_url", "")
    if checkout_url and not re.match(r"^https?://", checkout_url, flags=re.IGNORECASE):
        errors.append("Checkout URL must start with http:// or https://")

    drive_link = intake.get("drive_link", "")
    if drive_link and not re.match(r"^https?://", drive_link, flags=re.IGNORECASE):
        warnings.append("Google Drive link does not look like a valid URL.")

    objections = intake.get("objections", "")
    objection_count = len([x for x in re.split(r"[,\n;]+", objections) if x.strip()])
    if objection_count < 3:
        warnings.append("Top objections has fewer than 3 clear objections.")

    promise = intake.get("transformation_promise", "").lower()
    if promise and not (re.search(r"\d", promise) or re.search(r"\b(day|week|month|year)\b", promise)):
        warnings.append("Transformation promise may be vague (no clear number/timeframe).")

    buyer = intake.get("ideal_buyer", "")
    if buyer and not re.search(r"\d{2}", buyer):
        warnings.append("Ideal buyer text may be missing specific age/age-range.")

    image_count = safe_int(intake.get("image_count", ""))
    if image_count is None:
        warnings.append("Image count is not numeric.")
    elif image_count < 5:
        warnings.append("Usable image count is below 5. Creative quality may suffer.")

    budget = safe_int(intake.get("daily_budget", ""))
    if budget is None or budget <= 0:
        errors.append("Daily budget must be a positive number.")

    score = max(0, 100 - (len(errors) * 20) - (len(warnings) * 7))
    ready = not errors

    return {
        "ready": ready,
        "score": score,
        "errors": errors,
        "warnings": warnings,
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
    }


def ensure_client_structure(client_dir: Path) -> None:
    folders = [
        "inputs",
        "outputs/brand-brief",
        "outputs/creatives",
        "outputs/landing-page",
        "outputs/organic",
        "outputs/meta-setup",
        "outputs/optimization",
        "prompts-ready",
        "status",
    ]
    for folder in folders:
        (client_dir / folder).mkdir(parents=True, exist_ok=True)


def init_pipeline_state(client_dir: Path, intake: dict[str, str], quality: dict[str, Any]) -> None:
    state = {
        "client_name": intake.get("client_name", ""),
        "client_slug": client_dir.name,
        "created_at": dt.datetime.now().isoformat(timespec="seconds"),
        "updated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "steps": [
            {
                "id": step_id,
                "name": step_name,
                "status": "completed" if step_id == "intake" and quality["ready"] else ("blocked" if step_id == "intake" else "pending"),
                "notes": "",
            }
            for step_id, step_name in PIPELINE_STEPS
        ],
    }
    (client_dir / "status" / "pipeline-state.json").write_text(
        json.dumps(state, indent=2, ensure_ascii=True), encoding="utf-8"
    )


def write_quality_report(client_dir: Path, quality: dict[str, Any]) -> None:
    report_path = client_dir / "status" / "quality-gates.md"
    status_label = "PASS" if quality["ready"] else "FAIL"
    lines = [
        "# Intake Quality Gates",
        "",
        f"- Status: **{status_label}**",
        f"- Readiness score: **{quality['score']} / 100**",
        f"- Generated at: `{quality['generated_at']}`",
        "",
        "## Errors",
    ]
    if quality["errors"]:
        lines.extend([f"- {item}" for item in quality["errors"]])
    else:
        lines.append("- None")
    lines.extend(["", "## Warnings"])
    if quality["warnings"]:
        lines.extend([f"- {item}" for item in quality["warnings"]])
    else:
        lines.append("- None")
    lines.extend(
        [
            "",
            "## Gate Logic",
            "- Errors block the pipeline until fixed.",
            "- Warnings allow continuation but should be reviewed before Step 2.",
        ]
    )
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def choose_artifact(client_dir: Path, candidates: list[str], label: str) -> str:
    for relative in candidates:
        candidate = client_dir / relative
        if candidate.exists():
            content = candidate.read_text(encoding="utf-8").strip()
            if content:
                return (
                    f"\n<!-- AUTO-INJECTED: {candidate.relative_to(client_dir)} -->\n"
                    f"{content}\n"
                )
    return (
        f"\n[[TODO:{label}]]\n"
        f"Expected one of: {', '.join(candidates)}\n"
    )


def resolve_placeholder(name: str, intake: dict[str, str], client_dir: Path) -> str:
    clean = name.strip()
    lower = clean.lower()
    canonical = normalize_key(clean)
    normalized_intake = {normalize_key(k): v for k, v in intake.items() if v}

    if clean in {"%"}:
        return "%"

    if clean in intake and intake[clean]:
        return intake[clean]
    if canonical in intake and intake[canonical]:
        return intake[canonical]
    if canonical in normalized_intake and normalized_intake[canonical]:
        return normalized_intake[canonical]

    if lower == "insert contents of niche-knowledge.md here":
        if NICHE_FILE.exists():
            return NICHE_FILE.read_text(encoding="utf-8").strip()
        return "[[MISSING:niche_knowledge_file]]"

    if "paste approved brand brief" in lower or "paste the complete approved brand brief" in lower:
        return choose_artifact(
            client_dir,
            [
                "outputs/brand-brief/brand-brief-approved.md",
                "outputs/brand-brief/04-compile-qa.md",
                "outputs/brand-brief/brand-brief-draft.md",
            ],
            "approved_brand_brief",
        )

    if "paste visual direction section from brand brief" in lower or "paste visual direction from brand brief" in lower:
        return choose_artifact(
            client_dir,
            [
                "outputs/brand-brief/03-visual-direction.md",
                "outputs/brand-brief/brand-brief-approved.md",
            ],
            "visual_direction",
        )

    if "paste ad creative output" in lower or "paste output from prompt 1 — angle selection and testing matrix" in lower:
        return choose_artifact(
            client_dir,
            [
                "outputs/creatives/01-angle-selection.md",
                "outputs/creatives/02-copy-generation.md",
            ],
            "creative_outputs",
        )

    if "paste output from prompt 2 — all 8 creatives with copy" in lower:
        return choose_artifact(
            client_dir,
            ["outputs/creatives/02-copy-generation.md"],
            "creative_copy_output",
        )

    if "paste output from prompt 1 and prompt 2" in lower:
        chunk_1 = choose_artifact(
            client_dir, ["outputs/brand-brief/01-positioning-personas.md"], "brand_brief_prompt_1"
        )
        chunk_2 = choose_artifact(
            client_dir, ["outputs/brand-brief/02-tone-messaging-angles.md"], "brand_brief_prompt_2"
        )
        return f"{chunk_1}\n{chunk_2}"

    if "output from prompt 1" in lower:
        return choose_artifact(
            client_dir, ["outputs/brand-brief/01-positioning-personas.md"], "brand_brief_prompt_1"
        )

    if "output from prompt 2" in lower:
        return choose_artifact(
            client_dir, ["outputs/brand-brief/02-tone-messaging-angles.md"], "brand_brief_prompt_2"
        )

    if "output from prompt 3" in lower:
        return choose_artifact(
            client_dir, ["outputs/brand-brief/03-visual-direction.md"], "brand_brief_prompt_3"
        )

    if "paste lp strategy from prompt 1" in lower:
        return choose_artifact(
            client_dir, ["outputs/landing-page/01-lp-strategy.md"], "lp_strategy_output"
        )

    if "paste lp copy from prompt 2" in lower:
        return choose_artifact(
            client_dir, ["outputs/landing-page/02-section-copy.md"], "lp_copy_output"
        )

    if "paste content calendar from prompt 1" in lower:
        return choose_artifact(
            client_dir, ["outputs/organic/01-content-calendar-posts.md"], "content_calendar_output"
        )

    if "paste previous week" in lower:
        return choose_artifact(
            client_dir, ["outputs/optimization/previous-week-summary.md"], "previous_week_summary"
        )

    if "team observations" in lower or "any observations from the team" in lower:
        return intake.get("call_notes", "No additional team notes yet.")

    if "client asset inventory from intake" in lower:
        return intake.get("asset_summary", "[[MISSING:asset_summary]]")

    if "paste the complete approved brand brief" in lower:
        return choose_artifact(
            client_dir,
            [
                "outputs/brand-brief/brand-brief-approved.md",
                "outputs/brand-brief/04-compile-qa.md",
            ],
            "approved_brand_brief",
        )

    if lower.startswith("paste ") or lower.startswith("output from "):
        return f"[[TODO:{clean}]]"

    if canonical in intake and intake.get(canonical):
        return intake[canonical]

    return f"[[MISSING:{clean}]]"


def render_prompts(client_dir: Path, intake: dict[str, str]) -> dict[str, Any]:
    pattern = re.compile(r"\{([^{}]+)\}")
    unresolved: dict[str, list[str]] = {}

    for relative in PROMPT_ORDER:
        source = PROMPTS_DIR / relative
        if not source.exists():
            continue
        raw = source.read_text(encoding="utf-8")

        local_unresolved: list[str] = []

        def replacer(match: re.Match[str]) -> str:
            name = match.group(1).strip()
            value = resolve_placeholder(name, intake, client_dir)
            if "[[MISSING:" in value or "[[TODO:" in value:
                local_unresolved.append(name)
            return value

        compiled = pattern.sub(replacer, raw)
        output = client_dir / "prompts-ready" / relative
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(compiled, encoding="utf-8")

        if local_unresolved:
            unresolved[relative] = sorted(set(local_unresolved))

    status = {
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "total_prompts": len(PROMPT_ORDER),
        "prompts_with_gaps": len(unresolved),
        "unresolved": unresolved,
    }
    (client_dir / "status" / "prompt-health.json").write_text(
        json.dumps(status, indent=2, ensure_ascii=True), encoding="utf-8"
    )
    return status


def write_runbook(client_dir: Path, intake: dict[str, str], quality: dict[str, Any]) -> None:
    runbook_path = client_dir / "status" / "runbook.md"
    lines = [
        "# Client Runbook (Simple)",
        "",
        f"- Client: **{intake.get('client_name', 'Unknown')}**",
        f"- Brand: **{intake.get('brand_name', 'Unknown')}**",
        f"- Created: `{dt.datetime.now().isoformat(timespec='seconds')}`",
        f"- Intake gate: **{'PASS' if quality['ready'] else 'FAIL'}**",
        "",
        "## 3-Step Flow (Structure Is Intact)",
        "1. Run prompt files from `prompts-ready/` top-to-bottom.",
        "2. Save each LLM output into the matching `outputs/...` file.",
        "3. After each module, run `python3 scripts/agency_os_tool.py refresh --client <slug>`.",
        "",
        "## Prompt Order",
    ]
    for relative in PROMPT_ORDER:
        lines.append(f"- `{relative}`")
    lines.extend(
        [
            "",
            "## Required Output Files",
            "- `outputs/brand-brief/01-positioning-personas.md`",
            "- `outputs/brand-brief/02-tone-messaging-angles.md`",
            "- `outputs/brand-brief/03-visual-direction.md`",
            "- `outputs/brand-brief/04-compile-qa.md`",
            "- `outputs/brand-brief/brand-brief-approved.md` (after review)",
            "- `outputs/creatives/01-angle-selection.md`",
            "- `outputs/creatives/02-copy-generation.md`",
            "- `outputs/creatives/03-image-direction.md`",
            "- `outputs/landing-page/01-lp-strategy.md`",
            "- `outputs/landing-page/02-section-copy.md`",
            "- `outputs/landing-page/03-html-generation.html`",
            "- `outputs/organic/01-content-calendar-posts.md`",
            "- `outputs/organic/02-reel-scripts.md`",
            "- `outputs/meta-setup/01-campaign-setup-guide.md`",
            "- `outputs/optimization/week-01.md`",
        ]
    )
    runbook_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_client_readme(client_dir: Path, intake: dict[str, str]) -> None:
    path = client_dir / "README.md"
    slug = client_dir.name
    content = f"""# {intake.get("client_name", "Client")} Automation Workspace

This folder was generated by `scripts/agency_os_tool.py`.

## Commands

```bash
python3 scripts/agency_os_tool.py status --client {slug}
python3 scripts/agency_os_tool.py refresh --client {slug}
python3 scripts/agency_os_tool.py mark --client {slug} --step brand_brief --state completed --note "Brief prompt chain complete"
```

## Key Files

- `inputs/intake.json`: normalized source data
- `status/quality-gates.md`: intake quality checks
- `status/runbook.md`: ordered execution checklist
- `status/pipeline-state.json`: step-level tracking
- `prompts-ready/`: copy/paste-ready prompts with auto-injected context
- `outputs/`: where your team stores generated outputs
"""
    path.write_text(content, encoding="utf-8")


def save_intake(client_dir: Path, intake: dict[str, str]) -> None:
    out = client_dir / "inputs" / "intake.json"
    out.write_text(json.dumps(intake, indent=2, ensure_ascii=True), encoding="utf-8")


def load_client_intake(client_dir: Path) -> dict[str, str]:
    intake_path = client_dir / "inputs" / "intake.json"
    if not intake_path.exists():
        raise FileNotFoundError(f"Missing intake file: {intake_path}")
    payload = read_json(intake_path)
    if not isinstance(payload, dict):
        raise ValueError("Client intake.json must contain an object.")
    return {str(k): str(v) for k, v in payload.items()}


def print_status(client_dir: Path) -> None:
    quality_path = client_dir / "status" / "quality-gates.md"
    state_path = client_dir / "status" / "pipeline-state.json"
    prompt_health_path = client_dir / "status" / "prompt-health.json"

    print(f"Client folder: {client_dir}")

    if quality_path.exists():
        print(f"- Quality report: {quality_path}")
    if prompt_health_path.exists():
        health = read_json(prompt_health_path)
        print(
            f"- Prompt health: {health.get('prompts_with_gaps', 0)} prompt files still have TODO/MISSING blocks"
        )
    if state_path.exists():
        state = read_json(state_path)
        print("- Pipeline steps:")
        for step in state.get("steps", []):
            print(f"  - {step['id']}: {step['status']}")


def update_step_state(client_dir: Path, step_id: str, state_value: str, note: str | None) -> None:
    state_path = client_dir / "status" / "pipeline-state.json"
    if not state_path.exists():
        raise FileNotFoundError(f"Missing pipeline state file: {state_path}")
    state = read_json(state_path)
    steps = state.get("steps", [])
    updated = False
    for step in steps:
        if step.get("id") == step_id:
            step["status"] = state_value
            if note:
                step["notes"] = note
            updated = True
            break
    if not updated:
        valid = ", ".join(x[0] for x in PIPELINE_STEPS)
        raise ValueError(f"Unknown step '{step_id}'. Valid steps: {valid}")
    state["updated_at"] = dt.datetime.now().isoformat(timespec="seconds")
    state_path.write_text(json.dumps(state, indent=2, ensure_ascii=True), encoding="utf-8")


def init_command(args: argparse.Namespace) -> int:
    intake_path = Path(args.intake).expanduser().resolve()
    if not intake_path.exists():
        print(f"Intake file not found: {intake_path}", file=sys.stderr)
        return 1

    raw = load_intake_file(intake_path, args.client_name)
    canonical = canonicalize_intake(raw)
    intake = derive_fields(canonical)
    quality = validate_intake(intake)

    slug = args.slug or slugify(intake.get("client_name", "client"))
    client_dir = CLIENTS_DIR / slug

    if client_dir.exists() and not args.overwrite:
        print(
            f"Client folder already exists: {client_dir}\n"
            "Use --overwrite to regenerate files in place.",
            file=sys.stderr,
        )
        return 1

    ensure_client_structure(client_dir)
    save_intake(client_dir, intake)
    write_quality_report(client_dir, quality)
    init_pipeline_state(client_dir, intake, quality)
    prompt_health = render_prompts(client_dir, intake)
    write_runbook(client_dir, intake, quality)
    write_client_readme(client_dir, intake)

    print(f"Initialized client workspace: {client_dir}")
    print(f"- Intake score: {quality['score']}/100")
    print(f"- Quality gate: {'PASS' if quality['ready'] else 'FAIL'}")
    print(f"- Prompt files generated: {prompt_health['total_prompts']}")
    print(f"- Prompt files with gaps: {prompt_health['prompts_with_gaps']}")
    print("Next: review status/quality-gates.md, then run prompts from prompts-ready/")
    return 0


def refresh_command(args: argparse.Namespace) -> int:
    client_dir = (CLIENTS_DIR / args.client).resolve()
    if not client_dir.exists():
        print(f"Client folder not found: {client_dir}", file=sys.stderr)
        return 1
    intake = derive_fields(canonicalize_intake(load_client_intake(client_dir)))
    quality = validate_intake(intake)
    save_intake(client_dir, intake)
    write_quality_report(client_dir, quality)
    prompt_health = render_prompts(client_dir, intake)
    write_runbook(client_dir, intake, quality)
    print(f"Refreshed prompts for: {client_dir.name}")
    print(f"- Prompt files with gaps: {prompt_health['prompts_with_gaps']}")
    return 0


def status_command(args: argparse.Namespace) -> int:
    client_dir = (CLIENTS_DIR / args.client).resolve()
    if not client_dir.exists():
        print(f"Client folder not found: {client_dir}", file=sys.stderr)
        return 1
    print_status(client_dir)
    return 0


def mark_command(args: argparse.Namespace) -> int:
    client_dir = (CLIENTS_DIR / args.client).resolve()
    if not client_dir.exists():
        print(f"Client folder not found: {client_dir}", file=sys.stderr)
        return 1
    try:
        update_step_state(client_dir, args.step, args.state, args.note)
    except (FileNotFoundError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"Updated step '{args.step}' -> '{args.state}'")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Agency OS internal automation tool",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    init_p = sub.add_parser("init", help="Create a client automation workspace from intake data")
    init_p.add_argument("--intake", required=True, help="Path to intake .json or .csv file")
    init_p.add_argument("--client-name", help="Client name filter (for multi-row files)")
    init_p.add_argument("--slug", help="Override client folder slug")
    init_p.add_argument("--overwrite", action="store_true", help="Overwrite files if client folder exists")
    init_p.set_defaults(func=init_command)

    refresh_p = sub.add_parser("refresh", help="Rebuild prompt files after outputs are added")
    refresh_p.add_argument("--client", required=True, help="Client folder slug in clients/")
    refresh_p.set_defaults(func=refresh_command)

    status_p = sub.add_parser("status", help="Show current status of a client workspace")
    status_p.add_argument("--client", required=True, help="Client folder slug in clients/")
    status_p.set_defaults(func=status_command)

    mark_p = sub.add_parser("mark", help="Mark pipeline step status")
    mark_p.add_argument("--client", required=True, help="Client folder slug in clients/")
    mark_p.add_argument("--step", required=True, help="Step id (see status output)")
    mark_p.add_argument(
        "--state",
        required=True,
        choices=["pending", "in_progress", "completed", "blocked"],
        help="New step state",
    )
    mark_p.add_argument("--note", help="Optional note for this step")
    mark_p.set_defaults(func=mark_command)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
