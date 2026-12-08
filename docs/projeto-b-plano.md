# Projeto B · plano, anotações do professor e dúvidas

26/11/2026 · branch `feat/projeto-b` · atualizado com a seção 2.8 do capítulo "O Escalonamento de Tempo Real" (Farines, Fraga e Oliveira, *Sistemas de Tempo Real*, cap. 2, p. 48–58)

## 1. Anotações do atendimento com o prof. Marco Aurélio (repassadas pela turma)

| # | Anotação | Situação no nosso projeto |
| --- | --- | --- |
| A1 | Req. B 1.1, correção do texto: são as tarefas **aperiódicas ou esporádicas** que não podem interferir nas periódicas (o PDF diz "periódicas ou esporádicas" por engano). | **Já seguimos.** Desde a sessão 1, aperiódicas e esporádicas ficam em `Configuracao.aperiodicas`, fora da fila do RM/EDF. Só um servidor as executa (sessões 2 a 4). |
| A2 | Req. B 1.3: a verificação do intervalo mínimo fica no carregador do arquivo ("config.c" no C; no nosso código, `configuracao.py`). Se a tarefa não passar, o usuário vê o motivo. Carregar o resto do arquivo ou não é decisão da dupla, desde que seja justificada. Sugestão do professor: ignorar a esporádica com aviso. | **Já seguimos.** `parsear_chegadas` (configuracao.py 139–176) faz a verificação; a esporádica inválida sai com aviso e o resto carrega (364–382). Justificativa: a verificação é feita linha por linha, e uma linha ruim não deve tirar as outras tarefas da simulação. Aviso ajustado para "A tarefa foi ignorada." (D4). |
| A3 | Formato do aviso quando o teste de escalonabilidade reprova: `tarefa X impedida de ser escalonada: motivo`, mostrando **a utilização, o limite e o algoritmo**. | **Feito em 08/12 (sessão 5, doc 20).** Mensagem "Tarefa X impedida de ser escalonada: utilização U ultrapassa o limite L do RM (n tarefas, m CPUs)". |
| A4 | Inserção manual de tarefa: seletor de tipo (aperiódica ou esporádica). A esporádica precisa aceitar várias ocorrências (a lista de eventos). Sugestão: o modo manual gera o mesmo texto de uma linha do .txt; também pode ser só formulário. | **Feito em 08/12 (sessão 7, doc 21).** Seletor com 4 tipos; a tela monta a linha do .txt e usa o mesmo leitor do arquivo. |
| A5 | Quando um servidor entra no sistema, mostrar uma sinalização. | **Feito.** Aviso "Servidores reconhecidos" ao carregar (sessão 2) e losango de entrada no Gantt/SVG (sessão 7). |
| A6 | Testes: um caso por servidor (4 casos) e um caso com vários servidores. | **Feito.** `teste_16` a `teste_19` (um por servidor, figuras 2.14 a 2.17) e `teste_20_varios_servidores`. |

## 2. Plano técnico corrigido (10 linhas, revisado com o capítulo 2.8)

1. **IDs (feito):** número continua número; texto vira maiúsculas. Uma única chave de ordenação para o eixo Y: números primeiro, depois textos.
2. **Tipos (feito):** o sinal do período decide. > 0 periódica (ou servidor, se o ID for BS/PS/DS/SS), 0 aperiódica, < 0 esporádica. A esporádica que viola o intervalo mínimo é **ignorada com aviso**; o resto carrega (A2).
3. **Sessão 2 (feito em 27/11):** cada chegada de aperiódica ou esporádica vira um job numa fila global própria, **FIFO** (ordem de chegada, como no cap. 2.8.2), separada da fila das periódicas. Elas nunca entram no RM/EDF direto (A1).
4. **Servidor (PS, DS, SS):** é uma tarefa periódica com capacidade C = `duracao` e período P = `periodo`, com prioridade dada pelo próprio algoritmo, igual a uma periódica (no RM, pelo período). Quando é escolhido, tira o primeiro job da fila FIFO e o executa, gastando 1 de capacidade por tick. Um servidor usa no máximo uma CPU por vez.
5. **Sessão 2, BS (cap. p. 49–50), feito em 27/11:** sem capacidade. Fica abaixo de todas as periódicas e só executa quando a fila de prontas das periódicas está vazia. Teste `teste_16_background` reproduz a figura 2.14.
6. **Sessão 3, PS e DS (p. 50–53), feito em 08/12:**
   - **PS:** no início de cada período a capacidade volta a C. Se não houver aperiódica pendente nesse instante, a capacidade se perde até o próximo período. Teste `teste_17_polling`, figura 2.15.
   - **DS:** guarda a capacidade durante todo o período e atende na hora quem chegar. A capacidade volta a C no início de cada período. Teste `teste_18_deferrable`, figura 2.16.
