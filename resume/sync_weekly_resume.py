"""Weekly automated resume & portfolio sync for Amol Singhal.

Pipeline (--auto):
1. Reads C:\\Users\\acer\\Desktop\\IKAAI\\IKAAI_Work_List_Digest.md.
2. If changed since last sync (or --force), uses `gemini -p` to update the
   IKAAI experience highlights in Amol_Singhal_CV.yaml (validating with
   RenderCV before keeping changes) and writes weekly_update_proposal.md.
3. Compiles AMOL_SINGHAL_Data_Analyst.pdf via `rendercv render`.
4. Uploads or updates AMOL_SINGHAL_Data_Analyst.pdf in Google Drive
   (account: amol.singhal25@gmail.com) via `gdrive`.
5. Commits and pushes updated resume + portfolio changes to GitHub Pages.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

DIGEST_PATH = Path(r"C:\Users\acer\Desktop\IKAAI\IKAAI_Work_List_Digest.md")
RESUME_DIR = Path(__file__).resolve().parent
REPO_DIR = RESUME_DIR.parent
YAML_PATH = RESUME_DIR / "Amol_Singhal_CV.yaml"
PDF_PATH = REPO_DIR / "AMOL_SINGHAL_Data_Analyst.pdf"
STATE_PATH = RESUME_DIR / ".sync_state.json"
PROPOSAL_PATH = RESUME_DIR / "weekly_update_proposal.md"
DRIVE_ACCOUNT = "amol.singhal25@gmail.com"
DRIVE_FILE_NAME = "AMOL_SINGHAL_Data_Analyst.pdf"


def load_state() -> dict:
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {}


def save_state(state: dict) -> None:
    STATE_PATH.write_text(json.dumps(state, indent=2), encoding="utf-8")


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render_pdf(yaml_path: Path = YAML_PATH) -> int:
    """Compile YAML into ../AMOL_SINGHAL_Data_Analyst.pdf via RenderCV."""
    cmd = ["rendercv", "render", str(yaml_path)]
    print(f"Running: {' '.join(cmd)}")
    proc = subprocess.run(cmd, cwd=RESUME_DIR)
    return proc.returncode


def build_yaml_update_prompt(digest_text: str, yaml_text: str, last_sync: str | None) -> str:
    return f"""You are updating Amol Singhal's RenderCV v2.8 YAML file (`Amol_Singhal_CV.yaml`) from his latest IKAAI work digest.
Last sync: {last_sync or 'Initial baseline'}

Rules:
- ONLY update the `highlights` under `Ikaai India Research Pvt. Ltd.` (and `skills` if a major new tool was used) to reflect any new verified achievements from the digest.
- Frame everything strictly for a Data Analyst position (ETL, data cleaning/validation, KPI dashboards, MIS reporting, SQL/Python automation, statistical analysis).
- Do NOT mention specific client/internal project names, place/district names, WhatsApp feedback, or specific form/cell counts; describe the analytical work and scale (e.g., 50+ portals) generically.
- Keep the exact RenderCV v2.8 structure, `design` block, `settings` block, NCRTC experience, projects, education, and certifications intact.
- Keep the entire resume strictly 1 page (4 concise, impact-driven bullets for Ikaai).
- Output ONLY the complete valid YAML inside a single ```yaml ... ``` block.

--- CURRENT YAML ---
{yaml_text}

