# 22. Roteiro da defesa · Projeto B (sessão 8)

08/12/2026 · código congelado na branch `feat/projeto-b`. Todos os 45 testes passam:

```
/opt/homebrew/bin/python3.13 testes/rodar_todos.py
```

Antes de entrar: abra o simulador (`/opt/homebrew/bin/python3.13 main.py`) e o VS Code com `simulador.py`, `escalonabilidade.py` e `configuracao.py`. Tenha à mão `docs/Projeto_B_telas.pdf`.

---

## Demonstração em 5 passos (cerca de 4 minutos)

1. **BS**: carregar `testes/teste_16_background.cfg`. Mostrar o aviso "Servidores reconhecidos". Avançar até o tick 18. C e D (listradas) só rodam em 16 e 17, com o BS01 de borda grossa.
2. **PS × DS**: carregar `teste_17_polling.cfg` e avançar até 16. D espera até 15. Carregar `teste_18_deferrable.cfg`: D roda em 12. "A diferença é que o PS perde a capacidade quando não há aperiódica; o DS guarda."
3. **SS**: carregar `teste_19_sporadic.cfg` e avançar até 37. Mostrar a coluna "Falta" do SS01 (`cap. 5` → 3 → 1 → 3 → 5) e os "+" em 29 e 36.
4. **Escalonabilidade**: carregar `teste_05_deadline_miss.cfg` e ler a mensagem "Tarefa 2 impedida de ser escalonada…". Desmarcar a caixa: carrega inteiro e mostra o estouro (Projeto A).
5. **Nova tarefa**: carregar antes `teste_13_ids_texto.cfg`. No `teste_05` e no `teste_17` a CPU já está cheia e o teste recusaria a esporádica. Tipo = Esporádica, intervalo 5, chegadas `0,2`. Mostrar a linha gerada e o erro. Trocar para `0,5,12` e adicionar.

---

## Perguntas prováveis e respostas curtas

### Sessão 1 · IDs e leitura

**"Por que não usar `sorted()` puro? Por que BS2 aparece antes de BS10?"**
O `sorted()` puro dá erro ao comparar número com texto (1 com "BS01"). E, comparando só texto, "BS10" vem antes de "BS2", porque compara letra por letra e "1" < "2". A chave `chave_ordenacao_id` (tarefa.py) põe números primeiro e, nos textos, compara o prefixo e depois o número do final como número: 2 < 10.

**"Período -5 com chegadas 0,3,10: o que acontece?"**
É uma esporádica com intervalo mínimo 5. As chegadas 0 e 3 estão a 3 ticks, menos que 5. Ela é **ignorada com aviso** (`configuracao.py`, `parsear_chegadas`), e o resto do arquivo carrega. Foi a sugestão do professor: uma linha ruim não tira as outras tarefas da simulação.

**"Por que as aperiódicas ficam em lista separada?"**
O req. B 1.1 diz que elas não podem interferir nas periódicas. No RM, uma aperiódica com período 0 teria a maior prioridade de todas. Por isso elas nunca entram na disputa do RM/EDF: vão para uma fila própria, que só os servidores atendem.

### Sessão 2 · fila e BS

**"Por que a aperiódica não entra direto no RM?"**
Mesma razão acima. No código, `simulador.py`, `_escalonar`: os candidatos do RM/EDF excluem os jobs aperiódicos.

**"Como o BS sabe que pode rodar?"**
O escalonador escolhe primeiro as periódicas. Só as CPUs que sobraram vão para o BS (`_atender_background`). Sem CPU sobrando, o BS espera.

**"Se uma periódica chega enquanto o BS roda uma aperiódica?"**
A periódica ganha a CPU na próxima rodada. A aperiódica volta para a fila, mas continua sendo daquele BS (`job.servidor`) e retoma quando sobrar CPU.

### Sessões 3 e 4 · PS, DS e SS

**"Diferença entre PS, DS e SS?"**
- PS: recarrega a cada período; sem aperiódica pendente, perde a capacidade.
- DS: recarrega a cada período e guarda a capacidade.
- SS: guarda a capacidade, mas só repõe o que gastou, em RT = início do intervalo ativo + P.

**"Qual a prioridade do servidor?"**
A do mesmo algoritmo das periódicas: no RM, pelo período; no EDF, prazo = fim do período atual (`_prioridade_servidor`).

**"Por que a figura 2.17 foi multiplicada por 2?"**
O simulador só tem ticks inteiros, e o livro usa 2,5 e 4,5. Multiplicar por 2 mantém a ordem dos acontecimentos.

**"Dois servidores podem pegar a mesma aperiódica?"**
Não. O mais prioritário escolhe primeiro e o job fica marcado com o dono. Os outros pulam jobs com dono (`teste_20`).

### Sessão 5 · escalonabilidade

**"Qual teste vocês usam?"**
- RM: limite de Liu-Layland. Se ele reprovar e houver 1 CPU, o teste exato de tempo de resposta (cap. 2.5).
- EDF: U ≤ 1 por CPU.
- PS e SS entram como periódicas; o DS entra com jitter P − C; BS e aperiódicas ficam fora; a esporádica entra como C/|período|.

**"E com várias CPUs?"**
Limite × número de CPUs. É uma simplificação declarada, porque o capítulo só trata de uma CPU.

**"Por que a figura 2.16 foi alterada?"**
No pior caso, o DS pode executar no fim de um período e logo no início do seguinte, e B estouraria (21 > 20). O livro também não garante esse conjunto (eq. 19). Com B = 7 ele passa e o DS se comporta igual.

### Sessão 7 · telas

**"Como diferenciam servidor e aperiódica no Gantt?"**
Servidor: borda grossa. Aperiódica executada por servidor: listras. Entrada do servidor: losango. Recarga: "+". Tudo está na legenda, na tela e no SVG.

**"A tela de nova tarefa valida igual ao arquivo?"**
Sim. Ela monta a linha do .txt e chama o mesmo leitor do arquivo (`ler_linha_de_tarefa`).

---

## Decisões e simplificações (para citar se perguntarem)

| # | O que | Onde está |
| --- | --- | --- |
| D3 | Aperiódica criada pela tela sem nenhum servidor é recusada. | interface, "Nova tarefa" |
| D5 | Arquivo com aperiódicas e sem servidor carrega com aviso; elas não rodam. | configuracao, simulador |
| D6 | BS sem capacidade; duração e período da linha são ignorados (com aviso). | configuracao |
| D7 | Fila FIFO; empate pelo ID. | `_fila_aperiodicas` |
| D9 | Um servidor usa uma CPU por vez; um job aperiódico tem um único dono. | `_candidatos_servidores` |
| D10 | Várias CPUs: limite × CPUs. | escalonabilidade |
| SS | Intervalo ativo simplificado: abre quando o SS tem trabalho e capacidade. | `_atualizar_intervalos_ss` |
