# 4. simulador.py · passo e histórico

## Para que serve

As linhas 339–469 fazem o tempo andar e guardam a memória da simulação. `passo` executa um tick. `executar_completo` repete `passo` até o fim. O histórico de snapshots permite avançar e retroceder (req. 1.5.2). Por fim, há as duas formas de o usuário mudar a simulação no meio do caminho: editar parâmetros/tarefas e editar o estado de uma tarefa.

## Linhas 339–370 · `passo`: um tick

```python
    def passo(self):
        if self.finalizado:
            return False
        inicio, fim = self.tick, self.tick + 1
        blocos = []
        for idx, cpu in enumerate(self.cpus):
            jid = cpu.get('job')
            if jid is not None:
                job = self.jobs[jid]
                job.restante -= 1
                job.tempo_cpu += 1
                job.fatia_usada += 1
                if job.primeira_execucao is None:
                    job.primeira_execucao = inicio
                blocos.append((job.tarefa, idx, inicio, fim, 'executando'))
        for job in self.jobs.values():
            if job.estado == 'suspensa':
                blocos.append((job.tarefa, None, inicio, fim, 'suspensa'))
            elif job.estado == 'pronta' and job.conclusao is None:
                job.tempo_espera += 1
        self.tick = fim
        eventos = self._processar_tick(self.tick)
        eventos += self._escalonar()
        self._sincronizar_tcbs()
        self.finalizado = all(...)
        self._registrar_snapshot(eventos, blocos)
        return True
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 341–342 | Se já terminou, não faz nada e devolve `False`. | A interface usa o `False` para parar o "Reproduzir". |
| 343 | O intervalo simulado é `[tick, tick+1)`. | Um passo = um tick (req. 1.1). |
| 344 | Lista de blocos deste intervalo. | Cada bloco vira um retângulo no Gantt. |
| 345–347 | Para cada CPU ocupada… | Quem foi escalonado no fim do tick anterior executa agora. |
| 349 | …desconta 1 tick do que falta. | Quando chegar a 0, a próxima chamada de `_processar_tick` conclui o job. |
| 350 | Soma 1 ao tempo de CPU usado. | Usado pelos eventos de bloqueio e pelo aproveitamento. |
| 351 | Soma 1 à fatia do quantum. | Usado por `_aplicar_quantum`. |
| 352–353 | Se é a primeira vez que executa, anota o tick. | Base do tempo de resposta Tr. |
| 354 | Grava `(tarefa, CPU, início, fim, 'executando')`. | O Gantt pinta a cor da tarefa e escreve a CPU (req. 2.1). |
| 355–357 | Jobs suspensos geram bloco `'suspensa'` sem CPU. | Bloco preto no Gantt. |
| 358–359 | Jobs prontos somam 1 tick de espera. | Base do tempo de espera Tw. O Gantt não desenha nada para eles ("ausência de cor"). |
| 360 | O relógio avança. | |
| 361–363 | Processa o novo tick, escalona e sincroniza o TCB. | Arquivos 02 e 03. |
| 364–368 | `finalizado` = toda tarefa liberou 10 e concluiu 10. | Req. 4.4. |
| 369 | Grava o snapshot com os eventos e blocos. | Histórico para retroceder. |

## Linhas 372–384 · `executar_completo`

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 376–377 | Se o usuário estava num passo antigo, volta ao último snapshot. | Sem isso os passos novos iriam depois de snapshots antigos e o Gantt duplicaria blocos. |
| 378–383 | Chama `passo` até terminar. | Modo completo, sem intervenção (req. 1.5b). |
| 380–381 | Para com erro depois de 200.000 passos. | Proteção contra laço infinito. |
| 384 | Exibe o último passo. | A tela mostra só o resultado final (req. 1.5.3). |

## Linhas 387–408 · restaurar, avançar, retroceder

```python
    def _restaurar_snapshot(self, indice):
        snap = self.historico[indice]
        self.tick = snap['tick']
        self.estado_tarefas = copy.deepcopy(snap['estado_tarefas'])
        self.jobs = copy.deepcopy(snap['jobs'])
        self.cpus = copy.deepcopy(snap['cpus'])
        self.proximo_job_id = snap['proximo_job_id']
        self.finalizado = snap['finalizado']
        self.rng.setstate(snap['rng_state'])
        self.indice_historico = indice
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 388–389 | Pega o snapshot e volta o relógio. | "Retroceder tem impacto no relógio global" (req. 1.5.2). |
| 390–392 | Copia **profundamente** TCB, jobs e CPUs do snapshot. | Se não copiasse, mexer no estado atual estragaria o snapshot guardado. |
| 393–394 | Restaura o contador de IDs e a flag de fim. | |
| 395 | Restaura o estado do gerador aleatório. | Avançar de novo repete o mesmo sorteio. |
| 396 | Atualiza o índice exibido. | |
| 398–402 | `avancar`: se há snapshot à frente, só restaura; senão simula um passo novo. | Avançar não recalcula o que já foi calculado. |
| 404–408 | `retroceder`: restaura o snapshot anterior; no passo 0 devolve `False`. | |

