# 16. Projeto B · IDs de texto, aperiódicas e esporádicas (sessão 1)

24/11/2026 · branch `feat/projeto-b`. Os números de linha são desta versão.

## Para que serve

O Projeto B traz dois tipos novos de tarefa e os servidores. Antes de simular qualquer coisa nova, o programa precisa **ler** isso do arquivo:

- **ID de texto**: servidores são declarados como `BS01`, `PS02`, `DS03`, `SS04`. Antes o ID tinha de ser número.
- **Aperiódica**: `periodo = 0`. Chega uma vez só, no ingresso.
- **Esporádica**: `periodo < 0`. O valor absoluto é o **intervalo mínimo** entre duas chegadas; os instantes de chegada vêm em `lista_eventos`, relativos ao ingresso.

Exemplo: `4;FF9900;10;1;-5;5;0,5,12` é a tarefa 4, esporádica, com chegadas nos ticks 10, 15 e 22. Intervalo mínimo 5: as distâncias são 5 e 7, então ela é aceita. Com `0,3,10` a distância 3 é menor que 5 e ela é **ignorada** com aviso.

Nesta sessão as aperiódicas e esporádicas são lidas, verificadas e guardadas numa lista separada (`Configuracao.aperiodicas`). Quem as executa são os servidores (sessões 2 a 4). Até lá, um aviso diz ao usuário que elas ainda não executam. (Na sessão 2 esse aviso saiu: o BS já as executa. Ver [17](17-projeto-b-fila-e-background.md).)

## A regra de ordem do eixo Y (req. 2.5)

**Números primeiro, do menor para o maior; depois os textos, pelo prefixo de letras e, com o mesmo prefixo, pelo número do final.**

```text
[10, 'PS02', 2, 'BS2', 'BS01', 1]  ->  [1, 2, 10, 'BS01', 'BS2', 'PS02']
```

No Gantt o primeiro da lista fica colado no eixo X. Por que precisa de uma regra: o Python 3 não compara número com texto (`sorted([1, 'BS01'])` dá erro). E ordem alfabética pura colocaria `BS10` antes de `BS2`; comparando o número do final como número, `BS2` vem antes, que é o que uma pessoa espera.

## tarefa.py

### Linhas 1–28 · import e constantes

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 4 | `import re` | Expressões regulares, para reconhecer o formato de um ID. |
| 15 | `FORMATO_ID_TEXTO`: só letras, dígitos e `_`. | Um ID nunca pode ter `;` ou `,` (quebrariam o arquivo) nem espaço. |
| 19 | `FORMATO_SERVIDOR`: `BS`, `PS`, `DS` ou `SS` seguido de número. | É o formato do enunciado (req. B 2, "BSxx"). |
| 23–28 | `NOMES_SERVIDORES`: sigla → nome por extenso. | Para mensagens e, na sessão 7, para a legenda. |

### Linhas 32–51 · `normalizar_id`

