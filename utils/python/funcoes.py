"""
Funções auxiliares de formatação.
"""
import pandas as pd
from pathlib import Path


def texto_r(valor):
    """Vazio vira 'NA' e float vira integer."""
    if pd.isna(valor):
        return 'NA'
    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor))
    return str(valor)


def formatar_num(serie):
    """Por exemplo, 1234567 vira '1.234.567', e alinha os valores à direita."""
    textos = serie.map(lambda valor: 'NA' if pd.isna(valor)
                       else f'{valor:,.0f}'.replace(',', '.'))
    textos = textos.str.rjust(textos.str.len().max())
    textos = textos.str.replace(r' *(-*\d+.+)', r'\1', regex=True)
    return textos.where(serie.notna(), '')


def formatar_num_tabela(serie):
    """Sem alinhamento à direita quando nenhum valor tem ponto de milhar."""
    textos = formatar_num(serie).where(serie.notna(), '')
    return textos if textos.str.contains('.', regex=False).any() else textos.str.strip()


def formatar_num_contabil(serie):
    """
    Como formatar_num, com os negativos entre parênteses: -1.234 vira '(1.234)'.
    """
    return formatar_num(serie).str.replace(r' *-(\d.+)', r'(\1)', regex=True)


def formatar_percentual(serie):
    """Por exemplo, 12.3456 vira '12,35'."""
    return serie.map(lambda valor: f'{round(valor, 2) + 0:.2f}'.replace('.', ','))


def nat(receita_cod, *naturezas):
    """
    Testa se o código da receita começa com alguma das naturezas.
    Naturezas negativas são excluídas: nat(codigos, 1, 9, -91) pega 1 e 9 menos 91.
    """
    incluir = tuple(str(natureza) for natureza in naturezas if natureza > 0)
    excluir = tuple(str(-natureza) for natureza in naturezas if natureza < 0)
    return receita_cod.str.startswith(incluir) & ~receita_cod.str.startswith(excluir)


def le_tabela(caminho):
    """
    Lê como texto, sem converter vazios, uma tabela gravada por escreve_tabela.
    """
    return pd.read_csv(caminho, sep='\t', dtype=str, keep_default_na=False)


def escreve_tabela(tabela, caminho):
    linhas = ['\t'.join(tabela.columns)]
    for linha in tabela.itertuples(index=False):
        linhas.append('\t'.join('' if pd.isna(valor) else texto_r(valor) for valor in linha))
    Path(caminho).write_text('\n'.join(linhas) + '\n', encoding='utf-8')
