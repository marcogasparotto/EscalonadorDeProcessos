# -*- coding: utf-8 -*-
# Declara a codificação UTF-8, para aceitar acentos nos comentários.

import re
# Biblioteca padrão de expressões regulares. Usada para reconhecer IDs como "BS01" (letras + número).

# ----------------------------------------------------------------------
# IDs de tarefa (Projeto B)
# ----------------------------------------------------------------------
# No Projeto A todo ID era um número inteiro. No Projeto B os servidores usam
# ID de texto (BS01, PS02...). Para não quebrar nada que já funcionava, o ID
# numérico CONTINUA sendo int (1, 2, 3) e só o ID que não é número vira texto,
# sempre em maiúsculas ("bs01" e "BS01" são o mesmo ID, req. 3.3.2).

FORMATO_ID_TEXTO = re.compile(r'^[A-Z0-9_]+$')
# Um ID de texto só pode ter letras sem acento, dígitos e '_'. Assim ele nunca
# contém ';' ou ',' (que quebrariam o arquivo) nem espaços (que confundiriam a tela).

FORMATO_SERVIDOR = re.compile(r'^(BS|PS|DS|SS)(\d+)$')
# Reconhece os IDs de servidor do enunciado (Projeto B, req. 2): duas letras do
# tipo seguidas de um número inteiro ("xx"). Ex.: BS01, PS2, SS10.

NOMES_SERVIDORES = {
    'BS': 'Background Server',
    'PS': 'Polling Server',
    'DS': 'Deferrable Server',
    'SS': 'Sporadic Server',
}
# Nome por extenso de cada tipo de servidor, para mensagens e legenda.


def normalizar_id(texto):
    """Converte o texto do campo ID no ID usado pelo programa.

    "7" -> 7 (int)   |   " bs01 " -> "BS01" (str)
    Levanta ValueError se o texto estiver vazio ou tiver caracteres proibidos.
    """
    valor = str(texto).strip().upper()
    # str() permite receber um int já pronto (ex.: vindo de uma lista da tela). strip() tira espaços; upper() ignora maiúsculas/minúsculas.
    if not valor:
        # Campo vazio não identifica nenhuma tarefa.
        raise ValueError("o ID não pode ser vazio")
    if re.match(r'^-?\d+$', valor):
        # Só dígitos (com '-' opcional na frente): é um ID numérico, como no Projeto A.
        # O '-' é aceito porque o Projeto A já aceitava ID negativo (int("-3")) e nada pode deixar de funcionar.
        return int(valor)
        # Devolve como inteiro. Assim "01" e "1" são o mesmo ID, como já era antes.
    if not FORMATO_ID_TEXTO.match(valor):
        # Tem algo diferente de letra, dígito ou '_' (ex.: "T-1", "T 1", "-3").
        raise ValueError(f"o ID '{texto}' só pode ter letras, números e '_'")
    return valor
    # ID de texto, já em maiúsculas.


def chave_ordenacao_id(id_tarefa):
    """Chave de ordenação de IDs: define a ordem no eixo Y do Gantt (req. 2.5).

    Regra ("ordem natural, números antes de textos"):
      1. IDs numéricos vêm primeiro, do menor para o maior (1 < 2 < 10).
      2. Depois os IDs de texto, em ordem alfabética do prefixo de letras e,
         com o mesmo prefixo, pelo número do final (BS2 < BS10, não BS10 < BS2).
    Ex.: [10, 'PS01', 2, 'BS10', 'BS2', 1] ordenado -> [1, 2, 10, 'BS2', 'BS10', 'PS01'].
    No Gantt o primeiro da lista fica mais perto do eixo X.
    """
    # Por que é preciso: o Python 3 não compara int com str (sorted([1, 'BS01'])
    # dá TypeError). Esta função transforma qualquer ID numa tupla comparável.
    if isinstance(id_tarefa, int):
        # ID numérico: grupo 0 (vem antes de todo texto), ordenado pelo próprio valor.
        return (0, '', id_tarefa, '')
    partes = re.match(r'^(.*?)(\d*)$', id_tarefa)
    # Separa o ID em prefixo e número final. Ex.: "BS10" -> ("BS", "10"); "TAREFA" -> ("TAREFA", "").
    prefixo, numero = partes.group(1), partes.group(2)
    return (1, prefixo, int(numero) if numero else -1, id_tarefa)
    # Grupo 1 (depois dos números), depois prefixo, depois número final como inteiro.
    # Sem número final usa -1 (vem antes do mesmo prefixo com número). O ID inteiro
    # no fim desempata casos como "BS1" e "BS01" (mesmo número, textos diferentes).


