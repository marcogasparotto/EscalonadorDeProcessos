"""
Projeto B, sessões 2 a 4: verifica a fila de aperiódicas (FIFO) e os servidores BS, PS, DS e SS.
É chamado por testes/rodar_todos.py, mas também roda sozinho:
    /opt/homebrew/bin/python3.13 testes/verifica_servidores_b.py
"""
# Docstring do módulo: o que este arquivo testa e como rodá-lo sozinho.

import os
# Biblioteca padrão para montar caminhos de arquivo.
import sys
# Biblioteca padrão; usada para o Python achar os módulos do projeto (pasta acima de testes/).

PASTA_TESTES = os.path.dirname(os.path.abspath(__file__))
# Caminho da pasta testes/, onde estão os .cfg.
sys.path.insert(0, os.path.dirname(PASTA_TESTES))
# Coloca a pasta do projeto no caminho de importação, para achar configuracao.py e simulador.py.

from configuracao import CarregadorConfiguracao
# Leitor dos arquivos de configuração.
from simulador import Simulador
# Núcleo da simulação.


def _simular(caminho):
    """Carrega o arquivo, simula até o fim e devolve (configuração, simulador)."""
    c = CarregadorConfiguracao().carregar(caminho)
    # Lê e valida o arquivo.
    sim = Simulador(c.algoritmo, c.quantum, c.num_cpus, c.tarefas + c.aperiodicas)
    # Mesma chamada da interface: periódicas, servidores e aperiódicas juntos.
    sim.reiniciar()
    sim.executar_completo()
    # Roda a simulação inteira.
    return c, sim


def _arquivo_temporario(nome, texto):
    """Grava um .cfg pequeno dentro de testes/ e devolve o caminho (apagado depois do uso)."""
    caminho = os.path.join(PASTA_TESTES, nome)
    with open(caminho, 'w', encoding='utf-8') as f:
        f.write(texto)
    return caminho


def _linha_cpu(sim, cpu, ate):
    """Texto com quem executou na CPU em cada tick, de 0 até 'ate'. '.' = CPU livre.

    Ex.: 'AAAABB' = A nos ticks 0-3, B nos ticks 4-5."""
    blocos, _ = sim.obter_todos_os_blocos()
    # Todos os blocos de execução da simulação.
    return ''.join(next((str(t) for (t, c, ini, _fim, estado) in blocos
                         if ini == k and c == cpu and estado == 'executando'), '.')
                   for k in range(ate))
    # Para cada tick k, procura o bloco que começou em k naquela CPU; se não houver, usa '.'.


def _blocos_servidor(sim):
    """Lista (servidor, tick) de cada tick em que um servidor executou uma aperiódica."""
    blocos, _ = sim.obter_todos_os_blocos()
    return [(t, ini) for (t, _c, ini, _f, estado) in blocos if estado == 'servidor']


