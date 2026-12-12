from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
required = (
    "README.md", "README.pt-BR.md", "LICENSE", "SECURITY.md",
    "CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "AGENTS.md", "ROADMAP.md",
    "docs/pt-BR/security.md", "docs/pt-BR/contributing.md",
    "docs/pt-BR/roadmap.md", "docs/en/repository-security.md",
    "docs/pt-BR/repository-security.md",
)
missing = [name for name in required if not (ROOT / name).is_file()
           or not (ROOT / name).stat().st_size]
if missing:
    raise SystemExit("Missing or empty foundation files: " + ", ".join(missing))
print("Foundation files present.")
