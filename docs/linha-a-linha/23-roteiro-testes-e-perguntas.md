# 23. Roteiro de testes e perguntas para a defesa (Projeto A + B)

08/12/2026 · branch `feat/projeto-b`. Este documento complementa o [doc 22](22-roteiro-defesa-projeto-b.md), que tem a demonstração de 5 passos.

**Como usar.**
1. Faça a parte 1 (testes automáticos) uma vez.
2. Faça a parte 2 com o programa aberto. Ela cobre cada cenário. Em 08/12 todos os 67 cenários da parte 2 foram executados por script, abrindo a janela de verdade e preenchendo as telas, e todos deram o resultado da coluna "Esperado".
3. Use as partes 3 e 4 como simulado de perguntas: um lê a pergunta, o outro responde sem olhar.

**Como ler as linhas de CPU desta página.**
- Cada caractere é um tick, começando no 0.
- A letra ou número é a tarefa que executou naquele tick. `.` = CPU livre.
- Quando um servidor executa uma aperiódica, aparece a letra da aperiódica (C, D…). Na tela, ela aparece listrada na linha da aperiódica, e o servidor aparece com borda grossa na linha dele.

---

## Parte 1 · Testes automáticos

```
/opt/homebrew/bin/python3.13 testes/rodar_todos.py
```

O esperado é **45/45 passando**. O que cada grupo verifica:

| Script | O que testa |
| --- | --- |
| `rodar_todos.py` (parte A) | Carrega todos os `.cfg`/`.txt` do Projeto A com o teste de escalonabilidade **desligado** e confere que o resultado continua igual ao do Projeto A. |
| `verifica_carregador_b.py` | IDs de texto, ordenação (BS2 antes de BS10), aperiódicas (período 0), esporádicas (período negativo) e chegadas inválidas. |
| `verifica_servidores_b.py` (10 verificações) | Fila FIFO, BS (fig. 2.14), PS (fig. 2.15), DS (fig. 2.16), SS (fig. 2.17, capacidade 5→3→1→3→5), os 4 servidores juntos com um único dono por job e o exemplo do professor (`teste_21`). |
| `verifica_escalonabilidade_b.py` (8 verificações) | Limite de Liu-Layland, EDF, tempo de resposta (tabela 2.3 do livro: R_C = 16), jitter do DS e o formato da mensagem. |
| `verifica_telas_b.py` (3 verificações) | Nova tarefa (4 tipos), editor de tarefa e Gantt/SVG com os marcadores novos. |

Cada script também roda sozinho, por exemplo `/opt/homebrew/bin/python3.13 testes/verifica_servidores_b.py`.

---

## Parte 2 · Roteiro manual, cenário por cenário

Abra com `/opt/homebrew/bin/python3.13 main.py`. A caixa **"Teste de escalonabilidade"** fica marcada por padrão. Quando um cenário pedir para desmarcar, desmarque (o arquivo é recarregado sozinho).

### 2.1 Regressão do Projeto A (nada pode ter mudado)

Com a caixa **desmarcada**, todos estes têm de se comportar como no Projeto A. Com a caixa marcada, só os 4 da última tabela mudam.

| Arquivo | Esperado (caixa desmarcada, CPU0 nos ticks 0–39) | O que observar |
| --- | --- | --- |
| `teste_01_rm_simples.cfg` | `11223311.22.1133.2112.331122..11322311..` | RM: período menor = mais prioridade. |
| `teste_02_edf_simples.cfg` | `11332211.22.1133.2112.331122..11332211..` | EDF: prazo absoluto menor primeiro. |
| `teste_03_multicore.cfg` | 4 CPUs; a CPU3 só é usada a partir do tick 31 | Várias CPUs. |
| `teste_06_empate_sorteio.cfg` | Marcadores "S" de sorteio | Critério 5: o sorteio só desempata. |
| `teste_07_cpus_sobrando.cfg` | CPU2 e CPU3 sempre livres | Mais CPUs que tarefas. |
| `teste_09_aperiodica_ignorada.cfg` | Aviso "Nenhum servidor declarado: … 2 não serão executadas" | Aperiódica sem servidor não roda e não gera estouro falso. |
| `teste_10_quantum_rodizio.cfg` | `32132121....` | Quantum 1: rodízio entre tarefas empatadas. |
| `teste_11_cor_repetida.cfg` | Aviso de cor repetida trocada por #FF9900 | Cores. |
| `teste_12_preempcao_rm.cfg` | `11211..2....` | Marcador de preempção (triângulo roxo). |
| `t_evento_ruim.cfg` | Aviso "evento inválido 'abc'" | Arquivo com erro parcial carrega mesmo assim. |

