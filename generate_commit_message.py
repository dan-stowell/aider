#!/usr/bin/env python3
"""
Standalone script to generate git commit messages using LLM.
Extracted from aider (https://github.com/paul-gauthier/aider).

Usage:
    python generate_commit_message.py [options]

Examples:
    # Generate commit message for staged changes
    python generate_commit_message.py

    # Generate commit message for all changes
    python generate_commit_message.py --all

    # Use with git commit
    git commit -m "$(python generate_commit_message.py)"

    # Generate stash message
    git stash push -m "$(python generate_commit_message.py)"

Requirements:
    pip install litellm
"""

import argparse
import os
import subprocess
import sys
from typing import Optional


# Commit message generation prompt (from aider/prompts.py)
COMMIT_SYSTEM_PROMPT = """You are an expert software engineer that generates concise, \
one-line Git commit messages based on the provided diffs.
Review the provided context and diffs which are about to be committed to a git repo.
Review the diffs carefully.
Generate a one-line commit message for those changes.
The commit message should be structured as follows: <type>: <description>
Use these for <type>: fix, feat, build, chore, ci, docs, style, refactor, perf, test

Ensure the commit message:{language_instruction}
- Starts with the appropriate prefix.
- Is in the imperative mood (e.g., "add feature" not "added feature" or "adding feature").
- Does not exceed 72 characters.

Reply only with the one-line commit message, without any additional text, explanations, or line breaks.
"""


def get_git_diffs(all_changes: bool = False, files: Optional[list] = None) -> str:
    """
    Get git diffs using subprocess (similar to aider's get_diffs method).

    Args:
        all_changes: If True, include both staged and unstaged changes
        files: Optional list of specific files to diff

    Returns:
        String containing the git diffs
    """
    # Check if branch has commits
    try:
        subprocess.run(
            ["git", "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True
        )
        has_commits = True
    except subprocess.CalledProcessError:
        has_commits = False

    file_args = ["--"] + files if files else []
    diffs = ""

    try:
        if has_commits:
            # Get diff from HEAD
            if all_changes:
                # Include both staged and unstaged changes
                result = subprocess.run(
                    ["git", "diff", "HEAD"] + file_args,
                    check=True,
                    capture_output=True,
                    text=True
                )
            else:
                # Only staged changes
                result = subprocess.run(
                    ["git", "diff", "--cached"] + file_args,
                    check=True,
                    capture_output=True,
                    text=True
                )
            diffs = result.stdout
        else:
            # Initial commit - get both staged and unstaged
            result_staged = subprocess.run(
                ["git", "diff", "--cached"] + file_args,
                check=True,
                capture_output=True,
                text=True
            )
            result_unstaged = subprocess.run(
                ["git", "diff"] + file_args,
                check=True,
                capture_output=True,
                text=True
            )
            diffs = result_staged.stdout + result_unstaged.stdout

    except subprocess.CalledProcessError as e:
        print(f"Error getting git diffs: {e}", file=sys.stderr)
        sys.exit(1)

    if not diffs.strip():
        print("No changes to commit", file=sys.stderr)
        sys.exit(1)

    return diffs


def generate_commit_message(
    diffs: str,
    model: str = "gpt-4o-mini",
    language: Optional[str] = None,
    custom_prompt: Optional[str] = None,
    max_retries: int = 3
) -> str:
    """
    Generate a commit message using an LLM (similar to aider's get_commit_message).

    Args:
        diffs: Git diffs to generate message for
        model: LLM model name (any model supported by litellm)
        language: Optional language for commit message (e.g., "Spanish")
        custom_prompt: Optional custom system prompt to override default
        max_retries: Maximum number of retry attempts

    Returns:
        Generated commit message
    """
    try:
        import litellm
    except ImportError:
        print("Error: litellm is not installed. Install with: pip install litellm", file=sys.stderr)
        sys.exit(1)

    # Prepare system prompt
    language_instruction = ""
    if language:
        language_instruction = f"\n- Is written in {language}."

    system_prompt = custom_prompt or COMMIT_SYSTEM_PROMPT
    system_prompt = system_prompt.format(language_instruction=language_instruction)

    # Prepare content
    content = "# Diffs:\n" + diffs

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": content}
    ]

    # Retry logic (similar to aider's simple_send_with_retries)
    retry_delay = 0.125
    max_retry_delay = 128

    for attempt in range(max_retries):
        try:
            response = litellm.completion(
                model=model,
                messages=messages,
                temperature=0,
                stream=False
            )

            if not response or not hasattr(response, "choices") or not response.choices:
                print(f"Error: Empty response from LLM (attempt {attempt + 1}/{max_retries})", file=sys.stderr)
                if attempt < max_retries - 1:
                    import time
                    time.sleep(retry_delay)
                    retry_delay = min(retry_delay * 2, max_retry_delay)
                    continue
                return None

            commit_message = response.choices[0].message.content.strip()

            # Remove outer quotes if present
            if commit_message and commit_message[0] == '"' and commit_message[-1] == '"':
                commit_message = commit_message[1:-1].strip()

            return commit_message

        except Exception as err:
            print(f"Error calling LLM: {err}", file=sys.stderr)
            if attempt < max_retries - 1:
                print(f"Retrying in {retry_delay:.1f} seconds...", file=sys.stderr)
                import time
                time.sleep(retry_delay)
                retry_delay = min(retry_delay * 2, max_retry_delay)
                continue
            return None

    return None


