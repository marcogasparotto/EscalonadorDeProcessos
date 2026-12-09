# 14. testes

## Para que servem

A pasta `testes/` tem 18 arquivos de configuração, cada um pensado para mostrar um comportamento na demonstração. Não há testes automatizados: cada arquivo é carregado pela interface (ou pelo núcleo, sem janela) e o resultado é conferido no Gantt e nas métricas. Todos rodam sem erro na branch `feat/quantum-rodizio`.

## Como ler uma linha de teste

```text
EDF;1;1                 <- algoritmo;quantum;CPUs
1;3366CC;0;3;12;12;     <- id;cor;ingresso;duração;período;prazo;eventos
```

## Arquivos e o que cada um mostra

| Arquivo | Cabeçalho | O que exercita | Resultado (fim · prazos perdidos) |
| --- | --- | --- | --- |
| teste_01_rm_simples | RM;2;1 | RM básico com 3 tarefas e períodos 6, 8, 10; preempção por período menor. | tick 94 · 0 |
| teste_02_edf_simples | EDF;3;1 | EDF com prazos diferentes dos períodos. | tick 94 · 0 |
| teste_03_multicore | RM;2;4 | 6 tarefas em 4 CPUs: fila global, afinidade de CPU, CPU desligada. | tick 140 · 0 |
| teste_04_sobreposicao | EDF;1;1 | Tarefa com duração 8 e período 5: ativações se acumulam; só a mais antiga roda. | tick 150 · 30 |
| teste_05_deadline_miss | EDF;2;1 | Sistema sobrecarregado: muitos prazos perdidos; tarefa continua após perder o prazo. | tick 93 · 29 |
| teste_06_empate_sorteio | EDF;2;1 | 3 tarefas idênticas: empate total → sorteio (S); com quantum 2, rodízio (Q). | tick 90 · 30 |
| teste_07_cpus_sobrando | RM;2;4 | 2 tarefas em 4 CPUs: CPUs desligadas a maior parte do tempo. | tick 85 · 0 |
| teste_08_eventos_bloqueio | RM;2;1 | Eventos `2:3,5:2` e `1:2`: blocos pretos de suspensão. | tick 168 · 12 |
| teste_09_aperiodica_ignorada | RM;2;2 | Tarefa 2 com período 0. Projeto A: aviso e tarefa ignorada. Projeto B: lida como aperiódica (aviso de que ainda não executa). | tick 75 · 0 |
| teste_10_quantum_rodizio | EDF;1;1 | 3 tarefas com o mesmo prazo e quantum 1: rodízio 3, 2, 1. | tick 116 · 0 |
| teste_11_cor_repetida | RM;2;1 | Duas tarefas com a mesma cor: aviso e cor nova. Cor em minúsculas (`dc3912`). | tick 74 · 0 |
| teste_12_preempcao_rm | RM;4;1 | Tarefa de período 5 interrompe a de período 20: marcador de preempção. | tick 184 · 0 |
| teste0.txt | EDF;25;2 | 5 tarefas em 2 CPUs, eventos `-`. | tick 114 · 0 |
| teste -1.txt | RM;2;1 | Nome com espaço e hífen (req. 3.3.4). | tick 56 · 0 |
| t_basico | RM;2;1 | Caso mínimo com duas tarefas. | tick 47 · 0 |
| t_bom | RM;2;1 | Arquivo com BOM no início (salvo no Windows). | tick 47 · 0 |
| t_evento_ruim | RM;2;1 | Evento `abc`: aviso e eventos ignorados. | tick 47 · 0 |
| t_sobreposicao | RM;2;2 | Duração maior que o período com 2 CPUs: a tarefa não roda em duas CPUs ao mesmo tempo. | tick 80 · 5 |
| teste_13_ids_texto | RM;2;1 | Projeto B: IDs de texto (`bs01`, `PS02`, `BS2`) misturados com números; ordem do eixo Y. | tick 361 · 0 |
| teste_14_aperiodicas_esporadicas | RM;2;1 | Projeto B: aperiódica (período 0) e esporádicas (período < 0, chegadas em lista_eventos). | só leitura (sessão 1) |
| teste_15_esporadica_invalida | RM;2;1 | Projeto B: esporádicas recusadas (intervalo mínimo violado, sem chegadas, valor inválido). | só leitura (sessão 1) |
| teste_16_background | RM;2;1 | Projeto B: figura 2.14 do capítulo. A (4, 10), B (8, 20), aperiódicas C (chega 5) e D (chega 12), BS01. C e D só rodam em 16 e 17. | CPU0 `AAAABBBBBBAAAABBCD..`, 0 perdidos |
| teste_17_polling | RM;2;1 | Projeto B: figura 2.15. Mesmo conjunto com PS01 (C=1, P=5). C roda em 5; D chega em 12 e espera até 15. | CPU0 `AAAABCBBBBAAAABDBB..` |
| teste_18_deferrable | RM;2;1 | Projeto B: figura 2.16 com DS01, B com duração 7 (com 8 o DS seria impedido no teste da sessão 5). D roda em 12. | CPU0 `AAAABCBBBBAADAABB...` |
| teste_19_sporadic | RM;1;1 | Projeto B: figura 2.17 com tempos ×2. SS01 (C=5, P=20); reposições em 29 e 36. | CPU0 `AABBBBBBBCAACBBBDDBB` |
| teste_20_varios_servidores | RM;1;2 | Projeto B: BS, PS, DS e SS juntos na mesma fila, com uma esporádica de 3 chegadas. | todos os jobs com um único dono, 0 perdidos |
| teste_21_exemplo_professor | RM;2;1 | Exemplo passado pelo professor, sem alteração: IDs mistos/minúsculos, SS1 e PS02, 3 aperiódicas e 2 esporádicas. | ESP02 recusada (utilização 1,20); 0 periódicas perdidas |

