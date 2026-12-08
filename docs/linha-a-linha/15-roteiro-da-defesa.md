# 15. Roteiro da defesa

> **Projeto B:** o roteiro do Projeto B está em [22](22-roteiro-defesa-projeto-b.md). Desde o Projeto B, IDs de texto (`BS01`, `A`) são aceitos, período 0 é aperiódica e período negativo é esporádica. As linhas da tabela de riscos abaixo sobre esses casos valem só para a versão do Projeto A.

Baseado no relato de quem já apresentou: o professor segue mais ou menos o mesmo roteiro para todos. Para cada pedido abaixo: **o que fazer na tela**, **onde está no código** e **o que falar**. A defesa tem no máximo 10 minutos, então as respostas são curtas.

Antes de entrar: abra o simulador (`python3 main.py`) e o VS Code com o projeto, já na branch `feat/quantum-rodizio`. Deixe abertos `simulador.py`, `escalonadores.py` e `configuracao.py`.

---

## 1. "Carregue o meu arquivo"

Foi aqui que seu amigo travou. O req. 3.3.7 diz que falhar com um arquivo válido é "falha grave".

**Na tela:** Carregar arquivo... → escolher o arquivo do professor (pen drive aparece na barra lateral do seletor, em `/Volumes/...`).

**O que o nosso carregador aceita sem erro:**

- Algoritmo em maiúsculas ou minúsculas (`rm`, `Rm`, `RM`).
- Linha terminando com `;` ou não; espaços e linhas em branco.
- Cor com ou sem `#` (`F0E0D0` ou `#f0e0d0`).
- Qualquer nome de arquivo e qualquer pasta, inclusive com espaços.
- Arquivo salvo no Windows (com BOM).
- `lista_eventos` vazia, `-` ou em qualquer outro formato: formato desconhecido vira **aviso**, e os eventos daquela tarefa são ignorados, mas o arquivo carrega.
- Período `0`: tarefa aperiódica, ignorada **com aviso** (req. 4.4).
- Cor repetida: vira aviso, e a tarefa recebe outra cor.

**O que ainda dá erro (riscos):**

| Situação | Mensagem | Risco |
| --- | --- | --- |
| ID não numérico (ex.: `T1`, `A`) | "Linha N: ID inválido" | **Alto.** O enunciado não diz que o ID é número. |
| Cabeçalho com mais ou menos de 3 campos | "Primeira linha inválida" | Baixo. |
| Linha de tarefa com menos de 6 ou mais de 7 campos | "Linha N: esperados 7 campos" | Baixo. |
| Algoritmo que não é RM nem EDF | "Algoritmo desconhecido… disponíveis: EDF, RM" | Baixo; o enunciado só pede esses dois. |
| Período negativo | "período inválido" | Correto: o enunciado diz que negativo é erro. |

**Se der erro, o que falar:** leia a mensagem em voz alta. Ela diz a linha e o motivo exato, que é o que o req. 3.3.6 pede. Ex.: "O arquivo foi recusado na linha 3 porque o ID não é um número inteiro; o nosso projeto assume IDs numéricos porque a ordem do eixo Y do Gantt é pelo valor do ID (req. 2.5)." Depois abra um arquivo seu (ex.: `testes/teste_01_rm_simples.cfg`).

---

## 2. "Edite o período da tarefa" / "Troque o algoritmo no meio"

**Na tela, para editar uma tarefa:**

1. Avance alguns passos (Avançar passo, umas 10 vezes).
2. **Editar tarefa...** → escolha a tarefa → mude o **Período** → **Aplicar**.
3. Mostre que o Gantt e o painel foram atualizados e que o relógio continua no mesmo tick.

**Para trocar o algoritmo:** **Parâmetros...** → Algoritmo: troque RM ↔ EDF → **Aplicar**. Dá para mudar também o quantum e o número de CPUs ali.

**Onde está no código:**

- `interface.py`: `abrir_editor_de_tarefa` (linhas 468–578) e `editar_parametros` (215–286).
- `simulador.py`: `aplicar_edicao_e_reconstruir` (linhas 410–420).

