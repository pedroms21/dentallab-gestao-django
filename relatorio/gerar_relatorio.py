# Gera o relatório da Ficha 8 em PDF.
#
#   python relatorio/gerar_relatorio.py
#
# 1. Lê relatorio/modelo.html (o texto do relatório, que se pode editar à vontade).
# 2. Substitui cada marca {{PROVA:nome.txt}} pelo ficheiro com esse nome em relatorio/provas/.
# 3. Imprime o resultado para relatorio/Relatorio_Ficha8_ABD.pdf com o Microsoft Edge.
import html
import re
import subprocess
from pathlib import Path

RELATORIO = Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def prova(nome):
    """Devolve o ficheiro de provas/ como um bloco <pre> (com os caracteres especiais escapados)."""
    texto = (RELATORIO / "provas" / nome).read_text(encoding="utf-8")
    return f'<pre>{html.escape(texto.rstrip())}</pre>'


def main():
    texto = (RELATORIO / "modelo.html").read_text(encoding="utf-8")
    texto = re.sub(r"\{\{PROVA:([^}]+)\}\}", lambda m: prova(m.group(1)), texto)

    # o Edge imprime a partir de um ficheiro HTML; depois de criar o PDF, este é apagado
    saida_html = RELATORIO / "relatorio.html"
    saida_html.write_text(texto, encoding="utf-8")

    saida_pdf = RELATORIO / "Relatorio_Ficha8_ABD.pdf"
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={saida_pdf}", saida_html.as_uri()], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    saida_html.unlink()
    print("Criado:", saida_pdf)


if __name__ == "__main__":
    main()