```python
def normalizar_id(texto):
    valor = str(texto).strip().upper()
    if not valor:
        raise ValueError("o ID não pode ser vazio")
    if re.match(r'^-?\d+$', valor):
        return int(valor)
    if not FORMATO_ID_TEXTO.match(valor):
        raise ValueError(...)
    return valor
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 38 | Tira espaços e põe em maiúsculas. | `bs01` e `BS01` são o mesmo ID (req. 3.3.2). `str()` aceita receber um número já pronto. |
| 40–42 | Vazio é erro. | |
| 43–46 | Se for só dígitos (com `-` opcional), devolve **int**. | Tudo que já funcionava com ID numérico continua igual: `"01"` e `"1"` seguem sendo o mesmo ID, e ID negativo, que o Projeto A aceitava, continua aceito. |
| 48–50 | Qualquer outro caractere (ex.: `T-1`) é erro. | Mensagem diz o que pode. |
| 51 | Devolve o texto em maiúsculas. | |

**Decisão:** ID numérico continua `int` e só o de texto vira `str`. A alternativa (tudo virar texto) obrigaria a mexer em todo lugar que já usava número e ainda trocaria a ordem `2 < 10` por `"10" < "2"`.

### Linhas 55–76 · `chave_ordenacao_id`

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 67–69 | ID numérico vira `(0, '', valor, '')`. | O `0` na frente põe todo número antes de todo texto. |
| 71 | Separa o texto em prefixo e número final: `BS10` → `BS` e `10`. | Para comparar o número como número. |
| 73 | Texto vira `(1, prefixo, número, id)`. | `1` = depois dos números. Sem número final usa `-1`. O `id` no fim desempata `BS1` e `BS01`. |

Tuplas são comparadas posição por posição, então `(0, …)` sempre vem antes de `(1, …)`, e dentro do mesmo grupo decide o próximo campo.

### Linhas 79–86 · `tipo_servidor`

Devolve `'BS'`, `'PS'`, `'DS'`, `'SS'` ou `None`. ID numérico nunca é servidor. Um ID de texto que não segue o formato (ex.: `T1`) é uma tarefa comum.

### Linhas 90–137 · classe `Tarefa`

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 96–101 | Docstring: tabela período → tipo. | Resume o req. B 1.2 e 1.3 no próprio código. |
| 104–105 | Novo parâmetro `chegadas=None`. | Com valor padrão, quem cria `Tarefa` com 7 argumentos (a tela de nova tarefa) continua funcionando. |
| 112 | `periodo` guardado **como veio** (0 ou negativo). | Req. B 1.2: o valor fica guardado na definição da tarefa (a parte estática do TCB). |
| 116 | `chegadas`: instantes relativos, já ordenados. | Só para esporádicas. |
| 119 | `servidor`: sigla do servidor ou `None`, calculado uma vez. | O resto do programa não precisa reconhecer o ID de novo. |
| 123–132 | `tipo` (property): `'periodica'`, `'aperiodica'` ou `'esporadica'` pelo sinal do período. | Calculado na hora, nunca fica desatualizado se o período for editado. |
| 134–137 | `intervalo_minimo`: `abs(periodo)` para esporádica, senão `None`. | |

## configuracao.py (só o que mudou)

| Linhas | O que faz | Por quê |
| --- | --- | --- |
| 17 | Importa `normalizar_id`. | |
| 26, 34 | `Configuracao` ganha `aperiodicas` (padrão lista vazia). | Aperiódicas não entram na fila das periódicas; quem as executa são os servidores (req. B 1.1). |
| 139–176 | `parsear_chegadas(campo, intervalo_minimo)`: lê `"0,5,12"`. | Req. B 1.3. Detalhe abaixo. |
| 206 | `_ler_tarefas` devolve duas listas: periódicas e aperiódicas/esporádicas. | |
| 209–212 | Sem nenhuma periódica continua sendo erro. | Aperiódica sozinha não tem quem a execute: servidor é declarado como tarefa periódica. |
| 213–220 | **Temporário:** aviso listando as aperiódicas/esporádicas lidas. | Até a sessão 2 elas não executam; o usuário fica sabendo em vez de elas sumirem. |
| 309–313 | ID passa por `normalizar_id`. | Aceita `3` e `BS01`. |
| 314–316 | ID repetido é erro, qualquer que seja o tipo. | `1` periódica e `1` aperiódica não podem coexistir. |
| 345–347 | Período vazio ou `-` vira `0`. | Como no Projeto A, continuam significando "sem período". |
| 348–354 | Período: qualquer inteiro é válido. | O sinal decide o tipo; só texto não numérico é erro. |
| 364–382 | **Esporádica**: `lista_eventos` vira instantes de chegada; se inválida, ignora só a tarefa, com aviso. | Detalhe abaixo. |
| 398–406 | Período 0 vai para `aperiodicas`; positivo (servidores incluídos) para `tarefas`. | |
| 409 | Cores repetidas verificadas nas duas listas juntas. | Cada tarefa precisa de cor própria no Gantt (req. 2.1). |

### `parsear_chegadas` (linhas 139–176)

```python
instantes.sort()
for anterior, seguinte in zip(instantes, instantes[1:]):
    if seguinte - anterior < intervalo_minimo:
        raise ValueError(...)
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 148–151 | Vazio ou `-`: erro "nenhum instante de chegada". | Esporádica sem chegada nunca executaria. |
| 154–163 | Cada parte tem de ser inteiro ≥ 0. | Instante negativo seria antes do ingresso. |
| 165 | Ordena. | O arquivo pode trazer `8,0,4`; a verificação precisa da ordem cronológica. |
| 167–175 | Compara cada chegada com a seguinte; distância menor que o intervalo mínimo é erro. | `zip(l, l[1:])` forma os pares vizinhos: `[0,5,12]` → `(0,5)`, `(5,12)`. Basta olhar vizinhos: se os vizinhos respeitam o mínimo, os mais distantes também respeitam. |