Arquivos que **mudam com a caixa marcada** (o teste recusa uma tarefa):

| Arquivo | Mensagem com a caixa marcada | Com a caixa desmarcada |
| --- | --- | --- |
| `teste_04_sobreposicao.cfg` | Tarefa 1 impedida (1,60 > 1,00 do EDF) e Tarefa 3 impedida (1,10 > 1,00) | As 3 tarefas rodam, com estouros. |
| `teste_05_deadline_miss.cfg` | "Tarefa 2 impedida de ser escalonada: utilização 1,04 ultrapassa o limite 1,00 do EDF (2 tarefas, 1 CPU)." | Estouro de prazo (X vermelho). |
| `teste_08_eventos_bloqueio.cfg` | Tarefa 3 impedida: 1,27 > 0,78 do RM, "e no teste de tempo de resposta a tarefa 1 terminaria em 20 com prazo 12" | As 3 rodam. |
| `t_sobreposicao.cfg` | Tarefa 2 impedida: 1,93 > 1,66 do RM (2 tarefas, 2 CPUs) | As 2 rodam. |

### 2.2 Leitura do arquivo no Projeto B

| Arquivo | Esperado | O que observar |
| --- | --- | --- |
| `teste_13_ids_texto.cfg` | Ordem na tabela: 1, 2, 10, BS01, BS2, PS02. Avisos: "Servidores reconhecidos: BS01 = Background Server, PS02 = Polling Server, BS2 = Background Server" e o aviso do BS sem capacidade. | `bs01` minúsculo vira `BS01`. Números vêm antes dos textos, e BS2 vem antes de BS10. |
| `teste_14_aperiodicas_esporadicas.cfg` | Carrega 1 e 2 (periódicas) e 3, 4 e 5 (aperiódica/esporádicas). Aviso "Nenhum servidor declarado". | As chegadas da esporádica 5 (`8,0,4`) são ordenadas para 0, 4, 8. |
| `teste_15_esporadica_invalida.cfg` | 3 avisos: chegadas 0 e 3 a menos de 5 ticks; sem chegadas; chegada `abc` inválida. Cada esporádica ruim é ignorada e o resto carrega. | Uma linha ruim não derruba o arquivo. |

### 2.3 Servidores (figuras do capítulo 2.8)

Todos estes são RM com 1 CPU, exceto o `teste_20`. Avance passo a passo e olhe a linha do servidor e a coluna "Falta" da tabela (nos servidores ela mostra `cap. N`).

| Arquivo | CPU0 esperada (ticks 0–39) | Ticks em que o servidor roda | O que mostrar |
| --- | --- | --- | --- |
| `teste_16_background.cfg` (fig. 2.14) | `AAAABBBBBBAAAABBCD..AAAABBBBBBAAAABB....` | BS01: 16, 17 | O BS só roda quando nenhuma periódica quer a CPU. C chega em 5 e só roda em 16. |
| `teste_17_polling.cfg` (fig. 2.15) | `AAAABCBBBBAAAABDBB..AAAABBBBBBAAAABB....` | PS01: 5, 15 | D chega em 12, mas o PS perdeu a capacidade em 10 (não havia ninguém na fila). D só roda em 15. |
| `teste_18_deferrable.cfg` (fig. 2.16, B = 7) | `AAAABCBBBBAADAABB...AAAABBBBBBAAAAB.....` | DS01: 5, 12 | O DS guardou a capacidade e atende D assim que ela chega, em 12. |
| `teste_19_sporadic.cfg` (fig. 2.17 × 2) | `AABBBBBBBCAACBBBDDBBAA......BBAABBBBBBBB` | SS01: 9, 12, 16, 17 | Capacidade em 9, 13, 18, 29 e 36: 5 → 3 → 1 → 3 → 5. Marcadores "+" nas recargas em 29 e 36. |
| `teste_20_varios_servidores.cfg` (RM, 2 CPUs) | CPU0 `1117..55567...72222.111…`, CPU1 `234222..3.111…` | DS01, SS01, BS01 e PS01 rodam | Os 4 tipos juntos. Nenhuma aperiódica é executada por dois servidores. |

