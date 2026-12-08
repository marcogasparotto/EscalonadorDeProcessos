# 11. interface.py · ações e diálogos

## Para que serve

As linhas 188–676 são o que acontece em cada clique. Todas seguem o mesmo roteiro:

1. Se não há simulação carregada, mostra "Carregue um arquivo primeiro" e para.
2. Lê e valida o que o usuário digitou. Se algo está errado, mostra uma caixa de erro com o motivo (req. 5) e não muda nada.
3. Chama um método do `Simulador`.
4. Chama `_apos_mudanca_de_estado()` para redesenhar status, painel e Gantt (arquivo 12).

Os diálogos são janelas `tk.Toplevel` (janelas filhas). `transient(self)` as mantém na frente da principal. As linhas de layout (`tk.Label(...)`, `.grid(row=..., column=...)`, título e tamanho da janela) se repetem: cada rótulo vai na coluna 0 e cada campo na coluna 1 da mesma linha. Abaixo explico só as linhas com lógica.

## Linhas 188–213 · carregar arquivo

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 189–192 | Abre o seletor de arquivo do sistema, aceitando qualquer extensão. | Qualquer nome e pasta (req. 3.3.4). |
| 193–194 | Se o usuário escolheu um arquivo, carrega. Cancelar não faz nada. | |
| 197–201 | Lê com `CarregadorConfiguracao`; erro de formato, de disco ou de codificação vira caixa de erro e a função para. | A simulação anterior continua intacta (req. 3.3.6). |
| 203–204 | Cria o `Simulador` com o que foi lido e reinicia. | |
| 205–206 | Guarda o caminho e libera um novo SVG automático. | |
| 208–209 | Redesenha tudo e a legenda (as cores das tarefas mudaram). | |
| 211–213 | Se houve avisos, redesenha a tela e mostra todos numa caixa de aviso. | Aperiódicas, eventos ignorados, cor trocada (req. 4.4). |

## Linhas 215–286 · janela Parâmetros

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 234 | Lista os nomes do registro de algoritmos, em ordem. | Algoritmo novo aparece sozinho (req. 4.2). |
| 235–238 | Combobox só de leitura com o algoritmo atual pré-selecionado. | `StringVar` liga o valor do combobox a uma variável. |
| 240–249 | Rótulo com a descrição do algoritmo, atualizado sempre que a seleção muda (`bind`). | |
| 253–254 e 259–260 | Campos de quantum e CPUs já preenchidos com os valores atuais. | Valores padrão sugeridos (req. 3.2). |
| 266–275 | `aplicar`: converte para inteiro; zero, negativo ou texto mostram erro. | |
| 277–279 | Grava algoritmo, quantum e CPUs no simulador. | |
| 280–283 | Reconstrói até o tick atual, redesenha e fecha a janela. | Mudança durante a simulação (req. 3.1). |

Ponto de atenção: aqui não há limite máximo de CPUs (o arquivo limita a 64).

## Linhas 288–340 · executar, reproduzir, avançar, retroceder

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 292–296 | `executar_modo_completo`: roda até o fim; o limite de segurança vira caixa de erro. | |
| 297–300 | Redesenha e força a tela a se atualizar (`update_idletasks`). | Sem isso, o Gantt final só aparecia depois de fechar a mensagem. |
| 301–305 | Mostra "Simulação concluída no tick N" e avisa do SVG. | |
| 310–313 | `alternar_reproducao`: liga/desliga e troca o texto do botão entre Reproduzir e Pausar. | |
| 315–324 | `_tick_de_reproducao`: avança um passo, redesenha e agenda a si mesma para daqui 350 ms com `after`. Se não avançou (fim), desliga. | `after` agenda sem travar a janela; um `while` com `sleep` congelaria a interface. |
| 326–334 | `avancar_passo`: chama `Simulador.avancar()` e redesenha. | Modo passo a passo. |
| 336–340 | `retroceder_passo`: chama `Simulador.retroceder()` e redesenha. | Req. 1.5.2. |

