"""CLI entry point."""

import argparse
from .coder import Coder


def main():
    parser = argparse.ArgumentParser(description="Mikka - Minimal Coding Agent")
    parser.add_argument("repo", nargs="?", default=".", help="Repository path")
    parser.add_argument("--model", default="gpt-4o", help="LLM model to use")
    parser.add_argument("--api-key", help="OpenAI API key (or set OPENAI_API_KEY)")
    parser.add_argument("--base-url", help="OpenAI base URL (or set OPENAI_BASE_URL)")
    parser.add_argument("--add", action="append", default=[], help="Files to add initially")
    
    args = parser.parse_args()
    
    coder = Coder(
        repo_path=args.repo,
        model=args.model,
        api_key=args.api_key,
        base_url=args.base_url,
    )
    
    # Add initial files
    for f in args.add:
        try:
            coder.add_file(f)
            print(f"✓ Added {f}")
        except FileNotFoundError as e:
            print(f"✗ {e}")
    
    coder.chat()


if __name__ == "__main__":
    main()
