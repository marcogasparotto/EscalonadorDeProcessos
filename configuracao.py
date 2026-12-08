# -*- coding: utf-8 -*-
# Declara a codificação do arquivo como UTF-8, para aceitar acentos em português nos comentários e mensagens.

"""Leitura e validação do arquivo de configuração (requisito 3.3)."""
# Docstring do módulo: resume a responsabilidade deste arquivo, que é ler o arquivo de entrada e checar se ele está correto.

import os
# Importa o módulo padrão do Python para lidar com caminhos e arquivos (abspath, expanduser, isfile).
import re
# Biblioteca padrão de expressões regulares. Projeto B: limpa o "Linha N:" das mensagens na tela.

from constantes import MAX_CPUS, PALETA_CORES_PADRAO
# Importa dois valores de constantes.py: o limite máximo de CPUs e a lista de cores sugeridas para tarefas sem cor válida.
# ATENÇÃO: veja a observação 1 no fim. Na versão de constantes.py que você me enviou antes, PALETA_CORES_PADRAO não existe.

from escalonadores import ALGORITMOS_DE_ESCALONAMENTO
# Importa o dicionário de algoritmos registrados (RM, EDF...). Usado para validar o nome do algoritmo lido no arquivo.

from escalonabilidade import filtrar as filtrar_escalonaveis
# Projeto B, sessão 5: teste de escalonabilidade (aceita as tarefas uma a uma, na ordem do arquivo).
from tarefa import NOMES_SERVIDORES, Tarefa, normalizar_id
# Importa a classe Tarefa, que guarda os dados estáticos de cada tarefa lida,
# e normalizar_id, que transforma o texto do ID em int (ex.: 3) ou texto em maiúsculas (ex.: 'BS01').
# NOMES_SERVIDORES ('BS' -> 'Background Server'...) é usado no aviso de servidores reconhecidos (sessão 2).


class Configuracao:
    # Classe "de transporte": só guarda o resultado da leitura para entregar ao resto do programa.
    """Resultado de uma leitura: parâmetros gerais, tarefas e avisos."""

    def __init__(self, algoritmo, quantum, num_cpus, tarefas, avisos, aperiodicas=None):
        # Construtor: recebe os dados já validados e os armazena no objeto.
        # 'aperiodicas' tem padrão None para não quebrar quem cria Configuracao com 5 argumentos.
        self.algoritmo = algoritmo    # nome do algoritmo, em maiúsculas (ex.: 'RM')
        self.quantum = quantum        # tamanho da fatia de CPU, inteiro maior que zero
        self.num_cpus = num_cpus      # quantidade de CPUs que a simulação vai usar
        self.tarefas = tarefas        # tarefas PERIÓDICAS (inclui servidores BSxx/PSxx/...), já com cores resolvidas
        self.avisos = avisos          # mensagens que não impedem a leitura (cores trocadas, esporádica ignorada...)
        self.aperiodicas = aperiodicas or []
        # Projeto B: tarefas aperiódicas (período 0) e esporádicas (período < 0).
        # Ficam numa lista separada porque não entram na fila das periódicas:
        # quem as executa são os servidores (req. B 1.1).


