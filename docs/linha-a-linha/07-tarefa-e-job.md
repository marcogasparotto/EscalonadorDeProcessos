# 7. tarefa.py e job.py

> **Projeto B:** este arquivo descreve a versão do Projeto A. O que mudou (IDs de texto, aperiódicas, esporádicas) e os números de linha atuais estão em [16](16-projeto-b-ids-e-aperiodicas.md).

## Para que servem

São duas classes só de dados, sem métodos além do construtor. A **Tarefa** é uma linha do arquivo de configuração e não muda durante a simulação. O **Job** é uma ativação daquela tarefa e muda a cada tick. Uma tarefa periódica gera até 10 jobs.

Exemplo: a linha `1;3366CC;0;2;6;6;` vira uma `Tarefa` com período 6. Ela gera jobs liberados nos ticks 0, 6, 12…, cada um com prazo absoluto 6, 12, 18…

## tarefa.py (20 linhas)

```python
class Tarefa:
    def __init__(self, id_tarefa, cor, ingresso, duracao, periodo, prazo, eventos):
        self.id = id_tarefa
        self.cor = cor
        self.ingresso = ingresso
        self.duracao = duracao
        self.periodo = periodo
        self.prazo = prazo
        self.eventos = eventos
```

| Linha | Campo | Significado |
| --- | --- | --- |
| 1 | — | Codificação UTF-8. |
| 4–10 | — | Declaração e docstring: o que é estático fica aqui; o que muda fica no TCB e nos Jobs. Essa separação facilita reiniciar e guardar histórico. |
| 12 | — | Construtor com os 7 campos de uma linha do arquivo. |
| 13 | `id` | Identificador único (inteiro). Define a ordem das linhas do Gantt. |
| 14 | `cor` | Texto `"#RRGGBB"`, cor dos blocos de execução. |
| 15 | `ingresso` | Tick de chegada da **primeira** ativação. |
| 16 | `duracao` | Ticks de CPU que cada ativação precisa. |
| 17–18 | `periodo` | Intervalo entre ativações; sempre > 0, porque aperiódicas são descartadas no carregamento. |
| 19 | `prazo` | Prazo **relativo**: conta a partir da liberação de cada ativação. |
| 20 | `eventos` | Lista de pares `(deslocamento, duração)` de bloqueio. |

## job.py (39 linhas)

```python
class Job:
    def __init__(self, id_job, tarefa_id, numero, liberacao, prazo_abs, duracao, eventos):
        self.id = id_job
        self.tarefa = tarefa_id
        self.numero = numero
        self.liberacao = liberacao
        self.prazo_abs = prazo_abs
        self.restante = duracao
        self.estado = 'pronta'
        ...
```

| Linha | Campo | Significado e quem usa |
| --- | --- | --- |
| 4–11 | — | Docstring: cada liberação é um Job independente; estados `pronta`, `executando`, `suspensa`, `concluido`. |
| 13 | — | Construtor. Chamado só em `Simulador._criar_job`. |
| 14 | `id` | Número único do job. |
| 15 | `tarefa` | ID da tarefa dona. Liga o job à `Tarefa`. |
| 16 | `numero` | 1ª, 2ª… ativação. Usado para achar a mais antiga de cada tarefa. |
| 17 | `liberacao` | Tick em que foi liberada. |
| 18 | `prazo_abs` | Liberação + prazo relativo. Prioridade no EDF e teste de prazo perdido. |
| 19 | `restante` | Ticks de CPU que faltam. Começa na duração; `passo` desconta 1 por tick. |
| 20 | `estado` | Nasce `pronta`. |
| 21 | `cpu` | Índice da CPU quando executa; `None` se não. |
| 22 | `execucao_continua_desde` | Tick em que entrou na CPU pela última vez. |
| 23 | `eventos_pendentes` | **Cópia** da lista de eventos da tarefa (`list(...)`), para que disparar um evento neste job não apague o evento dos outros jobs. |
| 24 | `bloqueio_fim` | Tick em que a suspensão atual acaba. |
| 25 | `deadline_perdido` | Marcado uma vez quando o prazo passa. |
| 26 | `motivo_suspensao` | Hoje só `'evento'`; preparado para mutex/E/S no Projeto B. |
| 27 | `tempo_cpu` | Ticks de CPU já usados. Disparo de eventos e aproveitamento. |
| 28–31 | — | Comentário dos campos do quantum. |
| 32 | `fatia_usada` | Ticks seguidos na CPU desde que entrou. Comparado com o quantum. |
| 33 | `fim_fila_desde` | Tick em que esgotou o quantum e foi para o fim da fila; `None` se não está lá. |
| 34 | — | Comentário: métricas do capítulo 6. |
| 35 | `ingresso` | Igual à liberação. Base de Tt e Tr. |
| 36 | `conclusao` | Tick em que terminou. |
| 37 | `tempo_espera` | Ticks em que esteve pronto sem CPU (Tw). |
| 38 | `trocas` | Quantas vezes entrou numa CPU. |
| 39 | `primeira_execucao` | Tick da primeira vez que executou (Tr). |

## Perguntas prováveis na defesa

- **Qual a diferença entre Tarefa e Job?** Tarefa = o que o arquivo descreve, fixo. Job = uma execução periódica dessa tarefa, com estado próprio.
- **Onde fica o estado de cada tarefa?** O estado dinâmico fica nos Jobs; o TCB (`Simulador.estado_tarefas`) junta tudo por tarefa para a tela.
- **Por que copiar a lista de eventos (linha 23)?** Porque listas são compartilhadas por referência. Sem a cópia, disparar um evento no job 1 o apagaria também da tarefa e dos jobs seguintes.