7. **Sessão 4, SS (p. 53–56), feito em 08/12 (reposição simplificada, ver doc 19):** guarda a capacidade como o DS, mas não a restaura no início do período. O que for gasto é reposto em RT = início do intervalo ativo + P. Intervalo ativo é o trecho em que roda uma tarefa de prioridade igual ou maior que a do servidor. A quantidade reposta é igual à consumida nesse intervalo. Teste `teste_19_sporadic` (figura 2.17) e `teste_20_varios_servidores` (A6).
8. **Sessão 5, escalonabilidade (cap. 2.4, 2.5 e 2.8), feito em 08/12 (ver doc 20; RM com 1 CPU também usa o tempo de resposta, e o DS entra com jitter P − C em vez da eq. 19):** testes de utilização no carregamento e na tela de nova tarefa, com a mensagem no formato do professor (A3).
   - RM, periódicas: limite de Liu-Layland `n(2^(1/n) − 1)`.
   - PS e SS: entram na conta como uma periódica comum (C/P), que é o que o capítulo diz para os dois.
   - DS: limite próprio do capítulo, `U_P ≤ ln((U_DS + 2)/(2·U_DS + 1))`.
   - BS: não entra, porque só usa sobras.
   - EDF: U ≤ 1 por CPU, com os servidores contados como C/P.
   - Exemplo de mensagem: `Tarefa 7 impedida de ser escalonada: utilização 0,93 ultrapassa o limite 0,78 do RM (3 tarefas, 1 CPU).`
9. **Sessão 7, tela de nova tarefa, feito em 08/12 (doc 21):** seletor de tipo. A esporádica ganha um campo de ocorrências (`0,5,12`). O formulário **monta a linha do .txt** e a passa pelo mesmo leitor do arquivo, então as validações e as mensagens são as mesmas do carregamento. A linha gerada aparece na tela antes de confirmar (A4).
10. **Sessão 7, Gantt e SVG, feito em 08/12 (doc 21):** servidor com borda grossa; aperiódica com listras dentro do bloco do servidor; marcador de sinalização quando um servidor entra no sistema (A5); tudo com legenda.

### Testes previstos (A6)

| Arquivo | Sessão | O que mostra |
| --- | --- | --- |
| `teste_16_background.cfg` | 2 | Figura 2.14: A (C=4, P=10), B (C=8, P=20) e aperiódicas C e D; o BS01 só as executa depois que a carga periódica termina. |
| `teste_17_polling.cfg` | 3 | Figura 2.15: PS01 (C=1, P=5). C chega em t=5 e é atendida na hora; D chega em t=12, depois que o PS se suspendeu, e espera até t=15. |
| `teste_18_deferrable.cfg` | 3 | Figura 2.16: o mesmo conjunto com DS01; D é atendida em t=12, porque o DS guardou a capacidade. |
| `teste_19_sporadic.cfg` | 4 | Figura 2.17: A (1, 5), B (6, 14), SS01 (P=10); reposição em RT = início do intervalo ativo + 10. |
| `teste_20_varios_servidores.cfg` | 4 | BS + PS + DS + SS juntos disputando a mesma fila de aperiódicas; cada job é pego por um único servidor. |