**Variação com EDF.** Troque `RM` por `EDF` na 1ª linha do arquivo (salve uma cópia). Os servidores continuam funcionando, agora com prioridade pelo prazo = início do período + P.

| Arquivo em EDF | CPU0 esperada |
| --- | --- |
| teste_16 | `AAAABBBBBBAABBAACD..` |
| teste_17 | `AAAABCBBBBAABBAADB..` |
| teste_18 | `AAAABCBBBBAADBBAA...` |
| teste_19 | `AABBBBBBBBAABBBBCCDD` |

### 2.4 Cenários de borda dos servidores (para testar na hora, se pedirem)

| Cenário | Como montar | Esperado |
| --- | --- | --- |
| Aperiódica sem servidor | `teste_09` ou `teste_14` | Aviso D5; a aperiódica nunca roda e não aparece estouro. |
| Servidor sem aperiódica | Apague as linhas C e D do `teste_17` | O PS não roda nunca. A capacidade vai para 0 em cada início de período. |
| Aperiódica maior que a capacidade | `teste_19`: C tem duração 2, mas só sobra 1 de capacidade | O servidor executa até a capacidade acabar e o resto espera a próxima recarga. |
| Periódica chega enquanto o BS roda | Arquivo novo com as linhas `RM;1;1`, `A;3366CC;0;2;5;5;`, `C;109618;2;4;0;20;` e `BS01;888888;0;1;20;20;` | CPU0 `AACCCAAC..`. A chega em 5 e toma a CPU. C continua sendo do BS01 e termina no tick 7. |
| Dois servidores, uma aperiódica | `teste_20` | O servidor de maior prioridade pega primeiro e marca o job como dele (`job.servidor`). |
| BS com duração/período | Qualquer arquivo com BS | Aviso: a duração e o período do BS são ignorados (D6). |
| Esporádica com chegadas próximas demais | `X;FF0000;0;2;-5;5;0,2` | Na tela "Nova tarefa": erro "as chegadas 0 e 2 estão a 2 tick(s) uma da outra, mas o intervalo mínimo (\|período\|) é 5." |

### 2.5 Tela "Nova tarefa"

Carregue `teste_13_ids_texto.cfg` antes (exceto na linha 4). Ele tem BS01, PS02 e BS2 e usa só 62,5% da CPU, então sobra espaço para as tarefas novas.

**Não use o `teste_17` aqui.** Ele já usa 100% da CPU (A 40% + B 40% + PS 20%), então o teste recusa qualquer periódica, esporádica ou DS nova. Essa recusa está certa, e também serve para demonstrar o teste.

