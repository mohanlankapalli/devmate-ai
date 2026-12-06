# Architecture

## The big picture

    +--------------------------------------------------+
    |                     CLI (cli.py)                 |
    |  REPL, permission prompts, slash commands        |
    +------------------------+-------------------------+
                             |
    +------------------------v-------------------------+
    |                  Agent loop (agent.py)           |
    |  decide -> call tool -> feed result -> repeat   |
    |  stops on text answer or runaway guard (40)     |
    +----------+-----------------+--------------------+
               |                 |
    +----------v-----+  +--------v-----------+
    |  Provider      |  |  Tools (tools.py)  |
    |  (provider.py) |  |  read_file, ...    |
    |  Gemini or any |  +--------+-----------+
    |  ModelProvider |           |
    +----------+-----+  +--------v-----------+
               |        | Permission gate    |
               |        | (permissions.py)   |
               |        | ask/allow/deny     |
               |        +--------+-----------+
               |                 |
               |        +--------v-----------+
               |        | filesystem / shell  |
               |        +--------------------+
    +----------v-----------+
    |  Session log (JSONL) |
    |  ~/.devmate/sessions |
    +----------------------+

## The agent loop

One user turn runs zero or more tool rounds:

1. Send the conversation to the model.
2. If the reply contains function calls, execute each through the gate,
   collect the results.
3. Send all results back as `function_response` parts.
4. Repeat until the model answers in plain text (or the 40-round guard fires).

The loop knows nothing about Gemini: it talks to the `ModelProvider`
interface. An Ollama provider drops into the same loop unchanged.

## The permission gate

The single choke point between tools and the machine:

- `check_read` — free inside allowed roots; asks elsewhere; granting a read
  also unlocks that file's parent folder for the session.
- `check_write` / `check_edit` — always ask, with the full diff as preview.
- `check_run` — asks, showing the command; approving remembers that exact
  command for the session.
- Sensitive paths (`safety.py`) get an extra red warning on top of any ask.

The gate takes an `ask` callback, so the CLI supplies a console prompt and
the tests supply scripted decisions.

## Tools

| Tool          | Gated | Notes                                        |
|---------------|-------|----------------------------------------------|
| read_file     | read  | line ranges, 2 MB cap, binary rejected       |
| list_dir      | read  | skips .git/node_modules/__pycache__/.venv   |
| search_files  | read  | glob match, 200 result cap                   |
| write_file    | write | diff preview, .bak backup on overwrite       |
| edit_file     | write | exact-snippet replace, ambiguous text rejected |
| run_command   | run   | full command shown, 10-minute cap, output truncated |

All results are truncated to 30,000 chars before entering model context.

## Sessions

One JSONL file per session: user_message, assistant_message, tool_call,
tool_result, permission events. The schema is deliberately MongoDB-shaped so
a future Atlas mirror needs no transformation.

## Configuration

`~/.devmate/config.json` — allowed roots and model name. The API key is read
from the `GEMINI_API_KEY` environment variable only; it is never stored on
disk by the agent.
