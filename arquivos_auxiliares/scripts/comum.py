"""
Caminhos e utilidades compartilhados pelos scripts de apoio do SIGIC.

Todo script desta pasta faz "import comum" antes de "import codigo_fonte":
este módulo coloca a raiz do projeto no sys.path, então os scripts funcionam
de qualquer pasta (python3 arquivos_auxiliares/scripts/<script>.py).
"""
import os
import subprocess
import sys
import tempfile

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
AUXILIARES = os.path.dirname(SCRIPTS)
RAIZ = os.path.dirname(AUXILIARES)

PASTA_ESTILOS_PDF = os.path.join(AUXILIARES, "estilos_pdf")  # CSS de cada PDF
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
    """Imprime <nome>.pdf na raiz do projeto com o Chrome headless.

    O HTML é só uma etapa intermediária (o Chrome "imprime" HTML em PDF):
    ele é gravado numa pasta temporária, apagada logo depois.
    """
    caminho_pdf = os.path.join(RAIZ, nome + ".pdf")
    if not os.path.exists(CHROME):
        caminho_html = os.path.join(tempfile.gettempdir(), nome + ".html")
        gravar_texto(caminho_html, html)
        print(f"Chrome não encontrado: abra {caminho_html} no navegador e use Imprimir > Salvar como PDF.")
        return
    with tempfile.TemporaryDirectory() as pasta:
        caminho_html = os.path.join(pasta, nome + ".html")
        gravar_texto(caminho_html, html)
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={caminho_pdf}", "file://" + caminho_html],
                       check=True, capture_output=True)
    print(f"PDF: {caminho_pdf}")
