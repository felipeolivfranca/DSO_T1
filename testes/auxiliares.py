"""Apoio aos testes: pasta de dados temporária e um "usuário" que preenche as janelas."""
import shutil
import tempfile
import unittest
from unittest.mock import patch

from controle.controlador_atendimento import ControladorAtendimento
from controle.controlador_clinica import ControladorClinica
from controle.controlador_paciente import ControladorPaciente
from controle.controlador_pagamento import ControladorPagamento
from controle.controlador_procedimento import ControladorProcedimento
from controle.controlador_profissional import ControladorProfissional
from controle.controlador_relatorio import ControladorRelatorio
from controle.controlador_tipo_atendimento import ControladorTipoAtendimento
from persistencia.dao import DAO
from usuario_simulado import UsuarioSimulado

CPF_JOAO = "11111111111"     # paciente adulto
CPF_BIA = "22222222222"      # paciente menor de idade
CPF_CAIO = "44444444444"     # paciente menor de idade
CPF_ANA = "33333333333"      # profissional
CPF_BETO = "55555555555"     # profissional
DATA_ATENDIMENTO = "20/10/2026"


def executar(funcao, respostas: list = ()) -> UsuarioSimulado:
    """Executa a função com um usuário simulado respondendo às janelas e confere
    que todas as respostas foram usadas. Devolve o usuário (mensagens, tabelas)."""
    with UsuarioSimulado(respostas) as usuario:
        funcao()
    if usuario.respostas_restantes:
        raise AssertionError(f"Sobraram {usuario.respostas_restantes} respostas sem janela")
    return usuario


def executar_ate_sair(funcao, respostas: list) -> tuple[int, UsuarioSimulado]:
    """Como executar(), para funções que encerram o programa; devolve (código, usuário)."""
    with UsuarioSimulado(respostas) as usuario:
        try:
            funcao()
        except SystemExit as e:
            return e.code, usuario
    raise AssertionError("O sistema deveria ter sido encerrado")


class TesteComArquivos(unittest.TestCase):
    """Os DAOs de cada teste gravam numa pasta temporária, apagada no final."""

    def setUp(self):
        pasta = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, pasta, True)
        pasta_patch = patch.object(DAO, "PASTA", pasta)
        pasta_patch.start()
        self.addCleanup(pasta_patch.stop)


class Sistema:
    """Monta os controladores do mesmo jeito que o ControladorPrincipal."""

    def __init__(self):
        self.pacientes = ControladorPaciente()
        self.profissionais = ControladorProfissional()
        self.clinicas = ControladorClinica(self.profissionais)
        self.tipos = ControladorTipoAtendimento()
        self.atendimentos = ControladorAtendimento(self.pacientes, self.profissionais,
                                                   self.tipos, self.clinicas)
        self.procedimentos = ControladorProcedimento(self.atendimentos, self.profissionais)
        self.pagamentos = ControladorPagamento(self.atendimentos)
        self.relatorios = ControladorRelatorio(self.clinicas, self.atendimentos)

    def cadastrar_paciente(self, nome, cpf, nascimento):
        executar(self.pacientes.incluir_paciente, [
            {"nome": nome, "celular": "48999990000", "cpf": cpf, "data_nascimento": nascimento}])

    def cadastrar_profissional(self, nome, cpf, registro):
        executar(self.profissionais.incluir_profissional, [
            {"nome": nome, "celular": "48988880000", "cpf": cpf, "data_nascimento": "01/01/1980",
             "especialidade": "Cardiologia", "registro_profissional": registro}])

    def cadastrar_clinica(self, nome, abertura="08:00", fechamento="18:00"):
        executar(self.clinicas.incluir_clinica, [clinica(nome, abertura, fechamento)])

    def vincular(self, clinica, cpf_profissional):
        executar(self.clinicas.vincular_profissional, [clinica, cpf_profissional])

    def cadastrar_atendimento(self, clinica, cpf_paciente, responsavel=None, **campos):
        respostas = [atendimento(clinica, cpf_paciente, **campos)]
        if responsavel:
            respostas.append(responsavel)
        executar(self.atendimentos.incluir_atendimento, respostas)

    def cadastrar_procedimento(self, id_atendimento, descricao, custo,
                               cpf_profissional=CPF_ANA):
        executar(self.procedimentos.incluir_procedimento, [
            str(id_atendimento),
            {"descricao": descricao, "custo": custo, "cpf_profissional": cpf_profissional}])

    def pagar_dinheiro(self, id_atendimento, data, valor):
        executar(self.pagamentos.incluir_pagamento, [
            1, {"id_atendimento": id_atendimento, "data": data, "valor_pago": valor}])

    def com_dados_basicos(self):
        """Pacientes João, Bia e Caio; profissional Ana vinculada à clínica Vida (08h às 18h)."""
        self.cadastrar_paciente("João", CPF_JOAO, "01/01/1990")
        self.cadastrar_paciente("Bia", CPF_BIA, "21/10/2010")
        self.cadastrar_paciente("Caio", CPF_CAIO, "01/01/2012")
        self.cadastrar_profissional("Ana", CPF_ANA, "CRM1")
        self.cadastrar_clinica("Vida")
        self.vincular("Vida", CPF_ANA)
        return self


def clinica(nome, abertura="08:00", fechamento="18:00", cidade="Florianópolis") -> dict:
    return {"nome": nome, "cidade": cidade, "descricao": "Clínica geral",
            "horario_abertura": abertura, "horario_fechamento": fechamento}


def atendimento(clinica, cpf_paciente, cpf_profissional=CPF_ANA, inicio="09:00", fim="10:00",
                tipo="Consulta", valor="100", data=DATA_ATENDIMENTO) -> dict:
    return {"clinica": clinica, "cpf_paciente": cpf_paciente,
            "cpf_profissional": cpf_profissional, "data": data, "horario_inicio": inicio,
            "horario_fim": fim, "tipo": tipo, "valor": valor}