## Linhas 410–420 · `aplicar_edicao_e_reconstruir`

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 415 | Anota até qual tick o usuário tinha chegado. | Para voltar ao mesmo ponto depois de editar. |
| 416 | Refaz o dicionário `id → Tarefa`. | A edição pode ter adicionado ou removido tarefas. |
| 417–419 | Reinicia e roda `passo` até o tick anotado. | Req. 3.1: configurar durante a simulação. |
| 420 | Exibe o último passo. | |

Limitação documentada nas linhas 413–414: o passado também é recalculado com os valores novos.

## Linhas 422–442 · editar o estado de uma tarefa

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 424–425 | Aceita só `pronta` ou `suspensa`; senão, erro. | "Executando" quem decide é o escalonador. Mudança inválida avisa o usuário (req. 3.4). |
| 426–428 | Sem job vivo, erro "não possui ativação pendente". | Não há o que alterar. |
| 429 | Corta o histórico depois do passo atual. | O futuro antigo deixa de valer: nasce uma nova ramificação. |
| 430–432 | Tira o job da CPU e aplica o estado; suspensa dura 1 tick. | |
| 433–436 | Desmarca o fim, reescalona e **substitui** o snapshot atual. | A tela mostra o efeito na hora, no mesmo tick. |
| 438–442 | `_substituir_snapshot_atual`: junta os eventos antigos com os novos e troca o snapshot. | Mantém os blocos já desenhados deste passo. |

## Linhas 444–469 · criar snapshot e juntar blocos

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 445–455 | Snapshot = tick, cópias de TCB, jobs, CPUs, eventos e blocos, contador de IDs, flag de fim e estado do gerador. | Tudo que é preciso para voltar exatamente a este ponto. |
| 457–459 | `_registrar_snapshot`: acrescenta no fim e aponta o índice para ele. | |
| 461–469 | `obter_todos_os_blocos`: junta blocos e eventos dos snapshots 0 até o índice pedido, anotando o tick de cada evento. | O Gantt da tela desenha até o passo exibido; o SVG desenha tudo. |

## Perguntas prováveis na defesa

- **Como funciona o retroceder?** Cada passo guarda um snapshot completo (linhas 444–455). Retroceder restaura o anterior com `deepcopy` (387–396), inclusive o relógio e o estado do sorteio.
- **Avançar depois de retroceder recalcula?** Não: restaura o snapshot seguinte (399–401). Só simula se estiver no fim do histórico.
- **O que acontece ao editar o estado no meio?** O futuro é descartado (429) e a simulação segue por um caminho novo.
- **Por que `deepcopy`?** Objetos Python são referências; sem cópia profunda, o snapshot mudaria junto com o estado atual.
