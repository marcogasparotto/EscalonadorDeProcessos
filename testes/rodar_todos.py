# -*- coding: utf-8 -*-
# Declara a codificação UTF-8, para aceitar acentos nas mensagens.

"""
Roda TODOS os testes da pasta testes/ sem abrir janela.

Uso (dentro da pasta EscalonadorDeProcessos):
    /opt/homebrew/bin/python3.13 testes/rodar_todos.py

Parte 1 (regressão do Projeto A): carrega cada arquivo de configuração,
executa a simulação completa e confere o tick final e o número de prazos
perdidos com a tabela ESPERADO abaixo (a mesma de docs/linha-a-linha/14-testes.md).
Se algum número mudar, alguma alteração quebrou o que já funcionava.

Parte 2 (Projeto B): roda cada arquivo testes/verifica_*.py. Cada um tem uma
função rodar() que devolve uma lista de (nome_do_teste, passou, detalhe).

Termina com código 0 se tudo passou e 1 se algo falhou, para ser fácil de
usar em linha de comando.
"""
# Docstring do módulo: explica o que o script faz e como usar.

import glob
# Biblioteca padrão para listar arquivos por padrão de nome (ex.: testes/verifica_*.py).
import importlib.util
# Biblioteca padrão para carregar um arquivo .py pelo caminho, sem precisar de pacote.
import os
# Biblioteca padrão para montar caminhos de forma independente do sistema operacional.
import sys
# Biblioteca padrão: usada para acrescentar a pasta do projeto ao caminho de importação e para o código de saída.

PASTA_TESTES = os.path.dirname(os.path.abspath(__file__))
# Pasta onde este script está (testes/), qualquer que seja a pasta de onde ele foi chamado.
PASTA_PROJETO = os.path.dirname(PASTA_TESTES)
# Pasta acima (EscalonadorDeProcessos/), onde estão simulador.py, configuracao.py etc.
sys.path.insert(0, PASTA_PROJETO)
# Coloca a pasta do projeto no início do caminho de importação, para os 'import' abaixo acharem os módulos.

from configuracao import CarregadorConfiguracao
# Leitor do arquivo de configuração.
from simulador import Simulador
# Núcleo da simulação (não depende da interface).

# arquivo -> (tick final, prazos perdidos). Valores da versão entregue no Projeto A.
ESPERADO = {
    'teste_01_rm_simples.cfg': (94, 0),
    'teste_02_edf_simples.cfg': (94, 0),
    'teste_03_multicore.cfg': (140, 0),
    'teste_04_sobreposicao.cfg': (150, 30),
    'teste_05_deadline_miss.cfg': (93, 29),
    'teste_06_empate_sorteio.cfg': (90, 30),
    'teste_07_cpus_sobrando.cfg': (85, 0),
    'teste_08_eventos_bloqueio.cfg': (168, 12),
    'teste_09_aperiodica_ignorada.cfg': (75, 0),
    'teste_10_quantum_rodizio.cfg': (116, 0),
    'teste_11_cor_repetida.cfg': (74, 0),
    'teste_12_preempcao_rm.cfg': (184, 0),
    'teste0.txt': (114, 0),
    'teste -1.txt': (56, 0),
    't_basico.cfg': (47, 0),
    't_bom.cfg': (47, 0),
    't_evento_ruim.cfg': (47, 0),
    't_sobreposicao.cfg': (80, 5),
}
# Tabela de resultados esperados. Um arquivo novo de regressão entra aqui com seus dois números.


def rodar_regressao():
    """Parte 1: simula cada arquivo da tabela e compara com o esperado."""
    resultados = []
    # Lista de (nome, passou, detalhe).
    for nome, (tick_esperado, perdidos_esperados) in ESPERADO.items():
        # Percorre a tabela na ordem em que foi escrita.
        caminho = os.path.join(PASTA_TESTES, nome)
        # Caminho completo do arquivo de teste.
        try:
            config = CarregadorConfiguracao().carregar(caminho, testar_escalonabilidade=False)
            # Lê o arquivo como no Projeto A: sem o teste de escalonabilidade do Projeto B,
            # que recusaria as tarefas dos testes de estouro de prazo. O teste com ele ligado
            # está em testes/verifica_escalonabilidade_b.py.
            sim = Simulador(config.algoritmo, config.quantum, config.num_cpus,
                            config.tarefas + config.aperiodicas)   # igual à interface
            # Cria o simulador com as tarefas periódicas lidas.
            sim.reiniciar()
            # Prepara o tick inicial.
            sim.executar_completo()
            # Executa até o fim (modo completo, req. 1.5 b).
            resumo = sim.calcular_metricas()['resumo']
            # Pega o resumo geral, onde estão o tick final e os prazos perdidos.
            obtido = (resumo['tick_final'], resumo['deadlines_perdidos'])
            # O par que vai ser comparado.
            passou = obtido == (tick_esperado, perdidos_esperados)
            # Passa só se os dois números forem iguais aos esperados.
            detalhe = f"tick {obtido[0]} · {obtido[1]} perdidos"
            if not passou:
                # Em caso de falha, mostra também o esperado para facilitar achar o problema.
                detalhe += f" (esperado tick {tick_esperado} · {perdidos_esperados})"
        except Exception as erro:  # noqa: BLE001 - qualquer erro conta como falha do teste
            # Qualquer exceção (erro de leitura, de simulação...) é falha, com a mensagem.
            passou, detalhe = False, f"ERRO: {erro}"
        resultados.append((nome, passou, detalhe))
    return resultados


def rodar_verificacoes():
    """Parte 2: carrega cada testes/verifica_*.py e chama a sua função rodar()."""
    resultados = []
    for caminho in sorted(glob.glob(os.path.join(PASTA_TESTES, 'verifica_*.py'))):
        # sorted() deixa a ordem sempre igual, independente do sistema de arquivos.
        nome_modulo = os.path.splitext(os.path.basename(caminho))[0]
        # Ex.: 'verifica_carregador_b'.
        especificacao = importlib.util.spec_from_file_location(nome_modulo, caminho)
        modulo = importlib.util.module_from_spec(especificacao)
        especificacao.loader.exec_module(modulo)
        # As três linhas acima carregam o arquivo .py como um módulo comum.
        for nome, passou, detalhe in modulo.rodar():
            resultados.append((f"{nome_modulo}: {nome}", passou, detalhe))
            # Prefixa com o nome do arquivo para saber de onde veio cada teste.
    return resultados


def main():
    todos = rodar_regressao() + rodar_verificacoes()
    # Junta as duas partes numa lista só.
    for nome, passou, detalhe in todos:
        print(f"[{'OK ' if passou else 'FALHOU'}] {nome}: {detalhe}")
        # Uma linha por teste: situação, nome e detalhe.
    falhas = sum(1 for _, passou, _ in todos if not passou)
    print(f"\n{len(todos) - falhas} de {len(todos)} testes passaram.")
    return 1 if falhas else 0
    # Código de saída: 0 = tudo certo, 1 = alguma falha.


if __name__ == '__main__':
    # Só roda quando o arquivo é executado diretamente (não quando importado).
    sys.exit(main())
