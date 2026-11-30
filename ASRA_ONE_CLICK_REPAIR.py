#!/usr/bin/env python3
"""
ASRA AI ASSISTANT — one-run safe repair + optional original-profile migration.

Run from the project folder:
    py ASRA_ONE_CLICK_REPAIR.py

This script:
- Verifies it is running in the existing Asra project.
- Backs up every file before changing it.
- Prevents production from silently falling back to temporary in-memory data.
- Lets the Profile page recover from a stale guest ID by selecting an existing saved profile.
- Runs Python/JavaScript syntax checks and checks the important API routes.
- Optionally imports the user's real MongoDB Compass JSON export into Atlas.
- Never deletes or overwrites existing MongoDB documents.
- Optionally commits/pushes only the two repaired files after explicit confirmation.

It does NOT invent data, modify secrets, or guarantee external services (Atlas/Gemini)
are available. Read the printed report at the end.
"""
from __future__ import annotations

import getpass
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_FILE = ROOT / "backend" / "database.py"
PROFILE_JS = ROOT / "frontend" / "profile.js"
CONFIG_FILE = ROOT / "backend" / "config.py"
MAIN_FILE = ROOT / "backend" / "main.py"
FRONTEND = ROOT / "frontend"

def stop(message: str, code: int = 1) -> None:
    print(f"\nSTOP: {message}")
    raise SystemExit(code)

def run(command: list[str], cwd: Path = ROOT) -> tuple[int, str]:
    try:
        p = subprocess.run(command, cwd=str(cwd), text=True, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, check=False)
        return p.returncode, p.stdout.strip()
    except FileNotFoundError:
        return 127, f"{command[0]} is not installed or not on PATH."

def backup_files(paths: list[Path]) -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder = ROOT / f".asra_one_click_backup_{stamp}"
    folder.mkdir(exist_ok=False)
    for path in paths:
        if path.exists():
            rel = path.relative_to(ROOT)
            dest = folder / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)
    return folder

