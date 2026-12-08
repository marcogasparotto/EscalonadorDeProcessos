"""
Projeto B, sessão 5: verifica o teste de escalonabilidade (req. B 3).
É chamado por testes/rodar_todos.py, mas também roda sozinho:
    /opt/homebrew/bin/python3.13 testes/verifica_escalonabilidade_b.py
"""
# Docstring do módulo: o que este arquivo testa e como rodá-lo sozinho.

import os
# Biblioteca padrão para montar caminhos.
import sys
# Biblioteca padrão; usada para o Python achar os módulos do projeto.

PASTA_TESTES = os.path.dirname(os.path.abspath(__file__))
# Caminho da pasta testes/.
sys.path.insert(0, os.path.dirname(PASTA_TESTES))
# Coloca a pasta do projeto no caminho de importação.

from configuracao import CarregadorConfiguracao
# Leitor dos arquivos de configuração (o teste roda dentro dele).
from escalonabilidade import limite_rm, tempo_resposta, verificar, _itens
# Funções do teste, chamadas direto para conferir os números do livro.
from tarefa import Tarefa
# Para montar tarefas de exemplo sem arquivo.


def _t(tid, c, p, d=None):
    """Atalho: tarefa periódica (ou servidor, pelo ID) com duração c, período p e prazo d."""
    return Tarefa(tid, '#000000', 0, c, p, d if d is not None else abs(p), [])


def _carregar(nome, testar=True):
    """Carrega testes/<nome> com o teste ligado ou desligado."""
    return CarregadorConfiguracao().carregar(os.path.join(PASTA_TESTES, nome),
                                             testar_escalonabilidade=testar)


def rodar():
    """Devolve uma lista de (nome, passou, detalhe), como rodar_todos.py espera."""
    r = []

    # 1) Limite de Liu-Layland (equação [2]): n = 2 -> 0,828; n = 3 -> 0,780; com 2 CPUs, o dobro (D10).
    ok = (round(limite_rm(2, 1), 3) == 0.828 and round(limite_rm(3, 1), 3) == 0.780
          and round(limite_rm(2, 2), 3) == 1.657)
    r.append(("limite de Liu-Layland", ok, "n=2: 0,828; n=3: 0,780; n=2 com 2 CPUs: 1,657"))

    # 2) Exemplo do livro (tabela 2.3, cap. 2.5): A (2, 10, D=6), B (2, 10, D=8), C (8, 20, D=16).
    #    O livro calcula R_A = 2, R_B = 4 e R_C = 16 = D_C: escalonável, no limite.
    #    Conferência: com D_C = 16 aprova; com D_C = 15 reprova mostrando R_C = 16.
    livro = [_t('A', 2, 10, 6), _t('B', 2, 10, 8), _t('C', 8, 20, 16)]
    apertado = [_t('A', 2, 10, 6), _t('B', 2, 10, 8), _t('C', 8, 20, 15)]
    ok = tempo_resposta(_itens(livro)) is None and tempo_resposta(_itens(apertado)) == ('C', 16, 15)
    r.append(("tempo de resposta (livro, R_C = 16)", ok, f"com D_C=15: {tempo_resposta(_itens(apertado))}"))

    # 3) O limite reprova mas o teste exato aprova: períodos harmônicos, U = 1,0.
    #    (2, 4), (2, 8), (2, 8) -> U = 0,5 + 0,25 + 0,25 = 1,0 > 0,78; respostas 2, 4, 8.
    motivo = verificar([_t(1, 2, 4), _t(2, 2, 8), _t(3, 2, 8)], 'RM', 1)
    r.append(("harmônico U=1 aprovado pelo tempo de resposta", motivo is None, str(motivo)))

    # 4) Mensagem no formato do professor (anotação A3): utilização, limite e algoritmo.
    c = _carregar('teste_05_deadline_miss.cfg')
    impedidas = [a for a in c.avisos if 'impedida' in a]
    ok = (impedidas == ["Tarefa 2 impedida de ser escalonada: utilização 1,04 ultrapassa o "
                        "limite 1,00 do EDF (2 tarefas, 1 CPU)."]
          and [t.id for t in c.tarefas] == [1, 3])
    r.append(("EDF recusa a tarefa que estoura (teste_05)", ok, ' | '.join(impedidas)))

    # 5) Desligado (caixa da tela desmarcada): carrega tudo, como no Projeto A.
    c = _carregar('teste_05_deadline_miss.cfg', testar=False)
    r.append(("teste desligado = Projeto A", [t.id for t in c.tarefas] == [1, 2, 3],
              f"tarefas {[t.id for t in c.tarefas]}"))

    # 6) Servidores: PS e SS contam como periódica (C/P); BS não conta; DS entra com jitter P - C.
    #    Os exemplos das figuras 2.15 e 2.17 passam no tempo de resposta.
    ok = all(not any('impedida' in a for a in _carregar(n).avisos)
             for n in ('teste_16_background.cfg', 'teste_17_polling.cfg',
                       'teste_18_deferrable.cfg', 'teste_19_sporadic.cfg',
                       'teste_20_varios_servidores.cfg'))
    r.append(("testes 16 a 20 aceitos inteiros", ok, "nenhuma tarefa impedida"))

    # 7) Figura 2.16 original (B com 8): o DS atrasaria B no pior caso -> DS01 impedido.
    #    O próprio livro diz que o DS não cabe no teste simples do RM.
    motivo = verificar([_t('A', 4, 10), _t('B', 8, 20), _t('DS01', 1, 5)], 'RM', 1)
    ok = motivo is not None and 'tarefa B terminaria em 21 com prazo 20' in motivo
    r.append(("DS da figura 2.16 original reprovado", ok, str(motivo)))

    # 8) BS fora da conta e esporádica como C/|T|: BS (10, 10) não pesa; esporádica (2, -4) pesa 0,5.
    bs = Tarefa('BS01', '#000000', 0, 10, 10, 10, [])
    esp = Tarefa(9, '#000000', 0, 2, -4, 4, [], [0, 4])
    ok = (verificar([_t(1, 2, 4), bs], 'RM', 1) is None
          and verificar([_t(1, 2, 4), esp], 'EDF', 1) is None
          and verificar([_t(1, 3, 4), esp], 'EDF', 1) is not None)
    r.append(("BS não conta; esporádica conta C/|T|", ok, "0,5 + 0,5 = 1 passa; 0,75 + 0,5 reprova"))

    return r


if __name__ == '__main__':
    for nome, passou, detalhe in rodar():
        print(f"[{'OK ' if passou else 'FALHOU'}] {nome}: {detalhe}")
