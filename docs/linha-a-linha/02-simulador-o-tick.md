# 2. simulador.py · o tick

## Para que serve

`_processar_tick(tick)` é o que o simulador "verifica a cada tick" (req. 1.1). Ele roda no início de cada tick, logo depois de o relógio avançar, e faz 5 coisas **nesta ordem**: conclui jobs, libera suspensos, marca prazos perdidos, dispara eventos de bloqueio e libera novas ativações. Cada ação vira um evento (um dict `{tipo, tarefa, job}`) que o Gantt desenha. Não decide quem roda: isso é o `_escalonar` (arquivo 03).

## Linhas 133–150 · 1) conclusões

```python
    def _processar_tick(self, tick):
        eventos = []
        for jid, job in list(self.jobs.items()):
            if job.estado == 'executando' and job.restante <= 0:
                job.restante = 0
                self._desvincular_job(jid)
                job.estado = 'concluido'
                job.conclusao = tick
                ultima = (self.estado_tarefas[job.tarefa]['instancias_liberadas'] >= ATIVACOES_POR_TAREFA
                          and sum(1 for j in self.jobs.values()
                                  if j.tarefa == job.tarefa and j.estado == 'concluido')
                          >= ATIVACOES_POR_TAREFA)
                eventos.append({'tipo': 'conclusao_tarefa' if ultima else 'conclusao_instancia',
                                'tarefa': job.tarefa, 'job': jid})
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 133 | Recebe o tick que acabou de começar. | É chamado por `reiniciar` e por `passo`. |
| 135 | Lista de eventos deste tick. | Vai para o snapshot e o Gantt desenha os marcadores. |
| 137–138 | Comentário da regra de ordem. | Concluir antes de checar o prazo: terminar exatamente no prazo não é atraso. |
| 139 | Percorre uma **cópia** (`list(...)`) dos jobs. | Segurança: o laço altera os jobs que percorre. |
| 140 | Job executando e sem ticks restantes? | `passo` já descontou o tick que acabou. |
| 141 | Garante `restante = 0`. | Evita valor negativo. |
| 142 | Tira o job da CPU. | Libera a CPU para o escalonamento deste tick. |
| 143–144 | Estado `concluido` e anota o tick de conclusão. | A conclusão entra no cálculo de Tt (arquivo 05). |
| 145–148 | `ultima` = a tarefa já liberou 10 ativações **e** tem 10 concluídas. | Distingue o fim de uma ativação do fim da tarefa inteira (req. 4.4). |
| 149–150 | Registra `conclusao_tarefa` ou `conclusao_instancia`. | O Gantt desenha o traço com ponto no tick exato (req. 2.2). |

## Linhas 152–157 · 2) fim de bloqueio

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 152–154 | Job `suspensa` cujo `bloqueio_fim` já chegou. | O bloqueio tem duração fixa em ticks. |
| 155 | Volta para `pronta`. | A partir daqui ele compete por CPU neste mesmo tick. |
| 156–157 | Limpa o fim do bloqueio e o motivo. | O job não está mais suspenso. |

## Linhas 159–164 · 3) prazo perdido

```python
        for jid, job in self.jobs.items():
            if (job.estado in ('pronta', 'executando', 'suspensa')
                    and not job.deadline_perdido and job.restante > 0
                    and tick >= job.prazo_abs):
                job.deadline_perdido = True
                eventos.append({'tipo': 'deadline_miss', 'tarefa': job.tarefa, 'job': jid})
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 160 | Considera só jobs vivos. | Concluídos não podem atrasar. |
| 161 | Ainda não marcado **e** ainda tem trabalho. | O evento aparece uma vez só por job. |
| 162 | O relógio alcançou o prazo absoluto. | Prazo absoluto = liberação + prazo relativo. |
| 163 | Marca `deadline_perdido`. | O painel mostra "SIM" e a linha fica vermelha. |
| 164 | Registra `deadline_miss`. | O Gantt desenha o círculo vermelho com "!". |

O job **não é cancelado**: continua até cumprir a duração, como manda o req. 3.3.

## Linhas 166–183 · 4) eventos de bloqueio

```python
        for jid, job in list(self.jobs.items()):
            if job.estado not in ('pronta', 'executando'):
                continue
            restantes = []
            disparou = False
            for desloc, dur in job.eventos_pendentes:
                if not disparou and desloc <= job.tempo_cpu:
                    self._desvincular_job(jid)
                    job.estado = 'suspensa'
                    job.bloqueio_fim = tick + dur
                    job.motivo_suspensao = 'evento'
                    disparou = True
                    eventos.append({'tipo': 'suspensao', 'tarefa': job.tarefa, 'job': jid})
                else:
                    restantes.append((desloc, dur))
            job.eventos_pendentes = restantes
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 166–167 | Comentário: o deslocamento é medido em **ticks de CPU já usados** pela ativação. | Convenção provisória; a lista de eventos é do Projeto B (req. 3.3.5). |
| 169–170 | Pula jobs suspensos ou concluídos. | Só quem pode executar pode ser bloqueado. |
| 171–172 | Prepara a lista do que sobra e uma flag. | No máximo um bloqueio por job por tick. |
| 173–174 | Para cada evento `(desloc, dur)`: se ainda não disparou e o job já usou `desloc` ticks de CPU… | Ex.: `2:3` dispara depois de 2 ticks de execução. |
| 175–178 | …tira da CPU, põe `suspensa` e marca o fim em `tick + dur`. | O bloco preto no Gantt dura `dur` ticks. |
| 179–180 | Liga a flag e registra `suspensao`. | Os demais eventos ficam para depois. |
| 181–182 | Eventos que ainda não dispararam continuam na lista. | Uma tarefa pode ter vários eventos (req. 3.3.5). |
| 183 | Guarda a lista restante no job. | Evento disparado não dispara de novo. |

## Linhas 185–196 · 5) novas ativações

```python
        for t in self.definicoes:
            et = self.estado_tarefas[t.id]
            if et['instancias_liberadas'] >= ATIVACOES_POR_TAREFA:
                continue
            proxima = t.ingresso + et['instancias_liberadas'] * t.periodo
            if tick >= proxima:
                jid = self._criar_job(t)
                eventos.append({'tipo': 'chegada', 'tarefa': t.id, 'job': jid})
        self._sincronizar_tcbs()
        return eventos
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 186–189 | Para cada tarefa, se já liberou 10, pula. | Req. 4.4. |
| 190 | Próxima liberação = `ingresso + k · período`, onde k = quantas já liberou. | Ex.: ingresso 1, período 8 → ticks 1, 9, 17… |
| 191–193 | Se chegou a hora, cria o job e registra `chegada`. | O triângulo verde do Gantt (req. 2.2). |
| 195 | Atualiza os TCBs. | O painel reflete tudo que mudou. |
| 196 | Devolve os eventos. | Quem chamou junta com os do escalonamento. |

Como a liberação vem por último, um job que acabou de chegar só é testado contra eventos de bloqueio no tick seguinte.

## Perguntas prováveis na defesa

- **Por que essa ordem?** Concluir primeiro libera a CPU e evita marcar como atrasado quem terminou no prazo exato. Desbloquear antes de escalonar deixa o job voltar a competir no mesmo tick.
- **A tarefa que perdeu o prazo para?** Não. Só é marcada (linha 163) e segue executando.
- **Como funciona `2:3` na lista de eventos?** Depois de 2 ticks de CPU daquela ativação, o job fica suspenso por 3 ticks.
- **Onde está a regra das 10 execuções?** Linhas 188 e 145–148, usando `ATIVACOES_POR_TAREFA` de `constantes.py`.