def tipo_servidor(id_tarefa):
    """Devolve 'BS', 'PS', 'DS' ou 'SS' se o ID for de um servidor; senão None."""
    if isinstance(id_tarefa, int):
        # ID numérico nunca é servidor.
        return None
    encontrado = FORMATO_SERVIDOR.match(id_tarefa)
    # Tenta casar com BSxx, PSxx, DSxx ou SSxx.
    return encontrado.group(1) if encontrado else None
    # group(1) são as duas letras do tipo.


class Tarefa:
    """
    Definição ESTÁTICA de uma tarefa: o que veio do arquivo de configuração e
    não muda durante a simulação. O que muda (estado, tempo restante, CPU)
    fica no TCB dinâmico e nos Jobs do Simulador. Essa separação facilita
    reiniciar o sistema e guardar o histórico para voltar no tempo.

    Tipos (Projeto B, campo período):
      periodo > 0  -> 'periodica'  (ou servidor, se o ID for BSxx/PSxx/DSxx/SSxx)
      periodo == 0 -> 'aperiodica' (ativada uma única vez, no ingresso)
      periodo < 0  -> 'esporadica' (|periodo| = intervalo mínimo entre chegadas;
                      os instantes de chegada ficam em 'chegadas')
    """

    def __init__(self, id_tarefa, cor, ingresso, duracao, periodo, prazo, eventos,
                 chegadas=None):
        # 'chegadas' tem valor padrão None para que o código antigo, que cria
        # Tarefa com 7 argumentos, continue funcionando sem mudança.
        self.id = id_tarefa             # int (ex.: 3) ou texto em maiúsculas (ex.: 'BS01')
        self.cor = cor                  # string "#RRGGBB"
        self.ingresso = ingresso        # tick de chegada da PRIMEIRA ativação
        self.duracao = duracao          # tempo de CPU por ativação
        self.periodo = periodo          # valor do arquivo, guardado como veio (req. B 1.2):
                                        # > 0 periódica, 0 aperiódica, < 0 esporádica
        self.prazo = prazo              # prazo RELATIVO à liberação da ativação
        self.eventos = eventos          # lista de (deslocamento, duracao_bloqueio)
        self.chegadas = list(chegadas or [])
        # Só para esporádicas: instantes de chegada RELATIVOS ao ingresso, já
        # ordenados e verificados. Ex.: ingresso 10 e chegadas [0, 5] -> ticks 10 e 15.
        self.servidor = tipo_servidor(id_tarefa)
        # 'BS', 'PS', 'DS', 'SS' ou None. Calculado uma vez aqui para o resto do
        # programa não precisar reconhecer o ID de novo.

    @property
    # @property deixa ler t.tipo como se fosse um atributo, mas o valor é sempre
    # calculado a partir do período, então nunca fica desatualizado após uma edição.
    def tipo(self):
        """'periodica', 'aperiodica' ou 'esporadica', conforme o sinal do período."""
        if self.periodo > 0:
            return 'periodica'
        if self.periodo == 0:
            return 'aperiodica'
        return 'esporadica'

    @property
    def rotulo_legenda(self):
        """Projeto B, sessão 7: texto da legenda com o tipo (req. B 4).

        Ex.: "Tarefa 1", "Tarefa C (aperiódica)", "Servidor PS01 (Polling Server)"."""
        if self.servidor:
            return f"Servidor {self.id} ({NOMES_SERVIDORES[self.servidor]})"
        if self.tipo == 'aperiodica':
            return f"Tarefa {self.id} (aperiódica)"
        if self.tipo == 'esporadica':
            return f"Tarefa {self.id} (esporádica)"
        return f"Tarefa {self.id}"

    @property
    def intervalo_minimo(self):
        """Esporádica: intervalo mínimo entre chegadas (valor absoluto do período)."""
        return abs(self.periodo) if self.periodo < 0 else None
        # Para os outros tipos não faz sentido, então devolve None.
