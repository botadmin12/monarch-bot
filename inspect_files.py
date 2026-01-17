from pathlib import Path

def list_structure(startpath: str):
    """Prints the directory tree starting from startpath."""
    base_path = Path(startpath)
    
    # Define folders to ignore (keeps the output clean)
    ignore = {'.git', '__pycache__', 'venv', '.venv', 'venv77', '.vscode'}
    
    print(f"\n📂 Project Root: {base_path.resolve()}")
    print("━" * 30)

    for path in sorted(base_path.rglob('*')):
        # Skip ignored directories and their contents
        if any(part in ignore for part in path.parts):
            continue
            
        # Calculate indentation based on depth
        depth = len(path.relative_to(base_path).parts)
        spacer = '  ' * (depth - 1)
        prefix = '┗━━ ' if depth > 0 else ''
        
        # Colorize folders vs files for clarity
        label = f"📁 {path.name}/" if path.is_dir() else f"📄 {path.name}"
        print(f"{spacer}{prefix}{label}")

if __name__ == "__main__":
    # Lists everything in your current project folder
    list_structure('.')