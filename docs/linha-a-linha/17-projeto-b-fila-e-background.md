# 17. Projeto B · fila de aperiódicas e Background Server (sessão 2)

27/11/2026 · branch `feat/projeto-b`. Os números de linha são desta versão.

## Para que serve

Na sessão 1 as aperiódicas e esporádicas eram só **lidas**. Agora elas **executam**, e quem as executa é o **Background Server (BS)**.

Regra do BS (capítulo 2.8, p. 49): ele só usa a CPU quando **nenhuma tarefa periódica precisa dela**. Ele não tem capacidade nem período: a duração e o período escritos na linha `BS01` são ignorados (decisão D6).

Exemplo do livro (figura 2.14), que virou o `teste_16_background.cfg`:

| Tarefa | Duração | Período | Chegada |
| --- | --- | --- | --- |
| A (periódica) | 4 | 10 | 0 |
| B (periódica) | 8 | 20 | 0 |
| C (aperiódica) | 1 | — | 5 |
| D (aperiódica) | 1 | — | 12 |

Resultado na CPU 0, um caractere por tick: `AAAABBBBBBAAAABBCD..`

C chegou no tick 5, mas só roda no 16. Até lá sempre havia A ou B prontas. D chega no 12 e roda logo depois de C, no 17. É exatamente o que a figura do livro mostra.

## As três ideias da sessão

1. **Fila separada (req. B 1.1).** O job de uma aperiódica nunca entra na disputa do RM/EDF. Ele entra numa fila própria, que só os servidores consultam.
2. **Fila FIFO (D7).** Quem chegou primeiro é atendido primeiro. Se duas chegam no mesmo tick, a de menor ID vai na frente. O prazo não muda a ordem.
3. **Um job por servidor (D9).** Cada BS executa um job de cada vez, numa CPU. Se o job for interrompido por uma periódica, ele continua sendo daquele BS até terminar (`job.servidor`).

## simulador.py

| Linhas | O que faz |
| --- | --- |
| 87–124 | Funções novas que separam os tipos. As aperiódicas, esporádicas e servidores ficam na **mesma lista** das periódicas (`definicoes`), para a interface mostrá-las sem mudança. Quem decide o comportamento são estas funções. |
| 93–100 | `instantes_de_chegada`: aperiódica chega uma vez, no ingresso. Esporádica chega em ingresso + cada chegada do arquivo. Ex.: ingresso 2 e `0,5,12` → ticks 2, 7 e 14. |
| 102–111 | `total_ativacoes`: 10 para periódicas (req. 4.4), 0 para o BS, e o número de chegadas para aperiódicas e esporádicas. Usado para saber quando a tarefa terminou. |
| 113–116 | `_ids_background`: lista dos BSs em ordem (`BS01` antes de `BS2`). |
| 118–124 | `_aperiodicas_executaveis`: existe algum BS? Sem BS ninguém executa aperiódicas (D5). |
| 135–137 | Cada CPU ganha o campo `servidor`: qual servidor está usando a CPU (ou None). |
| 184–197 | O TCB do BS: "Executando" com a CPU, se ele está rodando uma aperiódica; senão "Ocioso". |
| 201–205 | "Terminou" usa `total_ativacoes` em vez do 10 fixo. |
| 259 | Ao tirar um job da CPU, limpa também o `servidor`. |
| 287–292 | A conclusão "da última ativação" também usa `total_ativacoes`. |
| 360–381 | Liberação de jobs. O BS não libera nenhum (360–362). A aperiódica libera um job em cada instante de chegada (363–381). **Sem servidor ela não libera nada** (366–369), para não marcar um prazo perdido falso de um job que ninguém ia executar. |
| 482–484 | `_eh_aperiodico`: o job é de uma aperiódica ou esporádica? |
| 486–501 | `_fila_aperiodicas`: a fila FIFO. Ordena por tick de chegada, depois pelo ID, depois pelo número da ativação. |
| 503–533 | `_atender_background`: para cada job da fila, em ordem, escolhe um BS livre enquanto houver CPU sobrando. Se o job já tinha dono, só o dono pode continuá-lo (D9). |
| 541–543 | Na lista de candidatos do RM/EDF, os jobs aperiódicos ficam **de fora** (req. B 1.1). |
| 583–588 | Depois que as periódicas escolheram as CPUs, as CPUs que **sobraram** vão para o BS. Por isso o BS nunca atrasa uma periódica. |
| 641–644 | A CPU guarda o servidor que está rodando a aperiódica. |
| 697–702 | No Gantt, a linha do servidor também ganha um bloco (estado `servidor`), para mostrar **quem** executou a aperiódica. A CPU fica None nesse bloco, para a linha da CPU não contar duas vezes. |
| 720–730 | Fim da simulação: todas as tarefas concluíram suas ativações. O BS tem 0 e não segura o fim. Sem servidor, as aperiódicas ficam fora da conta, senão a simulação nunca terminaria. |