### Esporádica em `_ler_tarefas` (linhas 364–382)

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 364 | Só entra se `periodo < 0`. | |
| 368–370 | Chama `parsear_chegadas` com `abs(periodo)`. | O módulo do período é o intervalo mínimo. |
| 372–376 | Se der erro: aviso com o motivo + "A tarefa foi ignorada." e `continue`. | **Decisão** (é a sugestão do professor no atendimento): ignora a tarefa, não recusa o arquivo. O enunciado manda verificar "ao ler a linha"; recusar o arquivo inteiro por uma linha tiraria todas as outras tarefas da simulação. |
| 378–382 | Aceita: cria a `Tarefa` com `eventos = []` e `chegadas`, registra o ID. | Para esporádica, `lista_eventos` são chegadas, não bloqueios. |

## Outros arquivos

| Arquivo · linha | Mudança | Por quê |
| --- | --- | --- |
| simulador.py 21, 751 | Métricas ordenadas com `chave_ordenacao_id`. | `sorted` de IDs mistos daria erro. |
| exportador_svg.py 4, 29 | Eixo Y do SVG com `chave_ordenacao_id`. | Mesma ordem da tela. |
| interface.py 21 | Importa as funções de ID. | |
| interface.py 171–173 | Coluna "Tarefa" do painel de estado passou de 70 para 96 px (com `minwidth`). | Com 70 px, "Tarefa BS01" aparecia cortado como "Tarefa BS0" (visto no print de 26/11). |
| interface.py 410–413 | Sugestão de próximo ID usa só IDs numéricos. | `max()` com `BS01` daria erro, e `BS01 + 1` não existe. |
| interface.py 436–439 | Nova tarefa aceita ID de texto. | A tela segue a mesma regra do arquivo. |
| interface.py 490, 599, 755, 788 | Listas e Gantt ordenados com `chave_ordenacao_id`. | |
| interface.py 510, 525, 560, 617 | `int(...)` do ID trocado por `normalizar_id(...)`. | A lista de seleção mostra o ID como texto; `int("BS01")` daria erro. |

## Testes desta sessão

| Arquivo | O que mostra |
| --- | --- |
| `testes/teste_13_ids_texto.cfg` | IDs `2, bs01, 10, PS02, 1, BS2` fora de ordem. No Gantt, de baixo para cima: 1, 2, 10, BS01, BS2, PS02. Os servidores ainda rodam como periódicas comuns. |
| `testes/teste_14_aperiodicas_esporadicas.cfg` | Aperiódica 3, esporádicas 4 (`0,5,12`) e 5 (`8,0,4`, ordenada). Aviso lista as três. |
| `testes/teste_15_esporadica_invalida.cfg` | Esporádicas 2 (intervalo violado), 3 (sem chegadas) e 4 (`abc`) ignoradas, cada uma com o motivo; a 5 é aceita. |
| `testes/verifica_carregador_b.py` | Confere tudo acima automaticamente. |
| `testes/rodar_todos.py` | Roda os 18 arquivos do Projeto A (tick final e prazos perdidos iguais aos de antes) e todos os `verifica_*.py`. |

```bash
/opt/homebrew/bin/python3.13 testes/rodar_todos.py
```

## Perguntas prováveis na defesa

- **Por que não comparar os IDs direto?** Python 3 não compara `int` com `str`. A chave transforma cada ID numa tupla comparável (tarefa.py 55–76).
- **Por que `BS2` vem antes de `BS10`?** O número do final é comparado como número, não como texto (linha 73).
- **Onde o período da aperiódica/esporádica fica guardado?** Em `Tarefa.periodo`, do jeito que veio do arquivo (0 ou negativo), linha 112. O tipo é derivado dele (linhas 123–132).
- **Como é verificado o intervalo mínimo?** Ordena as chegadas e compara cada uma com a seguinte (configuracao.py 165–175).
- **Por que ignorar a tarefa e não recusar o arquivo?** A verificação é por linha; as outras tarefas continuam válidas, e o aviso diz exatamente qual tarefa saiu e por quê.
- **Por que aperiódicas ficam numa lista separada?** Não podem interferir nas periódicas (req. B 1.1): elas não entram na fila do RM/EDF, quem as executa é um servidor.
