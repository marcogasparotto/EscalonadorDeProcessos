# 10. interface.py · montagem da janela

## Para que serve

As linhas 1–185 constroem a janela principal: estilo dos botões, as duas linhas de botões, a barra de status, a área do Gantt com rolagem, o painel "Estado das tarefas" e a faixa da legenda. Nada aqui calcula simulação; só cria os componentes visuais ("widgets") e liga cada botão a uma função (arquivo 11).

Conceitos de Tkinter usados:

- **Widget**: um componente da tela (botão, rótulo, tabela, Canvas).
- **`tk` x `ttk`**: `tk` são os widgets clássicos; `ttk` são os "temáveis", estilizados por `ttk.Style`.
- **`pack` / `grid`**: gerenciadores de layout. `pack` empilha (em cima, à esquerda…); `grid` posiciona em linhas e colunas.
- **`command=`**: a função chamada quando o botão é clicado.
- **Canvas**: área de desenho livre, onde o Gantt e a legenda são desenhados.

## Linhas 1–21 · imports

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 4 | `import os` | Pegar o nome do arquivo e montar o caminho do SVG automático. |
| 5 | `import tkinter as tk` | Biblioteca gráfica que vem com o Python (req. geral 5: sem instalar nada). |
| 6 | Importa `ttk`, `filedialog` (janela de abrir/salvar arquivo) e `messagebox` (caixas de mensagem). | |
| 8 | `CarregadorConfiguracao` | Ler o arquivo. |
| 9–17 | Constantes de cores, medidas e paleta. | Ver arquivo 09. |
| 18 | Registro de algoritmos. | Lista de algoritmos na janela Parâmetros. |
| 19–21 | `ExportadorSVG`, `Simulador`, `Tarefa`. | A interface cria o simulador, cria tarefas novas e exporta o SVG. |

## Linhas 24–59 · a classe `Aplicacao` e o construtor

