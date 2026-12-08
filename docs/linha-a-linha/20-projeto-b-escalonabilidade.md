# 20. Projeto B · teste de escalonabilidade (sessão 5)

08/12/2026 · branch `feat/projeto-b`. Os números de linha são desta versão.

## Para que serve

Req. B 3: antes de aceitar **qualquer** tarefa (do arquivo ou da tela), o programa verifica se o conjunto continua escalonável. Se não continuar, a tarefa fica de fora, com a mensagem no formato do professor (anotação A3):

```
Tarefa 2 impedida de ser escalonada: utilização 1,04 ultrapassa o limite 1,00 do EDF (2 tarefas, 1 CPU).
```

## As regras, em ordem

1. **O que entra na conta**:
   - periódica: C/P;
   - esporádica: C/|período|, o pior caso de uma chegada a cada intervalo mínimo;
   - PS e SS: C/P, como uma periódica (o capítulo diz isso para os dois);
   - DS: C/P;
   - BS e aperiódica: não entram (o BS só usa sobras; a aperiódica é absorvida pelo servidor).
2. **EDF**: aceita se a utilização total ≤ 1 por CPU.
3. **RM**: aceita se a utilização ≤ n(2^(1/n) − 1), o limite de Liu-Layland (equação [2] do capítulo). Com várias CPUs, o limite é multiplicado pelo número de CPUs (D10, simplificação declarada).
4. **RM com 1 CPU, se o limite reprovou**: ainda tenta o **teste exato de tempo de resposta** (equação [8]). O limite de Liu-Layland é só *suficiente*: reprova conjuntos que funcionam. Exemplos: `teste_01` (U = 0,783, limite 0,780) e a figura 2.15 com o PS (U = 1,0). O tempo de resposta mostra que os dois cumprem os prazos.
5. **DS no tempo de resposta**: entra com jitter J = P − C (equação [10]). O DS guarda a capacidade, então pode executar no fim de um período e logo no começo do próximo, atrapalhando as outras duas vezes seguidas. Por isso a figura 2.16 original (B com 8) é **reprovada**: no pior caso B terminaria em 21, com prazo 20. O livro também não garante esse conjunto (equação [19]). No `teste_18` usamos B com 7.

A ordem do arquivo importa: as tarefas são aceitas uma a uma, e a que faz o conjunto passar do limite é a impedida.

## Caixa "Teste de escalonabilidade" (tela)

Fica na segunda barra, ligada por padrão. Desmarcada, o programa volta ao Projeto A: aceita tudo e mostra os estouros de prazo (`teste_04`, `teste_05`, `teste_08`, `t_sobreposicao`). Ao mudar a caixa, o arquivo atual é recarregado.

Por isso o `rodar_todos.py` roda a regressão do Projeto A com o teste **desligado**. Os resultados do Projeto A continuam idênticos. O teste ligado é conferido em `verifica_escalonabilidade_b.py`.

## escalonabilidade.py (arquivo novo)

| Linhas | O que faz |
| --- | --- |
| 1–27 | Docstring com todas as regras acima. |
| 36–53 | `_itens`: transforma as tarefas que contam em (id, C, P, D, J). BS e aperiódica saem; esporádica usa abs(período); DS ganha J = P − C. |
| 56–58 | `_formatar`: 0.93 → "0,93". |
| 61–65 | `limite_rm`: n(2^(1/n) − 1) × CPUs. |
| 68–95 | `tempo_resposta`: ordena por período (RM). Para cada tarefa repete W = C + Σ ceil((W + J)/P_j)·C_j até parar de mudar. Se passar do prazo, devolve quem falhou. |
| 98–127 | `verificar`: EDF (U ≤ CPUs); RM (limite; senão, com 1 CPU, tempo de resposta). Devolve None (escalonável) ou o motivo. |
| 130–142 | `filtrar`: aceita as tarefas uma a uma, na ordem do arquivo. A que não cabe recebe o aviso "Tarefa X impedida de ser escalonada: …". |

## Outros arquivos

| Arquivo · linhas | O que faz |
| --- | --- |
| configuracao.py 17 | Importa o `filtrar`. |
| configuracao.py 182 | `carregar(caminho, testar_escalonabilidade=True)`. |
| configuracao.py 216–226 | Roda o teste nas periódicas, servidores e esporádicas, e tira as impedidas das listas. |
| interface.py 56 | Variável da caixa (ligada por padrão). |
| interface.py 134–160 | A caixa na barra; recarregar ao mudar; `_impedida_pelo_teste`, que mostra a mensagem e recusa. |
| interface.py 231 | O carregamento segue a caixa. |
| interface.py 496 e 581 | "Nova tarefa" e "Editar tarefa" passam pelo mesmo teste. |
| testes/rodar_todos.py | Regressão do Projeto A com o teste desligado. |
| testes/teste_18_deferrable.cfg | B com duração 7. |

## Testes (`verifica_escalonabilidade_b.py`, 8 verificações)

1. Limite de Liu-Layland: 0,828 (n=2), 0,780 (n=3), 1,657 (n=2, 2 CPUs).
2. Exemplo do livro (tabela 2.3): R_C = 16. Com D_C = 15 reprova mostrando 16.
3. Períodos harmônicos com U = 1: o limite reprova, o tempo de resposta aprova.
4. Mensagem exata no formato do professor (`teste_05`).
5. Com o teste desligado, `teste_05` carrega inteiro, como no Projeto A.
6. Os testes 16 a 20 (servidores) são aceitos inteiros.
7. A figura 2.16 original é reprovada pelo jitter do DS.
8. BS não conta; esporádica conta C/|período|.

## Perguntas que a banca pode fazer

**"Por que não usar só o limite de Liu-Layland?"**
Ele é suficiente, mas não necessário. Reprovaria o `teste_01` e a figura 2.15 do livro, que funcionam. O teste de tempo de resposta (cap. 2.5) é exato para 1 CPU. Usamos o limite primeiro, porque é a conta que o professor pediu na mensagem (utilização, limite e algoritmo), e o tempo de resposta só quando o limite reprova.

**"Como o teste trata cada servidor?"**
PS e SS: como uma periódica (C, P), que é o que o capítulo afirma. DS: também (C, P), mas com jitter P − C no tempo de resposta, porque pode executar duas vezes seguidas na virada do período. BS: fora, porque só usa sobras.

**"E com várias CPUs?"**
O capítulo só trata de uma CPU. Multiplicamos o limite pelo número de CPUs (D10) e não usamos o tempo de resposta. É uma simplificação declarada.

**"Os testes de estouro de prazo do Projeto A não funcionam mais?"**
Funcionam com a caixa desmarcada. Com ela marcada, a tarefa que causaria o estouro é impedida, que é o que o Projeto B exige.
