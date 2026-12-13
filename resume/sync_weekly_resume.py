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
- Keep the exact RenderCV v2.8 structure, `design` block, `settings` block, NCRTC experience, projects, education, and certifications intact.
- Keep the entire resume strictly 1 page (4 concise, metric-driven bullets for Ikaai).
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


def sync_google_drive(state: dict) -> str | None:
    """Upload or update AMOL_SINGHAL_Data_Analyst.pdf in Google Drive."""
    gdrive_bin = shutil.which("gdrive")
    if not gdrive_bin:
        print("gdrive CLI not found in PATH; skipping Drive upload.", file=sys.stderr)
        return state.get("drive_file_id")

    env = os.environ.copy()
    env["AGY_ACCOUNT"] = DRIVE_ACCOUNT

    file_id = state.get("drive_file_id")
    if not file_id:
        # Check if file already exists in Drive root
        ls_proc = subprocess.run(
            [gdrive_bin, "readonly", "ls", "--query", f"name='{DRIVE_FILE_NAME}' and trashed=false", "--json"],
            capture_output=True,
            text=True,
            env=env,
        )
        if ls_proc.returncode == 0 and ls_proc.stdout.strip():
            try:
                data = json.loads(ls_proc.stdout)
                files = data if isinstance(data, list) else data.get("files", [])
                if files:
                    file_id = files[0].get("id")
            except json.JSONDecodeError:
                pass

    if file_id:
        print(f"Updating existing Google Drive file ({file_id}) for {DRIVE_ACCOUNT} ...")
        proc = subprocess.run(
            [gdrive_bin, "mutate", "update", file_id, "--file", str(PDF_PATH)],
            capture_output=True,
            text=True,
            env=env,
        )
        if proc.returncode == 0:
            print("Google Drive file updated in place.")
            return file_id
        print(f"Drive update failed: {proc.stderr.strip()}", file=sys.stderr)
        return file_id

    print(f"Uploading {DRIVE_FILE_NAME} to Google Drive ({DRIVE_ACCOUNT}) ...")
    proc = subprocess.run(
        [gdrive_bin, "mutate", "upload", str(PDF_PATH), "--name", DRIVE_FILE_NAME, "--json"],
        capture_output=True,
        text=True,
        env=env,
    )
    if proc.returncode == 0:
        try:
            res = json.loads(proc.stdout)
            new_id = res.get("id")
            print(f"Uploaded to Google Drive (id={new_id}).")
            return new_id
        except json.JSONDecodeError:
            print("Uploaded to Google Drive.")
            return None
    print(f"Drive upload failed: {proc.stderr.strip()}", file=sys.stderr)
    return None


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
