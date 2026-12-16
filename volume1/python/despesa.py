"""
Tabelas do volume 1 a partir de orcamento_despesa.csv:
- T4: DEMONSTRATIVO DA DESPESA POR UNIDADE ORÇAMENTÁRIA SEGUNDO OS GRUPOS DE DESPESA
- T5: DEMONSTRATIVO CONSOLIDADO DA CATEGORIA DE PESSOAL POR UNIDADE ORÇAMENTÁRIA
- T12: DEMONSTRATIVO DA EVOLUÇÃO DA DESPESA POR CATEGORIA ECONÔMICA
- T13: DEMONSTRATIVO CONSOLIDADO DA DESPESA
- T14: DEMONSTRATIVO DA DESPESA POR FUNÇÃO, SUBFUNÇÃO E PROGRAMA CONFORME O VÍNCULO COM OS RECURSOS
- T15: PROGRAMA DE TRABALHO DO GOVERNO
- T17: DEMONSTRATIVO DA APLICAÇÃO DE RECURSOS EM PROGRAMAS DE SAÚDE E INVESTIMENTO EM TRANSPORTE
- T23: DEMONSTRATIVO DO SERVIÇO DA DÍVIDA PÚBLICA
- T28B: DESPESA PREVISTA E REALIZADA NO EXERCÍCIO DOS PROGRAMAS FINANCIADOS COM RECURSOS DA UNIÃO
- T28D: DESPESA PREVISTA NA LOA DOS PROGRAMAS FINANCIADOS COM RECURSOS DA UNIÃO
"""
import sys
import unicodedata
import pandas as pd

from utils.python.formata_texto import corrige_caracteres_especiais
from utils.python.funcoes import escreve_tabela, formatar_num, formatar_num_contabil, formatar_percentual

GRUPOS = {1: 'pessoal', 2: 'juros', 3: 'outras', 4: 'investimentos', 5: 'inversoes', 6: 'amort', 9: 'reserva'}
CATEGORIAS = {3: 'DESPESAS CORRENTES', 4: 'DESPESAS DE CAPITAL', 9: 'RESERVA DE CONTIGÊNCIA'}
NIVEIS = ['funcao_cod', 'subfuncao_cod', 'programa_cod']

# Parâmetros do T14
REC_ORDINARIOS = [10, 11, 12, 15, 18, 19]
REC_DIRETAMENTE_ARRECADADOS = [60, 61]

# Parâmetros do T23
ACOES_DIVIDA_INTERNA = [7886, 7030, 7043, 7658, 7003]
ACOES_DIVIDA_EXTERNA = [7896]

# Parâmetros do T28
FONTES_UNIAO = [1, 2, 3, 4, 5, 6, 7, 8, 16, 17, 21, 22, 24, 36, 37, 38, 56, 57,
                62, 63, 64, 65, 73, 84, 85, 86, 87, 88, 92, 93, 97, 98]
FONTES_EXCLUIR = [22, 84, 85, 86, 87, 88]
FONTES_RELATORIO = [str(fonte) for fonte in FONTES_UNIAO if fonte not in FONTES_EXCLUIR]
FONTES_CONSIDERADAS = ', '.join(FONTES_RELATORIO[:-1]) + ' e ' + FONTES_RELATORIO[-1]
MES = 8
MES_EXECUTADO = {8: 'Agosto', 9: 'Setembro'}[MES]


def gera_t4(despesa, caminho):
    tabela = despesa.groupby(['uo_cod', 'uo_nome', 'uo_sigla', 'grupo_cod'])['vlr_loa_desp'].sum()
    tabela = tabela.unstack(fill_value=0).reindex(columns=list(GRUPOS), fill_value=0)
    tabela = tabela.rename(columns=GRUPOS).reset_index().sort_values(['uo_nome', 'uo_sigla'], kind='stable')
    tabela['total'] = tabela[list(GRUPOS.values())].sum(axis=1)

    total = tabela[list(GRUPOS.values()) + ['total']].sum().to_dict() | {'uo_nome': 'TOTAL'}
    tabela = pd.concat([tabela, pd.DataFrame([total])], ignore_index=True)
    colunas = list(GRUPOS.values()) + ['total']
    tabela[colunas] = tabela[colunas].apply(formatar_num)

    escreve_tabela(tabela[['uo_nome', 'uo_sigla'] + colunas], caminho)