**O que falar:** "Ao aplicar, o simulador reinicia e refaz a simulação até o tick em que eu estava, já com os valores novos (`aplicar_edicao_e_reconstruir`). Isso atende o req. 3.1: configurar antes e durante a execução."

**Se ele perguntar se o passado mudou:** seja honesto. "Sim, o passado também é recalculado com os parâmetros novos. É uma limitação conhecida e está documentada no código (linhas 413–414). Optamos por isso para manter o histórico coerente: todo snapshot corresponde aos mesmos parâmetros."

**Se ele pedir para mudar o estado de uma tarefa:** **Estado...** → tarefa → `pronta` ou `suspensa` → **Aplicar**. "Executando" não aparece porque quem decide é o escalonador. "O futuro já simulado é descartado e a simulação segue por um caminho novo a partir deste tick (`alterar_estado_tarefa`, linhas 422–436)."

---

## 3. "Mostre um estouro de deadline"

**Jeito mais rápido:** carregue `testes/teste_05_deadline_miss.cfg` e avance uns 10 passos.

**Jeito "ao vivo", que ele pode pedir:** num arquivo qualquer, **Editar tarefa...** e coloque o **Prazo menor que a Duração** (ex.: duração 4, prazo 3). Aplicar e avançar.

**O que mostrar na tela:**

- **Círculo vermelho com "!"** no Gantt, no tick exato em que o prazo estourou.
- No painel, a linha da tarefa fica **vermelha** e a coluna **Prazo?** mostra **SIM**.
- A tarefa **continua executando** depois do estouro, até completar a duração.
- **Métricas...** mostra o total de prazos perdidos por tarefa.

**Onde está no código:** `simulador.py`, linhas 159–164 (`_processar_tick`).

**O que falar:** "A cada tick, se uma ativação ainda tem trabalho e o relógio alcançou o prazo absoluto dela, ela é marcada como atrasada e geramos o evento `deadline_miss`, que o Gantt desenha como o círculo vermelho. A conclusão é verificada antes, então terminar exatamente no prazo não conta como atraso. Ela não é cancelada: continua até terminar, como manda o enunciado."

Prazo absoluto = tick de liberação + prazo relativo (calculado em `_criar_job`, linha 118).

---

## 4. "Mostre a TCB do seu projeto"

**Onde está:** `simulador.py`

- Linhas **42–50**, `_novo_tcb`: o formato da TCB.
- Linha **34**, `self.estado_tarefas`: o dicionário `id da tarefa → TCB`.
- Linhas **78–110**, `_sincronizar_tcbs`: atualiza a TCB a cada tick.

**Na tela:** o painel **"Estado das tarefas"** à direita. Cada linha é a TCB de uma tarefa no passo exibido.

**O que falar:** "A TCB de cada tarefa é um dicionário em `estado_tarefas`. Guarda estado, CPU, tempo restante, prazo absoluto, quantas ativações foram liberadas e concluídas, eventos pendentes e se perdeu prazo. O painel da direita mostra exatamente esses campos."

**Se ele perguntar sobre o req. 1.3 ("uma única estrutura de dados"):** "A TCB é a estrutura única por tarefa que a tela e o histórico usam. Por dentro, separamos a definição fixa (`Tarefa`, o que veio do arquivo) das ativações (`Job`, uma por liberação periódica), porque uma ativação nova pode chegar antes da anterior terminar. A TCB junta tudo isso por tarefa."

---

## 5. "Mostre o relógio global"

**Onde está:** `simulador.py`

| Linha | O que |
| --- | --- |
| 33 | `self.tick = 0`: a variável do relógio global, um atributo da classe `Simulador`. |
| 54 | `reiniciar`: o relógio começa no menor ingresso entre as tarefas. |
| 360 | `passo`: `self.tick = fim`, avança exatamente 1 tick por passo. |
| 389 | `_restaurar_snapshot`: ao retroceder, o relógio volta junto. |

**Na tela:** barra de status, "Tick atual: N".

**O que falar:** "O relógio global é `self.tick`, um inteiro no `Simulador`. Cada passo simula o intervalo de um tick: desconta o tempo de quem está na CPU, avança o relógio e verifica tudo que acontece naquele tick (conclusões, prazos, eventos, chegadas) antes de escalonar de novo. Ao retroceder, o tick é restaurado do snapshot, então o relógio volta junto (req. 1.5.2)."

