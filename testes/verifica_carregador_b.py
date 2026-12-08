# -*- coding: utf-8 -*-
# Declara a codificação UTF-8, para aceitar acentos nas mensagens.

"""
Projeto B, sessão 1: verifica IDs de texto e a leitura de aperiódicas e
esporádicas no carregador. É chamado por testes/rodar_todos.py, mas também
roda sozinho:
    /opt/homebrew/bin/python3.13 testes/verifica_carregador_b.py
"""
# Docstring do módulo: o que este arquivo verifica e como rodar.

import os
# Montar os caminhos dos arquivos de teste.
import sys
# Ajustar o caminho de importação.

PASTA_TESTES = os.path.dirname(os.path.abspath(__file__))
# Pasta testes/, onde estão os .cfg usados aqui.
sys.path.insert(0, os.path.dirname(PASTA_TESTES))
# Pasta do projeto no caminho de importação, para achar configuracao.py, tarefa.py etc.

from configuracao import CarregadorConfiguracao
# Leitor do arquivo de configuração, que é o que está sendo testado.
from simulador import Simulador
# Usado para confirmar que um arquivo com IDs de texto também simula até o fim.
from tarefa import chave_ordenacao_id, normalizar_id
# Funções de ID novas do Projeto B.


def _carregar(nome):
    """Atalho: carrega testes/<nome> e devolve a Configuracao."""
    return CarregadorConfiguracao().carregar(os.path.join(PASTA_TESTES, nome))


def rodar():
    """Devolve uma lista de (nome, passou, detalhe), como rodar_todos.py espera."""
    r = []
    # Lista de resultados.

    # 1) normalizar_id: número vira int, texto vira maiúsculas, caractere proibido é erro.
    ok = (normalizar_id(' 7 ') == 7 and normalizar_id('bs01') == 'BS01'
          and normalizar_id('-3') == -3)
    try:
        normalizar_id('T-1')
        # Não deveria chegar aqui: '-' no meio de texto é proibido.
        ok = False
    except ValueError:
        pass
        # Esperado: erro.
    r.append(("normalizar_id", ok, "'7'->7, 'bs01'->'BS01', 'T-1' recusado"))

    # 2) Ordem do eixo Y: números primeiro (por valor), depois textos (prefixo + número natural).
    ordem = sorted([10, 'PS02', 2, 'BS2', 'BS01', 1], key=chave_ordenacao_id)
    esperado = [1, 2, 10, 'BS01', 'BS2', 'PS02']
    r.append(("ordem dos IDs", ordem == esperado, f"{ordem}"))

    # 3) Arquivo com IDs de texto carrega, reconhece os servidores e simula até o fim.
    try:
        c = _carregar('teste_13_ids_texto.cfg')
        servidores = {t.id: t.servidor for t in c.tarefas if t.servidor}
        # Só as tarefas cujo ID é de servidor. bs01 (minúsculo no arquivo) deve virar 'BS01'.
        sim = Simulador(c.algoritmo, c.quantum, c.num_cpus, c.tarefas)
        sim.reiniciar()
        sim.executar_completo()
        # Se alguma parte ainda ordenasse int com str, daria TypeError aqui.
        ok = servidores == {'BS01': 'BS', 'PS02': 'PS', 'BS2': 'BS'}
        r.append(("teste_13 IDs de texto", ok,
                  f"servidores {servidores}; simulou até o tick {sim.historico[-1]['tick']}"))
    except Exception as erro:  # noqa: BLE001
        r.append(("teste_13 IDs de texto", False, f"ERRO: {erro}"))

    # 4) Aperiódica e esporádicas aceitas, separadas das periódicas, período guardado como veio.
    c = _carregar('teste_14_aperiodicas_esporadicas.cfg')
    periodicas = [t.id for t in c.tarefas]
    outras = {t.id: (t.tipo, t.periodo, t.chegadas) for t in c.aperiodicas}
    ok = (periodicas == [1, 2] and outras == {
        3: ('aperiodica', 0, []),
        4: ('esporadica', -5, [0, 5, 12]),
        5: ('esporadica', -4, [0, 4, 8]),   # "8,0,4" no arquivo: ordenado na leitura
    })
    r.append(("teste_14 aperiódicas/esporádicas", ok, f"periódicas {periodicas}; outras {outras}"))

    # 5) Esporádicas inválidas são recusadas uma a uma, com o motivo; a válida fica.
    c = _carregar('teste_15_esporadica_invalida.cfg')
    aceitas = [t.id for t in c.aperiodicas]
    texto_avisos = ' | '.join(c.avisos)
    ok = (aceitas == [5]
          and 'chegadas 0 e 3' in texto_avisos and 'intervalo mínimo (|período|) é 5' in texto_avisos
          and 'nenhum instante de chegada' in texto_avisos
          and "instante de chegada inválido 'abc'" in texto_avisos)
    r.append(("teste_15 intervalo mínimo violado", ok, f"aceitas {aceitas}"))

    # 6) ID repetido entre tipos diferentes (periódica 1 e aperiódica 1) continua sendo erro.
    caminho_tmp = os.path.join(PASTA_TESTES, '_tmp_id_repetido.cfg')
    with open(caminho_tmp, 'w', encoding='utf-8') as f:
        f.write("RM;1;1\n1;FF0000;0;1;5;5;\n1;00FF00;0;1;0;5;\n")
        # Arquivo temporário com o ID 1 duas vezes.
    try:
        CarregadorConfiguracao().carregar(caminho_tmp)
        r.append(("ID repetido entre tipos", False, "deveria ter recusado"))
    except ValueError as erro:
        r.append(("ID repetido entre tipos", 'duplicado' in str(erro), str(erro)))
    finally:
        os.remove(caminho_tmp)
        # Apaga o arquivo temporário, passe ou não o teste.

    return r


if __name__ == '__main__':
    # Execução direta: imprime cada resultado.
    for nome, passou, detalhe in rodar():
        print(f"[{'OK ' if passou else 'FALHOU'}] {nome}: {detalhe}")