def gera_t5(despesa, pessoal, caminho):
    # Terceirizado sempre zerado, como no R
    classificacoes = {'PESSOAL ATIVO': 'ativo', 'PESSOAL INATIVO': 'inativo'}
    tabela = pessoal[pessoal['pessoal_classificacao'].isin(classificacoes)]
    tabela = tabela.groupby(['uo_cod', 'pessoal_classificacao'])['pessoal_quantidade'].sum()
    tabela = tabela.unstack(fill_value=0).reindex(columns=list(classificacoes), fill_value=0)
    tabela = tabela.rename(columns=classificacoes).assign(terceirizado=0)

    uos = despesa[['uo_cod', 'uo_nome', 'uo_sigla']].drop_duplicates()
    tabela = uos.merge(tabela, left_on='uo_cod', right_index=True)

    if (tabela['uo_cod'] == '4291').any():
        print('Warning: V1_Tabela5_DEMONSTRATIVO_CONSOLIDADO_CATEGORIA_PESSOAL: 4291 FUNDO ESTADUAL DE SAÚDE '
              '(UO) será considerado como 1.32.0 - SECRETARIA DE ESTADO DE SAÚDE - SES (Órgão)',
              file=sys.stderr)
        tabela.loc[tabela['uo_cod'] == '4291', ['uo_nome', 'uo_sigla']] = ['SECRETARIA DE ESTADO DE SAÚDE', 'SES']

    tabela = tabela.sort_values(['uo_nome', 'uo_sigla'], kind='stable')
    colunas = ['ativo', 'inativo', 'terceirizado']
    tabela['total'] = tabela[colunas].sum(axis=1)

    # O total geral fica vazio, como no R
    total = tabela[colunas].sum().to_dict() | {'uo_nome': 'TOTAL'}
    tabela = pd.concat([tabela, pd.DataFrame([total])], ignore_index=True)
    tabela[colunas + ['total']] = tabela[colunas + ['total']].apply(formatar_num)

    escreve_tabela(tabela[['uo_nome', 'uo_sigla'] + colunas + ['total']], caminho)


def gera_t12(despesa, orcada, executada, caminho):
    colunas = ['ano', 'categoria_cod', 'grupo_cod', 'modalidade_cod', 'valor']
    categorias = executada['grupo_cod'].map({1: 3, 2: 3, 3: 3, 4: 4, 5: 4, 6: 4}).fillna(9)
    base = pd.concat([
        executada.assign(categoria_cod=categorias.astype(int)).rename(columns={'vlr_empenhado': 'valor'})[colunas],
        orcada.rename(columns={'vlr_loa_desp': 'valor'})[colunas],
        despesa.assign(ano=despesa['ano'].astype(int)).rename(columns={'vlr_loa_desp': 'valor'})[colunas],
    ])
    base = base[base['modalidade_cod'] != 91]

    categoria = base.groupby(['ano', 'categoria_cod'], as_index=False)['valor'].sum()
    categoria['ordem'] = categoria['categoria_cod'] * 10
    categoria['espec'] = categoria['categoria_cod'].map(CATEGORIAS).fillna('IGN')

    grupo = base.groupby(['ano', 'categoria_cod', 'grupo_cod'], as_index=False)['valor'].sum()
    grupo['ordem'] = grupo['categoria_cod'].astype(str) + grupo['grupo_cod'].astype(str)
    grupo['ordem'] = grupo['ordem'].astype(int)
    grupos = despesa.drop_duplicates('grupo_cod').set_index('grupo_cod')['grupo_desc']
    grupo['espec'] = grupo['grupo_cod'].map(grupos)

    total = base.groupby('ano', as_index=False)['valor'].sum().assign(ordem=100, espec='TOTAL')

    tabela = pd.concat([categoria, grupo, total])
    tabela = tabela.pivot_table(index=['ordem', 'espec'], columns='ano', values='valor', aggfunc='sum', fill_value=0)
    tabela = tabela.reset_index()
    tabela = tabela[tabela['ordem'] != 99]
    tabela['espec'] = corrige_caracteres_especiais(tabela['espec'])

    colunas = ['ordem', 'espec']
    total = tabela.iloc[-1]
    for ano in sorted(base['ano'].unique()):
        tabela[f'vl_{ano}'] = formatar_num_contabil(tabela[ano])
        tabela[f'perc_{ano}'] = formatar_percentual(tabela[ano] * 100 / total[ano])
        colunas += [f'vl_{ano}', f'perc_{ano}']

    escreve_tabela(tabela[colunas], caminho)


