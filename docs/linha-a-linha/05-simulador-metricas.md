# 5. simulador.py · métricas

## Para que serve

As linhas 471–543 calculam as métricas do capítulo 6 do livro do Maziero (tempo de vida, espera, resposta e trocas de contexto) e o aproveitamento das CPUs. A janela **Métricas...** mostra o texto montado aqui. Os valores vêm de campos que o `passo` e o `_escalonar` foram preenchendo nos jobs.

## Linhas 472–495 · métricas por tarefa

```python
    def calcular_metricas(self):
        linhas = []
        total_trocas = 0
        for t in sorted(self.definicoes, key=lambda x: x.id):
            jobs = [j for j in self.jobs.values()
                    if j.tarefa == t.id and j.estado == 'concluido']
            if not jobs:
                continue
            tt = sum((j.conclusao - j.ingresso) for j in jobs) / len(jobs)
            tw = sum(j.tempo_espera for j in jobs) / len(jobs)
            tr = sum((j.primeira_execucao - j.ingresso)
                     for j in jobs if j.primeira_execucao is not None)
            com_resposta = sum(1 for j in jobs if j.primeira_execucao is not None)
            trocas = sum(j.trocas for j in jobs)
            total_trocas += trocas
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 474–475 | Lista de linhas da tabela e total de trocas. | |
| 476 | Percorre as tarefas em ordem de ID. | A tabela sai ordenada. |
| 477–480 | Pega os jobs **concluídos** da tarefa; sem nenhum, pula. | Médias só fazem sentido para ativações que terminaram. |
| 481 | **Tt** médio = média de `conclusão − ingresso`. | Tempo de vida (turnaround) de cada ativação. |
| 482 | **Tw** médio = média de `tempo_espera`. | Ticks em que o job ficou pronto sem CPU (somados em `passo`, linha 359). |
| 483–485 | Soma de `primeira_execução − ingresso` e quantos jobs têm esse valor. | **Tr**, tempo de resposta. |
| 486–487 | Soma as trocas de contexto da tarefa e acumula no total. | Contadas em `_escalonar`, linha 326. |
| 488–495 | Monta o dict da linha: tarefa, período, duração, prazo, ativações, Tt, Tw, Tr, trocas e prazos perdidos. | Tr = soma ÷ quantidade (0 se nenhum executou). |

## Linhas 497–515 · resumo do sistema

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 497–498 | Sem histórico, devolve só as linhas. | Proteção: nada foi simulado. |
| 499–501 | Horizonte = último tick − primeiro tick (mínimo 1). | Evita divisão por zero. |
| 502 | Tempo de processamento = soma de `tempo_cpu` de todos os jobs. | Quanto as CPUs trabalharam de fato. |
| 503 | Capacidade = CPUs × horizonte. | Quanto poderiam ter trabalhado. |
| 504–514 | Resumo: algoritmo, ticks, processamento, capacidade, aproveitamento (processamento ÷ capacidade), ociosidade (1 − aproveitamento), trocas e prazos perdidos. | Mostra o req. 1.2 em números: quanto as CPUs ficaram ociosas. |
| 515 | Devolve `{'linhas': ..., 'resumo': ...}`. | `texto_metricas` e testes leem daqui. |

## Linhas 517–543 · `texto_metricas`

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 519–521 | Calcula as métricas e prepara a lista de linhas de texto. | |
| 522–534 | Três linhas de resumo com `f-strings`; `:.1%` formata como porcentagem com uma casa. | Ex.: "Aproveitamento: 63.8%". |
| 535–537 | Linha em branco e cabeçalho `Tar Ativ Tt Tw Tr Trocas Perdas`, alinhado à direita (`:>7`). | Colunas alinhadas em fonte monoespaçada. |
| 538–542 | Uma linha por tarefa, com uma casa decimal (`:>7.1f`). | |
| 543 | Junta tudo com quebras de linha. | A janela de métricas exibe esse texto. |

## Exemplo (`teste_01_rm_simples.cfg`)

```text
Algoritmo: RM  |  Ticks: 0 a 94 (94)  |  CPUs: 1
Tempo de processamento: 60  |  Capacidade: 94  |  Aproveitamento: 63.8%  |  Ociosidade: 36.2%
 Tar  Ativ      Tt      Tw      Tr  Trocas  Perdas
   1    10     2.0     0.0     0.0      10       0
   3    10     3.1     1.1     0.7      12       0
```

A Tarefa 1 tem o menor período (maior prioridade no RM): nunca espera, então Tt = duração = 2.

## Perguntas prováveis na defesa

- **De onde vem o Tw?** Cada tick em que um job está `pronta` soma 1 em `tempo_espera` (linha 359).
- **O que é uma troca de contexto aqui?** Um job entrar numa CPU vindo de outro estado ou de outra CPU (linha 321).
- **Como medem a ociosidade?** 1 − (ticks de CPU usados ÷ CPUs × horizonte).
