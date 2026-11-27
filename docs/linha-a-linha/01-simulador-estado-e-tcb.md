# 1. simulador.py · estado e TCB

## Para que serve

As linhas 1–131 criam o estado do sistema simulado: o relógio, as CPUs, o dicionário de jobs e o TCB de cada tarefa. Também trazem as funções auxiliares que o resto do arquivo usa o tempo todo: reiniciar, escolher o job que representa a tarefa na tela, recalcular o TCB, criar um job e tirar um job da CPU.

## Linhas 1–13 · cabeçalho e imports

```python
import copy
import random

from constantes import ATIVACOES_POR_TAREFA
from escalonadores import ALGORITMOS_DE_ESCALONAMENTO
from job import Job
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 1 | Declara a codificação UTF-8 do arquivo. | Comentários e textos têm acentos. |
| 2–5 | Docstring do módulo. | Avisa que o núcleo não depende da interface. |
| 7 | `import copy` | `copy.deepcopy` tira cópias completas do estado para os snapshots. |
| 8 | `import random` | Gerador de números para o desempate por sorteio. |
| 10 | Importa `ATIVACOES_POR_TAREFA` (10). | Regra do req. 4.4: cada tarefa periódica termina depois de 10 execuções. |
| 11 | Importa o registro de algoritmos. | O simulador consulta o registro em vez de ter RM/EDF escritos dentro dele (req. 4.2). |
| 12 | Importa a classe `Job`. | Cada ativação vira um `Job`. |

## Linhas 15–40 · a classe e seus atributos

```python
class Simulador:
    def __init__(self, algoritmo, quantum, num_cpus, tarefas, semente=0):
        self.algoritmo = algoritmo
        self.quantum = quantum
        self.num_cpus = num_cpus
        self.definicoes = tarefas
        self.tarefas_por_id = {t.id: t for t in tarefas}
        self.semente = semente
        self.rng = random.Random(semente)
        self.tick = 0
        self.estado_tarefas = {}
        self.jobs = {}
        self.proximo_job_id = 1
        self.cpus = []
        self.historico = []
        self.indice_historico = 0
        self.finalizado = False
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 15 | Declara a classe `Simulador`. | É o "kernel": tudo que muda durante a simulação fica nela. |
| 16–23 | Docstring da classe. | Explica a ideia central: o escalonador escolhe Jobs, a tela mostra o resumo por tarefa. |
| 25 | Construtor. Recebe o que veio do arquivo. `semente=0` tem valor padrão. | A semente fixa faz o sorteio dar sempre o mesmo resultado. |
| 26 | Guarda o nome do algoritmo (`'RM'` ou `'EDF'`). | Usado como chave no registro de algoritmos. |
| 27 | Guarda o quantum. | Usado em `_aplicar_quantum` (arquivo 03). |
| 28 | Guarda a quantidade de CPUs. | Define quantas CPUs `reiniciar` cria. |
| 29 | Guarda a lista de `Tarefa`. | São as definições estáticas; a interface também edita esta lista. |
| 30 | Monta um dicionário `id → Tarefa`. | Buscar a tarefa de um job pelo ID sem percorrer a lista. |
| 31 | Guarda a semente. | Para recriar o mesmo gerador em `reiniciar`. |
| 32 | Cria um gerador aleatório **próprio**. | Não usa o `random` global: assim o estado do gerador pode ir no snapshot e o sorteio se repete ao voltar no tempo. |
| 33 | Relógio global em 0. | Req. 1.1. O valor real é definido em `reiniciar`. |
| 34 | `estado_tarefas = {}` | Será o TCB: um dicionário por tarefa. |
| 35 | `jobs = {}` | Todas as ativações, indexadas pelo ID do job. |
| 36 | Próximo ID de job livre. | Cada job novo recebe um número único e crescente. |
| 37 | `cpus = []` | Lista de CPUs; criada em `reiniciar`. |
| 38 | `historico = []` | Lista de snapshots, um por passo (req. 1.5.2). |
| 39 | Índice do snapshot exibido. | Retroceder só move este índice e restaura o snapshot. |
| 40 | `finalizado = False` | Vira `True` quando todas as tarefas fazem 10 ativações. |