def main():
    parser = argparse.ArgumentParser(
        description="Generate git commit messages using LLM (extracted from aider)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate commit message for staged changes
  %(prog)s

  # Generate commit message for all changes
  %(prog)s --all

  # Use specific model
  %(prog)s --model gpt-4o

  # Use with git commit
  git commit -m "$(%(prog)s)"

  # Generate stash message
  git stash push -m "$(%(prog)s)"

  # Use Claude
  export ANTHROPIC_API_KEY=your-key-here
  %(prog)s --model claude-3-5-sonnet-20241022

Environment Variables:
  OPENAI_API_KEY      - OpenAI API key
  ANTHROPIC_API_KEY   - Anthropic API key
  Or any other API key supported by litellm
        """
    )

    parser.add_argument(
        "--all", "-a",
        action="store_true",
        help="Include all changes (staged + unstaged), not just staged"
    )

    parser.add_argument(
        "--model", "-m",
        default=os.environ.get("COMMIT_MESSAGE_MODEL", "gpt-4o-mini"),
        help="LLM model to use (default: gpt-4o-mini, or $COMMIT_MESSAGE_MODEL)"
    )

    parser.add_argument(
        "--language", "-l",
        help="Language for commit message (e.g., 'Spanish', 'French')"
    )

    parser.add_argument(
        "--prompt", "-p",
        help="Custom system prompt (overrides default)"
    )

    parser.add_argument(
        "--files", "-f",
        nargs="+",
        help="Specific files to include in diff"
    )

    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Print verbose output to stderr"
    )

    args = parser.parse_args()

    # Check if we're in a git repo
    try:
        subprocess.run(
            ["git", "rev-parse", "--git-dir"],
            check=True,
            capture_output=True
        )
    except subprocess.CalledProcessError:
        print("Error: Not in a git repository", file=sys.stderr)
        sys.exit(1)

    # Get diffs
    if args.verbose:
        print("Getting git diffs...", file=sys.stderr)

    diffs = get_git_diffs(all_changes=args.all, files=args.files)

    if args.verbose:
        print(f"Diff size: {len(diffs)} characters", file=sys.stderr)
        print(f"Using model: {args.model}", file=sys.stderr)

    # Generate commit message
    if args.verbose:
        print("Generating commit message...", file=sys.stderr)

    commit_message = generate_commit_message(
        diffs=diffs,
        model=args.model,
        language=args.language,
        custom_prompt=args.prompt
    )

    if not commit_message:
        print("Error: Failed to generate commit message", file=sys.stderr)
        sys.exit(1)

    # Output commit message to stdout (so it can be captured by git commit -m "$(script)")
    print(commit_message)

    if args.verbose:
        print(f"Generated: {commit_message}", file=sys.stderr)


if __name__ == "__main__":
    main()
