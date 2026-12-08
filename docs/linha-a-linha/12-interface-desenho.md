# 12. interface.py · desenho

## Para que serve

As linhas 678–927 transformam o snapshot exibido em imagem: barra de status, tabela do painel, Gantt e legenda. Ponto-chave: tudo é lido de `historico[indice_historico]`, **o passo que está sendo exibido**, e não do estado mais recente. Por isso retroceder volta também o painel e o Gantt.

## Linhas 678–689 · `_apos_mudanca_de_estado`

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 682–684 | Atualiza status, painel e Gantt. | Ponto único chamado depois de qualquer ação. Nenhum botão esquece de redesenhar algo. |
| 685–689 | Se a simulação terminou, está no último passo e o SVG ainda não foi salvo: exporta e marca como feito. | Req. 2.4, uma vez por simulação. |

## Linhas 691–706 · `_ociosidade_por_cpu`

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 695 | Junta os blocos até o passo exibido. | |
| 696–700 | Monta o conjunto de pares (CPU, tick) em que a CPU executou algo. | |
| 701 | Ticks decorridos até o passo exibido. | |
| 703–705 | Desligado = ticks decorridos − ticks ocupados, por CPU. | Req. 1.2: o tempo desligado de cada processador é mostrado ao usuário. |
| 706 | Texto `CPU0=10, CPU1=14`, só das CPUs com valor > 0. | |

## Linhas 708–729 · `_atualizar_status`

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 710–712 | Sem simulação: "Nenhum arquivo carregado." | |
| 713–718 | Monta arquivo, algoritmo, quantum, CPUs, tick do passo exibido e "Passo X de Y". | Informações do sistema (req. 1.5.1). |
| 719–720 | Acrescenta "SIMULAÇÃO FINALIZADA" no último passo de uma simulação terminada. | |
| 721–725 | Conta jobs prontos, executando e suspensos no snapshot exibido. | |
| 726–729 | Acrescenta "CPUs desligadas (ticks)" e grava o texto no rótulo. | |

## Linhas 731–774 · `_atualizar_painel_tarefas`

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 735–736 | Apaga todas as linhas da tabela. | A tabela é refeita a cada atualização. |
| 742–744 | Pega TCBs e CPUs **do snapshot exibido**. | |
| 746–749 | Traduz o estado interno para texto. | |
| 751 | Uma linha por tarefa, em ordem de ID. | |
| 753–756 | Se a tarefa está sem job vivo mas já teve ativações, mostra "Aguardando". | "Não chegou" confundia quem já tinha executado. |
| 758–760 | Coluna CPU: `CPU0`, ou `—`. | |
| 762–766 | Falta, Prazo abs., Inst. (`3/10`) e Prazo? (SIM/não), com `—` quando não se aplica. | Campos do TCB (arquivo 01). |
| 768–774 | Insere a linha; com prazo perdido, aplica a tag vermelha. | |

## Linhas 777–827 · eixos e linhas do Gantt

```python
        ids_tarefas = sorted(s.tarefas_por_id.keys(), reverse=True)
        ...
        def x_do_tick(tk_):
            return MARGEM_ESQUERDA + (tk_ - tick_inicial) * LARGURA_TICK
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 779 | Apaga tudo do Canvas. | O Gantt é redesenhado inteiro a cada passo (req. 2.3). |
| 784 | IDs em ordem **decrescente**. | A linha de cima é o maior ID; o menor fica junto ao eixo X (req. 2.5). |
| 788–790 | Do primeiro tick até o tick exibido. | O Gantt cresce conforme a simulação avança. |
| 792–794 | Calcula o tamanho total e define a área de rolagem. | As barras de rolagem alcançam tudo. |
| 796–797 | `x_do_tick`: converte tick em pixel (26 px por tick). | Todas as posições horizontais usam esta função. |
| 800–806 | A cada 5 ticks, linha vertical de grade e o número do tick (a régua). | Régua entre as linhas de tarefa e as de CPU. |
| 808–815 | Para cada tarefa: guarda o y da linha, escreve "Tarefa N" à esquerda e uma linha de grade embaixo. | |
| 817–827 | Para cada CPU: guarda o y, escreve "CPU N" e pinta a faixa inteira de **cinza**. | Fundo cinza = desligada. Os blocos coloridos pintados por cima mostram quando estava ligada. |

## Linhas 829–852 · blocos

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 829 | Junta blocos e eventos até o passo exibido. | Função do simulador (arquivo 04). |
| 831–841 | Bloco `executando`: retângulo na cor da tarefa; se cabe, escreve `CPU0` em branco dentro. | Req. 2.1: cor da tarefa e processador usado. |
| 842–844 | Bloco `suspensa`: retângulo preto pontilhado (`stipple`). | Req. 2.1: suspensa em preto com preenchimento diferente. |
| — | Tarefa pronta não tem bloco. | "Ausência de cor" (req. 2.1). |
| 846–852 | Repete os blocos de execução nas linhas de CPU, sem texto. | Mostra o que cada processador fez. |

## Linhas 854–879 · marcadores de eventos

| Linhas | Evento | Desenho |
| --- | --- | --- |
| 861–863 | `chegada` | Triângulo verde para cima na base da linha. |
| 864–866 | `conclusao_instancia` / `conclusao_tarefa` | Traço vertical preto com bolinha no topo. |
| 867–870 | `deadline_miss` | Círculo vermelho com "!". |
| 871–873 | `sorteio` | Letra "S" laranja na base. |
| 874–876 | `preempcao` | Triângulo roxo para baixo no topo. |
| 877–879 | `fim_quantum` | Letra "Q" azul no topo. |

Cada marcador é posicionado em `x_do_tick(ev['tick'])`: o tick exato do evento (req. 2.2). Um símbolo e uma cor por tipo (req. geral 3).

## Linhas 881–927 · `desenhar_legenda`

| Linhas | O que faz |
| --- | --- |
| 881–893 | Limpa o Canvas da legenda e escreve "Legenda:". Todo texto recebe `fill=COR_TEXTO` para continuar legível no modo escuro. |
| 894–898 | 1ª linha: um quadrado na cor de cada tarefa com "Tarefa N". |
| 899–914 | 2ª linha: Pronta (quadrado branco), Suspensa (preto pontilhado), CPU desligada (cinza), Preempção (▼ roxo), Fim de quantum (Q azul). |
| 915–927 | 3ª linha: Chegada (▲ verde), Conclusão, Estouro de prazo (círculo vermelho), Escolhida por sorteio (S). |

Os desenhos da legenda usam as mesmas formas e cores dos marcadores do Gantt, com a coordenada `x` avançando um espaço fixo a cada item.

## Perguntas prováveis na defesa

- **Por que o ID menor fica embaixo?** `sorted(..., reverse=True)` na linha 784, exigência do req. 2.5.
- **Como a tela mostra a CPU desligada?** Faixa cinza de fundo (825–827); onde houve execução, o bloco colorido cobre o cinza.
- **Ao retroceder, o painel volta junto?** Sim: tudo é lido do snapshot exibido (742–744, 789, 829).
