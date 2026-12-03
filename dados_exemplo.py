"""Preenche o sistema com dados de exemplo para testes manuais e para a apresentação.

Uso: py main.py --exemplo

ATENÇÃO: apaga os dados já salvos (pasta dados/) antes de carregar os exemplos.

Os dados são "preenchidos" nas janelas do próprio sistema por um usuário
simulado, então passam pelas mesmas validações e são gravados pelos DAOs como
se uma pessoa tivesse digitado. Quando acabam, aparece um resumo e as janelas
voltam a ser controladas por quem está usando o programa.
"""
import os
import shutil

import FreeSimpleGUI as sg

from persistencia.dao import DAO
from usuario_simulado import UsuarioSimulado

PACIENTES = [
    # nome, celular, CPF, nascimento
    ("João Silva", "48991110001", "11111111111", "15/03/1985"),
    ("Maria Souza", "48991110002", "22222222222", "08/07/1992"),
    ("Pedro Santos", "48991110003", "33333333333", "30/11/1978"),
    ("Bia Lima", "48991110004", "44444444444", "21/10/2012"),       # menor de idade
    ("Lucas Costa", "48991110005", "55555555555", "05/05/2015"),    # menor de idade
]

PROFISSIONAIS = [
    # nome, celular, CPF, nascimento, especialidade, registro
    ("Ana Ribeiro", "48992220001", "66666666666", "12/04/1980", "Cardiologia", "CRM-SC 1001"),
    ("Carlos Mendes", "48992220002", "77777777777", "23/09/1975", "Ortopedia", "CRM-SC 1002"),
    ("Fernanda Alves", "48992220003", "88888888888", "02/02/1988", "Pediatria", "CRM-SC 1003"),
]

CLINICAS = [
    # nome, cidade, descrição, abertura, fechamento
    ("Vida", "Florianópolis", "Clínica geral", "08:00", "18:00"),
    ("Saúde Total", "São José", "Exames e ortopedia", "07:00", "19:00"),
    ("Plantão 24h", "Palhoça", "Pronto atendimento", "00:00", "00:00"),
]

VINCULOS = [
    # clínica, CPF do profissional
    ("Vida", "66666666666"), ("Vida", "88888888888"),
    ("Saúde Total", "77777777777"), ("Saúde Total", "66666666666"),
    ("Plantão 24h", "77777777777"), ("Plantão 24h", "88888888888"),
]

TIPOS_EXTRAS = ["Teleconsulta"]

ATENDIMENTOS = [
    # clínica, CPF paciente, CPF profissional, data, início, fim, tipo, valor, CPF responsável
    ("Vida", "11111111111", "66666666666", "10/11/2026", "09:00", "10:00", "Consulta", "250", None),
    ("Vida", "44444444444", "88888888888", "10/11/2026", "10:00", "10:30", "Consulta", "180",
     "22222222222"),
    ("Saúde Total", "33333333333", "77777777777", "11/11/2026", "14:00", "15:00", "Exame", "400",
     None),
    ("Saúde Total", "22222222222", "66666666666", "12/11/2026", "08:00", "09:00", "Retorno",
     "120", None),
    ("Plantão 24h", "55555555555", "88888888888", "12/11/2026", "23:30", "00:30", "Consulta",
     "300", "33333333333"),
    ("Plantão 24h", "11111111111", "77777777777", "13/11/2026", "02:00", "03:00", "Exame", "350",
     None),
    ("Vida", "22222222222", "66666666666", "14/11/2026", "15:00", "16:00", "Teleconsulta", "150",
     None),
]

PROCEDIMENTOS = [
    # ID do atendimento, descrição, custo, CPF do profissional
    (1, "Eletrocardiograma", "120", "66666666666"),
    (2, "Vacina", "80", "88888888888"),
    (3, "Raio-X", "180", "77777777777"),
    (3, "Imobilização", "90", "77777777777"),
    (4, "Eletrocardiograma", "120", "66666666666"),
    (5, "Nebulização", "60", "88888888888"),
    (6, "Raio-X", "180", "77777777777"),
]

