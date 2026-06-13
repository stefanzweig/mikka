"""Core coder class - the main agent loop."""

from pathlib import Path
from .llm import LLM
from .git_repo import GitRepo
from .edits import find_edits, apply_edit
from .prompts import SYSTEM_PROMPT, EXAMPLE_MESSAGES


class Coder:
    """Minimal coding agent."""
    
    def __init__(
        self,
        repo_path: str = ".",
        model: str = "gpt-4o",
        api_key: str = None,
        base_url: str = None,
    ):
        self.repo = GitRepo(repo_path)
        self.llm = LLM(model=model, api_key=api_key, base_url=base_url)
        self.files: list[str] = []  # Files being edited
        self.history: list[dict] = []  # Chat history
    
    def add_file(self, path: str):
        """Add a file to the conversation."""
        abs_path = self.repo.repo_path / path
        if not abs_path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        if path not in self.files:
            self.files.append(path)
    
    def remove_file(self, path: str):
        """Remove a file from the conversation."""
        if path in self.files:
            self.files.remove(path)
    
    def _build_messages(self, user_message: str) -> list[dict]:
        """Build the message list for LLM."""
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(EXAMPLE_MESSAGES)
        
        # Add file contents
        files_content = []
        for f in self.files:
            abs_path = self.repo.repo_path / f
            content = abs_path.read_text()
            files_content.append(f"--- {f} ---\n{content}\n")
        
        if files_content:
            messages.append({
                "role": "system",
                "content": "Current files:\n\n" + "\n".join(files_content),
            })
        
        # Add history
        messages.extend(self.history)
        
        # Add current message
        messages.append({"role": "user", "content": user_message})
        
        return messages
    
    def _apply_edits(self, response: str) -> list[str]:
        """Parse and apply edits from LLM response."""
        edits = find_edits(response, self.files)
        applied = []
        
        for filename, original, updated in edits:
            abs_path = self.repo.repo_path / filename
            
            if not abs_path.exists():
                if not original.strip():
                    # Creating new file
                    abs_path.parent.mkdir(parents=True, exist_ok=True)
                    abs_path.write_text(updated)
                    applied.append(filename)
                    print(f"✓ Created {filename}")
                    continue
                else:
                    print(f"✗ File not found: {filename}")
                    continue
            
            content = abs_path.read_text()
            new_content = apply_edit(filename, content, original, updated)
            
            if new_content is not None:
                abs_path.write_text(new_content)
                applied.append(filename)
                print(f"✓ Updated {filename}")
            else:
                print(f"✗ Failed to apply edit to {filename}")
        
        return applied
    
    def run(self, user_message: str) -> str:
        """Process a user message and return the response."""
        # Build messages and call LLM
        messages = self._build_messages(user_message)
        print("\n🤖 Mikka:\n")
        response = self.llm.chat(messages)
        
        # Apply edits
        print("\n📝 Applying edits...")
        applied = self._apply_edits(response)
        
        # Auto-commit if changes were made
        if applied and self.repo.has_changes():
            self.repo.add(*applied)
            commit_msg = f"mikka: {user_message[:50]}..."
            self.repo.commit(commit_msg)
            print(f"\n✓ Committed: {commit_msg}")
        
        # Update history
        self.history.append({"role": "user", "content": user_message})
        self.history.append({"role": "assistant", "content": response})
        
        return response
    
    def chat(self):
        """Interactive chat loop."""
        print("🎨 Mikka - Minimal Coding Agent")
        print(f"Repository: {self.repo.repo_path}")
        print("Type 'exit' to quit, 'add <file>' to add files\n")
        
        while True:
            try:
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() == "exit":
                    break
                
                if user_input.startswith("add "):
                    file_path = user_input[4:].strip()
                    try:
                        self.add_file(file_path)
                        print(f"✓ Added {file_path}")
                    except FileNotFoundError as e:
                        print(f"✗ {e}")
                    continue
                
                if user_input.startswith("files"):
                    if self.files:
                        print("Files in conversation:")
                        for f in self.files:
                            print(f"  - {f}")
                    else:
                        print("No files added yet. Use 'add <file>' to add files.")
                    continue
                
                if not self.files:
                    print("⚠️  No files added. Use 'add <file>' first.")
                    continue
                
                self.run(user_input)
                
            except KeyboardInterrupt:
                print("\n")
                continue
            except EOFError:
                break
        
        print("\nGoodbye!")
