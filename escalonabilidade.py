# -*- coding: utf-8 -*-
# Declara que o arquivo está em UTF-8, para aceitar acentos nos textos e comentários.

"""
Projeto B, sessão 5: teste de escalonabilidade (req. B 3).

Antes de aceitar uma tarefa (no arquivo ou na tela "Nova tarefa"), o programa
verifica se o conjunto continua escalonável. Se não continuar, a tarefa é
recusada com a mensagem no formato pedido pelo professor (anotação A3):

    Tarefa X impedida de ser escalonada: utilização U ultrapassa o limite L do RM (n tarefas, m CPUs).

Regras (decisões D3 e D10 em docs/projeto-b-plano.md; capítulo 2.4, 2.5 e 2.8):
- Periódica: entra como C/P.
- Esporádica: entra como uma periódica com P = intervalo mínimo (pior caso).
- PS e SS: entram como uma periódica comum (C, P). É o que o capítulo diz para os dois.
- DS: entra como (C, P), e no teste de tempo de resposta com jitter J = P - C, porque
  pode executar no fim de um período e logo no início do seguinte.
- BS e aperiódica: não entram. O BS só usa sobras; a aperiódica é absorvida pelo servidor.
- RM: primeiro o limite de Liu-Layland n(2^(1/n) - 1) (equação [2]). Se passar, aceita.
  Com 1 CPU, se não passar, ainda tenta o teste exato de tempo de resposta (equações
  [8] e [10]), que aprova conjuntos que o limite reprova (ex.: períodos harmônicos).
- EDF: utilização total <= 1.
- Várias CPUs (D10): o limite é multiplicado pelo número de CPUs. O capítulo só trata
  de uma CPU, então isso é uma simplificação declarada.
"""
# Docstring do módulo: resume as regras, para a banca achar tudo num lugar só.

import math
# Biblioteca padrão de matemática: ceil (arredondar para cima) no teste de tempo de resposta.

from tarefa import chave_ordenacao_id
# Ordena IDs mistos (números e textos), usado para desempatar prioridades iguais.


def _itens(tarefas):
    """Converte as tarefas que contam no teste em dicionários simples.

    Cada item: id, C (duração), P (período), D (prazo), J (jitter) e tipo."""
    itens = []
    for t in tarefas:
        if t.servidor == 'BS' or t.tipo == 'aperiodica':
            # BS e aperiódica não usam capacidade própria: ficam fora da conta.
            continue
        periodo = abs(t.periodo)
        # Esporádica tem período negativo: o valor absoluto é o intervalo mínimo.
        prazo = periodo if t.servidor else t.prazo
        # Servidor não tem prazo próprio; usamos o período (só importa para o EDF).
        jitter = (periodo - t.duracao) if t.servidor == 'DS' else 0
        # DS: pode executar "colado" no fim de um período e no início do seguinte.
        itens.append({'id': t.id, 'C': t.duracao, 'P': periodo, 'D': prazo, 'J': jitter,
                      'servidor': t.servidor})
    return itens


def _formatar(valor):
    """0.9333 -> '0,93' (vírgula decimal, como no livro)."""
    return f"{valor:.2f}".replace('.', ',')


def limite_rm(n, num_cpus):
    """Limite de Liu-Layland, equação [2]: n(2^(1/n) - 1), vezes o número de CPUs (D10)."""
    if n == 0:
        return float(num_cpus)
    return n * (2 ** (1 / n) - 1) * num_cpus


def tempo_resposta(itens):
    """Teste exato do RM para 1 CPU (cap. 2.5, equações [8] e [10]).

    Para cada tarefa i (menos os servidores, que não têm prazo próprio):
        W = C_i + soma, para cada j mais prioritária, de ceil((W + J_j) / P_j) * C_j
    repetindo até W parar de mudar. A resposta R_i = W deve ser <= D_i.
    Devolve None se todas cumprem o prazo, ou (id, R, D) da primeira que não cumpre."""
    ordem = sorted(itens, key=lambda x: (x['P'], chave_ordenacao_id(x['id'])))
    # RM: menor período = mais prioritária. Empate desempatado pelo ID, como no simulador.
    for posicao, tarefa in enumerate(ordem):
        if tarefa['servidor']:
            continue
            # Servidor não tem prazo próprio a cumprir; ele só interfere nas outras.
        mais_prioritarias = ordem[:posicao]
        w = tarefa['C'] + sum(j['C'] for j in mais_prioritarias)
        # Chute inicial: a própria duração mais uma execução de cada mais prioritária.
        while True:
            novo = tarefa['C'] + sum(math.ceil((w + j['J']) / j['P']) * j['C']
                                     for j in mais_prioritarias)
            # Quantas vezes cada mais prioritária chega dentro da janela w, vezes a duração dela.
            if novo > tarefa['D']:
                return (tarefa['id'], novo, tarefa['D'])
                # Já passou do prazo: não precisa continuar.
            if novo == w:
                break
                # Convergiu: w é o tempo de resposta.
            w = novo
    return None


def verificar(tarefas, algoritmo, num_cpus):
    """Testa o conjunto inteiro. Devolve None se é escalonável, ou o motivo (texto) se não é."""
    itens = _itens(tarefas)
    n = len(itens)
    utilizacao = sum(i['C'] / i['P'] for i in itens)
    # Soma de C/P de tudo que conta.
    cpus = f"{num_cpus} CPU" + ("s" if num_cpus > 1 else "")
    qtd = f"{n} tarefa" + ("s" if n != 1 else "")
    # Plural certo: "1 tarefa", "3 tarefas".
    if algoritmo == 'EDF':
        if utilizacao <= num_cpus + 1e-9:
            return None
        return (f"utilização {_formatar(utilizacao)} ultrapassa o limite {_formatar(num_cpus)} "
                f"do EDF ({qtd}, {cpus})")
    # Qualquer outro algoritmo de prioridade fixa é tratado como o RM.
    limite = limite_rm(n, num_cpus)
    if utilizacao <= limite + 1e-9:
        return None
        # Passou no limite de Liu-Layland.
    motivo = (f"utilização {_formatar(utilizacao)} ultrapassa o limite {_formatar(limite)} "
              f"do {algoritmo} ({qtd}, {cpus})")
    if num_cpus == 1:
        falha = tempo_resposta(itens)
        if falha is None:
            return None
            # O limite reprovou, mas o teste exato aprovou: é escalonável.
        tid, resposta, prazo = falha
        motivo += (f", e no teste de tempo de resposta a tarefa {tid} terminaria em "
                   f"{resposta} com prazo {prazo}")
    return motivo


def filtrar(tarefas, algoritmo, num_cpus):
    """Aceita as tarefas na ordem do arquivo, uma a uma. Devolve (aceitas, avisos).

    Uma tarefa só entra se o conjunto (as já aceitas + ela) continua escalonável.
    Se não continua, ela fica de fora com o aviso no formato do professor."""
    aceitas, avisos = [], []
    for t in tarefas:
        motivo = verificar(aceitas + [t], algoritmo, num_cpus)
        if motivo is None:
            aceitas.append(t)
        else:
            avisos.append(f"Tarefa {t.id} impedida de ser escalonada: {motivo}.")
    return aceitas, avisos
