"""
Monta o .zip da entrega (item 2.3 do enunciado) depois de conferir tudo.

Para rodar (na pasta do projeto):  python3 arquivos_auxiliares/montar_entrega.py
Antes, crie link_video.txt na pasta do projeto com o link do YouTube ("Não listado").
O .zip é gravado em CC FIAP/Fase 4/, fora do repositório.
"""
import os
import subprocess
import sys
import zipfile

PASTA = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(PASTA)
DESTINO = os.path.join(os.path.dirname(RAIZ), "Aurora Siger - Fase 4 - SIGIC.zip")

# Arquivos da raiz que entram no .zip (os obrigatórios do enunciado + apoio).
ARQUIVOS_RAIZ = ["codigo_fonte.py", "rede_colonia.pdf", "documentacao_complementar.pdf",
                 "link_video.txt", "README.md", "testes_sigic.py"]


def conferir():
    """Devolve a lista de problemas que impedem a entrega (vazia = pode entregar)."""
    problemas = []
    for nome in ARQUIVOS_RAIZ:
        if not os.path.isfile(os.path.join(RAIZ, nome)):
            problemas.append(f"falta {nome}")
    link = os.path.join(RAIZ, "link_video.txt")
    if os.path.isfile(link):
        texto = open(link, encoding="utf-8").read().strip()
        if "youtu" not in texto:
            problemas.append("link_video.txt não tem um link do YouTube")
    testes = subprocess.run([sys.executable, "-m", "unittest", "testes_sigic"],
                            cwd=RAIZ, capture_output=True, text=True)
    if testes.returncode != 0:
        problemas.append("os testes não passaram")
    return problemas


def montar():
    with zipfile.ZipFile(DESTINO, "w", zipfile.ZIP_DEFLATED) as pacote:
        for nome in ARQUIVOS_RAIZ:
            pacote.write(os.path.join(RAIZ, nome), nome)
        for nome in sorted(os.listdir(PASTA)):
            if nome.startswith(".") or nome == "__pycache__" or nome == "log_decisoes.txt":
                continue
            pacote.write(os.path.join(PASTA, nome), "arquivos_auxiliares/" + nome)
        return pacote.namelist()


if __name__ == "__main__":
    problemas = conferir()
    if problemas:
        print("Entrega NÃO montada:")
        for problema in problemas:
            print("  - " + problema)
        sys.exit(1)
    conteudo = montar()
    print(f"Entrega montada: {DESTINO}")
    for nome in conteudo:
        print("  " + nome)