```python
class Aplicacao(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simulador de SO Multitarefa - Projeto A (v0.6)")
        self.geometry("1280x800")
        self.minsize(1000, 650)
        self.configure(bg=COR_FUNDO_APP)
        self.option_add("*Label.foreground", COR_TEXTO)
        for classe in ("Entry", "Text"):
            self.option_add(f"*{classe}.background", "#FFFFFF")
            self.option_add(f"*{classe}.foreground", COR_TEXTO)
            self.option_add(f"*{classe}.insertBackground", COR_TEXTO)
        self._configurar_estilo_ttk()
        self.simulador = None
        self.caminho_arquivo_atual = None
        self.reproducao_automatica = False
        self.svg_exportado_automaticamente = False
        self._montar_barra_de_ferramentas()
        self._montar_area_status()
        self._montar_area_gantt()
        self._montar_area_legenda()
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 24 | `Aplicacao` **herda** de `tk.Tk`, a janela principal do Tkinter. | A própria classe é a janela. |
| 25–30 | Docstring: aqui só se desenha e se chamam métodos do Simulador. | Separação interface × núcleo. |
| 33 | `super().__init__()` | Inicializa a janela Tk. |
| 34–37 | Título, tamanho inicial 1280×800, tamanho mínimo e cor de fundo. | |
| 39–47 | Define cores padrão para rótulos (`Label`), campos (`Entry`) e caixas de texto (`Text`): texto escuro, fundo branco, cursor escuro. | No macOS em modo escuro o Tk usa texto branco por padrão, e os rótulos sumiam no fundo claro. |
| 49 | Configura o estilo dos widgets `ttk`. | Linhas 62–90. |
| 51 | `simulador = None` | Nenhum arquivo carregado ainda. Todo botão verifica isso antes de agir. |
| 52 | Caminho do arquivo atual. | Mostrado na barra de status e base do nome do SVG automático. |
| 53 | `reproducao_automatica` | Se o botão Reproduzir está ligado. |
| 54 | `svg_exportado_automaticamente` | Garante que o SVG do fim é salvo uma vez só por simulação. |
| 56–59 | Monta as quatro áreas, de cima para baixo. | A ordem dos `pack` define a ordem na tela. |

## Linhas 62–90 · `_configurar_estilo_ttk`

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 65 | Cria o objeto de estilo. | |
| 66–69 | Tenta usar o tema `clam`; se não existir, mantém o do sistema. | `clam` aceita cores planas personalizadas em todos os sistemas. |
| 71 | Fundo branco das barras de botões. | |
| 72–76 | Estilo `Accent.TButton` (azul, texto branco) e as cores ao passar o mouse (`active`) e ao clicar (`pressed`). | Botões principais: Carregar e Executar tudo. |
| 77–81 | Estilo `Secondary.TButton` (cinza claro). | Demais botões. |
| 82–83 | Estilo da barra de status: fundo escuro, texto claro. | |
| 84–85 | Combobox e separador. | |
| 86–90 | Tabela (`Treeview`): fonte, altura das linhas, fundo branco e cabeçalho cinza. | Painel "Estado das tarefas". |

## Linhas 93–127 · barra de botões

Todo botão segue o mesmo padrão:

```python
ttk.Button(barra, text="…", style="…", command=self.funcao).pack(side=tk.LEFT, padx=6)
```

Cria o botão dentro de uma barra, com texto e estilo, liga o clique a uma função e o coloca à esquerda do anterior com 6 px de espaço.

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 94–102 | Cria um quadro externo e, dentro dele, duas barras empilhadas: `barra` e `barra_edicao`. | Numa linha só, os últimos botões ficavam fora da janela em 1280 px. |
| 104–105 | **Carregar arquivo...** → `carregar_arquivo`. | |
| 106–107 | **Parâmetros...** → `editar_parametros`. | |
| 108 | Separador vertical. | Agrupa visualmente arquivo × execução. |
| 109–110 | **Executar tudo** → `executar_modo_completo`. | Modo completo (req. 1.5b). |
| 111–113 | **Reproduzir** → `alternar_reproducao`. Guardado em `self.botao_reproduzir`. | O texto do botão muda para "Pausar", então é preciso guardar a referência. |
| 114–117 | **Retroceder passo** e **Avançar passo**. | Modo passo a passo (req. 1.5a). |
| 118–127 | Linha 2: **Nova tarefa**, **Editar tarefa**, **Estado**, **Métricas**, **Exportar SVG**. | Edição (req. 3.1, 3.4) e saídas. |

## Linhas 129–185 · status, Gantt, painel e legenda

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 130–132 | Rótulo da barra de status, ocupando toda a largura. Texto inicial "Nenhum arquivo carregado." | Atualizado por `_atualizar_status` (arquivo 12). |
| 135–136 | Quadro que ocupa o espaço restante (`expand=True`). | O Gantt cresce com a janela. |
| 138–139 | `PanedWindow` horizontal. | Divisor arrastável entre Gantt e painel. |
| 141–142 | Canvas branco do Gantt. | Onde `desenhar_gantt` desenha. |
| 143–145 | Barras de rolagem vertical e horizontal ligadas ao Canvas. | O Gantt pode ficar mais longo que a janela. |
| 147–151 | Posiciona Canvas e barras em grade; a célula do Canvas se expande. | |
| 153–157 | Cria o quadro do painel e adiciona os dois lados ao divisor (peso 4 para o Gantt, 1 para o painel). | O Gantt fica com ~80% da largura. |
| 162–165 | Título "Estado das tarefas". | |
| 167–168 | Cria a tabela (`Treeview`) com 6 colunas + a coluna da árvore (`#0`), usada para "Tarefa N". | Uma linha por tarefa (req. 1.5.1). |
| 169–177 | Define título e largura de cada coluna: Estado, CPU, Falta, Prazo abs., Inst., Prazo?. | |
| 178 | Define a tag `deadline_perdido` com texto vermelho. | Linha inteira vermelha quando o prazo foi perdido. |
| 182–185 | Faixa de 92 px no rodapé com um Canvas para a legenda. | Desenhada por `desenhar_legenda` (arquivo 12). |

## Perguntas prováveis na defesa

- **Qual biblioteca gráfica?** Tkinter, que vem com o Python. Nada precisa ser instalado.
- **Onde a interface decide algo do escalonamento?** Em nenhum lugar: ela só chama métodos do `Simulador` e desenha o que ele guarda.
- **Como um botão sabe o que fazer?** Pelo `command=`: o Tkinter chama a função indicada a cada clique.