| # | Tipo / valores | Esperado |
| --- | --- | --- |
| 1 | Periódica, duração 1, período 20 | A linha gerada aparece embaixo. Adiciona e aparece no Gantt. |
| 2 | Periódica, duração 10, período 10 | "Tarefa X impedida de ser escalonada: utilização … ultrapassa o limite … do RM". Com a caixa desmarcada, ela é aceita. |
| 3 | Aperiódica, chegada 3, duração 1 | Linha com período `0`. Adiciona; o BS01 a executa no tick 3 (CPU livre). |
| 4 | Aperiódica em arquivo **sem** servidor (ex.: `teste_01`) | Recusada: "nenhum servidor no sistema" (D3). |
| 5 | Esporádica, intervalo 5, chegadas `0,2` | Erro do intervalo mínimo (mesma mensagem do arquivo, sem o "Linha N"). |
| 6 | Esporádica, intervalo 5, chegadas `0,5,12` | Linha com período `-5`. Adicionada. |
| 7 | Servidor, tipo DS | O ID é sugerido sozinho (DS01). Ao adicionar, aparece "Servidor DS01 (Deferrable Server) entrou no sistema." e o losango laranja no Gantt. |
| 8 | Servidor BS, capacidade 5, período 5 | ID sugerido BS02. Adicionado mesmo assim, porque o BS não entra no teste de escalonabilidade. |
| 9 | ID com espaço (`a b`) | "ID inválido ('a b'): o ID 'a b' só pode ter letras, números e '_'." |
| 10 | Cor `GGGGGG` | "cor inválida ('GGGGGG')." |
| 11 | Duração 0 | "duração inválida ('0')." |
| 12 | Ingresso -1 | "ingresso inválido ('-1')." |
| 13 | ID repetido (ex.: `2`) | "Já existe uma tarefa com ID 2. Escolha outro ID." |
| 14 | Cor de outra tarefa (ex.: `3366CC`) | "A cor #3366CC já pertence à Tarefa 2…" |
| 15 | Tipo Periódica com ID `PS09` | "O ID PS09 é reservado para servidores…" |
| 16 | Tipo Servidor com ID `X1` | "O ID de um servidor precisa começar com BS, PS, DS ou SS…" |

### 2.6 Editar tarefa, estado, passos e exportação

| # | Ação | Esperado |
| --- | --- | --- |
| 1 | Editar a aperiódica C do `teste_17` (chegada 5 → 7) | Aceita. O Gantt é recalculado desde o início. Antes da sessão 7, isso dava erro. |
| 2 | Editar a esporádica do `teste_20` | O campo mostra as chegadas (`0,6,12`) e o intervalo positivo (6). O rótulo diz "Tipo: Tarefa 7 (esporádica)". |
| 3 | Editar o PS01, aumentando a duração até reprovar | Recusa com a mensagem de escalonabilidade. |
| 4 | Remover o servidor do `teste_17` | As aperiódicas deixam de rodar. |
| 5 | Mudar o estado de uma tarefa (suspensa/pronta) | Funciona como no Projeto A. |
| 6 | Avançar até 20 e Retroceder até 5 no `teste_19` | A capacidade do SS volta ao valor certo. Os servidores entram no snapshot. |
| 7 | Executar completo e abrir Métricas | Tt, Tw, tr e trocas de contexto por tarefa (só jobs concluídos) e aproveitamento das CPUs. |
| 8 | Exportar SVG | Borda grossa, listras, losango, "+" e legenda com o tipo de cada linha, iguais à tela. |

### 2.7 Exemplo do professor (`teste_21_exemplo_professor.cfg`)

É o arquivo `caso-teste-rt-b-exemplo.txt` que o professor passou, copiado sem nenhuma alteração. Carregue com a caixa marcada.

| O que conferir | Esperado |
| --- | --- |
| IDs | `t01`, `sS1`, `Ps02`, `a003` e `esp02` viram `T01`, `SS1`, `PS02`, `A003` e `ESP02`. A tabela mostra 15 primeiro (número), depois os textos. |
| Avisos | "Tarefa ESP02 impedida de ser escalonada: utilização 1,20 ultrapassa o limite 0,73 do RM (6 tarefas, 1 CPU), e no teste de tempo de resposta a tarefa T02 terminaria em 20 com prazo 15." e "Servidores reconhecidos: SS1 = Sporadic Server, PS02 = Polling Server." |
| Ticks 0–11 | `15 15 T01 T01 T02 A01 A003 . . . A2 A2`. O SS1 roda a esporádica 15 em 0–1 e a A2 em 10–11. O PS02 entra em 5 (losango) e roda A01 e A003 na ordem de chegada. |
| Esporádica 15 | Chega em 0, 11, 21 e 47 (ingresso 0 + cada valor da lista). |
| Recargas | SS1: "+" em 0 (inicial), 10, 20, 30, 40 e 57. PS02: "+" em 5, 20, 35… (a cada 15). Entre 5 e 20 o PS02 não recarrega no meio: ele perdeu a capacidade em 7 porque a fila ficou vazia. |
| Estouros | Só em aperiódica/esporádica: A2 (precisa de 5 ticks em 5, mas o SS1 só dá 2 a cada 10), e 15 nas chegadas 11 e 21 (ficou atrás da A2 na fila FIFO). Nenhuma periódica perde prazo. |
| Caixa desmarcada | A ESP02 também carrega. Ela chega em 14, 17, 20, 37, 44 e 48: as chegadas são **relativas ao ingresso 7** (req. B 1.3). |
| SVG | Na linha da CPU, os blocos aparecem como `T01`, `A2`, `T15`. Antes saía `TT01`; corrigido em 09/12. |

