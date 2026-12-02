"""
Caminhos e utilidades compartilhados pelos scripts de apoio do SIGIC.

Todo script desta pasta faz "import comum" antes de "import codigo_fonte":
este módulo coloca a raiz do projeto no sys.path, então os scripts funcionam
de qualquer pasta (python3 arquivos_auxiliares/scripts/<script>.py).
"""
import os
import subprocess
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
AUXILIARES = os.path.dirname(SCRIPTS)
RAIZ = os.path.dirname(AUXILIARES)

PASTA_PDF = os.path.join(AUXILIARES, "pdf")          # HTML e CSS de origem dos PDFs
PASTA_PAINEL = os.path.join(AUXILIARES, "painel")    # painel interativo (bônus)
PASTA_TESTES = os.path.join(RAIZ, "testes")

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)


def ler_texto(caminho):
    with open(caminho, encoding="utf-8") as arquivo:
        return arquivo.read()


def gravar_texto(caminho, texto):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(texto)


def gerar_pdf(html, nome):
    """Grava pdf/<nome>.html e imprime <nome>.pdf na raiz com o Chrome headless."""
    caminho_html = os.path.join(PASTA_PDF, nome + ".html")
    caminho_pdf = os.path.join(RAIZ, nome + ".pdf")
    gravar_texto(caminho_html, html)
    print(f"HTML: {caminho_html}")
    if not os.path.exists(CHROME):
        print("Chrome não encontrado: abra o HTML no navegador e use Imprimir > Salvar como PDF.")
        return
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={caminho_pdf}", "file://" + caminho_html],
                   check=True, capture_output=True)
    print(f"PDF:  {caminho_pdf}")
