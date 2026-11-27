# 13. exportador_svg.py

## Para que serve

Gera a imagem final do Gantt (req. 2.4) como um arquivo **SVG**. SVG é um formato de imagem vetorial escrito em texto (XML): `<rect>` é um retângulo, `<text>` um texto, `<line>` uma linha. Por isso basta montar strings e gravá-las num arquivo, sem nenhuma biblioteca de desenho (req. geral 5). A imagem não é um print da tela: cobre a simulação inteira, do primeiro ao último tick, e a largura cresce com a duração.

A lógica é a mesma de `desenhar_gantt` (arquivo 12), trocando `canvas.create_rectangle(...)` por `'<rect .../>'`.

## Linhas 1–46 · preparo e medidas

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 4–5 | Importa as cores dos marcadores. | Mesmas cores da tela. |
| 8–16 | Classe `ExportadorSVG`; o construtor só guarda o simulador. | |
| 18–21 | `exportar(caminho)`: sem histórico, erro. | Nada para desenhar. |
| 23–25 | Do primeiro ao **último** tick do histórico. | Simulação inteira, sem limite de tempo. |
| 27 | IDs em ordem decrescente. | Menor ID junto ao eixo (req. 2.5). |
| 31–32 | 22 px por tick, 28 px por linha e margens. | |
| 33–36 | Altura da legenda: uma linha por tarefa + 9 itens fixos + folga. | Antes faltava espaço e a última linha era cortada. |
| 38–43 | Calcula largura e altura totais da imagem. | |
| 45–46 | `x_do_tick`: tick → coordenada x. | |

## Linhas 48–89 · cabeçalho, régua e linhas

```python
        partes = []
        partes.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura_total}" ...>')
        partes.append(f'<rect x="0" y="0" width="{largura_total}" height="{altura_total}" fill="#FFFFFF"/>')
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 48 | Lista `partes`: cada elemento do SVG vira uma string. | Juntar no fim é mais rápido que concatenar a cada passo. |
| 49–53 | Abre a tag `<svg>` com largura, altura e fonte. | |
| 54 | Fundo branco. | Sem isso o fundo fica transparente. |
| 56–61 | Define o padrão `hachura` (preto com listras diagonais). | Preenchimento das tarefas suspensas (req. 2.1). |
| 62–66 | Título com algoritmo, quantum e número de CPUs. | |
| 69–73 | A cada 5 ticks, linha de grade e número. | Régua. |
| 76–81 | Para cada tarefa: guarda o y, escreve "Tarefa N" e uma linha de grade. | |
| 84–89 | Para cada CPU: guarda o y, escreve "CPU N" e pinta a faixa de cinza. | Cinza = desligada. |

## Linhas 91–141 · blocos e marcadores

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 91 | Dicionário `id → cor`. | |
| 92 | Pega **todos** os blocos e eventos do histórico (sem limite de índice). | |
| 95–106 | Nas linhas de tarefa: bloco executando na cor da tarefa com "CPU N" escrito se couber; bloco suspenso com `url(#hachura)`. | |
| 109–117 | Nas linhas de CPU: bloco na cor da tarefa com "T N". | Qual tarefa ocupou cada CPU. |
| 120–126 | Para cada evento, acha a linha da tarefa e o x do tick. | |
| 127–141 | Desenha o marcador do tipo: chegada (triângulo verde), conclusão (traço e círculo), prazo perdido (círculo vermelho e "!"), sorteio ("S"), preempção (triângulo roxo), fim de quantum ("Q"). | Mesmos símbolos da tela (req. 2.2). |

## Linhas 143–186 · legenda e gravação

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 144–147 | Posição da legenda abaixo das CPUs e título "Legenda". | |
| 149–156 | `linha_legenda`: desenha um quadrado (cor, hachura ou nada) e um texto, e desce 20 px. `nonlocal` permite alterar `y_leg` de dentro da função interna. | Evita repetir as mesmas linhas para cada item. |
| 158–162 | Uma linha por tarefa, depois Pronta, Suspensa e CPU desligada. | |
| 164–180 | Os 6 marcadores de evento com seus textos. | Legenda completa (req. geral 3). |
| 182 | Fecha a tag `</svg>`. | |
| 184–186 | Junta as partes e grava o arquivo em UTF-8. | |

## Perguntas prováveis na defesa

- **Usaram alguma biblioteca para gerar a imagem?** Não: SVG é texto, então o código escreve as tags à mão.
- **A imagem tem limite de tempo?** Não. A largura é `ticks × 22 px`, então cresce com a simulação.
- **Quando o SVG é gerado?** Automaticamente quando a simulação termina (ao lado do arquivo de configuração) ou a qualquer momento pelo botão Exportar SVG.
