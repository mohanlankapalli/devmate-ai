# Roadmap

## v1 — Local agent (done)

- CLI REPL (`devmate`)
- Agent loop with Gemini function calling
- Tools: read_file, list_dir, search_files, write_file (with .bak
  backups and diff previews), edit_file, run_command
- Permission gate: free reads in allowed roots, ask for everything else,
  sensitive-path warnings
- Session logs (JSONL) under ~/.devmate/sessions
- Unit tests (loop, tools, gate, safety) + e2e smoke test

## Next

1. Fresh GEMINI_API_KEY + first real session on real projects
2. `/grant` the GitHub folder, work on a real task end to end
3. Better run_command policy: session-scoped allowlists per command
4. Session restore: `devmate --resume <id>` replays log into context
5. MongoDB Atlas mirror of session events (same event schema)
6. Ollama provider (fully local, free) — plug into ModelProvider
7. Optional web UI on top of the same agent