Os testes 16 a 19 reproduzem as figuras do capítulo. Assim o resultado esperado de cada um já está desenhado no livro e serve de prova na defesa. O simulador só tem ticks inteiros, então tempos fracionários do livro (D com 0,5 de duração; C chegando em 4,5) são arredondados para inteiros e o arredondamento é anotado no próprio arquivo de teste.

## 3. Decisões tomadas (26/11/2026)

A dupla seguiu a recomendação em todas as dúvidas. O texto original de cada dúvida está logo abaixo, para referência na defesa.

| # | Decisão | Quando entra | Justificativa para a banca |
| --- | --- | --- | --- |
| D1 | Sinalização nas duas formas: (1) aviso ao carregar listando os servidores reconhecidos (`BS01 = Background Server`); (2) marcador próprio no Gantt e no SVG no instante em que o servidor chega e quando recebe capacidade nova, com legenda. | Aviso: sessão 2. Marcador: sessão 7. | Cobre as duas leituras da anotação: o usuário sabe na hora que o arquivo tem servidores, e o Gantt mostra quando cada um entra. |
| D2 | O seletor de tipo da tela "Nova tarefa" tem quatro opções: periódica, aperiódica, esporádica e servidor (BS/PS/DS/SS). | Sessão 7. | A tela já criava periódicas; ela não pode perder isso, e o req. B 3 fala de criar servidores durante a execução. |
| D3 | Teste de escalonabilidade: periódicas, PS e SS entram como C/P; o DS entra como C/P e, no teste de tempo de resposta, com jitter P − C (ver doc 20; substituiu a eq. 19); o BS não entra. A esporádica entra como `duração / abs(período)`, o pior caso. A aperiódica não altera a utilização (o servidor a absorve), mas, quando criada pela tela, é recusada se não houver nenhum servidor para executá-la (no arquivo vale D5). | Sessão 5. | Cap. 2.8: o PS e o SS podem ser trocados por uma periódica (C, P) no teste do RM, e o DS tem limite próprio. A esporádica com intervalo mínimo tem garantia de projeto, equivalente a um SS dedicado com P = intervalo mínimo (p. 56). |
| D4 | Esporádica que viola o intervalo mínimo: o aviso diz "A tarefa foi ignorada." (termo do professor). | **Feito em 26/11** (configuracao.py 375). | Usar o mesmo termo do professor evita ambiguidade. |
| D5 | Arquivo com aperiódicas e nenhum servidor: carrega e avisa "nenhum servidor declarado: as aperiódicas X, Y não serão executadas". | Sessão 2. | Não recusa um arquivo que respeita o formato (req. 3.3.7), mas deixa claro por que elas não aparecem no Gantt. |
| D6 | BS sem capacidade: a duração e o período da linha BSxx não limitam o servidor (aviso ao carregar). O BS fica abaixo de todas as periódicas e só executa com a fila das periódicas vazia. | Sessão 2. | É a definição do capítulo (p. 49): o BS atende "quando a fila de prontos envolvendo tarefas periódicas está vazia", sem capacidade. |
| D7 | Fila de aperiódicas FIFO (ordem de chegada; empate pelo ID). O prazo de uma aperiódica é mostrado no Gantt se estourar, mas não muda a ordem da fila. | Sessão 2. | Cap. 2.8.2 (p. 58): as aperiódicas são atendidas por "melhor esforço usando políticas FIFO". |
| D8 | Prioridade do servidor dada pelo mesmo algoritmo das periódicas: no RM, pelo período; no EDF, prazo = início do período do servidor + P. | Sessões 2 a 4. | O capítulo atribui a prioridade do servidor pelo RM, "como as outras tarefas da carga periódica" (p. 50). Com EDF, o prazo = fim do período mantém a mesma ideia. |
| D9 | Um servidor executa em no máximo uma CPU por vez, e cada job aperiódico é de um único servidor até terminar. | Sessão 2. | O servidor é uma tarefa; o req. B 2.2 diz que quem pega uma aperiódica a torna inacessível aos outros. |
| D10 | O capítulo é monoprocessador. Com várias CPUs, o teste de utilização compara a utilização total com o limite × número de CPUs, e a mensagem diz isso. | Sessão 5. | Simplificação declarada: o enunciado exige várias CPUs, e o capítulo não traz teste para multiprocessador. |

