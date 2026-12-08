# 21. Projeto B · Gantt diferenciado e tela "Nova tarefa" (sessão 7)

08/12/2026 · branch `feat/projeto-b`. Os números de linha são desta versão.

## Para que serve

Duas partes:

1. **Req. B 4**: o Gantt (tela e SVG) diferencia a execução do servidor da execução da aperiódica, com legenda. Também sinaliza a entrada do servidor (anotação A5, decisão D1).
2. **Anotação A4 e decisão D2**: a tela "Nova tarefa" tem seletor de tipo e monta a linha do arquivo .txt.

## Como o Gantt mostra cada coisa

| No Gantt | Significa |
| --- | --- |
| Bloco na cor do servidor com **borda grossa preta**, na linha do servidor | o servidor estava executando uma aperiódica naquele tick |
| Bloco na cor da aperiódica com **listras brancas** (linha da tarefa e linha da CPU) | a aperiódica/esporádica estava executando por meio de um servidor |
| **Losango laranja** na linha do servidor | o servidor entrou no sistema (o ingresso dele) |
| **"+" verde-azulado** na linha do servidor | a capacidade foi recarregada (início de período no PS/DS; reposição no SS) |

A legenda também diz o tipo de cada linha: "Servidor PS01 (Polling Server)", "Tarefa C (aperiódica)", "Tarefa 7 (esporádica)".

Exemplo: no `teste_17_polling`, a linha PS01 tem borda grossa em 5 e em 15. As linhas C e D estão listradas nos mesmos ticks. Há um losango em 0 e um "+" em 0, 5, 10, 15 e 20.

## A tela "Nova tarefa"

- **Tipo**: Periódica, Aperiódica, Esporádica ou Servidor. No servidor, um segundo seletor escolhe BS, PS, DS ou SS, e o ID é sugerido sozinho (PS01, PS02…).
- Os rótulos mudam conforme o tipo:
  - esporádica: "Intervalo mínimo" e "Chegadas (ex.: 0,5,12)";
  - servidor: "Capacidade" e "Período do servidor";
  - aperiódica: o período fica bloqueado em 0.
- **Linha gerada**: embaixo do formulário aparece, ao vivo, a linha exata do arquivo. Ex.: `9;FF9900;0;1;-5;5;0,5,12`.
- Ao clicar em "Adicionar tarefa", essa linha passa pelo **mesmo leitor do arquivo**. As validações e as mensagens são exatamente as do carregamento. Ex.: "as chegadas 0 e 2 estão a 2 tick(s) uma da outra, mas o intervalo mínimo (|período|) é 5."
- Depois vêm:
  - ID repetido;
  - cor repetida;
  - aperiódica sem nenhum servidor no sistema (recusada, D3);
  - o teste de escalonabilidade da sessão 5.
- Quando um servidor entra pela tela, aparece o aviso "Servidor PS01 (Polling Server) entrou no sistema." (sinalização A5).

## Arquivos

| Arquivo · linhas | O que faz |
| --- | --- |
| simulador.py 420–424 | Gera o evento `entrada_servidor` no tick de ingresso de cada servidor. |
| constantes.py 29–30 | Cores do losango de entrada e do "+" de recarga. |
| tarefa.py 134–145 | `rotulo_legenda`: texto da legenda com o tipo. |
| configuracao.py 261–285 | `montar_linha`: transforma os campos da tela na linha do .txt. Aperiódica → período 0; esporádica → período negativo; servidor → prazo = período, sem eventos. |
| configuracao.py 287–303 | `ler_linha_de_tarefa`: lê uma linha com o mesmo `_ler_tarefas` do arquivo e tira o "Linha 2:" das mensagens. |
| interface.py 428–595 | A nova tela "Nova tarefa": seletor de tipo (467), prévia da linha (497), `linha_atual` (509), rótulos por tipo (`atualizar`, 514), ID sugerido (`ao_mudar_tipo`, 531), `aplicar` (548), que usa o leitor do arquivo (552) e recusa aperiódica sem servidor (571). |
| interface.py 976–988 | Gantt: borda grossa no servidor; listras na aperiódica. |
| interface.py 1031–1038 | Losango de entrada e "+" de recarga. |
| interface.py 1041–1063 | `_listras`: desenha as listras a 45 graus, cortadas na borda do bloco. O Tk do macOS não tem padrão de listras. |
| interface.py 1078–1080 e 1112–1128 | Legenda com o tipo e as 4 entradas novas. |
| exportador_svg.py 66–69 | Padrão SVG `listras`. |
| exportador_svg.py 114–122, 163–168 e 210–225 | As mesmas marcações e legenda no SVG. |

## Testes (`verifica_telas_b.py`)

1. A tela monta a linha certa para os 4 tipos.
2. A linha passa pelo leitor do arquivo: o tipo sai certo e o erro do intervalo mínimo é o mesmo do arquivo.
3. O SVG do `teste_20` tem listras, borda grossa, os losangos dos 4 servidores, os "+" e as 4 linhas novas da legenda.

## Perguntas que a banca pode fazer

**"Como sei, no Gantt, que a aperiódica foi executada pelo servidor?"**
Nos mesmos ticks em que a aperiódica aparece listrada, a linha do servidor tem um bloco de borda grossa. A legenda explica os dois.

**"Por que a tela monta uma linha do arquivo?"**
Foi a sugestão do professor. Usar o mesmo leitor do arquivo garante que a tela e o arquivo aceitam e recusam exatamente as mesmas coisas, com as mesmas mensagens. Não existe uma segunda validação para manter.

**"O que é o losango?"**
A sinalização da entrada do servidor no sistema, pedida no atendimento (anotação A5). Ao carregar o arquivo também aparece o aviso "Servidores reconhecidos: …".
