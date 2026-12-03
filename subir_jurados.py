"""Sobe os 7 jurados A2A (um processo por jurado, portas 8001-8007). Ctrl+C encerra todos.
Uso: CENARIO=A python subir_jurados.py   (A homogêneo, B heterogêneo, C misto)"""
import os
import subprocess
import sys
import time
from jurado import todos
from llm import CENARIO

procs = []
print(f"cenário {CENARIO}")
for cfg in todos():
    env = {**os.environ, "JURADO": cfg["nome"], "CENARIO": CENARIO}
    procs.append(subprocess.Popen([sys.executable, "jurado.py"], env=env))
    print(f"{cfg['nome']:10s} http://127.0.0.1:{cfg['porta']}  modelo={cfg['modelo']}"
          + ("  (perfil incompleto)" if cfg["incompleto"] else ""))
try:
    while all(p.poll() is None for p in procs):
        time.sleep(1)
finally:
    for p in procs:
        p.terminate()
