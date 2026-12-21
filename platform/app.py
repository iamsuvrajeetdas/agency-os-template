#!/usr/bin/env python3
"""Agency OS local platform.

Run:
    python3 platform/app.py

Then open:
    http://127.0.0.1:8080
"""

from __future__ import annotations

import argparse
import html
import json
import subprocess
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlencode, urlparse

ROOT = Path(__file__).resolve().parents[1]
CLIENTS_DIR = ROOT / "clients"
TOOL = ROOT / "scripts" / "agency_os_tool.py"

STEP_LABELS = {
    "intake": "Intake checked",
    "brand_brief": "Generate brand brief",
    "brand_brief_review": "Review and approve brief",
    "creatives": "Generate ad creatives",
    "landing_page": "Generate landing page",
    "organic": "Generate organic content",
    "meta_setup": "Generate Meta setup guide",
    "execution": "Build creatives and deploy LP",
    "launch": "Launch campaign",
    "optimization": "Weekly optimization",
}

STATUS_LABELS = {
    "pending": "Not started",
    "in_progress": "In progress",
    "completed": "Done",
    "blocked": "Blocked",
}

FILE_EXT_ALLOWLIST = {
    ".md",
    ".txt",
    ".json",
    ".csv",
    ".html",
    ".py",
    ".yaml",
    ".yml",
}


def run_tool(args: list[str]) -> tuple[bool, str]:
    cmd = [sys.executable, str(TOOL), *args]
    result = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    output = (result.stdout or "").strip()
    error = (result.stderr or "").strip()
    if error:
        output = f"{output}\n{error}".strip()
    return result.returncode == 0, output


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def parse_quality_status(path: Path) -> str:
    if not path.exists():
        return "UNKNOWN"
    text = path.read_text(encoding="utf-8", errors="replace")
    if "**PASS**" in text:
        return "PASS"
    if "**FAIL**" in text:
        return "FAIL"
    return "UNKNOWN"


def list_clients() -> list[dict]:
    clients: list[dict] = []
    CLIENTS_DIR.mkdir(parents=True, exist_ok=True)
    for client_dir in sorted(CLIENTS_DIR.iterdir()):
        if not client_dir.is_dir():
            continue
        state_path = client_dir / "status" / "pipeline-state.json"
        if not state_path.exists():
            continue
        state = read_json(state_path)
        prompt = read_json(client_dir / "status" / "prompt-health.json")
        intake = read_json(client_dir / "inputs" / "intake.json")

        steps = state.get("steps", [])
        completed = sum(1 for step in steps if step.get("status") == "completed")
        in_progress = sum(1 for step in steps if step.get("status") == "in_progress")
        total = len(steps)

        clients.append(
            {
                "slug": client_dir.name,
                "client_name": intake.get("client_name") or state.get("client_name") or client_dir.name,
                "quality": parse_quality_status(client_dir / "status" / "quality-gates.md"),
                "gaps": prompt.get("prompts_with_gaps", 0),
                "completed": completed,
                "in_progress": in_progress,
                "total": total,
            }
        )
    return clients


def escape(text: str) -> str:
    return html.escape(text, quote=True)


def display_step(step_id: str) -> str:
    return STEP_LABELS.get(step_id, step_id.replace("_", " ").title())


def display_status(status: str) -> str:
    return STATUS_LABELS.get(status, status)


