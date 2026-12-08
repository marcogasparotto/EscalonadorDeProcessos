# Código do Escalonador linha a linha

21/10/2026

Explicação de todos os arquivos da branch `feat/quantum-rodizio` (a versão de entrega), na ordem de prioridade para a defesa. Os números de linha são os dessa versão.

## Como ler

Cada arquivo desta pasta cobre um arquivo (ou uma parte dele) e segue o mesmo molde:

1. **Para que serve**: o papel do trecho no sistema, em poucas frases.
2. **Blocos de linhas**: o código do bloco seguido de uma tabela *Linha · O que faz · Por quê*. Linhas triviais (imports, linhas em branco, docstrings) aparecem agrupadas; toda linha com lógica tem a sua explicação.
3. **Perguntas prováveis na defesa**, com a resposta curta.

A ordem dos arquivos é a de prioridade para a defesa: primeiro o núcleo (`simulador.py`), depois o que ele usa, por fim a interface e os testes. 

### Vocabulário usado em todos os arquivos

| Termo | Significado no código |
| --- | --- |
| Tick | Uma unidade do relógio global (`Simulador.tick`). Cada `passo()` simula o intervalo \[t, t+1). |
| Tarefa | Definição lida do arquivo (`tarefa.py`). Não muda durante a simulação. |
| Job | Uma ativação periódica de uma tarefa (`job.py`). É o job que o escalonador põe na CPU. |
| TCB | Dicionário por tarefa em `Simulador.estado_tarefas`, com o resumo que a tela mostra. |
| Snapshot | Cópia completa do estado após um passo, guardada em `Simulador.historico`. É o que permite retroceder. |
| Prioridade primária | Valor dado pelo algoritmo (período no RM, prazo absoluto no EDF). Menor = mais prioritário. |

## Quem chama quem

![Quem chama quem](diagrama-quem-chama-quem.png)

Um clique em **Avançar passo** percorre este caminho: `interface.py` chama `Simulador.avancar()`; o simulador processa o tick, consulta `escalonadores.py` para a prioridade de cada `Job`, grava um snapshot; a interface lê esse snapshot e redesenha. O `simulador.py` não importa nada da interface, por isso roda sozinho nos testes.

Arquivos: 01–05 o núcleo · 6–9 o que ele usa · 10–12 a interface · 13 o SVG · 14 os testes.

## Índice

| Arquivo | Conteúdo |
| --- | --- |
| [01](01-simulador-estado-e-tcb.md) | simulador.py · estado e TCB (linhas 1–131) |
| [02](02-simulador-o-tick.md) | simulador.py · o tick (133–196) |
| [03](03-simulador-escalonamento-e-quantum.md) | simulador.py · escalonamento e quantum (198–337) |
| [04](04-simulador-passo-e-historico.md) | simulador.py · passo e histórico (339–469) |
| [05](05-simulador-metricas.md) | simulador.py · métricas (471–543) |
| [06](06-escalonadores.md) | escalonadores.py |
| [07](07-tarefa-e-job.md) | tarefa.py e job.py |
| [08](08-configuracao.md) | configuracao.py |
| [09](09-main-e-constantes.md) | main.py e constantes.py |
| [10](10-interface-montagem.md) | interface.py · montagem da janela (1–185) |
| [11](11-interface-acoes-e-dialogos.md) | interface.py · ações e diálogos (188–676) |
| [12](12-interface-desenho.md) | interface.py · desenho (678–927) |
| [13](13-exportador-svg.md) | exportador_svg.py |
| [14](14-testes.md) | arquivos de teste e roteiro da demonstração |
| [16](16-projeto-b-ids-e-aperiodicas.md) | Projeto B · IDs de texto, aperiódicas e esporádicas (sessão 1) |
| [17](17-projeto-b-fila-e-background.md) | Projeto B · fila de aperiódicas e Background Server (sessão 2) |
| [18](18-projeto-b-polling-e-deferrable.md) | Projeto B · Polling Server e Deferrable Server (sessão 3) |
| [19](19-projeto-b-sporadic-e-varios.md) | Projeto B · Sporadic Server e vários servidores (sessão 4) |
| [20](20-projeto-b-escalonabilidade.md) | Projeto B · teste de escalonabilidade (sessão 5) |
| [21](21-projeto-b-gantt-e-nova-tarefa.md) | Projeto B · Gantt diferenciado e tela "Nova tarefa" (sessão 7) |
| [22](22-roteiro-defesa-projeto-b.md) | Projeto B · roteiro da defesa (sessão 8) |
| [23](23-roteiro-testes-e-perguntas.md) | Projeto A + B · roteiro de testes e perguntas da defesa |
