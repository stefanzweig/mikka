"""Git integration."""

import subprocess
from pathlib import Path


class GitRepo:
    """Simple git wrapper for auto-committing changes."""
    
    def __init__(self, repo_path: str = "."):
        self.repo_path = Path(repo_path).resolve()
        if not (self.repo_path / ".git").exists():
            raise ValueError(f"Not a git repository: {self.repo_path}")
    
    def _run(self, *args) -> str:
        """Run a git command."""
        result = subprocess.run(
            ["git"] + list(args),
            cwd=self.repo_path,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr}")
        return result.stdout.strip()
    
    def add(self, *files: str):
        """Stage files."""
        if files:
            self._run("add", *files)
        else:
            self._run("add", "-A")
    
    def commit(self, message: str):
        """Commit staged changes."""
        self._run("commit", "-m", message)
    
    def diff(self, staged: bool = False) -> str:
        """Get diff of changes."""
        args = ["diff"]
        if staged:
            args.append("--cached")
        return self._run(*args)
    
    def get_tracked_files(self) -> list[str]:
        """Get list of tracked files."""
        output = self._run("ls-files")
        return output.splitlines() if output else []
    
    def has_changes(self) -> bool:
        """Check if there are uncommitted changes."""
        output = self._run("status", "--porcelain")
        return bool(output)