Python não tem `long int` separado: o `int` cresce sem limite, então não há risco de estouro.

---

## 6. "Como adiciono um algoritmo de escalonamento novo?"

No projeto do seu amigo isso só dava para fazer no código. **O nosso é igual**, e isso está de acordo com o req. 4.2 ("sem modificar o código da simulação").

**Onde está:** `escalonadores.py`, linhas 33–42. Os algoritmos são uma linha cada:

```python
registrar_algoritmo('RM',  lambda tarefa, job: tarefa.periodo,  descricao="...")
registrar_algoritmo('EDF', lambda tarefa, job: job.prazo_abs,   descricao="...")
```

**Demonstração ao vivo (30 segundos):** acrescente no fim de `escalonadores.py`:

```python
registrar_algoritmo('DM', lambda tarefa, job: tarefa.prazo,
                    descricao="Deadline Monotonic (menor prazo relativo primeiro)")
```

Feche e abra o simulador de novo: **DM** aparece em **Parâmetros...** e passa a ser aceito no arquivo (`DM;2;1`). Desfaça depois.

**O que falar:** "RM e EDF só diferem no critério de prioridade. Então o algoritmo é uma função que recebe a tarefa e o job e devolve a prioridade: menor número, mais prioritário. Todo o resto (fila global, desempates do 4.3, quantum, sorteio, preempção e distribuição das CPUs) fica no `_escalonar` do simulador e vale para qualquer algoritmo. O simulador chama a função na linha 205 do `simulador.py`. Um algoritmo novo é uma linha, e a tela e o carregador o enxergam sozinhos, porque leem o mesmo registro."

---

## Outras perguntas que podem aparecer

| Pergunta | Resposta curta | Onde |
| --- | --- | --- |
| Como funciona o quantum? | Se um job usa `quantum` ticks seguidos e há outro com a **mesma** prioridade, ele vai para o fim da fila (rodízio). Sem par de mesma prioridade, continua. Marcador "Q" azul. | `simulador.py` 224–243; teste `teste_10` |
| Onde estão os desempates? | Na tupla de ordenação: prioridade, rodízio, quem já estava executando, prazo, ingresso, duração. Sorteio na fronteira. | `simulador.py` 207–222 e 273–287 |
| Como retroceder funciona? | Cada passo guarda um snapshot completo (cópia profunda). Retroceder restaura o anterior, inclusive relógio e estado do sorteio. | `simulador.py` 387–408, 444–455 |
| Quando a CPU é desligada? | Quando não há job elegível para ela. Aparece cinza no Gantt e o tempo desligado vai na barra de status. | `simulador.py` 317–319 |
| A fila de prontos é por CPU? | Não, é global. Os N jobs mais prioritários ficam com as N CPUs. | `simulador.py` 265–271 |
| Como é gerada a imagem final? | SVG escrito como texto, sem biblioteca, com a simulação inteira. Salvo sozinho ao fim (`<arquivo>_gantt.svg`). | `exportador_svg.py` |
| Por que o ID menor fica embaixo? | Ordem decrescente de ID, req. 2.5. | `interface.py` 784 |
| Como "compila"? | Python é interpretado: `python3 main.py`. Só biblioteca padrão (Tkinter). | `main.py` |

---

## Ordem sugerida se ele deixar você conduzir

1. Carregar `teste_01_rm_simples.cfg`, avançar e retroceder alguns passos, mostrar o painel (TCB) e o relógio na barra de status.
2. Editar o período de uma tarefa e trocar RM → EDF em Parâmetros.
3. Carregar `teste_05_deadline_miss.cfg`: círculos vermelhos e "SIM" no painel.
4. Carregar `teste_10_quantum_rodizio.cfg`: "Q" do quantum e "S" do sorteio.
5. Executar tudo e abrir o SVG gerado.
6. No VS Code: `estado_tarefas` (TCB), `self.tick` (relógio) e `escalonadores.py` (algoritmo novo).