## job.py

| Linhas | O que faz |
| --- | --- |
| 40–43 | `self.servidor`: o servidor que pegou este job aperiódico. Fica gravado até o fim (D9). |

## configuracao.py

| Linhas | O que faz |
| --- | --- |
| 17–20 | Importa `NOMES_SERVIDORES` para escrever "Background Server" no aviso. |
| 214–215 | O aviso temporário da sessão 1 ("ainda não são executadas") saiu. No lugar, chama `_avisos_de_servidores`. |
| 218–246 | `_avisos_de_servidores`. (1) Lista os servidores reconhecidos: é a "sinalização na entrada de um servidor" que o professor pediu (D1). (2) Para cada BS, avisa que duração e período são ignorados (D6). (3) Aviso temporário: PS, DS e SS ainda rodam como periódica comum (sessões 3 e 4). (4) Aperiódicas sem servidor: o arquivo carrega, mas avisa que elas não serão executadas (D5). |

## interface.py e exportador_svg.py

| Arquivo · linhas | O que faz |
| --- | --- |
| interface 206–209 | O simulador recebe as periódicas **e** as aperiódicas, para todas aparecerem na tabela e no Gantt. |
| interface 758 | Novo rótulo "Ocioso" para o BS parado. |
| interface 775–777 | Coluna de ativações: `1/1` numa aperiódica, `—` no BS. |
| interface 848–850 e exportador 103–104 | O bloco `servidor` é desenhado como uma execução, na cor do servidor. A diferenciação com legenda própria vem na sessão 7. |

## Testes

`testes/verifica_servidores_b.py` faz 5 verificações, todas rodadas pelo `rodar_todos.py`:

1. **Figura 2.14** (`teste_16_background.cfg`): CPU 0 = `AAAABBBBBBAAAABBCD..`, BS01 executa nos ticks 16 e 17, nenhum prazo perdido.
2. **Avisos D1 e D6** ao carregar.
3. **Sem servidor (D5)**: `teste_14` carrega, só as periódicas usam CPU e a simulação termina.
4. **Preempção do BS**: a aperiódica 9 começa no BS e a periódica 1 chega no meio. A CPU fica `11999119..`: o BS cede a CPU e depois continua o mesmo job.
5. **FIFO e um job por BS**: com 2 CPUs livres e **um** BS, as aperiódicas 7 e 8 rodam uma depois da outra (7 primeiro, pelo ID). Com **dois** BSs, rodam juntas, cada uma num BS.

Arredondamento: na figura 2.14 a chegada de C fica entre os ticks 4 e 6. O simulador só tem ticks inteiros, então usamos 5. O resultado não muda: C só roda no 16 de qualquer jeito.

## Perguntas que a banca pode fazer

**"Por que a aperiódica não entra direto no RM?"**
No RM a prioridade vem do período. A aperiódica tem período 0, então ficaria com a maior prioridade de todas e poderia fazer uma periódica perder o prazo. O req. B 1.1 proíbe isso. Ela vai para uma fila separada, que só o servidor atende (simulador.py 541–543).

**"Como o BS sabe que pode rodar?"**
O escalonador primeiro escolhe as periódicas. Só as CPUs que sobraram vão para o BS (simulador.py 583–588). Se não sobrou nenhuma, o BS espera.

**"Se uma periódica chega enquanto o BS roda uma aperiódica, o que acontece?"**
Na próxima rodada a periódica ganha a CPU, porque é escolhida primeiro. A aperiódica volta para a fila, mas continua sendo daquele BS (`job.servidor`). Quando sobrar CPU, ela continua de onde parou. É o teste 4.

**"E se o arquivo tiver aperiódicas mas nenhum servidor?"**
Carrega, com o aviso "Nenhum servidor declarado: as aperiódicas … não serão executadas". Elas aparecem na tabela, mas não rodam e não seguram o fim da simulação (D5).