def gera_t13(despesa, caminho):
    base = despesa[despesa['modalidade_cod'] != 91].assign(recurso='outras')
    base.loc[base['fonte_cod'].isin([10, 11, 12, 15, 19]), 'recurso'] = 'tesouro'

    categoria = base.groupby(['categoria_cod', 'recurso'], as_index=False)['vlr_loa_desp'].sum()
    categoria['ordem'] = categoria['categoria_cod'] * 10
    categoria['espec'] = categoria['categoria_cod'].map(CATEGORIAS).fillna('IGN')

    grupo = base.groupby(['categoria_cod', 'grupo_cod', 'grupo_desc', 'recurso'], as_index=False)
    grupo = grupo['vlr_loa_desp'].sum()
    grupo['ordem'] = (grupo['categoria_cod'].astype(str) + grupo['grupo_cod'].astype(str)).astype(int)
    grupo['espec'] = grupo['grupo_desc']

    total = base.groupby('recurso', as_index=False)['vlr_loa_desp'].sum().assign(ordem=100, espec='TOTAL')

    tabela = pd.concat([categoria, grupo, total])
    tabela = tabela.pivot_table(index=['ordem', 'espec'], columns='recurso', values='vlr_loa_desp',
                                aggfunc='sum', fill_value=0)
    tabela = tabela.reindex(columns=['tesouro', 'outras'], fill_value=0).reset_index()
    tabela = tabela[tabela['ordem'] != 99]
    tabela['total'] = tabela['outras'] + tabela['tesouro']
    for coluna in ['tesouro', 'outras', 'total']:
        tabela[coluna] = formatar_num_contabil(tabela[coluna])

    escreve_tabela(tabela[['ordem', 'espec', 'tesouro', 'outras', 'total']], caminho)


def soma_niveis(despesa, coluna):
    """Soma por função, subfunção e programa, com os valores abertos pelas categorias de coluna"""
    partes = []
    for nivel, descricao in [(1, 'funcao_desc'), (2, 'subfuncao_desc'), (3, 'programa_desc')]:
        soma = despesa.groupby(NIVEIS[:nivel] + [descricao, coluna], as_index=False)['vlr_loa_desp'].sum()
        partes.append(soma.rename(columns={descricao: 'especificacao'}))

    tabela = pd.concat(partes)
    tabela[NIVEIS] = tabela[NIVEIS].fillna(0)
    tabela = tabela.pivot_table(index=NIVEIS + ['especificacao'], columns=coluna, values='vlr_loa_desp',
                                aggfunc='sum', fill_value=0)
    return tabela.reset_index()