class CarregadorConfiguracao:
    # Classe responsável pela leitura. Ela não guarda estado: cada chamada de carregar() lê um arquivo do zero.
    """
    Lê o arquivo texto no formato do enunciado:
        linha 1:     algoritmo_escalonamento;quantum;qtde_cpus
        linhas 2..N: id;cor;ingresso;duracao;periodo;prazo;lista_eventos

    Tolerado (nunca é erro): maiúsculas/minúsculas, espaços, linhas em
    branco, ';' no fim da linha, BOM no início do arquivo e qualquer caminho.
    Erros estruturais levantam ValueError com o motivo. Cor repetida
    vira aviso: o arquivo segue o formato (req. 3.3.7), então troca-se a cor
    da tarefa repetida por uma livre em vez de recusar o arquivo.

    Projeto B:
      - ID pode ser número (1, 2...) ou texto (BS01, PS02...).
      - período 0 (ou vazio/'-') = aperiódica; período < 0 = esporádica,
        com os instantes de chegada em lista_eventos ("0,5,12").
      - esporádica que viola o intervalo mínimo entre chegadas é IGNORADA
        (só ela, com aviso dizendo o motivo; sugestão do professor no atendimento); o resto do arquivo carrega.
    """
    # A docstring descreve o contrato: o que é aceito, o que é erro e o que é só aviso.

    @staticmethod
    # Marca o método como estático: ele não recebe 'self', então pode ser chamado como CarregadorConfiguracao.normalizar_cor(...).
    def normalizar_cor(valor):
        """Devolve '#RRGGBB' em maiúsculas, ou None se a cor for inválida."""
        v = valor.strip()
        # Copia o texto da cor sem espaços no começo e no fim. Ex.: "  3366CC " vira "3366CC".
        if not v:
            # Se sobrou string vazia, não há cor nenhuma.
            return None
            # Sinaliza erro devolvendo None; quem chamou decide o que fazer.
        if not v.startswith('#'):
            # Aceita cor sem o '#' inicial, por tolerância ao formato.
            v = '#' + v
            # Acrescenta o '#' na frente.
        if len(v) != 7:
            # Uma cor válida tem 7 caracteres: '#' mais 6 dígitos hexadecimais.
            return None
            # Tamanho errado (ex.: '#FFF' ou '#3366CCAA'): inválido.
        try:
            int(v[1:], 16)
            # Tenta interpretar os 6 caracteres depois do '#' como número em base 16. Se algum caractere não for hexadecimal, levanta ValueError.
            # Ver observação 2: esse teste aceita um sinal '-', o que deixa passar algumas cores inválidas.
        except ValueError:
            # Entra aqui se a conversão falhou, ou seja, há caracteres que não são hexadecimais.
            return None
            # Cor inválida.
        return v.upper()
        # Padroniza em maiúsculas, para que '#3366cc' e '#3366CC' sejam tratadas como a mesma cor.

    @staticmethod
    # Método estático de novo: não depende de atributos do objeto.
    def parsear_eventos(campo, contexto="lista de eventos"):
        """
        Lê "deslocamento:duracao,..." (formato provisório; a lista de eventos
        é definida no Projeto B). Levanta ValueError dizendo o que está errado.
        """
        # 'contexto' é só um texto usado nas mensagens de erro, para o usuário saber de qual tarefa veio o problema.
        campo = campo.strip()
        # Remove espaços das pontas do campo de eventos.
        if campo in ('', '-'):
            # Campo vazio ou '-' significam "sem eventos".
            return []
            # Devolve lista vazia: a tarefa não tem eventos.
        eventos, deslocamentos = [], set()
        # 'eventos' acumula os pares (deslocamento, duração). 'deslocamentos' é um conjunto usado para detectar repetições.
        for parte in campo.split(','):
            # Divide o campo pelas vírgulas. Ex.: "2:1,5:3" vira ["2:1", "5:3"]. Cada parte é tratada uma de cada vez.
            parte = parte.strip()
            # Remove espaços em volta de cada evento.
            if not parte or ':' not in parte:
                # Parte vazia (ex.: "2:1,,5:3") ou sem ':' é formato errado.
                raise ValueError(f"{contexto}: evento inválido '{parte}'. Use deslocamento:duração.")
                # Interrompe a leitura com uma mensagem clara. O ValueError é tratado por quem chamou.
            desloc_str, dur_str = parte.split(':', 1)
            # Separa no primeiro ':'. Ex.: "2:1" vira "2" e "1". O limite 1 evita quebrar em mais de um ':'.
            try:
                desloc, dur = int(desloc_str.strip()), int(dur_str.strip())
                # Converte os dois lados para inteiro. Se algum não for número, cai no except.
            except ValueError as erro:
                # Trata o erro de conversão e relança com mensagem amigável.
                raise ValueError(f"{contexto}: evento inválido '{parte}'; use inteiros.") from erro
                # 'from erro' preserva a causa original, útil para depuração.
            if desloc < 0 or dur <= 0:
                # Deslocamento negativo não faz sentido, e duração precisa ser positiva.
                raise ValueError(f"{contexto}: deslocamento >= 0 e duração > 0 são obrigatórios.")
            if desloc in deslocamentos:
                # Dois eventos no mesmo deslocamento seriam ambíguos: o simulador só trata um por vez.
                raise ValueError(f"{contexto}: dois eventos no deslocamento {desloc} não são permitidos.")
            deslocamentos.add(desloc)
            # Registra o deslocamento como usado, para o próximo teste de repetição.
            eventos.append((desloc, dur))
            # Guarda o evento como tupla (deslocamento, duração).
        return sorted(eventos, key=lambda par: par[0])
        # Ordena pelos deslocamentos, para que os eventos sejam processados em ordem cronológica, independentemente da ordem escrita no arquivo.

    @staticmethod
    # Estático: a tela de nova tarefa (sessão 7) também vai poder usar esta função.
    def parsear_chegadas(campo, intervalo_minimo, contexto="esporádica"):
        """
        Projeto B, req. 1.3: lê os instantes de chegada de uma esporádica,
        "instante01,instante02,...", relativos ao ingresso. Devolve a lista
        ordenada. Levanta ValueError se algum valor for inválido ou se duas
        chegadas seguidas estiverem mais perto que o intervalo mínimo.
        """
        campo = campo.strip()
        # Remove espaços das pontas.
        if campo in ('', '-'):
            # Sem nenhum instante: a esporádica nunca chegaria.
            raise ValueError(f"{contexto}: nenhum instante de chegada em lista_eventos (use 0,5,12...).")
        instantes = []
        # Acumula os instantes já convertidos para inteiro.
        for parte in campo.split(','):
            # Ex.: "0, 5,12" vira ["0", " 5", "12"].
            parte = parte.strip()
            try:
                instante = int(parte)
                # Converte para inteiro; texto como "abc" ou "2:1" cai no except.
                if instante < 0:
                    # Instante relativo negativo seria antes do ingresso da tarefa.
                    raise ValueError
            except ValueError:
                raise ValueError(f"{contexto}: instante de chegada inválido '{parte}'; use inteiros >= 0.")
            instantes.append(instante)
        instantes.sort()
        # Ordena: o arquivo pode trazer "12,0,5" e a verificação abaixo precisa da ordem cronológica.
        for anterior, seguinte in zip(instantes, instantes[1:]):
            # zip com a lista deslocada de 1 forma os pares de chegadas consecutivas:
            # [0, 5, 12] -> (0, 5) e (5, 12).
            if seguinte - anterior < intervalo_minimo:
                # Distância menor que |período|: viola a definição de esporádica.
                raise ValueError(
                    f"{contexto}: as chegadas {anterior} e {seguinte} estão a "
                    f"{seguinte - anterior} tick(s) uma da outra, mas o intervalo "
                    f"mínimo (|período|) é {intervalo_minimo}.")
        return instantes
        # Lista ordenada e verificada.

    def carregar(self, caminho, testar_escalonabilidade=True):
        """Lê o arquivo e devolve uma Configuracao (ou levanta ValueError).

        Projeto B (req. B 3): com testar_escalonabilidade=True, cada tarefa só é aceita se
        o conjunto continua escalonável. Com False, carrega como no Projeto A (sem teste);
        a interface tem uma caixa para desligar o teste e mostrar estouros de prazo."""
        caminho = os.path.abspath(os.path.expanduser(caminho.strip()))
        # Remove espaços, expande '~' para a pasta do usuário e converte em caminho absoluto. Assim funciona com caminhos relativos e com '~/...'.
        if not os.path.isfile(caminho):
            # Confere se existe um arquivo (e não uma pasta) nesse caminho.
            raise ValueError(f"Arquivo não encontrado: {caminho}")
            # Erro claro para a interface mostrar.

        # utf-8-sig descarta um BOM, comum em arquivos salvos no Windows
        with open(caminho, 'r', encoding='utf-8-sig') as arquivo:
            # Abre o arquivo para leitura. O 'with' garante que ele será fechado mesmo se houver erro.
            linhas_brutas = arquivo.readlines()
            # Lê todas as linhas, mantendo os '\n' do fim de cada uma.

        linhas = [linha.strip() for linha in linhas_brutas]
        # Remove espaços e quebras de linha de cada linha. Esta é uma lista por compreensão.
        linhas = [linha for linha in linhas if linha != '']
        # Descarta linhas vazias. Por isso a numeração de erros depois conta só linhas não vazias (observação 4).
        if not linhas:
            # Se não sobrou nenhuma linha, o arquivo está vazio ou só tem espaços.
            raise ValueError("O arquivo de configuração está vazio.")

        avisos = []
        # Lista onde serão acumuladas as mensagens não fatais.
        algoritmo, quantum, num_cpus = self._ler_cabecalho(linhas[0])
        # A primeira linha do arquivo é o cabeçalho. A função devolve os três valores já validados.
        tarefas, aperiodicas = self._ler_tarefas(linhas[1:], avisos)
        # Todas as demais linhas são tarefas. Voltam separadas: periódicas (e servidores) de um lado,
        # aperiódicas e esporádicas do outro. Os avisos são preenchidos dentro da própria lista 'avisos'.
        if testar_escalonabilidade:
            # Projeto B, sessão 5: teste de escalonabilidade antes de aceitar cada tarefa.
            esporadicas = [t for t in aperiodicas if t.tipo == 'esporadica']
            # A esporádica conta (pior caso: uma chegada a cada intervalo mínimo); a aperiódica não.
            aceitas, avisos_teste = filtrar_escalonaveis(tarefas + esporadicas, algoritmo, num_cpus)
            # Testa na ordem do arquivo (periódicas e servidores, depois esporádicas).
            avisos.extend(avisos_teste)
            # "Tarefa X impedida de ser escalonada: ..." (formato do professor, anotação A3).
            tarefas = [t for t in tarefas if t in aceitas]
            aperiodicas = [t for t in aperiodicas if t.tipo == 'aperiodica' or t in aceitas]
            # Tira das listas as tarefas impedidas.
        if not tarefas:
            # Sem nenhuma periódica não há o que simular: aperiódicas sozinhas
            # precisam de um servidor, e servidor é declarado como tarefa periódica.
            raise ValueError("Nenhuma tarefa periódica (ou servidor) válida foi encontrada no arquivo.")
        self._avisos_de_servidores(tarefas, aperiodicas, avisos)
        # Projeto B: sinaliza os servidores encontrados e o que acontece com as aperiódicas (D1, D5, D6).
        return Configuracao(algoritmo, quantum, num_cpus, tarefas, avisos, aperiodicas)
        # Empacota tudo em um objeto Configuracao e devolve.

    @staticmethod
    def _avisos_de_servidores(tarefas, aperiodicas, avisos):
        """Projeto B: avisos sobre servidores, mostrados ao carregar o arquivo.

        - D1 (anotação A5 do professor): "sinalização na entrada de um servidor".
        - D6: o Background Server não tem capacidade; duração e período da linha não valem.
        - D5: aperiódicas sem servidor que as execute carregam, mas o usuário é avisado."""
        servidores = [t for t in tarefas if t.servidor]
        # Tarefas cujo ID é BSxx, PSxx, DSxx ou SSxx.
        if servidores:
            lista = ', '.join(f"{t.id} = {NOMES_SERVIDORES[t.servidor]}" for t in servidores)
            # Ex.: "BS01 = Background Server, PS02 = Polling Server".
            avisos.append(f"Servidores reconhecidos: {lista}.")
        for t in servidores:
            if t.servidor == 'BS':
                avisos.append(f"{t.id}: o Background Server não tem capacidade; a duração ({t.duracao}) "
                              f"e o período ({t.periodo}) da linha são ignorados. Ele executa as aperiódicas "
                              "só nas CPUs que nenhuma tarefa periódica está usando.")
        if aperiodicas and not servidores:
            ids = ', '.join(str(t.id) for t in aperiodicas)
            # Ex.: "3, 4".
            avisos.append(f"Nenhum servidor declarado: as aperiódicas/esporádicas {ids} não serão executadas.")

    @staticmethod
    def montar_linha(tipo, valores):
        """Projeto B, sessão 7 (anotação A4): monta o texto de uma linha do .txt a partir
        do formulário "Nova tarefa".

        tipo: 'Periódica', 'Aperiódica', 'Esporádica' ou 'Servidor'.
        valores: dicionário com id, cor, ingresso, duracao, periodo, prazo, eventos (textos).
        Ex.: Esporádica com intervalo 5 e chegadas "0,5,12" -> "7;FF9900;0;1;-5;5;0,5,12"."""
        v = {k: str(valores.get(k, '')).strip() for k in
             ('id', 'cor', 'ingresso', 'duracao', 'periodo', 'prazo', 'eventos')}
        cor = v['cor'].lstrip('#')
        # No arquivo a cor vem sem '#', como nos exemplos do enunciado.
        if tipo == 'Aperiódica':
            periodo = '0'
            # Período 0 = aperiódica (req. B 1.2).
        elif tipo == 'Esporádica':
            periodo = '-' + v['periodo'].lstrip('-')
            # A tela pede o intervalo mínimo positivo; no arquivo ele vai negativo (req. B 1.3).
        else:
            periodo = v['periodo']
        prazo = v['periodo'] if tipo == 'Servidor' else v['prazo']
        # Servidor não tem prazo próprio: usa o período, que é o fim do período dele (D8).
        eventos = '' if tipo == 'Servidor' else v['eventos']
        # Na esporádica o último campo são as chegadas; no servidor fica vazio.
        return ';'.join([v['id'], cor, v['ingresso'], v['duracao'], periodo, prazo, eventos])

    def ler_linha_de_tarefa(self, linha):
        """Projeto B, sessão 7 (anotação A4): lê UMA linha no formato do arquivo.

        A tela "Nova tarefa" monta o texto da linha (ex.: "7;FF9900;0;1;-5;5;0,5,12") e
        chama esta função. Assim valem exatamente as mesmas validações e mensagens do
        carregamento do arquivo. Devolve (tarefa, avisos) ou levanta ValueError."""
        avisos = []
        try:
            tarefas, aperiodicas = self._ler_tarefas([linha], avisos)
        except ValueError as erro:
            raise ValueError(re.sub(r'^Linha \d+(, tarefa [^:]*)?: ', '', str(erro)))
            # Tira o "Linha 2:" do começo: na tela não existe número de linha.
        lidas = tarefas + aperiodicas
        if not lidas:
            # Esporádica com chegadas inválidas: no arquivo vira aviso ("ignorada"); aqui é erro.
            raise ValueError(' '.join(re.sub(r'^Linha \d+(, tarefa [^:]*)?: ', '', a) for a in avisos)
                             .replace(' A tarefa foi ignorada.', ''))
        return lidas[0], avisos

    # ------------------------------------------------------------------
    def _ler_cabecalho(self, linha):
        # O underline no início indica método "privado": uso interno da classe.
        if linha.endswith(';'):
            # Aceita um ';' sobrando no fim da linha.
            linha = linha[:-1]
            # Remove o último caractere, que é o ';'.
        campos = [c.strip() for c in linha.split(';')]
        # Divide a linha em campos pelo ';' e limpa espaços de cada um.
        if len(campos) != 3:
            # O cabeçalho exige exatamente três campos.
            raise ValueError(
                "Primeira linha inválida. O formato esperado é: "
                "algoritmo_escalonamento;quantum;qtde_cpus"
            )
            # Mensagem que mostra o formato correto.
        algoritmo_bruto, quantum_bruto, cpus_bruto = campos
        # Desempacota os três campos, mantendo os valores originais para usar nas mensagens de erro.

        algoritmo = algoritmo_bruto.upper()
        # Converte o nome do algoritmo para maiúsculas. Assim 'rm' e 'RM' são aceitos.
        if algoritmo not in ALGORITMOS_DE_ESCALONAMENTO:
            # Verifica se o algoritmo está no registro (RM, EDF e qualquer outro registrado depois).
            disponiveis = ', '.join(sorted(ALGORITMOS_DE_ESCALONAMENTO))
            # Monta a lista de algoritmos válidos para exibir na mensagem de erro.
            raise ValueError(
                f"Algoritmo de escalonamento desconhecido: '{algoritmo_bruto}'. "
                f"Algoritmos disponíveis: {disponiveis}."
            )
            # Erro informando o nome digitado e as opções válidas.
        try:
            quantum = int(quantum_bruto)
            # Converte o quantum para inteiro.
            if quantum <= 0:
                # Quantum zero ou negativo não faz sentido.
                raise ValueError
                # Força o salto para o except logo abaixo, reaproveitando a mesma mensagem de erro.
        except ValueError:
            # Entra aqui se não for número ou se for menor ou igual a zero.
            raise ValueError(f"Quantum inválido na primeira linha: '{quantum_bruto}'.")
            # Mensagem com o valor original digitado.
        try:
            num_cpus = int(cpus_bruto)
            # Converte a quantidade de CPUs para inteiro.
            if num_cpus <= 0 or num_cpus > MAX_CPUS:
                # Precisa estar entre 1 e MAX_CPUS (limite defensivo definido em constantes.py).
                raise ValueError
                # Reaproveita o except abaixo.
        except ValueError:
            raise ValueError(f"Quantidade de CPUs inválida: '{cpus_bruto}'. Use 1 a {MAX_CPUS}.")
            # Mensagem com o intervalo permitido.
        return algoritmo, quantum, num_cpus
        # Devolve os três valores validados como uma tupla.

    def _ler_tarefas(self, linhas, avisos):
        tarefas = []
        # Lista que vai receber as tarefas periódicas aceitas (servidores incluídos).
        aperiodicas = []
        # Projeto B: lista das aperiódicas e esporádicas aceitas.
        ids_vistos = set()
        # Conjunto com os IDs já lidos, para detectar IDs repetidos em tempo constante.

        for numero_linha, linha in enumerate(linhas, start=2):
            # Percorre as linhas de tarefas. 'start=2' faz a contagem começar em 2, porque a linha 1 é o cabeçalho. Assim as mensagens batem com o arquivo (quando não há linhas vazias).
            if linha.endswith(';'):
                # Tolera o ';' sobrando no fim da linha, igual ao cabeçalho.
                linha = linha[:-1]
                # Remove esse ';'.
            campos = [c.strip() for c in linha.split(';')]
            # Divide a linha nos campos e remove espaços de cada um.

            # Os seis primeiros campos são obrigatórios; lista_eventos pode faltar.
            if len(campos) == 6:
                # Seis campos significam que a coluna de eventos foi omitida. Ela é opcional.
                campos.append('')
                # Acrescenta um campo vazio, que depois será lido como "sem eventos".
            elif len(campos) != 7:
                # Nem 6 nem 7: formato errado.
                raise ValueError(f"Linha {numero_linha}: esperados 7 campos; recebidos {len(campos)}.")

            (id_str, cor_str, ingresso_str, duracao_str,
             periodo_str, prazo_str, eventos_str) = campos
            # Desempacota os sete campos em variáveis com nomes descritivos. Os valores ainda são texto.

            try:
                id_tarefa = normalizar_id(id_str)
                # Projeto B: número vira int ("3" -> 3); texto vira maiúsculas ("bs01" -> "BS01").
            except ValueError as erro_id:
                # Vazio ou com caracteres proibidos (ex.: "T-1"): o ID é inválido.
                raise ValueError(f"Linha {numero_linha}: ID inválido ('{id_str}'): {erro_id}.")
            if id_tarefa in ids_vistos:
                # Se o ID já apareceu em uma tarefa anterior (de qualquer tipo), é duplicado.
                raise ValueError(f"Linha {numero_linha}: ID {id_tarefa} duplicado.")

            cor = self.normalizar_cor(cor_str)
            # Converte o texto da cor para o formato '#RRGGBB'. Devolve None se for inválida.
            if cor is None:
                raise ValueError(f"Linha {numero_linha}: cor inválida ('{cor_str}').")
                # Cor inválida é erro fatal.

            try:
                ingresso = int(ingresso_str)
                # Instante em que a tarefa chega pela primeira vez.
                if ingresso < 0:
                    # Não existe tempo negativo.
                    raise ValueError
                    # Reaproveita o except.
            except ValueError:
                raise ValueError(f"Linha {numero_linha}: ingresso inválido ('{ingresso_str}').")

            try:
                duracao = int(duracao_str)
                # Tempo de CPU que cada ativação precisa.
                if duracao <= 0:
                    # Uma tarefa precisa de pelo menos 1 tick de CPU.
                    raise ValueError
            except ValueError:
                raise ValueError(f"Linha {numero_linha}: duração inválida ('{duracao_str}').")

            periodo_limpo = periodo_str.strip()
            # Remove espaços do campo período (já sem espaços por causa do strip anterior, mas deixa explícito).
            if periodo_limpo in ('', '-'):
                # Campo vazio ou '-' continuam valendo como "sem período" (aperiódica), como no Projeto A.
                periodo_limpo = '0'
            try:
                periodo = int(periodo_limpo)
                # Projeto B: o sinal decide o tipo. > 0 periódica, 0 aperiódica, < 0 esporádica.
                # Por isso aqui não há mais teste de "periodo <= 0": todo inteiro é válido.
            except ValueError:
                # Só falha se não for número (ex.: "abc").
                raise ValueError(f"Linha {numero_linha}: período inválido ('{periodo_str}').")

            try:
                prazo = int(prazo_str)
                # Prazo relativo: quantos ticks após a liberação a ativação precisa estar pronta.
                if prazo <= 0:
                    raise ValueError
            except ValueError:
                raise ValueError(f"Linha {numero_linha}: prazo inválido ('{prazo_str}').")

            if periodo < 0:
                # ---- Projeto B: tarefa esporádica ----
                # Aqui lista_eventos NÃO é bloqueio: são os instantes de chegada (req. B 1.3).
                try:
                    chegadas = self.parsear_chegadas(
                        eventos_str, abs(periodo),
                        f"Linha {numero_linha}, tarefa {id_tarefa} (esporádica)")
                    # abs(periodo) é o intervalo mínimo entre duas chegadas seguidas.
                except ValueError as erro_chegadas:
                    # Intervalo mínimo violado ou instante inválido: ignora SÓ esta tarefa (sugestão do professor),
                    # com o motivo. As outras linhas do arquivo continuam valendo.
                    avisos.append(f"{erro_chegadas} A tarefa foi ignorada.")
                    continue
                    # Pula para a próxima linha sem registrar o ID.
                aperiodicas.append(Tarefa(id_tarefa, cor, ingresso, duracao, periodo, prazo, [], chegadas))
                # Esporádica aceita: período negativo guardado como veio, chegadas já verificadas.
                ids_vistos.add(id_tarefa)
                # Marca o ID como usado.
                continue
                # A esporádica não passa pela leitura de eventos de bloqueio abaixo.

            try:
                eventos = self.parsear_eventos(eventos_str, f"Linha {numero_linha}, tarefa {id_tarefa}")
                # Tenta ler a lista de eventos. Se o campo estiver vazio, devolve [].
            except ValueError as erro_eventos:
                # Caso o formato dos eventos esteja errado, a tarefa não é descartada.
                # Projeto A: lista_eventos só é tratada no Projeto B (req. 3.3.5).
                # Conteúdo fora do formato provisório é ignorado com aviso, para
                # nunca recusar um arquivo que respeita o formato do enunciado.
                avisos.append(f"{erro_eventos} Eventos desta tarefa foram ignorados no Projeto A.")
                # Registra o motivo como aviso.
                eventos = []
                # Zera os eventos e segue com a tarefa.

            tarefa = Tarefa(id_tarefa, cor, ingresso, duracao, periodo, prazo, eventos)
            # Cria o objeto Tarefa com os valores validados.
            if periodo == 0:
                # Projeto B: aperiódica (ativada uma vez, no ingresso). Vai para a lista própria.
                aperiodicas.append(tarefa)
            else:
                # Periódica comum ou servidor (BSxx, PSxx, DSxx, SSxx): segue para o simulador como antes.
                tarefas.append(tarefa)
            ids_vistos.add(id_tarefa)
            # Marca o ID como usado, para detectar duplicatas nas próximas linhas.

        self._resolver_cores_repetidas(tarefas + aperiodicas, avisos)
        # Depois de ler todas as tarefas, verifica cores repetidas e troca as que colidem. Precisa ser feito no fim,
        # porque só então se conhece todas as cores. Aperiódicas entram juntas: cada tarefa precisa de cor própria no Gantt.
        return tarefas, aperiodicas
        # Devolve as duas listas: periódicas (e servidores) e aperiódicas/esporádicas.

    @staticmethod
    # Método estático: não usa 'self'.
    def _cor_livre(usadas):
        """Primeira cor da paleta padrão fora de `usadas`; esgotada a paleta,
        gera cores determinísticas (sempre as mesmas para o mesmo arquivo)."""
        # 'usadas' é um conjunto com as cores que não podem ser repetidas.
        for cor in PALETA_CORES_PADRAO:
            # Percorre a paleta na ordem.
            if cor not in usadas:
                # A primeira cor livre serve.
                return cor
                # Devolve e encerra a função.
        passo = 0
        # Contador usado para gerar cores extras quando a paleta acabar.
        while True:
            # Laço infinito, interrompido só pelo 'return' de dentro. Como 'usadas' é finito, ele sempre encontra uma cor livre.
            passo += 1
            # Avança o contador a cada tentativa.
            cor = f"#{(passo * 0x9E3779) & 0xFFFFFF:06X}"
            # Gera uma cor de forma determinística: multiplica pelo número 0x9E3779 (escolhido para espalhar os valores) e mantém só os 24 bits de cor (& 0xFFFFFF). Formata em hexadecimal com 6 dígitos maiúsculos. Mesmo arquivo, mesmas cores.
            if cor not in usadas:
                # Só usa se ainda não estiver em uso.
                return cor
                # Devolve a cor encontrada.

    def _resolver_cores_repetidas(self, tarefas, avisos):
        """Cada tarefa precisa de uma cor diferente no Gantt (req. 2.1). A
        primeira tarefa com a cor fica com ela; as seguintes recebem uma cor
        livre, que também não colide com nenhuma cor escrita no arquivo."""
        usadas = {t.cor for t in tarefas}
        # Conjunto com TODAS as cores do arquivo. Assim a cor nova não colide nem com cores de tarefas que ainda vão aparecer depois.
        vistas = set()
        # Cores já percorridas na ordem do arquivo. Quando uma cor aparece pela segunda vez, é repetida.
        for t in tarefas:
            # Percorre as tarefas na ordem em que foram lidas.
            if t.cor in vistas:
                # Esta cor já foi usada por uma tarefa anterior, então esta tarefa é a repetida.
                nova = self._cor_livre(usadas)
                # Pede uma cor livre.
                avisos.append(
                    f"Tarefa {t.id}: a cor {t.cor} já pertence a outra tarefa. "
                    f"Para o Gantt ficar legível ela recebeu a cor {nova}.")
                # Registra o aviso informando a troca.
                t.cor = nova
                # Troca a cor da tarefa no próprio objeto.
                usadas.add(nova)
                # Marca a nova cor como usada, para que não seja escolhida de novo.
            vistas.add(t.cor)
            # Registra a cor (original ou nova) como vista.