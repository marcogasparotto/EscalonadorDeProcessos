# 6. escalonadores.py

## Para que serve

Guarda os algoritmos de escalonamento num dicionário, cada um como uma função que devolve a prioridade de um job. Isso atende o **req. 4.2**: incluir um algoritmo novo não exige mexer no simulador, no carregador nem na interface. O `simulador.py` chama a função (arquivo 03, linha 205), o `configuracao.py` usa as chaves para validar o nome no arquivo e a janela Parâmetros lista as chaves.

## Código completo (sem as docstrings)

```python
ALGORITMOS_DE_ESCALONAMENTO = {}

def registrar_algoritmo(nome, funcao_prioridade_primaria, descricao=""):
    chave = nome.strip().upper()
    ALGORITMOS_DE_ESCALONAMENTO[chave] = {
        'funcao': funcao_prioridade_primaria,
        'descricao': descricao or chave,
    }

registrar_algoritmo(
    'RM',
    lambda tarefa, job: tarefa.periodo,
    descricao="Rate Monotonic (prioridade fixa: menor período primeiro)",
)
registrar_algoritmo(
    'EDF',
    lambda tarefa, job: job.prazo_abs,
    descricao="Earliest Deadline First (prioridade dinâmica: menor prazo absoluto primeiro)",
)
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 1–8 | Codificação e docstring do módulo. | Explica o req. 4.2. |
| 10 | Dicionário global vazio `nome → {funcao, descricao}`. | É o "registro". Qualquer módulo que importa enxerga o mesmo dicionário. |
| 13 | Função que registra um algoritmo. Recebe o nome, a função de prioridade e uma descrição opcional. | Uma única porta de entrada para algoritmos. |
| 14–24 | Docstring: a função recebe `(tarefa, job)` e devolve um valor comparável; **menor = mais prioritário**. Traz um exemplo de Deadline Monotonic. | O `sort` do Python ordena do menor para o maior. |
| 25 | `nome.strip().upper()` | Tira espaços e põe em maiúsculas: "rm", " Rm" e "RM" viram a mesma chave (req. 3.3.2). |
| 26–29 | Grava a função e a descrição; sem descrição, usa o próprio nome. | A janela Parâmetros mostra a descrição. |
| 33–37 | Registra **RM**: prioridade = `tarefa.periodo`. | Rate Monotonic: menor período, maior prioridade. Fixa, porque o período da tarefa não muda. |
| 38–42 | Registra **EDF**: prioridade = `job.prazo_abs`. | Earliest Deadline First: menor prazo absoluto primeiro. Dinâmica, porque cada ativação tem um prazo absoluto diferente. |

As funções são `lambda`: funções anônimas de uma linha. `lambda tarefa, job: tarefa.periodo` é o mesmo que `def f(tarefa, job): return tarefa.periodo`.

## Como incluir um algoritmo novo

Uma linha neste arquivo basta, e ele aparece na janela Parâmetros e passa a ser aceito no arquivo de configuração:

```python
registrar_algoritmo('DM', lambda tarefa, job: tarefa.prazo,
                    descricao="Deadline Monotonic (menor prazo relativo primeiro)")
```

Os desempates do req. 4.3 e o quantum ficam no simulador e valem automaticamente para o algoritmo novo.

## Perguntas prováveis na defesa

- **Por que RM é fixa e EDF é dinâmica?** RM olha o período da tarefa, que nunca muda. EDF olha o prazo absoluto do job, que muda a cada ativação.
- **O escalonador é "só uma função" como pede o 4.2?** Sim: cada algoritmo é uma função de prioridade. O simulador ordena os jobs por ela.
- **Daria para carregar de uma biblioteca externa?** Sim: qualquer módulo que importe `registrar_algoritmo` e o chame antes da simulação adiciona um algoritmo.