---

## Parte 3 · Perguntas conceituais

### Escalonamento em geral (Projeto A)

1. **O que é escalonamento de tempo real?** É garantir não só que as tarefas executem, mas que terminem até o prazo. O resultado é certo só se chegar a tempo.
2. **RM × EDF.**
   - RM tem prioridade **fixa**: período menor = maior prioridade.
   - EDF tem prioridade **dinâmica**: o prazo absoluto mais próximo ganha.
   - O EDF aproveita até 100% da CPU. O RM tem garantia só até o limite de Liu-Layland (~69% para muitas tarefas).
3. **O que é preempção?** Tirar uma tarefa da CPU porque chegou outra de maior prioridade. No Gantt é o triângulo roxo.
4. **Para que serve o quantum se é tempo real?** Só para desempatar tarefas de **mesma** prioridade (rodízio). Ele não passa por cima da prioridade.
5. **Por que sorteio?** É o último critério de desempate, quando tudo empata. A semente é fixa, então a simulação sempre dá o mesmo resultado.
6. **O que é deadline miss?** A tarefa não terminou até o prazo absoluto (liberação + D). No Gantt é o X vermelho.
7. **Por que 10 ativações?** O requisito 4.4 define que cada periódica termina depois de 10 execuções.

### Tipos de tarefa e servidores (Projeto B)

8. **Periódica, aperiódica e esporádica: diferença?**
   - Periódica: chega a cada P.
   - Aperiódica: chega em instantes imprevisíveis, sem garantia; no arquivo, período 0.
   - Esporádica: também é irregular, mas tem um **intervalo mínimo** entre chegadas; no arquivo, período negativo = −intervalo. Esse mínimo permite dar garantia a ela.
9. **Por que aperiódica não entra direto no RM?** Ela não tem período, então o RM não teria como dar prioridade a ela. Com período 0 ela ficaria com a maior prioridade e poderia fazer as periódicas perderem prazo. Por isso só um servidor a executa (req. B 1.1).
10. **O que é um servidor?** Uma tarefa periódica "de mentira", com capacidade C e período P, que reserva tempo de CPU para as aperiódicas.
11. **BS, PS, DS e SS em uma frase cada.**
    - **BS**: sem capacidade, usa só a CPU que sobra. Nunca atrapalha, mas a aperiódica pode esperar muito.
    - **PS**: recebe C no início de cada período. Se não tem ninguém na fila, perde a capacidade.
    - **DS**: recebe C no início do período e **guarda** até o fim, então responde mais rápido. Pode atrasar mais as periódicas (efeito do "pulo duplo").
    - **SS**: guarda a capacidade como o DS, mas só repõe o que gastou, em início do intervalo ativo + P. Responde rápido como o DS sem prejudicar mais as periódicas que um PS.
12. **Por que o DS prejudica mais as periódicas?** Ele pode executar no fim de um período e, logo em seguida, no início do próximo (2C seguidos). Por isso o teste o trata como uma tarefa com jitter J = P − C.
13. **O que é intervalo ativo do SS?** É o trecho em que o SS tem trabalho e capacidade. A recarga é marcada para início desse intervalo + P, com a quantidade consumida nele. É a versão simplificada (doc 19). Na figura 2.17 o resultado é igual ao do livro.
14. **Qual a prioridade do servidor?** A do mesmo algoritmo: RM pelo período P; EDF pelo prazo = início do período atual + P.
15. **Por que um servidor usa só uma CPU por vez?** Porque ele é uma tarefa, e uma tarefa não roda em duas CPUs ao mesmo tempo (D9).
16. **Por que a fila das aperiódicas é FIFO?** O capítulo (2.8.2) diz que elas são atendidas por melhor esforço com FIFO. Elas não têm prazo garantido.
17. **Por que multiplicaram a figura 2.17 por 2?** O simulador só tem ticks inteiros e o livro usa 2,5 e 4,5. Dobrando tudo, a ordem dos acontecimentos fica igual.

