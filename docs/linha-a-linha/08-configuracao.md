# 8. configuracao.py

> **Projeto B:** este arquivo descreve a versão do Projeto A. O que mudou (IDs de texto, aperiódicas, esporádicas) e os números de linha atuais estão em [16](16-projeto-b-ids-e-aperiodicas.md).

## Para que serve

Lê o arquivo de configuração (req. 3.3) e devolve um objeto `Configuracao` com algoritmo, quantum, CPUs, a lista de `Tarefa` e uma lista de avisos. A regra central é a separação entre:

- **Erro** (`ValueError`): o arquivo não pode ser usado. A interface mostra a mensagem e não carrega nada.
- **Aviso** (texto em `avisos`): o arquivo carrega, mas algo foi ajustado ou ignorado (tarefa aperiódica, evento fora do formato, cor repetida).

O req. 3.3.7 diz que falhar com um arquivo válido é "falha grave". Por isso tudo que respeita o formato vira no máximo aviso.

## Linhas 1–34 · imports, `Configuracao` e docstring

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 4 | `import os` | Para normalizar o caminho e verificar se o arquivo existe. |
| 6 | Importa `MAX_CPUS` (64) e a paleta de cores. | Limite de CPUs e cores livres para cor repetida. |
| 7 | Importa o registro de algoritmos. | Validar o nome do algoritmo sem fixar "RM"/"EDF" aqui. |
| 8 | Importa `Tarefa`. | Cada linha válida vira uma `Tarefa`. |
| 11–19 | Classe `Configuracao`: só guarda os 5 resultados da leitura. | A interface recebe tudo num objeto só. |
| 22–34 | Classe `CarregadorConfiguracao` e docstring com o formato e o que é tolerado. | Documenta o req. 3.3 no próprio código. |

## Linhas 36–50 · `normalizar_cor`

```python
    @staticmethod
    def normalizar_cor(valor):
        v = valor.strip()
        if not v:
            return None
        if not v.startswith('#'):
            v = '#' + v
        if len(v) != 7:
            return None
        try:
            int(v[1:], 16)
        except ValueError:
            return None
        return v.upper()
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 36 | `@staticmethod` | Não usa `self`; a interface também chama esta função para validar cores digitadas. |
| 39–41 | Tira espaços; vazio é inválido. | |
| 42–43 | Põe `#` se não tiver. | O enunciado usa `F0E0D0` sem `#`; a interface usa `#F0E0D0`. Os dois valem. |
| 44–45 | Exige 7 caracteres (`#` + 6). | Formato RGB hexadecimal. |
| 46–49 | Tenta converter de hexadecimal (base 16); se falhar, inválido. | Rejeita `GGHHII`. |
| 50 | Devolve em maiúsculas. | `ff0000` e `FF0000` viram a mesma cor (req. 3.3.2). |

## Linhas 52–77 · `parsear_eventos`

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 55–57 | Docstring: formato provisório `desloc:dur,...`. | A lista de eventos é do Projeto B (req. 3.3.5). |
| 58–60 | Vazio ou `-` = sem eventos. | |
| 61 | Lista de eventos e conjunto de deslocamentos já vistos. | Detectar dois eventos no mesmo ponto. |
| 62–65 | Separa por vírgula; cada parte precisa ter `:`. | Mensagem diz o formato certo. |
| 66–70 | Divide em deslocamento e duração e converte para inteiro. | `raise ... from erro` mantém o erro original encadeado. |
| 71–72 | Deslocamento ≥ 0 e duração > 0. | Bloqueio de 0 ticks não faz sentido. |
| 73–75 | Recusa dois eventos no mesmo deslocamento. | O simulador só dispara um bloqueio por vez. |
| 76–77 | Guarda o par e devolve a lista ordenada por deslocamento. | Os eventos disparam em ordem. |

## Linhas 79–99 · `carregar`