## Linhas 42–50 · `_novo_tcb`

```python
    def _novo_tcb(self):
        return {
            'instancias_liberadas': 0, 'concluidas': 0,
            'liberacao_atual': None, 'prazo_abs_atual': None,
            'restante_atual': 0, 'estado': 'nao_chegou', 'cpu': None,
            'execucao_continua_desde': None, 'eventos_pendentes': [],
            'bloqueio_fim': None, 'deadline_perdido': False,
            'jobs_pendentes': [],
        }
```

Cria o TCB vazio de uma tarefa (req. 1.3). Cada chave:

| Chave | Significado |
| --- | --- |
| `instancias_liberadas` | Quantas ativações já foram liberadas (de 0 a 10). |
| `concluidas` | Quantas ativações terminaram. |
| `liberacao_atual`, `prazo_abs_atual` | Tick de liberação e prazo absoluto do job mostrado. |
| `restante_atual` | Ticks de CPU que faltam ao job mostrado (coluna "Falta"). |
| `estado` | `nao_chegou`, `pronta`, `executando`, `suspensa` ou `concluida`. |
| `cpu` | Índice da CPU em uso, ou `None`. |
| `execucao_continua_desde` | Tick em que o job entrou na CPU pela última vez. |
| `eventos_pendentes`, `bloqueio_fim` | Eventos de bloqueio que ainda vão acontecer e quando a suspensão atual termina. |
| `deadline_perdido` | Se algum job vivo da tarefa já passou do prazo. |
| `jobs_pendentes` | IDs dos jobs ainda não concluídos, do mais antigo ao mais novo. |

## Linhas 52–67 · `reiniciar`

```python
    def reiniciar(self):
        self.tick = min(t.ingresso for t in self.definicoes)
        self.estado_tarefas = {t.id: self._novo_tcb() for t in self.definicoes}
        self.jobs = {}
        self.proximo_job_id = 1
        self.cpus = [{'ligada': False, 'tarefa': None, 'job': None}
                     for _ in range(self.num_cpus)]
        self.finalizado = False
        self.historico = []
        self.rng = random.Random(self.semente)
        eventos = self._processar_tick(self.tick)
        eventos += self._escalonar()
        self._sincronizar_tcbs()
        self._registrar_snapshot(eventos, [])
        self.indice_historico = 0
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 54 | Relógio começa no **menor ingresso** entre as tarefas. | Antes disso nada acontece. Consequência: se todas entram no tick 3, o Gantt começa no 3. |
| 55 | Um TCB novo para cada tarefa. | Dict comprehension: `{id: tcb}`. |
| 56–57 | Zera os jobs e o contador de IDs. | Começar do zero quando o usuário recarrega ou edita. |
| 58–59 | Cria `num_cpus` CPUs desligadas. | Cada CPU é um dict `{ligada, tarefa, job}`. |
| 60–61 | Desmarca o fim e apaga o histórico. | Simulação nova. |
| 62 | Recria o gerador com a mesma semente. | Mesmo arquivo = mesmos sorteios. |
| 63 | Processa o tick inicial. | Libera as primeiras ativações (arquivo 02). |
| 64 | Escalona. | Coloca jobs nas CPUs já no tick inicial (arquivo 03). |
| 65 | Atualiza os TCBs. | O painel mostra o estado certo no passo 1. |
| 66 | Grava o snapshot 0, sem blocos. | Nenhum tick foi executado ainda, então não há blocos no Gantt. |
| 67 | Aponta o índice para o snapshot 0. | É o passo exibido. |

## Linhas 69–76 · `_job_visivel`

```python
    def _job_visivel(self, tid):
        ativos = [j for j in self.jobs.values()
                  if j.tarefa == tid and j.estado != 'concluido']
        if not ativos:
            return None
        ordem = {'executando': 0, 'suspensa': 1, 'pronta': 2}
        return min(ativos, key=lambda j: (ordem.get(j.estado, 9), j.liberacao, j.numero))
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 71–72 | Lista os jobs não concluídos da tarefa `tid`. | Uma tarefa pode ter mais de um job vivo quando a duração passa do período. |
| 73–74 | Sem job vivo, devolve `None`. | A tarefa está esperando a próxima liberação ou terminou. |
| 75 | Define a prioridade de exibição: executando, depois suspensa, depois pronta. | O painel tem uma linha por tarefa e precisa escolher qual job mostrar. |
| 76 | Pega o menor pela tupla (ordem do estado, liberação, número). | Empate de estado: mostra o job mais antigo. |