### Escalonabilidade

18. **O que é o teste de escalonabilidade?** É uma verificação **antes** de rodar: se a utilização passa do limite, a tarefa pode perder prazo, e por isso é recusada.
19. **O que é utilização?** U = Σ C/P, a fração da CPU que as tarefas ocupam.
20. **Qual o limite do RM?** Liu-Layland: n·(2^(1/n) − 1). Com 1 tarefa é 1,00; com 2, 0,83; com 3, 0,78; com muitas, tende a 0,69.
21. **O limite do RM é necessário ou suficiente?** É **suficiente**. Passou = garantido. Reprovou = talvez ainda funcione. Por isso, quando reprova com 1 CPU, usamos o **teste exato de tempo de resposta** (cap. 2.5).
22. **Como funciona o tempo de resposta?** Para cada tarefa, soma a duração dela com a interferência das mais prioritárias: W = C + Σ ⌈(W + J)/P_j⌉·C_j. Repete até W parar de mudar. Se W ≤ D, passa.
23. **E o EDF?** U ≤ 1 (por CPU) é necessário e suficiente.
24. **Como entram os servidores?** PS e SS como periódicas C/P. O DS com jitter P − C. O BS fica fora, porque só usa sobras. As aperiódicas ficam fora, porque o servidor as absorve. A esporádica entra como C/|período|, o pior caso.
25. **E com várias CPUs?** Limite × número de CPUs. É uma simplificação declarada (D10), porque o capítulo só trata uma CPU.
26. **Por que a caixa "Teste de escalonabilidade"?** Para provar que o Projeto A continua igual: com ela desmarcada, dá para ver estouros de prazo, que o Projeto A precisava mostrar.
27. **Por que a tarefa B do `teste_18` ficou com 7 e não 8?** Com 8, o pior caso do DS faz B terminar em 21 > 20. O livro também não garante esse conjunto. Com 7 o comportamento do DS na figura é o mesmo.

28. **No exemplo do professor, a esporádica `esp02` tem ingresso 7 e chegadas `7,10,13…`. Por que ela chega em 14, e não em 7?** O req. B 1.3 diz que cada instante da lista é relativo ao instante de criação: "para uma tarefa criada no tempo 10, o valor 5 indica que ela só fica pronta no tempo 15". Então 7 + 7 = 14. Se o professor quis dizer instantes absolutos, a mudança é só em `instantes_de_chegada` (`simulador.py`).
29. **O teste aceitou a tarefa 15, mas ela perdeu prazo. O teste está errado?** Não. O teste garante as **periódicas**, e nenhuma perdeu prazo. A esporádica entra na conta como C/|T| para reservar espaço na CPU, mas quem a executa é um servidor, que atende a fila em FIFO por melhor esforço. A 15 ficou atrás da A2, que é grande (5 ticks) para a capacidade do SS1 (2 a cada 10). Para garantir a 15, seria preciso um servidor só para ela (ex.: SS com C = 2 e P = 10).
30. **Por que a ESP02 foi recusada?** Ela chega a cada 3 ticks com duração 1 (utilização 0,33). Somada ao resto, a utilização vai a 1,20, mais do que 1 CPU aguenta. Nenhum teste aprovaria isso.
---

## Parte 4 · "Onde está no código…?"

Os números de linha são da versão de 08/12. Se mudarem, procure pelo nome da função.

### Leitura do arquivo e tipos