## Roteiro sugerido para a demonstração

1. `teste_01_rm_simples`: avançar alguns passos, retroceder, mostrar o painel e a preempção.
2. `teste_03_multicore`: várias CPUs e CPU desligada na barra de status.
3. `teste_10_quantum_rodizio`: o rodízio do quantum e o sorteio.
4. `teste_05_deadline_miss`: prazo perdido em vermelho.
5. `teste_08_eventos_bloqueio`: suspensão em preto.
6. `teste_09_aperiodica_ignorada`: aviso ao carregar.
6b. `teste_16_background` (Projeto B): avançar até o tick 18 e mostrar C e D rodando só depois de A e B, com a linha do BS01 ocupada.
7. Executar tudo e abrir o SVG gerado.

## Rodar todos os testes de uma vez (Projeto B)

```bash
/opt/homebrew/bin/python3.13 testes/rodar_todos.py
```

Confere o tick final e os prazos perdidos dos 18 arquivos do Projeto A e roda os `testes/verifica_*.py` do Projeto B. Tem de terminar com "N de N testes passaram".

## Rodar sem abrir janela

```bash
python3 -c "from configuracao import CarregadorConfiguracao as C; from simulador import Simulador as S; c=C().carregar('testes/teste_01_rm_simples.cfg'); s=S(c.algoritmo,c.quantum,c.num_cpus,c.tarefas); s.reiniciar(); s.executar_completo(); print(s.texto_metricas())"
```

Troque o nome do arquivo para testar outro.


## Teste de escalonabilidade e a regressão do Projeto A

Desde a sessão 5 (ver [20](20-projeto-b-escalonabilidade.md)), o carregador recusa tarefas que tornam o conjunto não escalonável. A tabela acima (tick final e prazos perdidos) é a do Projeto A, rodada com o teste **desligado**, como a caixa "Teste de escalonabilidade" desmarcada na tela. Com o teste ligado, `teste_04`, `teste_05`, `teste_08` e `t_sobreposicao` têm tarefas impedidas, e isso é conferido em `verifica_escalonabilidade_b.py`.
