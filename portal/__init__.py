"""Código que monta as seções do portal a partir dos repositórios de origem.

Regra: o portal não guarda cópia editável de caderno nem de script de outro repositório. A cada
build, `docs/source/conf.py` chama os montadores daqui, que leem o repositório de origem e
escrevem as páginas geradas (no .gitignore). Corrigir um caderno é corrigi-lo na origem.

- `fontes.py`: onde achar cada repositório de origem e de que commit o site foi gerado;
- `scripts_para_cadernos.py`: converte um script .py num caderno .ipynb de leitura, por função;
- `derretimento_basal.py`: monta a seção do `thwaites-basal-melt-icesat2`.
"""