def render_layout(title: str, body: str, flash: str = "", kind: str = "info") -> str:
    flash_html = ""
    if flash:
        klass = "flash-error" if kind == "error" else "flash-ok"
        flash_html = f'<div class="flash {klass}">{escape(flash)}</div>'

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{escape(title)} | Agency OS Platform</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #fbf6ee;
      --bg-alt: #f3eadc;
      --panel: #fffaf2;
      --ink: #1f2a2e;
      --muted: #5f6a6f;
      --ok: #2b8a3e;
      --warn: #b08900;
      --bad: #b02a37;
      --accent: #db5b34;
      --accent-dark: #8f2f18;
      --line: #d7c7ad;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Space Grotesk", sans-serif;
      color: var(--ink);
      background:
        radial-gradient(circle at 10% 10%, #ffe6cc 0, transparent 28%),
        radial-gradient(circle at 90% 5%, #ffd7bf 0, transparent 20%),
        linear-gradient(165deg, var(--bg), var(--bg-alt));
      min-height: 100vh;
    }}
    .wrap {{
      max-width: 1200px;
      margin: 0 auto;
      padding: 24px 18px 44px;
    }}
    .hero {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 14px;
      align-items: center;
      margin-bottom: 20px;
    }}
    .hero h1 {{
      margin: 0;
      font-size: clamp(1.6rem, 3vw, 2.4rem);
      line-height: 1.05;
      letter-spacing: -0.03em;
    }}
    .hero p {{
      margin: 6px 0 0;
      color: var(--muted);
      font-size: 0.98rem;
    }}
    .mono {{
      font-family: "IBM Plex Mono", monospace;
      font-size: 0.86rem;
      color: var(--muted);
    }}
    .btn, button {{
      border: 1px solid var(--accent-dark);
      background: var(--accent);
      color: #fff;
      border-radius: 12px;
      padding: 10px 14px;
      text-decoration: none;
      font-weight: 600;
      cursor: pointer;
      min-height: 46px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      transition: transform .14s ease, box-shadow .14s ease;
      box-shadow: 0 8px 16px rgba(143, 47, 24, 0.15);
    }}
    .btn:hover, button:hover {{
      transform: translateY(-1px);
    }}
    .btn.secondary, button.secondary {{
      background: transparent;
      color: var(--ink);
      border-color: var(--line);
      box-shadow: none;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 16px;
      margin-top: 14px;
    }}
    .card {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 16px;
      padding: 16px;
      box-shadow: 0 12px 24px rgba(31, 42, 46, 0.06);
    }}
    .card h3 {{
      margin: 0 0 6px;
      font-size: 1.05rem;
    }}
    .muted {{
      color: var(--muted);
      margin: 0;
      font-size: 0.92rem;
    }}
    .chip {{
      display: inline-block;
      border-radius: 999px;
      padding: 4px 10px;
      font-size: 0.78rem;
      font-weight: 600;
      border: 1px solid var(--line);
      margin-right: 8px;
      margin-top: 8px;
    }}
    .chip.ok {{ color: var(--ok); border-color: #8bc79a; background: #edf9f0; }}
    .chip.warn {{ color: var(--warn); border-color: #e5cf7b; background: #fff8dc; }}
    .chip.bad {{ color: var(--bad); border-color: #e59aa1; background: #fff0f2; }}
    .flash {{
      border-radius: 12px;
      padding: 12px 14px;
      margin-bottom: 16px;
      font-size: 0.93rem;
      border: 1px solid;
    }}
    .flash-ok {{ background: #effaf2; border-color: #98d7a7; color: #1f6f33; }}
    .flash-error {{ background: #fff1f3; border-color: #e5a0a8; color: #8e1f2b; }}
    form {{
      display: grid;
      gap: 10px;
    }}
    input, select, textarea {{
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 10px;
      min-height: 44px;
      padding: 10px 12px;
      background: #fff;
      color: var(--ink);
      font-family: inherit;
      font-size: 0.94rem;
    }}
    textarea {{ min-height: 72px; resize: vertical; }}
    .row {{
      display: grid;
      gap: 10px;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
    }}
    .actions {{
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      margin-top: 8px;
    }}
    .help-list {{
      margin: 6px 0 0;
      padding-left: 20px;
      color: var(--muted);
      font-size: 0.92rem;
    }}
    .help-list li {{
      margin-bottom: 5px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin-top: 10px;
      font-size: 0.92rem;
    }}
    th, td {{
      text-align: left;
      padding: 8px 6px;
      border-bottom: 1px solid var(--line);
      vertical-align: top;
    }}
    a {{
      color: var(--accent-dark);
      text-decoration-thickness: 1.5px;
    }}
    pre {{
      background: #1f2428;
      color: #f8f8f2;
      border-radius: 12px;
      padding: 16px;
      overflow-x: auto;
      font-family: "IBM Plex Mono", monospace;
      font-size: 0.84rem;
      line-height: 1.45;
      max-height: 75vh;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="hero">
      <div>
        <h1>Agency OS Platform</h1>
        <p>Simple dashboard, same Agency OS structure.</p>
      </div>
      <div class="actions">
        <a class="btn secondary" href="/">Dashboard</a>
      </div>
    </div>
    {flash_html}
    {body}
  </div>
</body>
</html>
"""


class PlatformHandler(BaseHTTPRequestHandler):
    server_version = "AgencyOSPlatform/1.0"

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/":
            self.render_dashboard(query)
            return

        if path.startswith("/client/"):
            slug = path.replace("/client/", "", 1).strip("/")
            self.render_client(slug, query)
            return

        if path == "/view":
            self.render_file(query)
            return

        if path == "/health":
            self.send_plain("ok\n")
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Not Found")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        form = self.read_form()

        if path == "/create":
            self.handle_create(form)
            return

        if path.startswith("/client/") and path.endswith("/refresh"):
            slug = path.split("/")[2]
            self.handle_refresh(slug)
            return

        if path.startswith("/client/") and path.endswith("/mark"):
            slug = path.split("/")[2]
            self.handle_mark(slug, form)
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Not Found")

    def read_form(self) -> dict[str, str]:
        length = int(self.headers.get("Content-Length", "0") or 0)
        payload = self.rfile.read(length).decode("utf-8", errors="replace")
        parsed = parse_qs(payload, keep_blank_values=True)
        return {key: values[0] if values else "" for key, values in parsed.items()}

    def redirect(self, target: str, message: str = "", error: bool = False) -> None:
        query = {}
        if message:
            query["msg"] = message
            query["kind"] = "error" if error else "ok"
        suffix = f"?{urlencode(query)}" if query else ""
        self.send_response(HTTPStatus.SEE_OTHER)
        self.send_header("Location", f"{target}{suffix}")
        self.end_headers()

    def send_html(self, content: str, status: int = 200) -> None:
        body = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_plain(self, content: str, status: int = 200) -> None:
        body = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def render_dashboard(self, query: dict[str, list[str]]) -> None:
        flash = query.get("msg", [""])[0]
        kind = query.get("kind", ["ok"])[0]
        cards = []
        for client in list_clients():
            quality_chip = "ok" if client["quality"] == "PASS" else ("bad" if client["quality"] == "FAIL" else "warn")
            cards.append(
                f"""
<article class="card">
  <h3>{escape(client['client_name'])}</h3>
  <p class="muted mono">slug: {escape(client['slug'])}</p>
  <span class="chip {quality_chip}">Intake check: {escape(client['quality'])}</span>
  <span class="chip warn">Waiting items: {client['gaps']}</span>
  <span class="chip ok">Steps done: {client['completed']}/{client['total']}</span>
  <span class="chip warn">In progress: {client['in_progress']}</span>
  <div class="actions">
    <a class="btn" href="/client/{quote(client['slug'])}">Open Client</a>
  </div>
</article>
"""
            )
        grid_html = "".join(cards) if cards else '<div class="card"><p class="muted">No clients yet. Create one below.</p></div>'

        body = f"""
<section class="card">
  <h3>How this works (same structure)</h3>
  <ol class="help-list">
    <li>Create a client workspace from intake.</li>
    <li>Open the client and run prompt files in order.</li>
    <li>After each module output, refresh prompts and mark status.</li>
  </ol>
</section>

<section class="card">
  <h3>Step 1: Create workspace</h3>
  <p class="muted">Use relative paths from <span class="mono">{escape(str(ROOT))}</span>.</p>
  <form action="/create" method="post">
    <div class="row">
      <label>Intake path
        <input name="intake" value="templates/sample-intake.json" required>
      </label>
      <label>Client name filter (optional)
        <input name="client_name" placeholder="Use when intake has multiple rows">
      </label>
      <label>Client slug (optional)
        <input name="slug" placeholder="auto-generated from client name">
      </label>
    </div>
    <label>Overwrite existing folder
      <select name="overwrite">
        <option value="false">No</option>
        <option value="true">Yes</option>
      </select>
    </label>
    <div class="actions">
      <button type="submit">Create Client Workspace</button>
    </div>
  </form>
</section>

<section class="grid">
  {grid_html}
</section>
"""
        self.send_html(render_layout("Dashboard", body, flash=flash, kind=kind))

    def render_client(self, slug: str, query: dict[str, list[str]]) -> None:
        client_dir = (CLIENTS_DIR / slug).resolve()
        if not client_dir.exists() or not client_dir.is_dir():
            self.send_html(render_layout("Client Not Found", f'<div class="card"><p>Client "{escape(slug)}" not found.</p></div>'), status=404)
            return
        if not (client_dir / "status" / "pipeline-state.json").exists():
            self.send_html(
                render_layout(
                    "Client Not Ready",
                    (
                        f'<div class="card"><p>Client "{escape(slug)}" exists but is not an automation workspace yet.</p>'
                        "<p class='muted'>Create it from dashboard using Step 1.</p></div>"
                    ),
                ),
                status=400,
            )
            return

        flash = query.get("msg", [""])[0]
        kind = query.get("kind", ["ok"])[0]

        state = read_json(client_dir / "status" / "pipeline-state.json")
        intake = read_json(client_dir / "inputs" / "intake.json")
        prompt_health = read_json(client_dir / "status" / "prompt-health.json")
        steps = state.get("steps", [])

        quality = parse_quality_status(client_dir / "status" / "quality-gates.md")
        quality_chip = "ok" if quality == "PASS" else ("bad" if quality == "FAIL" else "warn")

        step_rows = []
        step_options = []
        next_action = "All steps done."
        for step in steps:
            sid = str(step.get("id", ""))
            st = str(step.get("status", "pending"))
            note = str(step.get("notes", ""))
            if next_action == "All steps done." and st in {"pending", "in_progress", "blocked"}:
                next_action = f"{display_step(sid)} ({display_status(st)})"
            step_rows.append(
                f"<tr><td>{escape(display_step(sid))}</td><td class='mono'>{escape(sid)}</td><td>{escape(display_status(st))}</td><td>{escape(note)}</td></tr>"
            )
            step_options.append(f"<option value='{escape(sid)}'>{escape(display_step(sid))} ({escape(sid)})</option>")

        prompt_links = []
        prompt_root = client_dir / "prompts-ready"
        if prompt_root.exists():
            for path in sorted(prompt_root.rglob("*")):
                if path.is_file():
                    rel = path.relative_to(ROOT)
                    prompt_links.append(
                        f"<tr><td class='mono'>{escape(str(rel))}</td><td><a href='/view?path={quote(str(rel))}'>Open</a></td></tr>"
                    )

        key_files = [
            "status/quality-gates.md",
            "status/runbook.md",
            "status/prompt-health.json",
            "status/pipeline-state.json",
            "inputs/intake.json",
        ]
        key_file_links = []
        for relative in key_files:
            target = client_dir / relative
            if target.exists():
                rel = target.relative_to(ROOT)
                key_file_links.append(f"<li><a href='/view?path={quote(str(rel))}'>{escape(relative)}</a></li>")

        unresolved = prompt_health.get("unresolved", {})
        unresolved_rows = []
        for prompt_file, placeholders in unresolved.items():
            unresolved_rows.append(
                f"<tr><td class='mono'>{escape(prompt_file)}</td><td>{escape(', '.join(placeholders))}</td></tr>"
            )
        unresolved_table = (
            "<table><thead><tr><th>Prompt File</th><th>Missing Context</th></tr></thead>"
            f"<tbody>{''.join(unresolved_rows)}</tbody></table>"
            if unresolved_rows
            else "<p class='muted'>No waiting context. Prompts are fully linked.</p>"
        )

        body = f"""
<section class="card">
  <h3>{escape(intake.get('client_name', slug))}</h3>
  <p class="muted mono">slug: {escape(slug)}</p>
  <span class="chip {quality_chip}">Intake check: {escape(quality)}</span>
  <span class="chip warn">Waiting items: {prompt_health.get('prompts_with_gaps', 0)}</span>
  <p class="muted">Next action: <strong>{escape(next_action)}</strong></p>
  <div class="actions">
    <form action="/client/{quote(slug)}/refresh" method="post">
      <button type="submit">Refresh Prompts (Step 2)</button>
    </form>
  </div>
</section>

<section class="grid">
  <article class="card">
    <h3>Full structure (unchanged)</h3>
    <table>
      <thead><tr><th>Simple Name</th><th>Step ID</th><th>Status</th><th>Note</th></tr></thead>
      <tbody>{''.join(step_rows)}</tbody>
    </table>
  </article>

  <article class="card">
    <h3>Step 3: Update progress</h3>
    <form action="/client/{quote(slug)}/mark" method="post">
      <label>Step
        <select name="step">{''.join(step_options)}</select>
      </label>
      <label>Status
        <select name="state">
          <option value="pending">pending</option>
          <option value="in_progress">in_progress</option>
          <option value="completed">completed</option>
          <option value="blocked">blocked</option>
        </select>
      </label>
      <label>Note
        <textarea name="note" placeholder="Optional status note"></textarea>
      </label>
      <button type="submit">Save Step Status</button>
    </form>
  </article>
</section>

<section class="grid">
  <article class="card">
    <h3>Important files</h3>
    <ul>{''.join(key_file_links)}</ul>
  </article>
  <article class="card">
    <h3>Waiting for previous outputs</h3>
    <p class="muted">This is normal early in the flow. Items reduce as you save module outputs.</p>
    {unresolved_table}
  </article>
</section>

<section class="card">
  <h3>Step 2: Run these prompt files in order</h3>
  <table>
    <thead><tr><th>Path</th><th>Open</th></tr></thead>
    <tbody>{''.join(prompt_links)}</tbody>
  </table>
</section>
"""
        self.send_html(render_layout(f"Client: {slug}", body, flash=flash, kind=kind))

    def render_file(self, query: dict[str, list[str]]) -> None:
        relative = query.get("path", [""])[0].strip()
        if not relative:
            self.send_html(render_layout("File Viewer", '<div class="card"><p>Missing `path` query parameter.</p></div>'), status=400)
            return

        requested = Path(relative)
        target = (ROOT / requested).resolve() if not requested.is_absolute() else requested.resolve()

        if ROOT not in target.parents and target != ROOT:
            self.send_html(render_layout("File Viewer", '<div class="card"><p>Path is outside workspace root.</p></div>'), status=403)
            return
        if not target.exists() or not target.is_file():
            self.send_html(render_layout("File Viewer", f'<div class="card"><p>File not found: {escape(str(target))}</p></div>'), status=404)
            return
        if target.suffix.lower() not in FILE_EXT_ALLOWLIST:
            self.send_html(render_layout("File Viewer", f'<div class="card"><p>Unsupported file type: {escape(target.suffix)}</p></div>'), status=415)
            return

        content = target.read_text(encoding="utf-8", errors="replace")
        rel = target.relative_to(ROOT)
        body = f"""
<section class="card">
  <h3>{escape(str(rel))}</h3>
  <p class="muted mono">{escape(str(target))}</p>
  <pre>{escape(content)}</pre>
</section>
"""
        self.send_html(render_layout(f"View: {rel}", body))

    def handle_create(self, form: dict[str, str]) -> None:
        intake = form.get("intake", "").strip()
        if not intake:
            self.redirect("/", "Intake path is required.", error=True)
            return
        args = ["init", "--intake", intake]
        client_name = form.get("client_name", "").strip()
        slug = form.get("slug", "").strip()
        overwrite = form.get("overwrite", "false").lower() == "true"
        if client_name:
            args += ["--client-name", client_name]
        if slug:
            args += ["--slug", slug]
        if overwrite:
            args.append("--overwrite")

        ok, output = run_tool(args)
        self.redirect("/", output if output else "Created", error=not ok)

    def handle_refresh(self, slug: str) -> None:
        ok, output = run_tool(["refresh", "--client", slug])
        self.redirect(f"/client/{quote(slug)}", output if output else "Refreshed", error=not ok)

    def handle_mark(self, slug: str, form: dict[str, str]) -> None:
        step = form.get("step", "").strip()
        state = form.get("state", "").strip()
        note = form.get("note", "").strip()
        if not step or not state:
            self.redirect(f"/client/{quote(slug)}", "Step and state are required.", error=True)
            return
        args = ["mark", "--client", slug, "--step", step, "--state", state]
        if note:
            args += ["--note", note]
        ok, output = run_tool(args)
        self.redirect(f"/client/{quote(slug)}", output if output else "Step updated", error=not ok)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Agency OS local platform")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind")
    parser.add_argument("--port", type=int, default=8080, help="Port to bind")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    server = ThreadingHTTPServer((args.host, args.port), PlatformHandler)
    print(f"Agency OS Platform running at http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