### O que o capítulo 2.8 define (lido em 26/11)

O arquivo `2-Sistemas de Tempo Real - Capitulo 2-full.pdf` está em `mapas mentais e conteúdo da matéria/`.

| Servidor | Capacidade | Quando executa | Reposição | Teste de escalonabilidade (RM) | Página |
| --- | --- | --- | --- | --- | --- |
| Background (BS) | nenhuma | só com a fila das periódicas vazia | não há | não interfere | 49–50 |
| Polling (PS) | C por período | só se houver aperiódica pendente no início do período; senão perde a capacidade | volta a C no início de cada período | periódica comum (C, P): `U_P + U_PS ≤ (n+1)(2^(1/(n+1)) − 1)` | 50–52 |
| Deferrable (DS) | C, guardada durante o período | a qualquer momento do período, na prioridade do servidor | volta a C no início de cada período | `U_P ≤ ln((U_DS + 2)/(2·U_DS + 1))` (eq. 19) | 52–53 |
| Sporadic (SS) | C, guardada | a qualquer momento, como o DS | repõe o que gastou em RT = início do intervalo ativo + P | periódica comum (C, P), ou `U_P ≤ ln(2/(U_SS + 1))` (eq. 20) | 53–56 |

Outros pontos do capítulo:
- O Priority Exchange também aparece no texto, mas não é pedido no enunciado.
- O SS é o servidor indicado para garantir esporádicas, com P ≤ intervalo mínimo (p. 56).
- As aperiódicas são atendidas em FIFO (p. 58).
- Os servidores do capítulo usam prioridade fixa (RM); a versão com EDF está no "Anexo A" do livro, que não temos.

## 4. Dúvidas originais (já decididas acima)

- **D1. "Sinalização na entrada de um servidor" (A5).** Onde ela deve aparecer?
  - (a) no Gantt, um marcador próprio no instante em que o servidor chega ou recebe capacidade nova, com legenda;
  - (b) um aviso ao carregar o arquivo, listando os servidores reconhecidos ("BS01 = Background Server");
  - (c) as duas coisas.
  - Recomendação: (c). Gasta pouco tempo e cobre as duas leituras possíveis.
- **D2. Seletor de tipo na tela (A4).** O seletor tem só "aperiódica / esporádica", ou também "periódica" e "servidor"? Hoje a tela já cria periódicas, então o seletor precisa de pelo menos três opções. Recomendação: periódica, aperiódica, esporádica e servidor (BS/PS/DS/SS).
- **D3. Teste de escalonabilidade para aperiódica e esporádica (A3 + req. B 3).** Elas são executadas pelo servidor; então o que reprova uma aperiódica criada pela tela?
  - (a) só a utilização das periódicas mais a dos servidores (a aperiódica sempre entra, porque o servidor a absorve);
  - (b) a esporádica conta como `duração / |período|`;
  - (c) testar se a aperiódica cabe na capacidade do servidor antes do prazo dela (teste de aceitação).
  - Recomendação: (a) para periódicas e servidores, mais (b) para esporádicas, que têm intervalo mínimo conhecido. Esta é a dúvida mais importante para o professor.
- **D4. Termo do aviso da esporádica (A2).** Trocar "recusada" por "ignorada", que é o termo do professor? É uma linha de código.
- **D5. Arquivo com aperiódicas mas sem nenhum servidor.** Arquivo só com aperiódicas já é recusado hoje (falta tarefa periódica). Mas e um arquivo com periódicas e aperiódicas e nenhum servidor? As aperiódicas nunca executariam. Recomendação: carregar e avisar "nenhum servidor declarado: as aperiódicas X, Y não serão executadas".
