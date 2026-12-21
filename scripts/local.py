"""Comandos locais portáveis. Executar a partir da raiz do repositório."""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def run(*args, **kwargs):
    executable = shutil.which(args[0])
    if not executable:
        raise SystemExit(f"Instale {args[0]} e tente novamente.")
    return subprocess.run([executable, *args[1:]], check=True, **kwargs)


def settings():
    return json.loads(run("supabase", "status", "-o", "json", capture_output=True, text=True).stdout)


def setup():
    run("supabase", "start", "-x", "analytics,vector,realtime,imgproxy,edge-runtime,logflare,pooler")
    run("supabase", "migration", "up", "--local")
    path = Path(".env")
    content = path.read_text(encoding="utf-8-sig") if path.exists() else Path(".env.example").read_text()
    lines = content.splitlines()
    key = settings()["ANON_KEY"]
    for index, line in enumerate(lines):
        if line.startswith("SUPABASE_ANON_KEY="):
            if line.split("=", 1)[1] in ("", "your-anon-key-here"):
                lines[index] = "SUPABASE_ANON_KEY=" + key
            break
    else:
        lines.append("SUPABASE_ANON_KEY=" + key)
    path.write_text("\n".join(lines) + "\n", encoding="utf8")


def test():
    config = settings()
    env = {**os.environ, "SUPABASE_URL": config["API_URL"], "DATABASE_URL": config["DB_URL"],
           "SUPABASE_ANON_KEY": config["ANON_KEY"], "TEST_SERVICE_ROLE_KEY": config["SERVICE_ROLE_KEY"]}
    run(sys.executable, "-m", "pytest", "backend", "-q", env=env)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["setup", "test"])
    if parser.parse_args().action == "setup":
        setup()
    else:
        test()