--- LATEST IKAAI WORK DIGEST ---
{digest_text[:18000]}
"""


def update_yaml_with_gemini(digest_text: str, last_sync: str | None) -> bool:
    gemini_bin = shutil.which("gemini")
    if not gemini_bin:
        print("gemini CLI not found in PATH; skipping AI YAML update.", file=sys.stderr)
        return False

    original_yaml = YAML_PATH.read_text(encoding="utf-8")
    prompt = build_yaml_update_prompt(digest_text, original_yaml, last_sync)
    print("Generating updated YAML via gemini -p ...")
    proc = subprocess.run(
        [gemini_bin, "-p", prompt],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        print(f"gemini -p failed (exit {proc.returncode}).", file=sys.stderr)
        return False

    PROPOSAL_PATH.write_text(proc.stdout.strip() + "\n", encoding="utf-8")
    match = re.search(r"```ya?ml\s*\n(.*?)\n```", proc.stdout, re.DOTALL | re.IGNORECASE)
    if not match:
        print("No ```yaml``` block found in gemini output; keeping current YAML.", file=sys.stderr)
        return False

    candidate_yaml = match.group(1).strip() + "\n"
    test_path = RESUME_DIR / "_candidate_cv.yaml"
    test_path.write_text(candidate_yaml, encoding="utf-8")
    try:
        rc = render_pdf(test_path)
        if rc == 0:
            YAML_PATH.write_text(candidate_yaml, encoding="utf-8")
            print("Validated and updated Amol_Singhal_CV.yaml.")
            return True
        print("Candidate YAML failed RenderCV validation; keeping previous YAML.", file=sys.stderr)
        return False
    finally:
        test_path.unlink(missing_ok=True)


def find_drive_desktop_dir(state: dict) -> Path | None:
    """Locate a mounted Google Drive for Desktop 'My Drive' folder."""
    configured = os.environ.get("DRIVE_SYNC_DIR") or state.get("drive_sync_dir")
    if configured:
        p = Path(configured)
        if p.parent.exists():
            return p

    for letter in ("G", "H", "I", "F", "E", "D"):
        candidate = Path(f"{letter}:\\My Drive")
        if candidate.exists():
            return candidate / "Resume"
    return None


def sync_google_drive(state: dict) -> str | None:
    """Sync AMOL_SINGHAL_Data_Analyst.pdf via Google Drive for Desktop or rclone."""
    drive_dir = find_drive_desktop_dir(state)
    if drive_dir is not None:
        drive_dir.mkdir(parents=True, exist_ok=True)
        dest = drive_dir / DRIVE_FILE_NAME
        shutil.copy2(PDF_PATH, dest)
        print(f"Copied {DRIVE_FILE_NAME} to Google Drive for Desktop: {dest}")
        return state.get("drive_file_id")

    rclone_bin = shutil.which("rclone")
    rclone_remote = os.environ.get("RCLONE_DRIVE_REMOTE") or state.get("rclone_remote") or "gdrive_amol"
    if rclone_bin:
        remotes = subprocess.run([rclone_bin, "listremotes"], capture_output=True, text=True)
        if f"{rclone_remote}:" in remotes.stdout:
            target = f"{rclone_remote}:Resume/{DRIVE_FILE_NAME}"
            proc = subprocess.run([rclone_bin, "copyto", str(PDF_PATH), target], capture_output=True, text=True)
            if proc.returncode == 0:
                print(f"Uploaded via rclone to {target}")
                return state.get("drive_file_id")
            print(f"rclone upload failed: {proc.stderr.strip()}", file=sys.stderr)

    print(
        "Google Drive for Desktop ('G:\\My Drive') is not mounted and no rclone remote "
        f"'{rclone_remote}:' was found. Open Google Drive for Desktop (signed in as {DRIVE_ACCOUNT}) "
        "or set drive_sync_dir in resume/.sync_state.json.",
        file=sys.stderr,
    )
    return state.get("drive_file_id")


def git_push_updates() -> None:
    """Commit and push updated resume PDF/YAML and index.html if changed."""
    status = subprocess.run(
        ["git", "status", "--porcelain", "AMOL_SINGHAL_Data_Analyst.pdf", "resume/Amol_Singhal_CV.yaml", "index.html"],
        cwd=REPO_DIR,
        capture_output=True,
        text=True,
    )
    if not status.stdout.strip():
        print("No git changes to push.")
        return

    subprocess.run(
        ["git", "add", "AMOL_SINGHAL_Data_Analyst.pdf", "resume/Amol_Singhal_CV.yaml", "index.html"],
        cwd=REPO_DIR,
        check=False,
    )
    msg = f"chore(resume): weekly auto-update ({datetime.now().strftime('%Y-%m-%d')})"
    subprocess.run(["git", "commit", "-m", msg], cwd=REPO_DIR, check=False)
    push = subprocess.run(["git", "push"], cwd=REPO_DIR, capture_output=True, text=True)
    if push.returncode == 0:
        print("Pushed updates to GitHub Pages (amol257.github.io).")
    else:
        print(f"git push skipped/failed: {push.stderr.strip()}", file=sys.stderr)


def main() -> int:
    parser = argparse.ArgumentParser(description="Weekly IKAAI -> RenderCV + Drive + Portfolio sync")
    parser.add_argument("--auto", action="store_true", help="Run full weekly pipeline (AI update, render, Drive, git push)")
    parser.add_argument("--render", action="store_true", help="Compile Amol_Singhal_CV.yaml to PDF")
    parser.add_argument("--drive", action="store_true", help="Upload/update PDF in Google Drive")
    parser.add_argument("--push", action="store_true", help="Commit and push changes to GitHub")
    parser.add_argument("--force", action="store_true", help="Run even if digest hash is unchanged")
    args = parser.parse_args()

    state = load_state()
    if not DIGEST_PATH.exists():
        print(f"Digest not found: {DIGEST_PATH}", file=sys.stderr)
        return 1

    digest_hash = file_sha256(DIGEST_PATH)
    changed = args.force or (state.get("digest_sha256") != digest_hash)

    if args.auto:
        if changed:
            digest_text = DIGEST_PATH.read_text(encoding="utf-8")
            update_yaml_with_gemini(digest_text, state.get("last_sync"))
        rc = render_pdf()
        if rc != 0:
            return rc
        drive_id = sync_google_drive(state)
        git_push_updates()
        save_state({
            "digest_sha256": digest_hash,
            "last_sync": datetime.now().isoformat(timespec="seconds"),
            "drive_file_id": drive_id,
        })
        return 0

    if args.render:
        rc = render_pdf()
        if rc != 0:
            return rc

    if args.drive:
        drive_id = sync_google_drive(state)
        state["drive_file_id"] = drive_id
        save_state(state)

    if args.push:
        git_push_updates()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