PAGAMENTOS = [
    # forma (1 dinheiro, 2 PIX, 3 cartão), ID do atendimento, data, valor, dados da forma
    ("2", 1, "05/11/2026", "200", ["11111111111"]),
    ("1", 1, "10/11/2026", "170", []),
    ("1", 2, "10/11/2026", "260", []),
    ("3", 3, "11/11/2026", "300", ["4111111111111111", "Visa"]),
    ("2", 6, "01/11/2026", "100", ["11111111111"]),
]


FORMAS = {"1": 1, "2": 2, "3": 3}


def montar_respostas() -> list:
    """Sequência de cliques e formulários que cadastra todos os dados acima,
    navegando pelo menu principal como uma pessoa faria."""
    respostas = [1]
    for nome, celular, cpf, nascimento in PACIENTES:
        respostas += [1, {"nome": nome, "celular": celular, "cpf": cpf,
                          "data_nascimento": nascimento}]
    respostas += [0, 2]
    for nome, celular, cpf, nascimento, especialidade, registro in PROFISSIONAIS:
        respostas += [1, {"nome": nome, "celular": celular, "cpf": cpf,
                          "data_nascimento": nascimento, "especialidade": especialidade,
                          "registro_profissional": registro}]
    respostas += [0, 3]
    for nome, cidade, descricao, abertura, fechamento in CLINICAS:
        respostas += [1, {"nome": nome, "cidade": cidade, "descricao": descricao,
                          "horario_abertura": abertura, "horario_fechamento": fechamento}]
    for clinica, cpf in VINCULOS:
        respostas += [5, clinica, cpf]
    respostas += [0, 4]
    for tipo in TIPOS_EXTRAS:
        respostas += [1, {"descricao": tipo}]
    respostas += [0, 5]
    for clinica, paciente, profissional, data, inicio, fim, tipo, valor, responsavel in ATENDIMENTOS:
        respostas += [1, {"clinica": clinica, "cpf_paciente": paciente,
                          "cpf_profissional": profissional, "data": data,
                          "horario_inicio": inicio, "horario_fim": fim, "tipo": tipo,
                          "valor": valor}]
        if responsavel:
            respostas.append(responsavel)
    respostas += [0, 6]
    for id_atendimento, descricao, custo, profissional in PROCEDIMENTOS:
        respostas += [1, str(id_atendimento), {"descricao": descricao, "custo": custo,
                                                "cpf_profissional": profissional}]
    respostas += [0, 7]
    for forma, id_atendimento, data, valor, extras in PAGAMENTOS:
        respostas += [1, FORMAS[forma], {"id_atendimento": id_atendimento, "data": data,
                                          "valor_pago": valor}]
        if forma == "2":
            respostas.append({"cpf_pagador": extras[0]})
        elif forma == "3":
            respostas.append({"numero_cartao": extras[0], "bandeira": extras[1]})
    respostas += [0]
    return respostas


def apagar_dados_salvos():
    if os.path.isdir(DAO.PASTA):
        shutil.rmtree(DAO.PASTA)


def mostrar_resumo(usuario: UsuarioSimulado):
    erros = [m for m in usuario.mensagens if m.startswith("Erro")]
    resumo = (f"Dados de exemplo carregados: {len(PACIENTES)} pacientes, "
              f"{len(PROFISSIONAIS)} profissionais, {len(CLINICAS)} clínicas, "
              f"{len(ATENDIMENTOS)} atendimentos, {len(PROCEDIMENTOS)} procedimentos e "
              f"{len(PAGAMENTOS)} pagamentos.")
    if erros:
        resumo += "\n\nProblemas ao carregar:\n" + "\n".join(erros)
    sg.popup(resumo, title="Atendimento em Clínicas", modal=True)


def ativar(mostrar_resumo_ao_terminar=True) -> UsuarioSimulado:
    """Apaga os dados salvos e faz as próximas janelas serem preenchidas com os
    dados de exemplo. Deve ser chamado antes de criar o ControladorPrincipal."""
    apagar_dados_salvos()
    usuario = UsuarioSimulado(montar_respostas(), continuar_de_verdade=True,
                              ao_terminar=mostrar_resumo if mostrar_resumo_ao_terminar else None)
    return usuario.__enter__()
