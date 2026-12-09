# Windows self-hosting

Use Python 3.10–3.12 and PowerShell from the repository root. No Bash or WSL is required by this entry point.

```powershell
.\scripts\windows.ps1 install
notepad .env
.\scripts\windows.ps1 configure -Preset planning_only -Locale en
.\scripts\windows.ps1 check
.\scripts\windows.ps1 run
```

Before configure, set `VAULT_PATH` to an absolute vault path (forward slashes work on Windows), `TELEGRAM_USER_ID` to your numeric owner ID, `TELEGRAM_UNIFIED_BOT_TOKEN`, and `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL` in `.env`. Never commit this file. Use a new empty vault for the first run; configuration initializes the enabled modules' folder layout.

Supported presets: `planning_only`, `finance_only`, `knowledge_only`, `full`. Existing capabilities and local prompt files are preserved. To change a configured profile, use `scripts/apply_capabilities_profile.py` explicitly. Optional connectors remain off. Locale catalogs currently support English and Russian; this installer does not imply Chinese UI support.

The Windows installer uses `requirements-core.txt` for text, task, finance and chart support. Local voice recognition is optional: install `finance_bot/requirements.txt` with the repository constraints to add faster-whisper. Advanced knowledge ingestion may require additional dependencies from `knowledge_bot/requirements.txt`; install with the repository constraints when enabling that functionality.

Stop with Ctrl+C. Keep only one polling process per Telegram bot token. Back up the vault with the bot stopped, including SQLite files. A startup check is not an end-to-end Telegram or model test: verify `/start`, one note capture, retrieval and a task round trip with your own credentials. Financial writes should still require chat confirmation.

Credential-free local acceptance: `.venv/Scripts/python.exe -m pytest tests/test_local_closed_loop.py -q`. A scripted model fixture drives the production agent loop and planning tools through create, read, complete and read-back. The final board is reopened from disk, and a failed atomic replacement must preserve its previous contents. No Telegram traffic or external model is involved; this checks tool orchestration and persistence, not natural-language model quality or all domains.

`scripts/windows.ps1 test` installs pytest and runs the repository tests. Windows UTF-8 mode is enabled for all Python invocations to support non-ASCII dependency comments and vault paths.