| Pergunta | Onde |
| --- | --- |
| Onde o arquivo é lido? | `configuracao.py`, `CarregadorConfiguracao.carregar` (linha 184) |
| Onde se decide se a tarefa é periódica, aperiódica ou esporádica? | `tarefa.py`, propriedade `Tarefa.tipo` (linha 126), pelo sinal do período |
| Onde se reconhece que um ID é servidor (BS/PS/DS/SS)? | `tarefa.py`, `FORMATO_SERVIDOR` (linha 19) e `tipo_servidor` (linha 79) |
| Onde o ID minúsculo vira maiúsculo? | `tarefa.py`, `normalizar_id` (linha 32) |
| Onde está a ordem BS2 antes de BS10? | `tarefa.py`, `chave_ordenacao_id` (linha 55) |
| Onde as chegadas da esporádica são validadas (intervalo mínimo)? | `configuracao.py`, `parsear_chegadas` (linha 144) |
| Onde as aperiódicas são separadas das periódicas? | `configuracao.py`, `_ler_tarefas` (linha 360), que devolve duas listas |
| Onde sai o aviso "Servidores reconhecidos" e "Nenhum servidor declarado"? | `configuracao.py`, `_avisos_de_servidores` (linha 239) |
| Onde se trata a cor repetida? | `configuracao.py`, `_resolver_cores_repetidas` (linha 522) |

### Simulação (núcleo)

| Pergunta | Onde |
| --- | --- |
| Onde está o laço de um tick? | `simulador.py`, `passo` (linha 853) |
| Onde os jobs são liberados a cada tick? | `simulador.py`, `_processar_tick` (linha 326) |
| Onde se detecta o deadline miss? | `simulador.py`, `_processar_tick`, evento `deadline_miss` (linha 376) |
| Onde o RM e o EDF estão definidos? | `escalonadores.py`, `registrar_algoritmo` (linhas 33 e 38) |
| Onde a prioridade de um job é calculada? | `simulador.py`, `_prioridade_primaria` (linha 525) e `_chave_job` (linha 541) |
| Onde está o quantum/rodízio? | `simulador.py`, `_aplicar_quantum` (linha 564) |
| Onde está o sorteio de desempate? | `simulador.py`, `_escalonar`, critério 5 (por volta da linha 728); gerador em `__init__` (linha 54) |
| Onde se escolhe quem fica com cada CPU? | `simulador.py`, `_escalonar` (linha 704) |
| Onde a tarefa termina após 10 ativações? | `constantes.py`, `ATIVACOES_POR_TAREFA` (linha 10); uso em `simulador.py`, `total_ativacoes` (linha 108) |
| Onde ficam os snapshots para voltar passo? | `simulador.py`, `_criar_snapshot` (linha 1039) e `_restaurar_snapshot` (linha 947) |
| Onde são calculadas as métricas? | `simulador.py`, `calcular_metricas` (linha 1086) |

### Servidores (Projeto B)

| Pergunta | Onde |
| --- | --- |
| Onde fica o estado de cada servidor (capacidade, recargas)? | `simulador.py`, `self.servidores`, criado por `_novo_estado_servidor` (linha 137) |
| Onde a aperiódica é impedida de entrar no RM/EDF? | `simulador.py`, `_escalonar`, filtro `not self._eh_aperiodico(jid)` (linha 712) |
| Onde está a fila FIFO de aperiódicas? | `simulador.py`, `_fila_aperiodicas` (linha 618) |
| Onde o BS pega as CPUs que sobraram? | `simulador.py`, `_atender_background` (linha 673) |
| Onde PS, DS e SS escolhem a aperiódica? | `simulador.py`, `_candidatos_servidores` (linha 635) |
| Onde o PS perde a capacidade sem trabalho? | `simulador.py`, `_candidatos_servidores`, `estado['capacidade'] = 0` (linha 662) |
| Onde se garante que cada aperiódica tem um único servidor? | `simulador.py`, `_candidatos_servidores`, campo `job.servidor` (linhas 654–666); o campo é criado em `job.py` |
| Onde está a prioridade do servidor? | `simulador.py`, `_prioridade_servidor` (linha 152) |
| Onde a capacidade é gasta? | `simulador.py`, `passo`, `capacidade -= 1` (linha 881) |
| Onde PS e DS recarregam e o SS repõe? | `simulador.py`, `_recarregar_servidores` (linha 464), evento `recarga` |
| Onde o SS marca a reposição (intervalo ativo)? | `simulador.py`, `_atualizar_intervalos_ss` (linha 498) |
| Onde é gerado o evento de entrada do servidor? | `simulador.py`, `_processar_tick`, evento `entrada_servidor` (linha 422) |
| Onde a aperiódica sem servidor deixa de ser liberada? | `simulador.py`, `_aperiodicas_executaveis` (linha 129) |

