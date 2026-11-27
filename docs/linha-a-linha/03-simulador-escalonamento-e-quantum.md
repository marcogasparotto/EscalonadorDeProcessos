# 3. simulador.py · escalonamento e quantum

## Para que serve

As linhas 198–337 decidem **quais jobs ficam com as CPUs** a cada tick. O resumo: filtra os jobs que podem competir, ordena por uma chave de 6 posições (menor ganha), resolve empates na fronteira por sorteio, entrega as N CPUs aos N primeiros mantendo cada job na CPU em que já estava, e devolve para a fila quem perdeu a CPU.

## Linhas 198–205 · `_prioridade_primaria`

```python
    def _prioridade_primaria(self, jid):
        job = self.jobs[jid]
        tarefa = self.tarefas_por_id[job.tarefa]
        return ALGORITMOS_DE_ESCALONAMENTO[self.algoritmo]['funcao'](tarefa, job)
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 203–204 | Pega o job e a tarefa dona dele. | O algoritmo pode olhar os dois (RM usa a tarefa, EDF usa o job). |
| 205 | Busca a função do algoritmo atual no registro e a chama. | **Req. 4.2**: o núcleo não sabe o que é RM ou EDF. Um algoritmo novo só precisa ser registrado em `escalonadores.py`. |

## Linhas 207–222 · `_chave_job`: a ordem de prioridade

```python
    def _chave_job(self, jid, incumbentes):
        job = self.jobs[jid]
        tarefa = self.tarefas_por_id[job.tarefa]
        primaria = self._prioridade_primaria(jid)
        rodizio = (0, 0) if job.fim_fila_desde is None else (1, job.fim_fila_desde)
        incumbente = 0 if (jid in incumbentes and job.fim_fila_desde is None) else 1
        return (primaria, rodizio, incumbente,
                job.prazo_abs, tarefa.ingresso, tarefa.duracao)
```

O Python compara tuplas posição por posição: a 2ª só importa se a 1ª empatar, e assim por diante. Por isso a tupla **é** a lista de critérios do enunciado.

| Posição | Valor | Critério |
| --- | --- | --- |
| 1 | `primaria` | RM: período. EDF: prazo absoluto. Menor = mais prioritário. |
| 2 | `rodizio` | `(0, 0)` se ainda tem quantum; `(1, tick)` se esgotou e foi para o fim da fila. Entre os que esgotaram, quem foi antes para o fim sai antes (FIFO). |
| 3 | `incumbente` | Req. 4.3 critério 1: 0 se já estava na CPU (e ainda tem quantum), 1 se não. Evita troca de contexto para a própria tarefa. |
| 4 | `job.prazo_abs` | Critério 2: menor prazo. |
| 5 | `tarefa.ingresso` | Critério 3: quem chegou antes. |
| 6 | `tarefa.duracao` | Critério 4: menor duração. |

Se até a posição 6 empatar, vale o critério 5 (sorteio), nas linhas 273–287. Linha 220: o critério 1 não protege quem esgotou o quantum; senão ele nunca sairia da CPU.

## Linhas 224–243 · `_aplicar_quantum`

```python
    def _aplicar_quantum(self, elegiveis):
        prioridade = {jid: self._prioridade_primaria(jid) for jid in elegiveis}
        for jid in elegiveis:
            job = self.jobs[jid]
            if job.estado != 'executando' or job.fatia_usada < self.quantum:
                continue
            tem_par = any(outro != jid and prioridade[outro] == prioridade[jid]
                          for outro in elegiveis)
            if tem_par:
                if job.fim_fila_desde is None:
                    job.fim_fila_desde = self.tick
            else:
                job.fatia_usada = 0
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 232 | Calcula a prioridade de cada elegível uma vez. | Usada na comparação da linha 237. |
| 235–236 | Ignora quem não está executando ou ainda tem fatia. | `fatia_usada` sobe 1 por tick em `passo` (arquivo 04). |
| 237–238 | Existe **outro** elegível com a **mesma** prioridade primária? | Só há com quem revezar se houver empate de prioridade. |
| 239–241 | Se sim, marca o tick em que foi para o fim da fila. | A posição 2 da chave passa a ser `(1, tick)` e ele perde para os pares. |
| 242–243 | Se não, zera a fatia e ele continua. | Tirá-lo deixaria CPU ociosa (req. 1.2) ou daria a CPU a alguém menos prioritário (violaria RM/EDF). |

Exemplo (`teste_10`, EDF, quantum 1, três tarefas com o mesmo prazo): a ordem vira 3, 2, 1, 3, 2, 1…

## Linhas 245–260 · `_jobs_mais_antigos_por_tarefa`

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 253–259 | Para cada tarefa, guarda o job não concluído de menor `numero`. | Só a ativação mais antiga de cada tarefa pode rodar. |
| 260 | Devolve o conjunto desses IDs. | Uma tarefa é um fluxo sequencial: sem isso, quando a duração passa do período, a mesma tarefa rodaria em duas CPUs ao mesmo tempo. |

## Linhas 262–271 · `_escalonar`: elegíveis e ordenação

