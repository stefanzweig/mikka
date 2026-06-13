"""Edit parsing and application - the core of the agent."""

import re
from pathlib import Path
from difflib import SequenceMatcher


# SEARCH/REPLACE block format
HEAD = r"^<{5,9} SEARCH>?\s*$"
DIVIDER = r"^={5,9}\s*$"
UPDATED = r"^>{5,9} REPLACE\s*$"

SEPARATORS = "|".join([HEAD, DIVIDER, UPDATED])
SPLIT_RE = re.compile(r"^((?:" + SEPARATORS + r")[ ]*\n)", re.MULTILINE | re.DOTALL)


def find_edits(content: str, valid_files: list[str] = None) -> list[tuple[str, str, str]]:
    """
    Parse SEARCH/REPLACE blocks from LLM output.
    
    Returns list of (filename, original_text, updated_text) tuples.
    """
    lines = content.splitlines(keepends=True)
    edits = []
    i = 0
    current_filename = None
    
    head_re = re.compile(HEAD)
    divider_re = re.compile(DIVIDER)
    updated_re = re.compile(UPDATED)
    
    while i < len(lines):
        line = lines[i]
        
        if head_re.match(line.strip()):
            try:
                # Find filename from preceding lines
                filename = _find_filename(lines[max(0, i-3):i], valid_files)
                if not filename:
                    filename = current_filename
                if not filename:
                    i += 1
                    continue
                
                current_filename = filename
                
                # Collect SEARCH block
                original_lines = []
                i += 1
                while i < len(lines) and not divider_re.match(lines[i].strip()):
                    original_lines.append(lines[i])
                    i += 1
                
                if i >= len(lines):
                    break
                
                # Collect REPLACE block
                updated_lines = []
                i += 1
                while i < len(lines) and not updated_re.match(lines[i].strip()):
                    updated_lines.append(lines[i])
                    i += 1
                
                original = "".join(original_lines)
                updated = "".join(updated_lines)
                edits.append((filename, original, updated))
                
            except Exception:
                pass
        
        i += 1
    
    return edits


def _find_filename(lines: list[str], valid_files: list[str] = None) -> str | None:
    """Extract filename from lines preceding a SEARCH block."""
    for line in reversed(lines):
        line = line.strip()
        # Remove code fences
        if line.startswith("```"):
            line = line[3:].strip()
        # Check if it looks like a filename
        if line and ("." in line or "/" in line):
            line = line.rstrip(":")
            line = line.strip("`*")
            if valid_files:
                # Try exact match first
                if line in valid_files:
                    return line
                # Try basename match
                for f in valid_files:
                    if Path(f).name == line:
                        return f
            return line
    return None


def apply_edit(file_path: str, content: str, original: str, updated: str) -> str | None:
    """
    Apply a single edit to file content.
    
    Returns updated content, or None if edit failed.
    """
    # Try exact match first
    if original in content:
        return content.replace(original, updated, 1)
    
    # Try with whitespace flexibility
    result = _apply_with_whitespace_flex(content, original, updated)
    if result:
        return result
    
    # Try fuzzy match
    result = _apply_fuzzy_match(content, original, updated)
    if result:
        return result
    
    return None


def _apply_with_whitespace_flex(content: str, original: str, updated: str) -> str | None:
    """Try to match with flexible leading whitespace."""
    orig_lines = original.splitlines(keepends=True)
    upd_lines = updated.splitlines(keepends=True)
    content_lines = content.splitlines(keepends=True)
    
    # Calculate minimum leading whitespace
    orig_stripped = [l.lstrip() for l in orig_lines if l.strip()]
    
    for i in range(len(content_lines) - len(orig_lines) + 1):
        chunk = content_lines[i:i+len(orig_lines)]
        chunk_stripped = [l.lstrip() for l in chunk if l.strip()]
        
        if orig_stripped == chunk_stripped:
            # Match found, calculate whitespace offset
            if chunk and chunk[0].strip():
                offset = chunk[0][:len(chunk[0]) - len(chunk[0].lstrip())]
                upd_with_offset = [offset + l if l.strip() else l for l in upd_lines]
            else:
                upd_with_offset = upd_lines
            
            new_content = "".join(
                content_lines[:i] + upd_with_offset + content_lines[i+len(orig_lines):]
            )
            return new_content
    
    return None


def _apply_fuzzy_match(content: str, original: str, updated: str, threshold: float = 0.8) -> str | None:
    """Try fuzzy matching for imperfect edits."""
    orig_lines = original.splitlines(keepends=True)
    upd_lines = updated.splitlines(keepends=True)
    content_lines = content.splitlines(keepends=True)
    
    best_ratio = 0
    best_start = -1
    
    for i in range(len(content_lines) - len(orig_lines) + 1):
        chunk = "".join(content_lines[i:i+len(orig_lines)])
        ratio = SequenceMatcher(None, chunk, original).ratio()
        if ratio > best_ratio:
            best_ratio = ratio
            best_start = i
    
    if best_ratio >= threshold and best_start >= 0:
        new_content = "".join(
            content_lines[:best_start] + upd_lines + content_lines[best_start+len(orig_lines):]
        )
        return new_content
    
    return None
