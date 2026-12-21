# Codespace setup

All Claude Code work happens in the codespace, so Entire records every session. Run these in the codespace terminal,
in this order. **Don't start Claude Code until step 2 is done.**

```bash
# 1. Entire CLI (Linux)
curl -fsSL https://entire.com/install.sh | bash
exec $SHELL -l                                   # pick up PATH

# 2. Track Claude Code sessions in this repo (no account needed for this step)
entire enable -y --agent claude-code
entire status                                    # must show tracking

# 3. Optional: sign in and mirror the repo on Entire (needs the Entire GitHub App on this repo)
entire login
entire repo mirror add

# 4. Python packages
python3 -m venv .venv && source .venv/bin/activate
pip install --upgrade pip cognee rdflib streamlit openai python-dotenv
cognee-cli demo                                  # optional smoke test

# 5. API key: create .env in the editor (never paste the key into Claude Code)
#    LLM_PROVIDER="openai"
#    LLM_API_KEY="sk-..."

# 6. Claude Code
curl -fsSL https://claude.ai/install.sh | bash
claude
```

Then start from the kickoff in [`SEED_README.md`](SEED_README.md).

## Entire checkpoints stay local

Entire records each Claude Code session as a checkpoint under `refs/entire/*`. These are full session transcripts,
so they are kept local and are **not** pushed to the public repo:

- Don't run `git push --all`, `git push --mirror`, or push `refs/entire/*` to the public remote.
- Push only the branch you mean to publish, e.g. `git push origin main`.
- To back checkpoints up, point them at a private remote instead.

Streamlit in a codespace: run `streamlit run <app>.py --server.port 8501` and open the forwarded port from the Ports tab.