```python
        eventos = []
        mais_antigo = self._jobs_mais_antigos_por_tarefa()
        elegiveis = [jid for jid, j in self.jobs.items()
                     if jid in mais_antigo and j.estado in ('pronta', 'executando')]
        self._aplicar_quantum(elegiveis)
        incumbentes = {cpu.get('job') for cpu in self.cpus if cpu.get('job') is not None}
        elegiveis.sort(key=lambda jid: self._chave_job(jid, incumbentes))
        vagas = min(self.num_cpus, len(elegiveis))
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 265–267 | Elegível = mais antigo da tarefa **e** pronto ou executando. | Suspensos não competem. A fila de prontos é **global**, não por CPU (req. 1.2). |
| 268 | Aplica o quantum. | Antes de ordenar, para a chave já enxergar quem foi para o fim da fila. |
| 269 | Conjunto dos jobs que estão nas CPUs agora. | Para o critério 1. |
| 270 | Ordena os elegíveis pela chave. | O primeiro da lista é o mais prioritário. |
| 271 | `vagas` = menor entre CPUs e elegíveis. | Nunca sobra CPU livre com job pronto esperando (req. 1.2). |

## Linhas 273–289 · critério 5: sorteio

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 274 | Só há disputa se tem mais elegíveis que vagas. | Com vaga para todos, ninguém precisa ser sorteado. |
| 275 | `fronteira` = chave do último que ganhou vaga. | O sorteio só importa no corte entre quem entra e quem fica de fora. |
| 276–277 | `empatados` = todos com chave igual à da fronteira. | Empate total nos critérios 1–4. |
| 278 | `inicio` = posição do primeiro empatado na lista. | Os que estão antes já ganharam sem sorteio. |
| 279 | `disputadas` = vagas que sobram para os empatados. | Ex.: 1 vaga para 3 empatados. |
| 280–281 | Se há mais empatados que vagas, sorteia `disputadas` deles com `self.rng.sample`. | Usa o gerador próprio (reproduzível). |
| 282–284 | Remonta a lista: os de antes, os sorteados, o resto. | Os sorteados passam a ocupar as vagas. |
| 285–287 | Registra um evento `sorteio` por escolhido. | O Gantt mostra o "S" laranja (req. 4.3). |
| 289 | `selecionados` = os primeiros `vagas` da lista. | São os jobs que vão executar neste tick. |

## Linhas 291–302 · qual CPU cada um usa

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 292–293 | Mapa `job → CPU` de quem está numa CPU agora. | Para manter cada um onde estava. |
| 294–299 | Selecionado que já estava numa CPU fica nela. | Evita migração artificial entre CPUs. |
| 300 | Lista as CPUs que sobraram. | |
| 301–302 | Os selecionados novos ocupam as CPUs livres, em ordem. | `zip` casa CPU livre com job novo. |

## Linhas 304–313 · preempção

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 307–308 | Job que estava executando e não foi selecionado. | Perdeu a CPU: sistema preemptivo. |
| 309 | Motivo: `fim_quantum` se esgotou a fatia; senão `preempcao`. | O Gantt desenha "Q" azul ou ▼ roxo. |
| 310 | Registra o evento. | |
| 311–313 | Volta para `pronta` e sai da CPU. | Fica na fila global. |

## Linhas 315–337 · aplica nas CPUs

```python
        for idx, cpu in enumerate(self.cpus):
            jid = atribuicoes.get(idx)
            if jid is None:
                cpu.update({'ligada': False, 'tarefa': None, 'job': None})
                continue
            job = self.jobs[jid]
            nova_fatia = job.estado != 'executando' or job.cpu != idx
            cpu.update({'ligada': True, 'tarefa': job.tarefa, 'job': jid})
            job.estado = 'executando'
            job.cpu = idx
            if nova_fatia:
                job.trocas += 1
                job.execucao_continua_desde = self.tick
                job.fatia_usada = 0
                job.fim_fila_desde = None
            elif job.fim_fila_desde is not None:
                job.fatia_usada = 0
                job.fim_fila_desde = None
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 317–319 | CPU sem job atribuído fica **desligada**. | Req. 1.2: cinza no Gantt; o tempo desligado aparece na barra de status. |
| 321 | `nova_fatia` = o job está entrando agora (não estava executando nesta CPU). | Distingue continuar de começar. |
| 322–324 | Liga a CPU e marca o job como executando nela. | CPU e job ficam coerentes. |
| 325–329 | Se entrou agora: conta uma troca de contexto, anota o início, ganha quantum novo e sai do fim da fila. | Métrica de trocas (arquivo 05) e reinício da fatia. |
| 330–334 | Se esgotou o quantum mas continua (havia CPU para todos os de mesma prioridade): quantum novo, sem troca. | Não houve troca de contexto de verdade. |
| 336–337 | Atualiza os TCBs e devolve os eventos. | |

## Perguntas prováveis na defesa

- **Onde estão os critérios de desempate?** Na tupla da linha 221; o sorteio nas linhas 273–287.
- **Como incluir um algoritmo novo?** Registrar em `escalonadores.py`; a linha 205 passa a usá-lo sem mudar o simulador.
- **Como o quantum funciona com RM/EDF?** Só reveza jobs de mesma prioridade primária. Entre prioridades diferentes, vale sempre o algoritmo.
- **A fila de prontos é por CPU?** Não, é global (linhas 266–270).
- **Quando a CPU é desligada?** Quando não há job elegível para ela (linhas 317–319).