def patch_database(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    if "production database operation guard" in text:
        return False

    # Keep the first connection handler special: it closes the client before raising.
    first_marker = 'print(f"[MongoDB] Connection failed: {type(exc).__name__}: {exc}. Falling back to in-memory storage.")\n        return None'
    first_replacement = (
        'print(f"[MongoDB] Connection failed: {type(exc).__name__}: {exc}.")\n'
        '        # Production must never report temporary memory as saved data.\n'
        '        if os.getenv("APP_ENV", "").strip().lower() == "production":\n'
        '            raise RuntimeError("MongoDB is unavailable; persistent storage is required in production.") from exc\n'
        '        return None'
    )
    if first_marker not in text:
        stop("The MongoDB connection handler differs from the inspected project version. No automatic database patch was applied.")
    text = text.replace(first_marker, first_replacement, 1)

    if "\nimport os\n" not in text:
        if "from __future__ import annotations\n" in text:
            text = text.replace("from __future__ import annotations\n", "from __future__ import annotations\n\nimport os\n", 1)
        else:
            text = "import os\n" + text

    # Add a production guard to the remaining DB-operation exception handlers.
    # Local development keeps the original in-memory fallback behavior.
    import re
    pattern = re.compile(r'^(\s*)except (?:Exception|ServerSelectionTimeoutError) as exc:\n', re.MULTILINE)
    matches = list(pattern.finditer(text))
    if len(matches) < 2:
        stop("Expected database exception handlers were not found; refusing a partial repair.")
    for match in reversed(matches[1:]):
        indent = match.group(1)
        insertion = (
            f'{indent}    # production database operation guard\n'
            f'{indent}    if os.getenv("APP_ENV", "").strip().lower() == "production":\n'
            f'{indent}        raise RuntimeError("MongoDB operation failed; refusing an in-memory fallback in production.") from exc\n'
        )
        text = text[:match.end()] + insertion + text[match.end():]

    path.write_text(text, encoding="utf-8")
    return True

def patch_profile_page(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    old = """  async function loadUserProfile() {
    const userId = localStorage.getItem('user_id');

    if (!userId) {
      const message = 'No saved profile is selected. <a href="users.html">Choose an existing saved profile</a> to edit, or complete the profile setup first.';
      console.error('Profile fetch diagnostic: missing localStorage.user_id');
      setStatus(profileStatus, message, 'error', true);
      return;
    }

    const profileUrl = `${window.API_BASE}/api/users/${encodeURIComponent(userId)}`;
"""
    new = """  async function loadUserProfile() {
    let userId = localStorage.getItem('user_id');

    // A stale guest ID is not a real saved profile. Select an existing saved
    // profile from the backend instead of repeatedly requesting guest-... .
    if (!userId || userId.startsWith('guest')) {
      try {
        const listResponse = await fetch(`${window.API_BASE}/api/users`);
        const listData = await listResponse.json().catch(() => ({}));
        if (!listResponse.ok) {
          throw new Error(listData.detail || 'Unable to retrieve saved profiles.');
        }
        const savedProfiles = Array.isArray(listData.profiles) ? listData.profiles : [];
        if (savedProfiles.length > 0 && savedProfiles[0].user_id) {
          userId = savedProfiles[0].user_id;
          localStorage.setItem('user_id', userId);
          localStorage.setItem('user_profile', JSON.stringify(savedProfiles[0]));
        } else {
          const message = 'No saved profiles were found in the connected database. Open Users to check your profiles, or complete profile setup.';
          setStatus(profileStatus, message, 'error');
          return;
        }
      } catch (error) {
        setStatus(profileStatus, error.message || 'Unable to find a saved profile.', 'error');
        console.error('Profile selection diagnostic:', error);
        return;
      }
    }

    const profileUrl = `${window.API_BASE}/api/users/${encodeURIComponent(userId)}`;
"""
    if "A stale guest ID is not a real saved profile." in text:
        return False
    if old not in text:
        stop("The Profile page loader differs from the inspected project version. No automatic patch was applied to profile.js.")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    return True

def import_profiles_to_atlas() -> None:
    answer = input("\nDo you want to import your original local profiles into Atlas now? (y/n): ").strip().lower()
    if answer not in {"y", "yes"}:
        print("Atlas import skipped. Your local MongoDB data was not changed.")
        return

    backup_path_text = input("Paste the full path to user_profiles_backup.json: ").strip().strip('"')
    backup_path = Path(backup_path_text).expanduser()
    if not backup_path.is_file():
        print("Backup JSON file was not found. No database changes were made.")
        return

    try:
        from bson import json_util
        from pymongo import MongoClient
        import certifi
    except ImportError:
        print("Installing the MongoDB client packages needed for this import...")
        code, output = run([sys.executable, "-m", "pip", "install", "pymongo", "certifi"])
        if output:
            print(output)
        if code != 0:
            print("Could not install MongoDB client packages. No database changes were made.")
            return
        try:
            from bson import json_util
            from pymongo import MongoClient
            import certifi
        except ImportError as exc:
            print(f"MongoDB client packages are still unavailable: {exc}")
            return

    try:
        raw = backup_path.read_text(encoding="utf-8-sig")
        try:
            parsed = json_util.loads(raw)
            documents = parsed if isinstance(parsed, list) else [parsed]
        except Exception:
            # Also accept newline-delimited JSON exports.
            documents = [json_util.loads(line) for line in raw.splitlines() if line.strip()]
        documents = [doc for doc in documents if isinstance(doc, dict)]
        if not documents:
            print("The backup contains no JSON profile documents. No database changes were made.")
            return
        missing_ids = [i for i, doc in enumerate(documents, 1) if not doc.get("user_id")]
        if missing_ids:
            print(f"Import stopped: {len(missing_ids)} document(s) have no user_id. No Atlas writes were made.")
            return
        user_ids = [str(doc.get("user_id")) for doc in documents]
        if len(user_ids) != len(set(user_ids)):
            print("Import stopped: duplicate user_id values exist in the backup. No Atlas writes were made.")
            return
        print(f"Found {len(documents)} profile document(s) in the backup.")
    except Exception as exc:
        print(f"Could not read the JSON backup: {type(exc).__name__}: {exc}")
        return

    uri = getpass.getpass("Paste the Atlas connection string (hidden input): ").strip()
    if not uri.startswith(("mongodb+srv://", "mongodb://")):
        print("The connection string format is not recognized. No Atlas writes were made.")
        return

    client = None
    try:
        client = MongoClient(uri, tlsCAFile=certifi.where(),
                             serverSelectionTimeoutMS=15000, connectTimeoutMS=15000)
        client.admin.command("ping")
        collection = client["Asra_ai_assistant"]["user_profiles"]
        existing_count = collection.count_documents({})
        if existing_count:
            print(f"Atlas already contains {existing_count} document(s).")
            print("To avoid accidental duplicates or overwrites, this script will not bulk-import into a non-empty collection.")
            print("No Atlas documents were changed.")
            return

        # Preserve each original document and its user_id. No replacement/upsert.
        result = collection.insert_many(documents, ordered=True)
        verified_count = collection.count_documents({})
        print(f"Atlas import succeeded: inserted {len(result.inserted_ids)} document(s).")
        print(f"Verified documents in Asra_ai_assistant.user_profiles: {verified_count}.")
    except Exception as exc:
        print(f"Atlas import failed: {type(exc).__name__}: {exc}")
        print("No local profiles were changed. Check Atlas Network Access and the database user's permissions/password.")
    finally:
        if client is not None:
            client.close()

def run_checks() -> bool:
    print("\n=== PROJECT CHECKS ===")
    backend_py = list((ROOT / "backend").rglob("*.py"))
    compile_failed = []
    for file in backend_py:
        if "__pycache__" in file.parts:
            continue
        code, output = run([sys.executable, "-m", "py_compile", str(file)])
        if code:
            compile_failed.append((file.relative_to(ROOT), output))
    if compile_failed:
        print("Python syntax: FAILED")
        for file, output in compile_failed:
            print(f" - {file}: {output}")
    else:
        print(f"Python syntax: PASS ({len(backend_py)} backend Python files checked)")

    js_files = [p for p in FRONTEND.glob("*.js") if ".backup" not in p.name and "-before-" not in p.name]
    node_code, _ = run(["node", "--version"])
    js_ok = True
    if node_code == 0:
        js_failed = []
        for file in js_files:
            code, output = run(["node", "--check", str(file)])
            if code:
                js_failed.append((file.name, output))
        if js_failed:
            js_ok = False
            print("JavaScript syntax: FAILED")
            for name, output in js_failed:
                print(f" - {name}: {output}")
        else:
            print(f"JavaScript syntax: PASS ({len(js_files)} frontend JS files checked)")
    else:
        print("JavaScript syntax: NOT RUN (Node.js is not installed).")

    # The only localhost reference allowed in active frontend code is the local-dev
    # branch in api-config.js. Old backup HTML files are excluded.
    import re
    stale = []
    for file in list(FRONTEND.glob("*.js")) + list(FRONTEND.glob("*.html")):
        if file.name == "api-config.js" or "before-" in file.name or ".backup" in file.name or "sidebar-" in file.name:
            continue
        body = file.read_text(encoding="utf-8", errors="replace")
        if re.search(r"https?://(?:127\.0\.0\.1|localhost)(?::\d+)?", body, re.I):
            stale.append(file.name)
    if stale:
        js_ok = False
        print("Frontend localhost URL check: FAILED — " + ", ".join(stale))
    else:
        print("Frontend localhost URL check: PASS")

    main_text = MAIN_FILE.read_text(encoding="utf-8", errors="replace")
    required_routes = [
        "/api/health", "/api/users", "/api/users/{user_id}",
        "/api/users/profile", "/api/tests/questions",
        "/api/tests/performance/{user_id}", "/api/tests/submit",
        "/api/chat", "/api/resume/analyze", "/api/jobs/recommendations",
    ]
    missing = [route for route in required_routes if route not in main_text]
    if missing:
        print("API route check: FAILED — missing " + ", ".join(missing))
    else:
        print(f"API route check: PASS ({len(required_routes)} key routes found)")

    api_config = (FRONTEND / "api-config.js").read_text(encoding="utf-8", errors="replace")
    if "window.location.origin" in api_config and "window.API_BASE" in api_config:
        print("Shared API configuration: PRESENT")
    else:
        print("Shared API configuration: CHECK REQUIRED")

    return not compile_failed and not missing and js_ok

def offer_git_push(changed: list[Path]) -> None:
    code, branch = run(["git", "branch", "--show-current"])
    if code != 0 or not branch:
        print("\nGit push skipped: this folder is not a usable Git checkout.")
        return
    staged_code, staged = run(["git", "diff", "--cached", "--name-only"])
    if staged_code == 0 and staged:
        print("\nGit push skipped because other files are already staged. I will not include or disturb your staged work.")
        print(staged)
        return
    code, status = run(["git", "status", "--short"])
    print("\nGit status:")
    print(status or "(clean)")
    answer = input("\nCommit and push ONLY the repaired files so Render can auto-deploy? (y/n): ").strip().lower()
    if answer not in {"y", "yes"}:
        print("Git push skipped. Local repairs remain in place.")
        return
    relative = [str(p.relative_to(ROOT)) for p in changed]
    add_code, add_output = run(["git", "add", "--", *relative])
    if add_code != 0:
        print(add_output)
        print("Could not stage the repaired files.")
        return
    commit_code, commit_output = run(["git", "commit", "-m", "Repair production persistence and profile loading"])
    print(commit_output)
    if commit_code != 0:
        print("Commit did not complete. Review the Git output above.")
        return
    push_code, push_output = run(["git", "push"])
    print(push_output)
    if push_code == 0:
        print("Push succeeded. If Render auto-deploy is enabled, it should begin deploying this commit.")
    else:
        print("Push failed. Local repairs and commit are preserved; check Git remote/authentication.")

def main() -> None:
    if not (DB_FILE.is_file() and PROFILE_JS.is_file() and MAIN_FILE.is_file()
            and CONFIG_FILE.is_file() and FRONTEND.is_dir()):
        stop("Open the existing project root (the folder containing backend/ and frontend/) and run this script there.")

    print("ASRA AI ASSISTANT — SAFE ONE-RUN REPAIR")
    print(f"Project folder: {ROOT}")
    print("No .env files, API keys, passwords, or unrelated files will be edited.")

    changed: list[Path] = []
    # Determine which files need changes before making a backup.
    db_text = DB_FILE.read_text(encoding="utf-8")
    profile_text = PROFILE_JS.read_text(encoding="utf-8")
    needs_db = "production database operation guard" not in db_text
    needs_profile = "A stale guest ID is not a real saved profile." not in profile_text
    targets = [p for p, needed in ((DB_FILE, needs_db), (PROFILE_JS, needs_profile)) if needed]
    if targets:
        backup = backup_files(targets)
        print(f"Backup created: {backup.name}")
    else:
        print("Both verified repairs are already present; no source backup needed.")

    try:
        if patch_database(DB_FILE):
            changed.append(DB_FILE)
            print("Applied: production MongoDB failures no longer silently fall back to temporary memory.")
        else:
            print("Already present: production MongoDB persistence guard.")
        if patch_profile_page(PROFILE_JS):
            changed.append(PROFILE_JS)
            print("Applied: Profile page can recover from a stale guest ID by selecting an existing saved profile.")
        else:
            print("Already present: stale guest-ID recovery on Profile page.")
    except SystemExit:
        raise
    except Exception as exc:
        stop(f"Repair stopped safely: {type(exc).__name__}: {exc}")

    checks_ok = run_checks()
    import_profiles_to_atlas()

    print("\n=== SUMMARY ===")
    print(f"Files changed: {len(changed)}")
    for path in changed:
        print(f" - {path.relative_to(ROOT)}")
    print("Original local MongoDB data was not modified.")
    if not checks_ok:
        print("Some code checks failed. Do not deploy until those failures are reviewed.")
    if changed and checks_ok:
        offer_git_push(changed)
    print("\nFinished. Keep the backup folder until the live Render site has been tested.")

if __name__ == "__main__":
    main()
