# 9. main.py e constantes.py

## main.py · ponto de entrada (30 linhas)

```python
from interface import Aplicacao

def main():
    app = Aplicacao()
    app.mainloop()

if __name__ == "__main__":
    main()
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 1 | Codificação UTF-8. | |
| 2–19 | Docstring com o título do projeto, os autores e a lista de módulos. | Mapa do código para quem abre o projeto pela primeira vez. |
| 21 | Importa a janela `Aplicacao`. | Importar `interface` carrega em cadeia todos os outros módulos. |
| 24 | Função `main`. | |
| 25 | Cria a janela. | O construtor monta botões, Gantt, painel e legenda (arquivo 10). |
| 26 | `mainloop()` | Laço de eventos do Tkinter: espera cliques e chama as funções dos botões até a janela fechar. |
| 29–30 | Só chama `main()` se o arquivo for executado direto (`python3 main.py`). | Se outro módulo importar `main`, a janela não abre sozinha. |

## constantes.py · valores fixos (55 linhas)

Só atribuições, sem lógica. Separar os valores permite ajustar limites e cores sem mexer no núcleo.

| Linhas | Constantes | Para que servem |
| --- | --- | --- |
| 10 | `ATIVACOES_POR_TAREFA = 10` | Req. 4.4: a tarefa periódica termina após 10 execuções. Usada no simulador e no painel ("3/10"). |
| 11 | `MAX_CPUS = 64` | Limite de CPUs aceito no arquivo. O enunciado diz "no máximo N" sem fixar N; 64 é um limite defensivo. |
| 16 | `LARGURA_TICK = 26` | Pixels por tick no Gantt da tela. |
| 17 | `ALTURA_LINHA = 32` | Altura de cada linha (tarefa ou CPU). |
| 18–20 | `MARGEM_ESQUERDA`, `MARGEM_TOPO`, `ESPACO_REGUA` | Espaço para os rótulos "Tarefa N", o topo e a régua de ticks. |
| 21–23 | `COR_GRADE`, `COR_CPU_DESLIGADA`, `COR_TEXTO` | Linhas de grade, cinza da CPU desligada, cor do texto. |
| 24–28 | `COR_CHEGADA`, `COR_DEADLINE_MISS`, `COR_SORTEIO`, `COR_PREEMPCAO`, `COR_FIM_QUANTUM` | Uma cor por tipo de evento no Gantt: verde, vermelho, laranja, roxo, azul (req. geral 3). |
| 30–35 | `PALETA_CORES_PADRAO` | 10 cores sugeridas para tarefa nova (req. 3.2) e para trocar uma cor repetida. |
| 40–52 | `COR_FUNDO_APP` … `COR_BORDA` | Cores da "casca" da janela: fundo, botões azuis (normal, mouse em cima, pressionado), botões cinza, barra de status, bordas. |
| 53–55 | `FONTE_PADRAO`, `FONTE_TITULO`, `FONTE_STATUS` | Fontes "Segoe UI". No macOS e no Linux essa fonte não existe e o Tk usa a fonte padrão do sistema, sem erro. |

As linhas 7–9, 13–15 e 37–39 são comentários que separam os três grupos: regras da simulação, aparência do Gantt e estilo da janela. Só o primeiro grupo afeta o resultado da simulação.

## Perguntas prováveis na defesa

- **Como compila/roda?** Python é interpretado: `python3 main.py`. Não há etapa de compilação nem biblioteca externa.
- **O que muda se eu trocar `ATIVACOES_POR_TAREFA`?** Cada tarefa passa a ter esse número de ativações antes de a simulação acabar.
- **Para que serve `if __name__ == "__main__"`?** Para a janela só abrir quando o arquivo é executado, não quando é importado.