### Escalonabilidade

| Pergunta | Onde |
| --- | --- |
| Onde está o teste? | `escalonabilidade.py` (arquivo novo) |
| Onde está a fórmula de Liu-Layland? | `escalonabilidade.py`, `limite_rm` (linha 61) |
| Onde está o teste de tempo de resposta? | `escalonabilidade.py`, `tempo_resposta` (linha 68); a fórmula está na linha 85 |
| Onde entra o jitter do DS? | `escalonabilidade.py`, `_itens` (linha 49) |
| Onde se decide quem entra na conta (BS fora, esporádica C/\|T\|)? | `escalonabilidade.py`, `_itens` (linha 36) |
| Onde a mensagem "impedida de ser escalonada" é montada? | `escalonabilidade.py`, `verificar` (linha 98) |
| Onde o arquivo é filtrado tarefa por tarefa? | `escalonabilidade.py`, `filtrar` (linha 130), chamado em `configuracao.py` (linha 222) |
| Onde está a caixa "Teste de escalonabilidade"? | `interface.py`, `_montar_barra_de_ferramentas` (linha 134) e `_ao_mudar_teste_escalonabilidade` (linha 139) |
| Onde a tela de nova tarefa aplica o teste? | `interface.py`, `_impedida_pelo_teste` (linha 144) |

### Telas e desenho

| Pergunta | Onde |
| --- | --- |
| Onde está a tela "Nova tarefa"? | `interface.py`, `abrir_nova_tarefa` (linha 401) |
| Onde a tela monta a linha do .txt? | `configuracao.py`, `montar_linha` (linha 262) |
| Onde a linha é lida com o mesmo leitor do arquivo? | `configuracao.py`, `ler_linha_de_tarefa` (linha 287) |
| Onde se recusa a aperiódica sem servidor (D3)? | `interface.py`, `abrir_nova_tarefa`, função interna `aplicar` (linha 547) |
| Onde está o editor de tarefa? | `interface.py`, `abrir_editor_de_tarefa` (linha 570) |
| Onde se desenha o Gantt? | `interface.py`, `desenhar_gantt` (linha 910) |
| Onde se desenha a borda grossa do servidor? | `interface.py`, `desenhar_gantt` (linha 973) |
| Onde se desenham as listras? | `interface.py`, `_listras` (linha 1034) |
| Onde se desenham o losango e o "+"? | `interface.py`, `desenhar_gantt` (linhas 1024–1030); no SVG, `exportador_svg.py` (linhas 163–166) |
| Onde está a legenda com o tipo de cada linha? | `tarefa.py`, `rotulo_legenda` (linha 135); usada em `interface.py`, `desenhar_legenda` (linha 1056) |
| Onde estão as cores dos marcadores novos? | `constantes.py`, `COR_ENTRADA_SERVIDOR` e `COR_RECARGA` (linhas 29–30) |
| Onde se exporta o SVG? | `exportador_svg.py`, `ExportadorSVG.exportar` (linha 20) |

---

## Parte 5 · Checklist do dia

- [ ] `git pull` da branch e `rodar_todos.py` com 45/45.
- [ ] Programa aberto; `teste_17` carregado.
- [ ] VS Code com `simulador.py`, `escalonabilidade.py`, `configuracao.py` e `interface.py` abertos.
- [ ] `docs/Projeto_B_telas.pdf` e este roteiro abertos.
- [ ] Saber de cor: a diferença PS/DS/SS, a fórmula de Liu-Layland, por que existe a caixa do teste e as duas mudanças nos exemplos do livro (fig. 2.17 × 2 e B = 7 na 2.16).