## Linhas 78–110 · `_sincronizar_tcbs`

Recalcula o TCB de todas as tarefas a partir dos jobs. O TCB é uma **projeção**: a verdade está nos jobs.

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 80–81 | Para cada tarefa, pega o TCB dela (`et`). | Atualiza tudo de uma vez. |
| 82–84 | Lista os jobs vivos da tarefa ordenados por liberação. | Mais antigo primeiro. |
| 85 | Grava os IDs em `jobs_pendentes`. | Fila de ativações da tarefa. |
| 86–87 | Conta os jobs concluídos. | Coluna "Inst." e teste de fim. |
| 88 | Escolhe o job visível. | Função das linhas 69–76. |
| 89–91 | Sem job vivo: a tarefa terminou se liberou 10 **e** concluiu 10. | Req. 4.4. |
| 92–99 | Limpa os campos e põe `concluida` ou `nao_chegou`. | A tela mostra "Concluída", ou "Aguardando" quando já teve ativações (decisão da interface, arquivo 12). |
| 100–110 | Com job vivo: copia liberação, prazo, restante, estado, CPU, eventos e fim do bloqueio do job visível. | O TCB espelha o job que aparece no painel. |
| 109 | `deadline_perdido` = algum job vivo perdeu o prazo. | Usa `any` para não esconder um atraso de um job que não é o visível. |

## Linhas 112–120 · `_criar_job`

```python
    def _criar_job(self, tarefa):
        et = self.estado_tarefas[tarefa.id]
        numero = et['instancias_liberadas'] + 1
        jid = self.proximo_job_id
        self.proximo_job_id += 1
        self.jobs[jid] = Job(jid, tarefa.id, numero, self.tick,
                             self.tick + tarefa.prazo, tarefa.duracao, tarefa.eventos)
        et['instancias_liberadas'] += 1
        return jid
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 114 | Número da ativação: 1ª, 2ª… | Mostrado como "Inst." e usado para achar a mais antiga. |
| 115–116 | Pega um ID novo e avança o contador. | IDs nunca se repetem. |
| 117–118 | Cria o `Job`: liberação = tick atual; prazo absoluto = tick + prazo relativo; restante = duração; eventos copiados da tarefa. | Req. 3.3: o prazo conta a partir da ativação. |
| 119 | Soma 1 em `instancias_liberadas`. | Controla o limite de 10. |
| 120 | Devolve o ID. | Quem chamou registra o evento de chegada. |

## Linhas 122–131 · `_desvincular_job`

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 124–128 | Procura a CPU que roda o job e a esvazia (`job`, `tarefa` = `None`, `ligada` = `False`). | Libera a CPU quando o job termina ou é bloqueado. |
| 129–131 | Do lado do job, apaga `cpu` e `execucao_continua_desde`. | CPU e job precisam concordar, senão o próximo escalonamento veria um estado contraditório. |

## Perguntas prováveis na defesa

- **Onde está o TCB?** Em `estado_tarefas`, um dict por tarefa (linhas 42–50). Ele é recalculado a partir dos jobs em `_sincronizar_tcbs`. A definição estática fica na `Tarefa` e cada ativação no `Job`.
- **Por que Job separado de Tarefa?** Uma ativação nova pode chegar antes da anterior terminar. Se houvesse um só contador por tarefa, a nova sobrescreveria a antiga.
- **Por que um `random.Random` próprio?** Para salvar o estado do gerador em cada snapshot. Ao retroceder e avançar, o mesmo sorteio se repete.
- **Por que o relógio começa no menor ingresso?** Antes dele não há nada para simular.
