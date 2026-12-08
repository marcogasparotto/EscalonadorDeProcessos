# 18. Projeto B · Polling Server e Deferrable Server (sessão 3)

08/12/2026 · branch `feat/projeto-b`. Os números de linha são desta versão (antes da sessão 4).

## Para que serve

O BS (sessão 2) só usa sobras de CPU. O **Polling Server (PS)** e o **Deferrable Server (DS)** são diferentes: cada um é uma "tarefa periódica" com **capacidade** C (a duração da linha) e **período** P. Eles disputam a CPU com as periódicas, com prioridade dada pelo próprio algoritmo (no RM, pelo período; decisão D8).

| | Polling Server (PS) | Deferrable Server (DS) |
| --- | --- | --- |
| Recarga | a capacidade volta a C no início de cada período | igual |
| Sem aperiódica pendente | **perde** a capacidade até o próximo período | **guarda** a capacidade durante o período |
| Resultado | a aperiódica que chega "atrasada" espera o próximo período | a aperiódica é atendida na hora, se ainda houver capacidade |

Exemplo do livro (figuras 2.15 e 2.16), mesmo conjunto da figura 2.14 com um servidor C=1, P=5:

- **PS (`teste_17_polling.cfg`)**: CPU 0 = `AAAABCBBBBAAAABDBB..`. Em t=0 não há aperiódica, o PS perde a capacidade. Em t=5 C chega junto com o período e roda na hora. Em t=10 de novo não há nada, perde. D chega em 12 e só roda em 15.
- **DS (`teste_18_deferrable.cfg`)**: CPU 0 = `AAAABCBBBBAADAABB...` (B com duração 7 desde a sessão 5; ver doc 20). O DS guardou a capacidade desde t=10, então D roda em 12, interrompendo A.

Arredondamento: no livro D dura 0,5. O simulador só tem ticks inteiros, então D dura 1.

## Como o servidor "compete como uma periódica"

A cada tick, cada PS/DS com capacidade escolhe o primeiro job da fila FIFO (ou o job que ele já tinha começado). Esse job entra na lista do RM/EDF, mas com a **prioridade do servidor**, não a dele. Se ganhar a CPU, executa e gasta 1 de capacidade por tick. Quando a capacidade chega a 0, o job sai da CPU e espera a próxima recarga (continua sendo daquele servidor, D9).

## simulador.py

| Linhas | O que faz |
| --- | --- |
| 23 | Importa `SimpleNamespace`, usado para criar um "job de mentira" com o prazo do servidor. |
| 72 | `self.servidores`: estado dinâmico de cada PS/DS/SS (capacidade, período atual). |
| 124–127 | `_ids_servidores_com_capacidade`: lista dos PS, DS e SS. |
| 129–134 | `_aperiodicas_executaveis`: agora vale **qualquer** servidor, não só o BS. |
| 137–150 | `_novo_estado_servidor`: estado inicial. A primeira recarga é no ingresso do servidor. |
| 152–169 | `_prioridade_servidor`: pergunta ao algoritmo registrado (RM, EDF) qual a prioridade do servidor. RM devolve o período; EDF, o prazo = início do período + P (D8). |
| 189–191 | `reiniciar` cria o estado de cada servidor. |
| 231–254 | TCB de qualquer servidor: "Executando", "Pronta" (tem job e capacidade, mas alguém mais prioritário está na CPU) ou "Ocioso". A coluna "Restante" mostra a capacidade. |
| 418–421 | Nenhum servidor libera jobs próprios. |
| 451–453 | Depois das chegadas, recarrega os servidores. A ordem importa: o PS precisa ver se chegou aperiódica no início do período. |
| 460–482 | `_recarregar_servidores`: no início de cada período (ingresso + k·P) a capacidade volta a C. Gera o evento `recarga`, que a sessão 7 desenha no Gantt (sinalização D1). |
| 489–492 | Um job aperiódico de PS/DS/SS roda na prioridade do servidor (cap. 2.8: "no nível de prioridade da tarefa servidora"). |
| 592–631 | `_candidatos_servidores`: o servidor mais prioritário escolhe primeiro. Pega o job que já era dele ou o primeiro da fila sem dono. Se não houver nada para executar, o **PS zera a capacidade** (linha 619); o DS guarda. |
| 672–676 | Os jobs escolhidos pelos servidores entram na disputa do RM/EDF. |
| 717–720 | Se o servidor não ganhou a CPU agora, o job volta a ficar sem dono. |
| 777 | A CPU guarda qual servidor está executando a aperiódica. |
| 834–836 | Cada tick executado gasta 1 de capacidade do servidor. |
| 915, 1010 | O estado dos servidores vai para o histórico, para o "Retroceder" funcionar. |

## Outros arquivos

| Arquivo · linhas | O que faz |
| --- | --- |
| configuracao.py 232–240 | Saiu o aviso temporário "o PS/DS/SS ainda executa como periódica". O aviso D5 vale quando não há **nenhum** servidor. |
| interface.py 774–776 | Na linha de um PS/DS/SS, a coluna "Restante" mostra `cap. 1`, a capacidade que sobra. |
| testes/verifica_servidores_b.py | Verificações 6 (figura 2.15) e 7 (figura 2.16). |

## Perguntas que a banca pode fazer

**"Qual a diferença entre PS e DS?"**
Os dois recebem C no início do período. O PS, se não houver aperiódica esperando, perde a capacidade até o próximo período. O DS guarda. Por isso, no teste 17, D espera até 15 no PS, e no teste 18 roda em 12 no DS. A diferença no código é uma linha: simulador.py 619.

**"Qual a prioridade do servidor?"**
A do algoritmo, como uma periódica. No RM, período 5 é o menor, então o servidor é o mais prioritário. No EDF, o prazo é o fim do período atual do servidor (simulador.py 152–169).

**"O que acontece quando a capacidade acaba no meio de uma aperiódica?"**
O job sai da CPU (as periódicas tomam o lugar) e espera a próxima recarga. Ele continua sendo do mesmo servidor (D9).
