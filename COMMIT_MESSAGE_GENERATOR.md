# Git Commit Message Generator

A standalone Python script extracted from [aider](https://github.com/paul-gauthier/aider) that generates intelligent commit messages using LLMs.

## Installation

1. Install the required dependency:
```bash
pip install litellm
```

2. Set up your API key (choose one based on your preferred model):
```bash
# For OpenAI (default)
export OPENAI_API_KEY="your-key-here"

# For Anthropic Claude
export ANTHROPIC_API_KEY="your-key-here"

# Or any other provider supported by litellm
```

## Usage

### Basic Usage

```bash
# Generate commit message for staged changes
python generate_commit_message.py

# Generate commit message for all changes (staged + unstaged)
python generate_commit_message.py --all
```

### Integration with Git

```bash
# Use with git commit
git commit -m "$(python generate_commit_message.py)"

# Use with git commit (all changes)
git add -A
git commit -m "$(python generate_commit_message.py)"

# Use with git stash
git stash push -m "$(python generate_commit_message.py --all)"
```

### Advanced Options

```bash
# Use a specific model
python generate_commit_message.py --model gpt-4o
python generate_commit_message.py --model claude-3-5-sonnet-20241022

# Generate commit message in a specific language
python generate_commit_message.py --language Spanish

# Generate for specific files only
python generate_commit_message.py --files src/main.py tests/test_main.py

# Use verbose mode to see progress
python generate_commit_message.py --verbose

# Use custom system prompt
python generate_commit_message.py --prompt "Generate a detailed commit message"
```

### Environment Variables

- `COMMIT_MESSAGE_MODEL` - Default model to use (default: `gpt-4o-mini`)
- `OPENAI_API_KEY` - OpenAI API key
- `ANTHROPIC_API_KEY` - Anthropic API key
- Or any other API key environment variable supported by litellm

Example:
```bash
export COMMIT_MESSAGE_MODEL="claude-3-5-sonnet-20241022"
export ANTHROPIC_API_KEY="your-key-here"
python generate_commit_message.py
```

## Shell Aliases

Add these to your `.bashrc` or `.zshrc` for convenience:

```bash
# Generate and show commit message
alias gcm='python /path/to/generate_commit_message.py'

# Commit with AI-generated message
alias gca='git commit -m "$(python /path/to/generate_commit_message.py)"'

# Add all and commit with AI-generated message
alias gcaa='git add -A && git commit -m "$(python /path/to/generate_commit_message.py)"'

# Stash with AI-generated message
alias gstm='git stash push -m "$(python /path/to/generate_commit_message.py --all)"'
```

## Git Alias Integration

You can also set up git aliases:

```bash
# Add to ~/.gitconfig
git config --global alias.aimsg '!python /path/to/generate_commit_message.py'
git config --global alias.aicommit '!git commit -m "$(python /path/to/generate_commit_message.py)"'
git config --global alias.aistash '!git stash push -m "$(python /path/to/generate_commit_message.py --all)"'

# Usage
git aimsg              # Show generated message
git aicommit          # Commit with AI message
git aistash           # Stash with AI message
```

## Commit Message Format

The generated messages follow the [Conventional Commits](https://www.conventionalcommits.org/) format:

```
<type>: <description>
```

Types used:
- `fix`: Bug fixes
- `feat`: New features
- `build`: Build system changes
- `chore`: Maintenance tasks
- `ci`: CI/CD changes
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `perf`: Performance improvements
- `test`: Test changes

## Supported Models

Any model supported by [litellm](https://docs.litellm.ai/docs/providers), including:

**OpenAI:**
- `gpt-4o-mini` (default, cost-effective)
- `gpt-4o`
- `gpt-4-turbo`
- `gpt-3.5-turbo`

**Anthropic:**
- `claude-3-5-sonnet-20241022`
- `claude-3-5-haiku-20241022`
- `claude-3-opus-20240229`

**Others:**
- Google Gemini models
- Azure OpenAI models
- Ollama (local models)
- Many more...

## Examples

### Example 1: Basic commit
```bash
$ git add src/auth.py
$ python generate_commit_message.py
feat: add user authentication with JWT tokens
```

### Example 2: Bug fix
```bash
$ git add src/validator.py tests/test_validator.py
$ python generate_commit_message.py
fix: handle null values in email validator
```

### Example 3: Multi-language support
```bash
$ python generate_commit_message.py --language French
feat: ajouter l'authentification utilisateur avec JWT
```

### Example 4: Using Claude
```bash
$ export ANTHROPIC_API_KEY="your-key"
$ python generate_commit_message.py --model claude-3-5-sonnet-20241022
refactor: simplify error handling in API client
```

## How It Works

1. **Gets git diffs**: Uses `git diff` to capture changes
   - For branches with commits: `git diff --cached` (staged changes only)
   - For initial commits: includes both staged and unstaged changes
   - With `--all`: uses `git diff HEAD` (all changes)

2. **Sends to LLM**: Formats the diff with a specialized prompt
   - Uses the same prompt template as aider
   - Instructs the LLM to follow Conventional Commits format
   - Enforces 72-character limit and imperative mood

3. **Returns message**: Cleans and outputs the generated message
   - Removes surrounding quotes
   - Strips whitespace
   - Ready to use with `git commit -m`

## Troubleshooting

### "No changes to commit"
Make sure you have staged changes with `git add`, or use `--all` to include unstaged changes.

### "litellm is not installed"
```bash
pip install litellm
```

### "Error calling LLM"
Check that your API key is set correctly:
```bash
echo $OPENAI_API_KEY
# or
echo $ANTHROPIC_API_KEY
```

### Model not found
Ensure the model name is correct and you have access to it. See [litellm providers](https://docs.litellm.ai/docs/providers) for supported models.

## Credits

This script is extracted from [aider](https://github.com/paul-gauthier/aider) by Paul Gauthier, an excellent AI pair programming tool. The commit message generation logic and prompts are adapted from aider's codebase.

## License

Since this is extracted from aider, it follows the same license as aider (Apache 2.0).