def finaliza_niveis(tabela, colunas, caminho):
    tabela['total'] = tabela[colunas].sum(axis=1)
    funcao = (tabela['subfuncao_cod'] == 0) & (tabela['programa_cod'] == 0)
    total = tabela.loc[funcao, colunas + ['total']].sum().to_dict()
    total |= {'funcao_cod': 100, 'subfuncao_cod': 0, 'programa_cod': 0, 'especificacao': 'TOTAL'}
    tabela = pd.concat([tabela, pd.DataFrame([total])], ignore_index=True)
    tabela = tabela.sort_values(NIVEIS, kind='stable')

    tabela[NIVEIS[1:]] = tabela[NIVEIS[1:]].where(tabela[NIVEIS[1:]] != 0)
    tabela[colunas + ['total']] = tabela[colunas + ['total']].apply(formatar_num)

    escreve_tabela(tabela[NIVEIS + ['especificacao'] + colunas + ['total']], caminho)


def gera_t14(despesa, caminho):
    base = despesa.assign(recurso='vinculados')
    base.loc[base['fonte_cod'].isin(REC_ORDINARIOS), 'recurso'] = 'ordinarios'
    base.loc[base['fonte_cod'].isin(REC_DIRETAMENTE_ARRECADADOS), 'recurso'] = 'arrecadados'

    colunas = ['ordinarios', 'vinculados', 'arrecadados']
    tabela = soma_niveis(base, 'recurso')
    finaliza_niveis(tabela.reindex(columns=NIVEIS + ['especificacao'] + colunas, fill_value=0),
                    colunas, caminho)


def gera_t15(despesa, caminho):
    base = despesa.assign(grupo=despesa['grupo_cod'].map(GRUPOS))
    colunas = list(GRUPOS.values())
    tabela = soma_niveis(base, 'grupo')
    finaliza_niveis(tabela.reindex(columns=NIVEIS + ['especificacao'] + colunas, fill_value=0),
                    colunas, caminho)


def gera_t17(despesa, caminho):
    saude = despesa[despesa['funcao_cod'] == 10]
    saude = saude.groupby(saude['uo_cod'] + '.10').agg(
        uo_nome=('uo_nome', 'first'), uo_sigla=('uo_sigla', 'first'), valor=('vlr_loa_desp', 'sum'))

    transporte = despesa[(despesa['funcao_cod'] == 26) & despesa['grupo_cod'].isin([4, 5])]
    transporte = transporte.groupby(transporte['uo_cod'] + '.26').agg(
        uo_nome=('uo_nome', 'first'), uo_sigla=('uo_sigla', 'first'), valor=('vlr_loa_desp', 'sum'))

    parte_a = pd.DataFrame([{'espec': 'A. PROGRAMA DE SAÚDE', 'valor': saude['valor'].sum()}])
    parte_b = pd.DataFrame([{'espec': 'B. INVESTIMENTO EM TRANSPORTES E SISTEMA VIÁRIO',
                             'valor': transporte['valor'].sum()}])
    tabela = pd.concat([parte_a, saude.sort_index().reset_index(names='cod'),
                        parte_b, transporte.sort_index().reset_index(names='cod')], ignore_index=True)
    tabela['valor'] = formatar_num(tabela['valor'])

    aplicacao = round(parte_a['valor'].iloc[0] / parte_b['valor'].iloc[0], 2)
    parte_c = {'espec': 'C - APLICAÇÃO DOS RECURSOS EM PROGRAMAS DE SAÚDE EM RELAÇÃO AOS INVESTIMENTOS EM '
                        'TRANSPORTE E SISTEMA VIÁRIO (A/B)',
               'valor': format(aplicacao, ',.7g').replace(',', '_').replace('.', ',').replace('_', '.')}
    tabela = pd.concat([tabela, pd.DataFrame([parte_c])], ignore_index=True)

    escreve_tabela(tabela[['cod', 'espec', 'uo_nome', 'uo_sigla', 'valor']], caminho)


