"""Teste de persistência: cadastra tudo, "fecha" o programa, abre de novo e
confere se os dados voltaram dos arquivos.

As telas são substituídas por respostas prontas (patch), então o teste roda sem
abrir janelas. Os arquivos são gravados numa pasta temporária.

Rodar com: python -m unittest testes.test_persistencia
"""
import shutil
import tempfile
import unittest
from datetime import date, time
from decimal import Decimal
from unittest.mock import patch

from controle.controlador_principal import ControladorPrincipal
from limite.tela import Tela
from limite.tela_atendimento import TelaAtendimento
from limite.tela_clinica import TelaClinica
from limite.tela_paciente import TelaPaciente
from limite.tela_pagamento import TelaPagamento
from limite.tela_procedimento import TelaProcedimento
from limite.tela_profissional import TelaProfissional
from persistencia.dao import DAO

CPF_JOAO = "11111111111"
CPF_BIA = "22222222222"      # menor de idade
CPF_ANA = "33333333333"      # profissional


def controlador(sistema: ControladorPrincipal, nome: str):
    return getattr(sistema, f"_ControladorPrincipal__controlador_{nome}")


class PersistenciaTest(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.mkdtemp()
        self.patches = [patch.object(DAO, "PASTA", self.pasta),
                        patch.object(Tela, "mostra_mensagem", lambda *args: None)]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        shutil.rmtree(self.pasta)

    def abrir_programa(self) -> ControladorPrincipal:
        return ControladorPrincipal()

    def cadastrar_tudo(self, sistema: ControladorPrincipal):
        pacientes = controlador(sistema, "paciente")
        for nome, cpf, nascimento in (("João", CPF_JOAO, date(1990, 1, 1)),
                                      ("Bia", CPF_BIA, date(2012, 5, 5))):
            with patch.object(TelaPaciente, "pega_dados_paciente", return_value={
                    "nome": nome, "celular": "48999990000", "cpf": cpf,
                    "data_nascimento": nascimento}):
                pacientes.incluir_paciente()

        with patch.object(TelaProfissional, "pega_dados_profissional", return_value={
                "nome": "Ana", "celular": "48988880000", "cpf": CPF_ANA,
                "data_nascimento": date(1980, 1, 1), "especialidade": "Cardiologia",
                "registro_profissional": "CRM1"}):
            controlador(sistema, "profissional").incluir_profissional()

        clinicas = controlador(sistema, "clinica")
        with patch.object(TelaClinica, "pega_dados_clinica", return_value={
                "nome": "Vida", "cidade": "Florianópolis", "descricao": "Clínica geral",
                "horario_abertura": time(8), "horario_fechamento": time(18)}):
            clinicas.incluir_clinica()
        with patch.object(TelaClinica, "pega_nome", return_value="Vida"), \
                patch.object(TelaClinica, "pega_cpf_profissional", return_value=CPF_ANA):
            clinicas.vincular_profissional()

        atendimentos = controlador(sistema, "atendimento")
        for cpf, valor in ((CPF_JOAO, "200"), (CPF_BIA, "150")):
            with patch.object(TelaAtendimento, "pega_dados_atendimento", return_value={
                    "clinica": "Vida", "cpf_paciente": cpf, "cpf_profissional": CPF_ANA,
                    "data": date(2026, 12, 10), "horario_inicio": time(9),
                    "horario_fim": time(10), "tipo": "Consulta", "valor": Decimal(valor)}), \
                    patch.object(TelaAtendimento, "pega_cpf_atendimento", return_value=CPF_JOAO):
                atendimentos.incluir_atendimento()

        with patch.object(TelaProcedimento, "pega_id_atendimento", return_value=1), \
                patch.object(TelaProcedimento, "pega_dados_procedimento", return_value={
                    "descricao": "Eletrocardiograma", "custo": Decimal("80"),
                    "cpf_profissional": CPF_ANA}):
            controlador(sistema, "procedimento").incluir_procedimento()

        with patch.object(TelaPagamento, "pega_forma", return_value=TelaPagamento.PIX), \
                patch.object(TelaPagamento, "pega_dados_pagamento", return_value={
                    "id_atendimento": 1, "data": date(2026, 12, 1),
                    "valor_pago": Decimal("100")}), \
                patch.object(TelaPagamento, "pega_dados_pix",
                             return_value={"cpf_pagador": CPF_JOAO}), \
                patch.object(TelaPagamento, "mostra_valor_restante"):
            controlador(sistema, "pagamento").incluir_pagamento()

    def test_dados_voltam_depois_de_reabrir(self):
        self.cadastrar_tudo(self.abrir_programa())

        sistema = self.abrir_programa()   # "fecha e abre" o programa
        paciente = controlador(sistema, "paciente").buscar_por_cpf(CPF_JOAO)
        profissional = controlador(sistema, "profissional").buscar_por_cpf(CPF_ANA)
        clinica = controlador(sistema, "clinica").buscar_por_nome("vida")
        tipo = controlador(sistema, "tipo_atendimento").buscar_por_descricao("Consulta")
        atendimento = controlador(sistema, "atendimento").buscar_por_id(1)
        menor = controlador(sistema, "atendimento").buscar_por_id(2)
        procedimento = controlador(sistema, "procedimento").buscar_por_id(1)
        pagamento = controlador(sistema, "pagamento").buscar_por_id(1)

        self.assertEqual(paciente.nome, "João")
        self.assertEqual(clinica.horario_abertura, time(8))
        self.assertEqual(atendimento.calcular_valor_total(), Decimal("280"))
        self.assertEqual(atendimento.calcular_total_restante(), Decimal("180"))
        self.assertEqual(procedimento.descricao, "Eletrocardiograma")
        self.assertEqual(pagamento.descrever_forma(), f"PIX (CPF do pagador: {CPF_JOAO})")

        # As referências apontam para os mesmos objetos dos DAOs, não para cópias.
        self.assertIs(atendimento.paciente, paciente)
        self.assertIs(atendimento.profissional, profissional)
        self.assertIs(atendimento.clinica, clinica)
        self.assertIs(atendimento.tipo, tipo)
        self.assertIs(menor.responsavel, paciente)
        self.assertIs(clinica.profissionais[0], profissional)
        self.assertEqual([a.id for a in clinica.atendimentos], [1, 2])
        self.assertIs(clinica.atendimentos[0], atendimento)
        self.assertIs(atendimento.procedimentos[0], procedimento)
        self.assertIs(procedimento.profissional, profissional)
        self.assertIs(atendimento.pagamentos[0], pagamento)
        self.assertIs(pagamento.atendimento, atendimento)
        self.assertIs(pagamento.paciente, paciente)

    def test_ids_continuam_depois_de_reabrir(self):
        sistema = self.abrir_programa()
        self.cadastrar_tudo(sistema)
        with patch.object(TelaPagamento, "pega_id", return_value=1):
            controlador(sistema, "pagamento").excluir_pagamento()

        sistema = self.abrir_programa()
        with patch.object(TelaPagamento, "pega_forma", return_value=TelaPagamento.DINHEIRO), \
                patch.object(TelaPagamento, "pega_dados_pagamento", return_value={
                    "id_atendimento": 2, "data": date(2026, 12, 1),
                    "valor_pago": Decimal("50")}), \
                patch.object(TelaPagamento, "mostra_valor_restante"):
            controlador(sistema, "pagamento").incluir_pagamento()

        sistema = self.abrir_programa()
        pagamentos = controlador(sistema, "pagamento")
        self.assertEqual(pagamentos.buscar_por_id(2).valor_pago, Decimal("50"))
        with self.assertRaises(Exception):
            pagamentos.buscar_por_id(1)
        self.assertEqual(controlador(sistema, "atendimento").buscar_por_id(1).pagamentos, [])

    def test_alteracao_de_paciente_aparece_no_atendimento_depois_de_reabrir(self):
        sistema = self.abrir_programa()
        self.cadastrar_tudo(sistema)
        with patch.object(TelaPaciente, "pega_cpf", return_value=CPF_JOAO), \
                patch.object(TelaPaciente, "pega_dados_paciente", return_value={
                    "nome": "João da Silva", "celular": "48900000000", "cpf": "99999999999",
                    "data_nascimento": date(1990, 1, 1)}):
            controlador(sistema, "paciente").alterar_paciente()
        sistema._ControladorPrincipal__salvar_dados()

        sistema = self.abrir_programa()
        paciente = controlador(sistema, "paciente").buscar_por_cpf("99999999999")
        atendimento = controlador(sistema, "atendimento").buscar_por_id(1)
        self.assertIs(atendimento.paciente, paciente)
        self.assertEqual(atendimento.paciente.nome, "João da Silva")

    def test_tipos_iniciais_nao_duplicam(self):
        self.abrir_programa()
        sistema = self.abrir_programa()
        tipos = controlador(sistema, "tipo_atendimento")
        with patch.object(Tela, "tabela") as tabela:
            tipos.listar_tipo_atendimento()
        self.assertEqual(sum(1 for _ in tabela.call_args[0][2]), 3)


if __name__ == "__main__":
    unittest.main()