## Linhas 343–389 · auxiliares de validação

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 343–349 | `_proxima_cor_padrao`: primeira cor da paleta que nenhuma tarefa usa. | Valor sugerido para tarefa nova (req. 3.2). |
| 351–362 | `_cor_disponivel`: se outra tarefa já tem a cor, erro explicando e sugerindo uma livre. | Cada tarefa com cor diferente (req. 2.1). |
| 364–380 | `_ler_campos_numericos`: ingresso ≥ 0; duração, período e prazo > 0. Devolve `None` e mostra erro se inválido. | Mesmas regras do arquivo. |
| 382–389 | `_ler_eventos`: reaproveita `parsear_eventos` do carregador. | Uma regra só para arquivo e interface. |

## Linhas 391–463 · Nova tarefa

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 409–410 | Próximo ID = maior ID + 1. | Sugestão que não colide. |
| 413–421 | Lista de campos com rótulo e valor padrão: ID, cor livre, ingresso 0, duração 1, período 5, prazo 5, eventos vazio. | Req. 3.2. |
| 422–428 | Cria um rótulo e um campo por item, já com o valor padrão, e guarda o campo em `campos`. | |
| 432–440 | `aplicar`: ID inteiro e não repetido. | |
| 441–446 | Cor válida e livre. | |
| 447–453 | Valida números e eventos. | Cada função já mostra o erro; aqui só se interrompe. |
| 455–457 | Cria a `Tarefa`, acrescenta à lista e refaz o dicionário por ID. | |
| 459–463 | Reconstrói até o tick atual, redesenha Gantt e legenda, fecha. | |

## Linhas 468–578 · Editar tarefa

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 486–489 | Combobox com os IDs, começando pelo menor. | |
| 505–518 | `carregar_valores`: preenche os campos com os dados da tarefa escolhida; roda ao abrir e a cada troca no combobox. | Os eventos voltam ao texto `desloc:dur,...`. |
| 520–534 | `aplicar`: mesmas validações da tarefa nova; a cor pode continuar a mesma da própria tarefa (`tarefa.id` é ignorado na checagem). | |
| 536–541 | Grava os valores novos na `Tarefa`. | |
| 543–547 | Reconstrói e redesenha. | |
| 549–555 | `remover`: não deixa remover a última tarefa. | O arquivo exige ao menos uma tarefa. |
| 556–561 | Pede confirmação (Sim/Não). | Ação sem desfazer. |
| 563–571 | Tira a tarefa da lista, refaz o dicionário, reconstrói e redesenha. | |
| 573–578 | Botões Aplicar e Remover tarefa. | |

## Linhas 580–622 · Estado

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 590 | `grab_set()`: bloqueia a janela principal enquanto esta está aberta. | Evita avançar a simulação no meio da edição. |
| 595–602 | Combobox de tarefa e de estado (`pronta` ou `suspensa`). | Só estados que o usuário pode impor. |
| 606–609 | Texto explicando que "executando" é do escalonador e que a suspensão dura 1 tick. | O usuário entende o limite antes de tentar. |
| 611–619 | Chama `alterar_estado_tarefa`; se o simulador recusar, mostra o motivo. | Req. 3.4: mudança inválida é informada. |

## Linhas 624–643 · Métricas

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 638 | Caixa de texto sem quebra de linha, em fonte monoespaçada. | Colunas alinhadas. |
| 639 | Insere o texto de `texto_metricas()`. | Cálculo no arquivo 05. |
| 640 | Deixa só leitura. | |
| 642–643 | Botão Fechar. | |

## Linhas 646–676 · exportar SVG

| Linha | O que faz | Por quê |
| --- | --- | --- |
| 646–662 | `exportar_para_svg`: pede onde salvar (nome sugerido `gantt_simulacao.svg`), chama `ExportadorSVG` e confirma ou mostra o erro. | Exportação sob demanda. |
| 664–676 | `_exportar_svg_automaticamente`: salva `<arquivo>_gantt.svg` ao lado do arquivo carregado e acrescenta o caminho na barra de status. | Req. 2.4: imagem ao final da simulação. |

## Perguntas prováveis na defesa

- **Como o usuário muda a simulação durante a execução?** Parâmetros, Nova/Editar tarefa e Estado. As três primeiras reconstroem até o tick atual; Estado altera o tick atual e descarta o futuro.
- **Onde ficam os valores padrão?** Linhas 413–421 (tarefa nova) e 253–260 (parâmetros).
- **Como o Reproduzir não trava a janela?** Usa `after(350, ...)`, que agenda o próximo passo e devolve o controle ao Tkinter.