def gera_t23(despesa, caminho):
    linhas = []
    for espec, acoes in [('INTERNA', ACOES_DIVIDA_INTERNA), ('EXTERNA', ACOES_DIVIDA_EXTERNA)]:
        divida = despesa[despesa['acao_cod'].isin(acoes)]
        linhas.append({'espec': espec,
                       'principal': divida.loc[divida['grupo_cod'] == 6, 'vlr_loa_desp'].sum(),
                       'acessorio': divida.loc[divida['grupo_cod'] == 2, 'vlr_loa_desp'].sum()})
    tabela = pd.DataFrame(linhas)
    tabela.loc[len(tabela)] = ['TOTAL', tabela['principal'].sum(), tabela['acessorio'].sum()]
    tabela['total'] = tabela['principal'] + tabela['acessorio']
    tabela[['principal', 'acessorio', 'total']] = tabela[['principal', 'acessorio', 'total']].apply(formatar_num)

    escreve_tabela(tabela, caminho)


def gera_t28d(despesa, caminho):
    tabela = despesa[despesa['fonte_cod'].isin(FONTES_UNIAO)]
    chave = ['uo_cod', 'uo_sigla', 'programa_cod', 'programa_desc']
    tabela = tabela.groupby(chave, as_index=False)['vlr_loa_desp'].sum()
    tabela = tabela.sort_values(['uo_cod', 'programa_cod'], key=lambda coluna: coluna.astype(int), kind='stable')

    total = {'uo_sigla': 'TOTAL', 'programa_desc': 'TOTAL', 'vlr_loa_desp': tabela['vlr_loa_desp'].sum()}
    tabela = pd.concat([tabela, pd.DataFrame([total])], ignore_index=True)
    tabela['vlr_loa_desp'] = formatar_num(tabela['vlr_loa_desp'])

    tabela['fonte_exec'] = ''
    tabela.loc[0, 'fonte_exec'] = FONTES_CONSIDERADAS

    escreve_tabela(tabela[['uo_cod', 'programa_cod', 'programa_desc', 'uo_sigla', 'vlr_loa_desp', 'fonte_exec']], caminho)


def gera_t28b(orcada, executada, caminho):
    siglas = orcada.drop_duplicates('uo_cod').set_index('uo_cod')['uo_sigla']
    programas = orcada.drop_duplicates('programa_cod').set_index('programa_cod')['programa_desc']

    chave = ['ano', 'uo_cod', 'programa_cod']
    orcada = orcada[orcada['fonte_cod'].isin(FONTES_UNIAO)]
    orcada = orcada.groupby(chave, as_index=False)['vlr_loa_desp'].sum()

    executada = executada[executada['fonte_cod'].isin(FONTES_UNIAO) & (executada['mes_cod'] <= MES)]
    executada = executada.groupby(chave, as_index=False)['vlr_liquidado'].sum().round()

    tabela = orcada.merge(executada, how='outer').fillna(0)
    tabela['uo_sigla'] = tabela['uo_cod'].map(siglas)
    tabela['programa_desc'] = tabela['programa_cod'].map(programas)

    valores = ['vlr_loa_desp', 'vlr_liquidado']
    total = tabela[valores].sum().to_dict() | {'uo_sigla': 'TOTAL', 'programa_desc': 'TOTAL'}
    tabela = pd.concat([tabela, pd.DataFrame([total])], ignore_index=True)
    tabela['programa_desc'] = corrige_caracteres_especiais(tabela['programa_desc'])
    tabela[valores] = tabela[valores].apply(formatar_num)

    tabela[['mes', 'fonte_exec']] = ''
    tabela.loc[0, ['mes', 'fonte_exec']] = [MES_EXECUTADO, FONTES_CONSIDERADAS]

    colunas = ['ano', 'uo_cod', 'uo_sigla', 'programa_cod', 'programa_desc']
    escreve_tabela(tabela[colunas + valores + ['mes', 'fonte_exec']], caminho)
