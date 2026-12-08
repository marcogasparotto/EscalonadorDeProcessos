# 19. Projeto B · Sporadic Server e vários servidores (sessão 4)

08/12/2026 · branch `feat/projeto-b`. Os números de linha são desta versão.

## Para que serve

O **Sporadic Server (SS)** guarda a capacidade como o DS, mas **não** a recarrega no início do período. Ele repõe exatamente o que gastou, num instante chamado **tempo de preenchimento (RT)**:

> RT = início do intervalo ativo + P

O **intervalo ativo** é o trecho em que o SS tem uma aperiódica para atender. Ele continua aberto mesmo se uma periódica mais prioritária interromper a aperiódica no meio.

### Exemplo do livro (figura 2.17), com os tempos ×2

O livro usa tempos fracionários (2,5 e 4,5). O simulador só tem ticks inteiros, então **todos os tempos foram multiplicados por 2**, o que não muda o desenho:

| Tarefa | Livro | `teste_19_sporadic.cfg` |
| --- | --- | --- |
| A (periódica) | C=1, P=5 | C=2, P=10 |
| B (periódica) | C=6, P=14 | C=12, P=28 |
| SS01 | C=2,5, P=10 | C=5, P=20 |
| C (aperiódica) | chega 4,5, dura 1 | chega 9, dura 2 |
| D (aperiódica) | chega 8, dura 1 | chega 16, dura 2 |

CPU 0: `AABBBBBBBCAACBBBDDBB`

- C chega em 9 e interrompe B (o SS é mais prioritário que B). Em 10, A chega e interrompe C. C volta em 12 e termina em 13. Foi um único intervalo ativo, de 9 a 13, com 2 de consumo. Reposição: 2 em 9 + 20 = **29** (no livro, 14,5).
- D roda em 16–17. Reposição: 2 em **36** (no livro, 18).
- Capacidade: 5 → 3 → 1 → 3 (em 29) → 5 (em 36). É a escada da figura.

**Simplificação declarada** (prevista no plano, "SS com reposição simplificada"): o intervalo ativo começa quando o SS tem capacidade e uma aperiódica para executar. No livro ele também abre quando uma tarefa mais prioritária está executando, mesmo sem aperiódica. Como nesse trecho nada é consumido, nada é reposto, e o resultado da figura é o mesmo.

## simulador.py

| Linhas | O que faz |
| --- | --- |
| 137–150 | (sessão 3) O estado do SS começa com `recargas = [(ingresso, C)]`: ele entra no sistema cheio. |
| 480–491 | Recarga do SS: aplica as reposições cujo RT já chegou, sem passar de C. Gera o evento `recarga`. |
| 494–523 | `_atualizar_intervalos_ss`: a cada tick, se o SS tem trabalho e o intervalo estava fechado, abre (`inicio_ativo = tick`). Se não tem mais trabalho e o intervalo estava aberto, fecha e agenda (início + P, consumido). |
| 841–842 | Chamado no fim de cada escalonamento. |
| 879–880 | Cada tick executado soma 1 em `consumido_ativo`: é o que será reposto. |

## Vários servidores juntos (`teste_20_varios_servidores.cfg`)

Atende a anotação A6 do professor ("um teste com vários servidores"). São 2 CPUs, duas periódicas, os quatro servidores (BS01, PS01, DS01, SS01) e sete jobs aperiódicos, contando as três chegadas da esporádica 7. Todos usam a **mesma fila FIFO** (req. B 2.2).

O verificador confere:

- cada job aperiódico termina e tem um único dono;
- nenhum servidor aparece em duas CPUs no mesmo tick (D9);
- os quatro tipos executam alguma coisa;
- nenhuma periódica perde prazo.

Exemplos do que acontece:

- A aperiódica 3 (duração 2) é pega pelo DS01 em t=1. A capacidade dele (1) acaba e ela espera a recarga do DS em t=8. O BS não pode pegá-la, porque ela já tem dono (D9).
- A segunda chegada da esporádica 7 (t=8) espera o PS01, que recarrega em t=10.

## Perguntas que a banca pode fazer

**"Qual a diferença entre DS e SS?"**
Os dois guardam a capacidade. O DS volta a C no início de cada período, gastando ou não. O SS só repõe o que gastou, P ticks depois do início do intervalo em que gastou. Por isso o SS pode ser tratado como uma periódica comum (C, P) no teste do RM, e o DS precisa de um limite próprio (sessão 5).

**"Por que multiplicar a figura 2.17 por 2?"**
O simulador avança 1 tick por passo, e o livro usa 2,5 e 4,5. Multiplicar tudo por 2 mantém as mesmas proporções e a mesma ordem dos acontecimentos.

**"Como dois servidores não pegam a mesma aperiódica?"**
O servidor mais prioritário escolhe primeiro. Cada job escolhido fica marcado com o dono (`job.servidor`), e os outros pulam jobs que já têm dono (simulador.py, `_candidatos_servidores` e `_atender_background`).
