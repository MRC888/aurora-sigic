"""
Refaz TUDO o que sai do código, na ordem certa: exemplos do menu, os dois
PDFs e os dados do painel. Rode depois de mudar qualquer dado em codigo_fonte.py.

Para rodar (na pasta do projeto):  python3 arquivos_auxiliares/scripts/gerar_tudo.py
"""
import os
import subprocess
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
GERADORES = ["gerar_exemplos.py", "gerar_diagrama.py", "gerar_documentacao.py", "gerar_painel.py"]

if __name__ == "__main__":
    for script in GERADORES:
        print(f"== {script}")
        subprocess.run([sys.executable, os.path.join(SCRIPTS, script)], check=True)