def rodar():
    """Devolve uma lista de (nome, passou, detalhe), como rodar_todos.py espera."""
    r = []
    # Resultados acumulados.

    # 1) Figura 2.14 do capítulo (Background Server). A (4, 10) e B (8, 20) com RM;
    #    C chega em 5 e D em 12, cada uma com 1 de duração. Na figura, C e D só rodam
    #    depois que a carga periódica termina: C em 16 e D em 17.
    #    Arredondamento: na figura a chegada de C fica entre 4 e 6; usamos 5 (ticks inteiros).
    c, sim = _simular(os.path.join(PASTA_TESTES, 'teste_16_background.cfg'))
    linha = _linha_cpu(sim, 0, 20)
    esperado = 'AAAABBBBBBAAAABBCD..'
    perdas = sum(1 for j in sim.jobs.values() if j.deadline_perdido)
    ok = (linha == esperado and _blocos_servidor(sim)[:2] == [('BS01', 16), ('BS01', 17)]
          and perdas == 0)
    r.append(("teste_16 figura 2.14 (BS)", ok, f"CPU0 {linha} (esperado {esperado}); perdas {perdas}"))

    # 2) Sinalização dos servidores ao carregar (D1) e aviso de que o BS não tem capacidade (D6).
    texto = ' | '.join(c.avisos)
    ok = 'Servidores reconhecidos: BS01 = Background Server' in texto and 'não tem capacidade' in texto
    r.append(("avisos do servidor (D1, D6)", ok, texto))

    # 3) Sem servidor (D5): o arquivo carrega, avisa, e as aperiódicas não rodam nem travam o fim.
    c, sim = _simular(os.path.join(PASTA_TESTES, 'teste_14_aperiodicas_esporadicas.cfg'))
    rodaram = {j.tarefa for j in sim.jobs.values() if j.tempo_cpu > 0}
    # Tarefas que usaram CPU.
    ok = (any('Nenhum servidor declarado' in a for a in c.avisos)
          and rodaram == {1, 2} and sim.finalizado)
    r.append(("sem servidor (D5)", ok, f"usaram CPU: {sorted(rodaram)}; terminou: {sim.finalizado}"))

    # 4) Preempção: o BS começa a aperiódica 9 e a periódica 1 chega no meio.
    #    1 roda 0-1, 9 roda 2-4, 1 volta em 5-6 (preempta o BS), 9 termina em 7.
    caminho = _arquivo_temporario('_tmp_bs_preempcao.cfg',
                                  "RM;1;1\n1;3366CC;0;2;5;5;\n9;109618;2;4;0;50;\nBS01;888888;0;1;5;5;\n")
    try:
        _c, sim = _simular(caminho)
        linha = _linha_cpu(sim, 0, 10)
        job9 = next(j for j in sim.jobs.values() if j.tarefa == 9)
        ok = linha == '11999119..' and job9.servidor == 'BS01' and job9.conclusao == 8
        r.append(("BS cede a CPU para a periódica", ok, f"CPU0 {linha} (esperado 11999119..)"))
    finally:
        os.remove(caminho)

    # 5) FIFO e um job por servidor (D7, D9): 2 CPUs livres, 1 BS, aperiódicas 7 e 8 chegam juntas.
    #    Com um BS só, uma roda de cada vez, na ordem do ID (7 antes de 8), mesmo com CPU sobrando.
    #    Com dois BSs, as duas rodam em paralelo.
    base = "RM;1;2\n1;3366CC;0;1;20;20;\n8;FF9900;1;2;0;30;\n7;109618;1;2;0;30;\nBS01;888888;0;1;5;5;\n"
    caminho = _arquivo_temporario('_tmp_bs_fifo.cfg', base)
    try:
        _c, sim = _simular(caminho)
        fim = {j.tarefa: j.conclusao for j in sim.jobs.values() if j.tarefa in (7, 8)}
        ok1 = fim == {7: 3, 8: 5}
    finally:
        os.remove(caminho)
    caminho = _arquivo_temporario('_tmp_bs_dois.cfg', base + "BS02;777777;0;1;5;5;\n")
    try:
        _c, sim = _simular(caminho)
        fim2 = {j.tarefa: j.conclusao for j in sim.jobs.values() if j.tarefa in (7, 8)}
        donos = {j.tarefa: j.servidor for j in sim.jobs.values() if j.tarefa in (7, 8)}
        ok2 = fim2 == {7: 3, 8: 3} and donos == {7: 'BS01', 8: 'BS02'}
    finally:
        os.remove(caminho)
    r.append(("fila FIFO, 1 job por BS", ok1 and ok2,
              f"1 BS: fim {fim}; 2 BS: fim {fim2}, donos {donos}"))

    # 6) Figura 2.15 (Polling Server, sessão 3). PS01 com C=1 e P=5, prioridade mais alta (RM).
    #    t=0: sem aperiódica, o PS perde a capacidade. t=5: C chega junto com o período e roda já.
    #    t=10: de novo sem pendência, perde. D chega em 12 e só roda em 15.
    #    Arredondamento: D tem 0,5 de duração no livro; aqui 1.
    _c, sim = _simular(os.path.join(PASTA_TESTES, 'teste_17_polling.cfg'))
    linha = _linha_cpu(sim, 0, 20)
    esperado = 'AAAABCBBBBAAAABDBB..'
    cap0 = sim.historico[0]['servidores']['PS01']['capacidade']
    ok = linha == esperado and cap0 == 0
    r.append(("teste_17 figura 2.15 (PS)", ok, f"CPU0 {linha} (esperado {esperado}); capacidade em t=0: {cap0}"))

    # 7) Figura 2.16 (Deferrable Server, sessão 3). Mesmo conjunto com DS01: a capacidade é
    #    guardada durante o período, então D é atendida assim que chega, em t=12.
    #    Diferença do livro: B tem duração 7 (no livro, 8). Com 8 o conjunto não passa no
    #    teste de escalonabilidade da sessão 5 (no pior caso o DS atrasa B); o livro também
    #    não o garante (equação 19). O comportamento do DS na figura é o mesmo.
    _c, sim = _simular(os.path.join(PASTA_TESTES, 'teste_18_deferrable.cfg'))
    linha = _linha_cpu(sim, 0, 20)
    esperado = 'AAAABCBBBBAADAABB...'
    perdas = sum(1 for j in sim.jobs.values() if j.deadline_perdido)
    ok = linha == esperado and perdas == 0
    r.append(("teste_18 figura 2.16 (DS)", ok, f"CPU0 {linha} (esperado {esperado}); perdas {perdas}"))

    # 8) Figura 2.17 (Sporadic Server, sessão 4), com todos os tempos multiplicados por 2
    #    para ficarem inteiros: A (2, 10), B (12, 28), SS01 (C=5, P=20), C chega em 9 e D em 16
    #    (no livro: 1 e 5, 6 e 14, 2,5 e 10, 4,5 e 8).
    #    C começa em 9 (preempta B), é interrompida por A em 10 e termina em 13. Intervalo ativo
    #    começou em 9 -> repõe 2 em 9 + 20 = 29 (no livro, 14,5). D roda em 16-17 -> repõe 2 em 36
    #    (no livro, 18). Capacidade: 5 -> 3 -> 1 -> 3 (t=29) -> 5 (t=36).
    _c, sim = _simular(os.path.join(PASTA_TESTES, 'teste_19_sporadic.cfg'))
    linha = _linha_cpu(sim, 0, 20)
    esperado = 'AABBBBBBBCAACBBBDDBB'
    cap = {h['tick']: h['servidores']['SS01']['capacidade'] for h in sim.historico}
    capacidades = [cap[t] for t in (9, 13, 18, 29, 36)]
    ok = linha == esperado and capacidades == [5, 3, 1, 3, 5]
    r.append(("teste_19 figura 2.17 (SS)", ok,
              f"CPU0 {linha} (esperado {esperado}); capacidade em 9/13/18/29/36: {capacidades}"))

    # 9) Vários servidores juntos (anotação A6 do professor): BS, PS, DS e SS, 2 CPUs,
    #    disputando a mesma fila de aperiódicas (inclui uma esporádica com 3 chegadas).
    #    Regras conferidas: cada job aperiódico termina e tem um único dono; nenhum servidor
    #    usa duas CPUs no mesmo tick (D9); os quatro tipos executam algo; nenhuma periódica perde prazo.
    _c, sim = _simular(os.path.join(PASTA_TESTES, 'teste_20_varios_servidores.cfg'))
    blocos, _ = sim.obter_todos_os_blocos()
    por_tick = {}
    for (t, _cpu, ini, _f, estado) in blocos:
        if estado == 'servidor':
            por_tick.setdefault(ini, []).append(t)
    um_por_tick = all(len(v) == len(set(v)) for v in por_tick.values())
    aperiodicos = [j for j in sim.jobs.values() if sim.tarefas_por_id[j.tarefa].tipo != 'periodica']
    todos_terminaram = all(j.conclusao is not None and j.servidor for j in aperiodicos)
    tipos = {str(sid)[:2] for v in por_tick.values() for sid in v}
    perdas = sum(1 for j in sim.jobs.values() if j.deadline_perdido and j not in aperiodicos)
    ok = um_por_tick and todos_terminaram and tipos == {'BS', 'PS', 'DS', 'SS'} and perdas == 0
    donos = sorted((str(j.tarefa), j.numero, j.servidor) for j in aperiodicos)
    r.append(("teste_20 vários servidores", ok,
              f"{len(aperiodicos)} jobs aperiódicos, donos {donos}; tipos que executaram {sorted(tipos)}; "
              f"perdas periódicas {perdas}"))

    # 10) Exemplo passado pelo professor (caso-teste-rt-b-exemplo.txt), sem nenhuma alteração.
    #     IDs em minúsculas e misturados (sS1, Ps02, a003, 15, esp02), um SS e um PS, 3 aperiódicas
    #     e 2 esporádicas. Conferido à mão:
    #     - a ESP02 (1/3) é recusada pelo teste: a utilização total vai a 1,20 > 1 CPU;
    #     - as chegadas da esporádica são relativas ao ingresso (req. B 1.3): a 15 tem ingresso 0,
    #       então chega em 0, 11, 21 e 47;
    #     - SS1 atende a 15 em 0-1 e a A2 em 10-11 e 20-21 (reposições em 10, 20 e 30);
    #       PS02 entra em 5 e atende A01 (5) e A003 (6), na ordem de chegada (FIFO);
    #     - nenhuma periódica perde prazo; só aperiódicas/esporádicas, que são "melhor esforço".
    c, sim = _simular(os.path.join(PASTA_TESTES, 'teste_21_exemplo_professor.cfg'))
    ids = sorted(str(t.id) for t in c.tarefas + c.aperiodicas)
    recusada = any('Tarefa ESP02 impedida de ser escalonada: utilização 1,20' in a for a in c.avisos)
    linha = _linha_cpu(sim, 0, 12)
    esperado = '1515T01T01T02A01A003...A2A2'
    # Na linha da CPU, cada ID aparece por inteiro (15 = esporádica 15, T01 = periódica T01...).
    chegadas_15 = sorted(j.liberacao for j in sim.jobs.values() if j.tarefa == 15)
    perdas_periodicas = sum(1 for j in sim.jobs.values()
                            if j.deadline_perdido and sim.tarefas_por_id[j.tarefa].tipo == 'periodica')
    ok = (ids == ['15', 'A003', 'A01', 'A2', 'PS02', 'SS1', 'T01', 'T02'] and recusada
          and linha == esperado and chegadas_15 == [0, 11, 21, 47] and perdas_periodicas == 0)
    r.append(("teste_21 exemplo do professor", ok,
              f"tarefas {ids}; ESP02 recusada: {recusada}; CPU0 {linha} (esperado {esperado}); "
              f"chegadas da 15: {chegadas_15}; perdas periódicas {perdas_periodicas}"))

    return r


if __name__ == '__main__':
    for nome, passou, detalhe in rodar():
        print(f"[{'OK ' if passou else 'FALHOU'}] {nome}: {detalhe}")