```python
    def carregar(self, caminho):
        caminho = os.path.abspath(os.path.expanduser(caminho.strip()))
        if not os.path.isfile(caminho):
            raise ValueError(f"Arquivo não encontrado: {caminho}")
        with open(caminho, 'r', encoding='utf-8-sig') as arquivo:
            linhas_brutas = arquivo.readlines()
        linhas = [linha.strip() for linha in linhas_brutas]
        linhas = [linha for linha in linhas if linha != '']
        if not linhas:
            raise ValueError("O arquivo de configuração está vazio.")
        avisos = []
        algoritmo, quantum, num_cpus = self._ler_cabecalho(linhas[0])
        tarefas = self._ler_tarefas(linhas[1:], avisos)
        if not tarefas:
            raise ValueError("Nenhuma tarefa periódica válida foi encontrada no arquivo.")
        return Configuracao(algoritmo, quantum, num_cpus, tarefas, avisos)
```

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 81 | Expande `~` e transforma em caminho absoluto. | Qualquer pasta, disco ou pendrive (req. 3.3.4). |
| 82–83 | Erro claro se o arquivo não existe. | Req. 3.3.6. |
| 85–87 | Abre com `utf-8-sig`. | Descarta o BOM que o Bloco de Notas do Windows põe no início. |
| 89–90 | Tira espaços das pontas e remove linhas vazias. | Espaços e linhas em branco não são erro (req. 3.3.6). |
| 91–92 | Arquivo vazio é erro. | |
| 95 | Primeira linha é o cabeçalho. | Req. 3.3.1. |
| 96 | As demais são tarefas; os avisos são acumulados. | |
| 97–98 | Nenhuma tarefa periódica válida é erro. | O arquivo precisa de pelo menos uma tarefa (req. 3.3.1). |
| 99 | Devolve a `Configuracao`. | |

## Linhas 102–132 · `_ler_cabecalho`

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 103–104 | Remove um `;` final. | A linha pode terminar com `;` ou não (req. 3.3.3). |
| 105–110 | Separa por `;`; exige exatamente 3 campos. | A mensagem mostra o formato esperado. |
| 113–119 | Algoritmo em maiúsculas; se não está no registro, erro que lista os disponíveis. | Req. 3.3.2 e 3.3.6. |
| 120–125 | Quantum inteiro e > 0. | `raise ValueError` dentro do `try` cai no mesmo `except` e gera a mensagem. |
| 126–131 | CPUs entre 1 e 64. | Req. geral 2: no mínimo 1, no máximo N. |
| 132 | Devolve os três valores. | |

## Linhas 134–211 · `_ler_tarefas`

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 138 | Percorre as linhas contando a partir de 2. | A mensagem de erro cita o número real da linha no arquivo. |
| 139–141 | Remove `;` final e separa os campos. | |
| 143–147 | 6 campos: acrescenta eventos vazio. 7: ok. Outro número: erro. | `lista_eventos` pode faltar. |
| 149–150 | Desempacota os 7 campos em variáveis. | |
| 152–157 | ID inteiro e único. | Erro claro para ID inválido ou repetido. |
| 159–161 | Valida a cor com `normalizar_cor`. | |
| 163–168 | Ingresso inteiro ≥ 0. | |
| 170–175 | Duração inteira > 0. | |
| 177–183 | Período vazio, `0` ou `-`: aviso e `continue` (tarefa ignorada). | Req. 4.4: aperiódicas ficam para o Projeto B. |
| 184–189 | Período inteiro > 0; negativo é erro. | Req. 3.3: período negativo é erro no arquivo. |
| 191–196 | Prazo inteiro > 0. | |
| 198–205 | Tenta ler os eventos; se o formato provisório não bater, vira aviso e a tarefa fica sem eventos. | Nunca recusar um arquivo válido só por causa da lista de eventos. |
| 207–208 | Cria a `Tarefa` e marca o ID como visto. | |
| 210–211 | Resolve cores repetidas e devolve as tarefas. | |

## Linhas 213–241 · cores repetidas

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 217–219 | `_cor_livre`: primeira cor da paleta fora das usadas. | Cores bem distintas. |
| 220–225 | Paleta esgotada: gera cores multiplicando um número fixo e pegando 24 bits. | Determinístico: o mesmo arquivo dá sempre as mesmas cores. |
| 231 | `usadas` = todas as cores escritas no arquivo. | A cor nova não pode colidir nem com tarefas que vêm depois. |
| 233–241 | A primeira tarefa fica com a cor; as seguintes recebem uma livre e geram aviso. | Req. 2.1: cada tarefa com uma cor diferente. |

## Perguntas prováveis na defesa

- **O que acontece com uma tarefa de período 0?** É ignorada e o usuário recebe um aviso (linhas 177–183).
- **Maiúsculas/minúsculas, `;` no fim, linhas em branco?** Tratados nas linhas 89–90, 103–104, 113 e 139–140.
- **Onde aparece a mensagem de erro?** Todo erro é um `ValueError` com texto; a interface mostra esse texto numa caixa de erro.
- **Ponto de atenção:** o ID precisa ser inteiro (linhas 152–155). Um arquivo com ID como `T1` é recusado.
