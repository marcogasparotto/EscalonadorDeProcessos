"""
Projeto B, sessão 7: verifica a linha montada pela tela "Nova tarefa" e a
diferenciação de servidores e aperiódicas no Gantt/SVG (req. B 4).
É chamado por testes/rodar_todos.py, mas também roda sozinho:
    /opt/homebrew/bin/python3.13 testes/verifica_telas_b.py
"""
# Docstring do módulo: o que este arquivo testa e como rodá-lo sozinho.

import os
# Biblioteca padrão para montar caminhos.
import sys
# Biblioteca padrão; usada para o Python achar os módulos do projeto.
import tempfile
# Biblioteca padrão: pasta temporária para gravar o SVG do teste sem sujar testes/.

PASTA_TESTES = os.path.dirname(os.path.abspath(__file__))
# Caminho da pasta testes/.
sys.path.insert(0, os.path.dirname(PASTA_TESTES))
# Coloca a pasta do projeto no caminho de importação.

from configuracao import CarregadorConfiguracao
# montar_linha e ler_linha_de_tarefa, usados pela tela "Nova tarefa".
from exportador_svg import ExportadorSVG
# Gera o SVG a conferir.
from simulador import Simulador
# Núcleo da simulação.


def rodar():
    """Devolve uma lista de (nome, passou, detalhe), como rodar_todos.py espera."""
    r = []
    base = {'id': '7', 'cor': '#FF9900', 'ingresso': '0', 'duracao': '1',
            'periodo': '5', 'prazo': '5', 'eventos': '0,5,12'}
    # Valores digitados no formulário (todos texto, como numa caixa de entrada).

    # 1) A tela monta a mesma linha que estaria no arquivo, para cada um dos 4 tipos (D2, A4).
    linhas = {tipo: CarregadorConfiguracao.montar_linha(tipo, dict(base, id=i))
              for tipo, i in (('Periódica', '7'), ('Aperiódica', '8'),
                              ('Esporádica', '9'), ('Servidor', 'PS01'))}
    esperado = {'Periódica': '7;FF9900;0;1;5;5;0,5,12',
                'Aperiódica': '8;FF9900;0;1;0;5;0,5,12',
                'Esporádica': '9;FF9900;0;1;-5;5;0,5,12',
                'Servidor': 'PS01;FF9900;0;1;5;5;'}
    r.append(("linha montada pela tela (4 tipos)", linhas == esperado, str(linhas)))

    # 2) A linha passa pelo MESMO leitor do arquivo: tipo certo e mesma mensagem de erro.
    leitor = CarregadorConfiguracao()
    tipos = {k: leitor.ler_linha_de_tarefa(v)[0].tipo for k, v in linhas.items() if k != 'Periódica'}
    try:
        leitor.ler_linha_de_tarefa('9;FF9900;0;1;-5;5;0,2')
        erro = ''
    except ValueError as e:
        erro = str(e)
    ok = (tipos == {'Aperiódica': 'aperiodica', 'Esporádica': 'esporadica', 'Servidor': 'periodica'}
          and erro.startswith('as chegadas 0 e 2 estão a 2 tick(s)'))
    r.append(("linha lida pelo leitor do arquivo", ok, f"tipos {tipos}; erro: {erro}"))

    # 3) SVG do teste_20 (os 4 servidores): listras nas aperiódicas, borda grossa no servidor,
    #    losango de entrada dos 4 servidores, '+' de recarga e as 4 linhas novas da legenda.
    c = CarregadorConfiguracao().carregar(os.path.join(PASTA_TESTES, 'teste_20_varios_servidores.cfg'))
    sim = Simulador(c.algoritmo, c.quantum, c.num_cpus, c.tarefas + c.aperiodicas)
    sim.reiniciar()
    sim.executar_completo()
    with tempfile.TemporaryDirectory() as pasta:
        caminho = os.path.join(pasta, 'g.svg')
        ExportadorSVG(sim).exportar(caminho)
        with open(caminho, encoding='utf-8') as f:
            svg = f.read()
    _b, eventos = sim.obter_todos_os_blocos()
    entradas = sorted(e['tarefa'] for e in eventos if e['tipo'] == 'entrada_servidor')
    ok = (svg.count('fill="url(#listras)"') > 2 and 'stroke-width="3"' in svg
          and entradas == ['BS01', 'DS01', 'PS01', 'SS01']
          and 'Servidor executando uma aperiódica (borda grossa)' in svg
          and 'Entrada do servidor no sistema' in svg and 'Recarga da capacidade' in svg
          and 'Servidor PS01 (Polling Server) executando' in svg)
    r.append(("SVG diferencia servidor e aperiódica", ok, f"entradas sinalizadas: {entradas}"))

    return r


if __name__ == '__main__':
    for nome, passou, detalhe in rodar():
        print(f"[{'OK ' if passou else 'FALHOU'}] {nome}: {detalhe}")
