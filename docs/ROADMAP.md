# Roadmap

## v1 — Local agent (done)

- CLI REPL (`devmate`)
- Agent loop with Gemini function calling
- Tools: read_file, list_dir, search_files, write_file (diff preview +
  .bak backups), edit_file, run_command
- Permission gate: free reads in allowed roots, ask for everything else,
  sensitive-path warnings
- Session logs (JSONL) under ~/.devmate/sessions
- Unit tests (loop, tools, gate, safety) + live e2e smoke test

## Next

1. Session restore: `devmate --resume <id>` replays a log into context
2. Better run_command policy: per-command session allowlists (not just
   exact-match repeats)
3. MongoDB Atlas mirror of session events (same event schema)
4. Ollama provider — fully local, free, plug into ModelProvider
5. `--auto` mode: read-only tools free, writes still gated (for demos)
6. Optional web UI on the same agent core

## Ideas

- Steering files (project-level agent rules, like .kiro/steering)
- Sub-agents for parallel exploration
- Tool plugins: user-defined tools in a config folder
