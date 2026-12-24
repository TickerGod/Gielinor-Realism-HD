#!/usr/bin/env python3
"""Static security hygiene checks; not a substitute for a full vulnerability assessment."""
from __future__ import annotations
import ast, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TOOLS=ROOT/"tools"
WORKFLOW=ROOT/".github"/"workflows"/"build-pack.yml"
BLOCKED_MODULES={"subprocess","socket","requests","urllib","http","ftplib","telnetlib","ctypes","pickle","paramiko","fabric","webbrowser"}
SECRET_PATTERNS=[
 re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"),re.compile(r"github_pat_[A-Za-z0-9_]{30,}"),
 re.compile(r"AKIA[0-9A-Z]{16}"),re.compile(r"xox[baprs]-[A-Za-z0-9-]{20,}"),
 re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]
BAD_SUFFIXES={".exe",".dll",".so",".dylib",".jar",".class",".ps1",".bat",".cmd"}
scripts=sorted(TOOLS.glob("*.py"))
assert scripts,"No Python tools found"
for path in scripts:
 tree=ast.parse(path.read_text(encoding="utf-8"),filename=str(path))
 for node in ast.walk(tree):
  mods=[]
  if isinstance(node,ast.Import): mods=[x.name.split(".")[0] for x in node.names]
  elif isinstance(node,ast.ImportFrom): mods=[(node.module or "").split(".")[0]]
  assert not (set(mods)&BLOCKED_MODULES),f"Blocked import in {path.name}: {set(mods)&BLOCKED_MODULES}"
  if isinstance(node,ast.Call):
   if isinstance(node.func,ast.Name):
    assert node.func.id not in {"eval","exec","compile"},f"Blocked dynamic call {node.func.id} in {path.name}"
   elif isinstance(node.func,ast.Attribute):
    assert node.func.attr not in {"system","popen","Popen"},f"Blocked process call {node.func.attr} in {path.name}"
assert WORKFLOW.is_file()
workflow=WORKFLOW.read_text(encoding="utf-8")
assert "pull_request:" not in workflow and "pull_request_target:" not in workflow,"Untrusted PR trigger must not run with write permissions"
assert "branches: [world-overhaul]" in workflow
assert "if: github.ref == 'refs/heads/world-overhaul'" in workflow, "Manual dispatch must be restricted to development branch"
assert 'if [ "$branch" != "world-overhaul" ]' in workflow, "Publish script must refuse other branches"
assert "permissions:" in workflow and "contents: write" in workflow, "Workflow must declare explicit write permissions"
assert "persist-credentials: false" in workflow, "Checkout must not retain the write token in git config"
assert "requirements-security.txt" in workflow, "Security scanner requirements must be tracked by CI"
assert "pip-audit" in workflow, "CI must scan installed dependencies for known vulnerabilities"
ignored_vulns = re.findall(r"--ignore-vuln\s+([A-Z0-9-]+)", workflow)
assert ignored_vulns == ["CVE-2026-137940"], f"Unexpected vulnerability exceptions: {ignored_vulns}"
scan_step = workflow.split("run: pip-audit", 1)[0].splitlines()[-4:]
scan_context = "\n".join(scan_step)
assert "ImageMath" in scan_context and "no published PyPI fix" in scan_context, "Ignored advisory needs a nearby, explicit risk rationale"
assert workflow.count("GITHUB_TOKEN:") == 1, "Write token should be scoped to the publish step only"
assert "trap 'git remote set-url origin" in workflow, "Temporary credential must be removed from git config on exit"
assert "Pack PNG/manifest mismatch" in workflow and "non-owner helper PNGs" in workflow, "Distributable PNGs must be pruned to the manifest"
for line in workflow.splitlines():
 if line.strip().startswith("uses:"):
  ref=line.strip().split("@",1)[-1].split()[0]
  assert re.fullmatch(r"[0-9a-f]{40}",ref),f"Action not pinned to full SHA: {line}"
scanned=0
for path in ROOT.rglob("*"):
 if not path.is_file() or ".git" in path.parts: continue
 assert path.suffix.lower() not in BAD_SUFFIXES,f"Unexpected executable: {path.relative_to(ROOT)}"
 if path.suffix.lower() in {".py",".yml",".yaml",".json",".md",".txt",".properties",".toml",".cfg"}:
  content=path.read_text(encoding="utf-8",errors="replace"); scanned+=1
  for pattern in SECRET_PATTERNS: assert not pattern.search(content),f"Possible credential in {path.relative_to(ROOT)}"
print(f"PASS: {len(scripts)} Python scripts parsed; no blocked imports or unsafe calls.")
print("PASS: workflow avoids PR execution, scopes the write token, and cleans temporary credentials.")
print("PASS: all GitHub Actions are pinned by full SHA.")
print("PASS: CI includes a pinned pip-audit known-vulnerability scan.")
print(f"PASS: {scanned} text files scanned for common hard-coded credential patterns.")
print("LIMIT: static checks only; not a full vulnerability scan or proof of zero vulnerabilities.")
