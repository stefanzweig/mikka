# Mikka 🎨

A minimal coding agent inspired by aider.

## Features

- **SEARCH/REPLACE blocks** - LLM outputs edits in a structured format
- **Fuzzy matching** - Handles imperfect edits with whitespace flexibility
- **Git integration** - Auto-commits changes
- **Streaming** - See LLM output in real-time
- **Simple** - ~500 lines of code, easy to understand and extend

## Installation

```bash
pip install -e .
```

## Usage

```bash
# Start interactive chat
mikka /path/to/repo

# Add files initially
mikka /path/to/repo --add src/main.py --add src/utils.py

# Use different model
mikka /path/to/repo --model gpt-4o-mini

# Use custom API endpoint
mikka /path/to/repo --base-url http://localhost:8080/v1 --api-key sk-xxx
```

## Commands

In the chat:
- `add <file>` - Add a file to the conversation
- `files` - List files in conversation
- `exit` - Quit

## Environment Variables

- `OPENAI_API_KEY` - Your OpenAI API key
- `OPENAI_BASE_URL` - Custom API base URL (optional)

## Architecture

```
mikka/
├── __main__.py    # CLI entry point
├── coder.py       # Main agent loop
├── llm.py         # LLM client wrapper
├── git_repo.py    # Git integration
├── edits.py       # Edit parsing & application
└── prompts.py     # System prompts
```

### Core Loop

1. User input → build messages (system + files + history + user)
2. Call LLM with streaming
3. Parse SEARCH/REPLACE blocks from response
4. Apply edits to files (with fuzzy matching)
5. Auto-commit changes to git
6. Repeat

### Edit Format

LLM outputs edits like this:

```
path/to/file.py
```python
<<<<<<< SEARCH
def old_function():
    pass
=======
def new_function():
    print("hello")
>>>>>>> REPLACE
```
```

The `edits.py` module:
- Parses these blocks
- Matches SEARCH section to file content (exact → whitespace-flex → fuzzy)
- Replaces with UPDATED section
- Writes file

## Comparison with aider

| Feature | aider | mikka |
|---------|-------|-------|
| Lines of code | ~13k | ~500 |
| Edit formats | 10+ | 1 (SEARCH/REPLACE) |
| Repo map | tree-sitter | None |
| Lint/test reflection | Yes | No |
| Multi-model | Yes | Single |
| Complexity | High | Minimal |

Mikka is meant to be a starting point for understanding and building coding agents.

## License

MIT
