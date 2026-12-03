"""Testes das telas: leitura e validação dos campos, menus e formatação.

As janelas são respondidas por um usuário simulado; os testes conferem o que a
tela devolve para o controlador e as mensagens de erro mostradas.
"""
import unittest
from datetime import date, time
from decimal import Decimal

from excecoes.operacao_cancelada_exception import OperacaoCanceladaException
from limite.tela_atendimento import TelaAtendimento
from limite.tela_pagamento import TelaPagamento
from limite.tela_principal import TelaPrincipal
from limite.tela_procedimento import TelaProcedimento
from usuario_simulado import CANCELAR, FECHAR, UsuarioSimulado


def ler(metodo, respostas):
    """Chama um método da tela e devolve (valor lido, mensagens mostradas)."""
    with UsuarioSimulado(respostas) as usuario:
        valor = metodo()
    return valor, usuario.texto_mensagens()


class TelaTest(unittest.TestCase):
    def setUp(self):
        self.tela = TelaPrincipal()

    def pergunta(self, tipo, respostas):
        return ler(lambda: self.tela.pergunta("Teste", "Campo", tipo), respostas)

    def test_inteiro_repete_ate_valor_valido(self):
        valor, mensagens = self.pergunta("inteiro", ["abc", "4.5", "42"])
        self.assertEqual(valor, 42)
        self.assertEqual(mensagens.count("Valor incorreto"), 2)

    def test_texto_nao_aceita_vazio(self):
        valor, mensagens = self.pergunta("texto", ["", "   ", "  Ana  "])
        self.assertEqual(valor, "Ana")
        self.assertEqual(mensagens.count("não pode ficar vazio"), 2)

    def test_decimal_aceita_virgula_e_rejeita_invalidos(self):
        valor, mensagens = self.pergunta("decimal", ["abc", "-5", "nan", "inf", "80,50"])
        self.assertEqual(valor, Decimal("80.50"))
        self.assertEqual(mensagens.count("Valor incorreto"), 4)

    def test_data(self):
        valor, mensagens = self.pergunta("data", ["2026-10-20", "31/02/2026", "20/10/2026"])
        self.assertEqual(valor, date(2026, 10, 20))
        self.assertEqual(mensagens.count("Data inválida"), 2)

    def test_hora(self):
        valor, mensagens = self.pergunta("hora", ["25:00", "9h", "09:30"])
        self.assertEqual(valor, time(9, 30))
        self.assertEqual(mensagens.count("Horário inválido"), 2)

    def test_cpf_aceita_pontuacao_e_exige_11_numeros(self):
        valor, mensagens = self.pergunta("cpf", ["123", "abcdefghijk", "111.222.333-44"])
        self.assertEqual(valor, "11122233344")
        self.assertEqual(mensagens.count("CPF inválido"), 2)

    def test_cancelar_e_fechar_formulario(self):
        for resposta in (CANCELAR, FECHAR):
            with self.assertRaises(OperacaoCanceladaException):
                self.pergunta("texto", [resposta])

    def test_formulario_mantem_o_que_foi_digitado_depois_de_um_erro(self):
        tela = TelaProcedimento()
        valor, mensagens = ler(tela.pega_dados_procedimento, [
            {"descricao": "ECG", "custo": "abc", "cpf_profissional": "33333333333"},
            {"custo": "50"}])
        self.assertEqual(valor, {"descricao": "ECG", "custo": Decimal("50"),
                                 "cpf_profissional": "33333333333"})
        self.assertIn("Valor incorreto", mensagens)

    def test_formatacao(self):
        self.assertEqual(self.tela.formata_valor(Decimal("1234.5")), "R$ 1.234,50")
        self.assertEqual(self.tela.formata_valor(Decimal("0")), "R$ 0,00")
        self.assertEqual(self.tela.formata_data(date(2026, 1, 5)), "05/01/2026")
        self.assertEqual(self.tela.formata_hora(time(8, 5)), "08:05")

    def test_menu_principal(self):
        valor, _ = ler(self.tela.mostra_menu, [8])
        self.assertEqual(valor, 8)
        valor, _ = ler(self.tela.mostra_menu, [FECHAR])
        self.assertEqual(valor, 0)

    def test_menu_nao_tem_opcao_inexistente(self):
        with self.assertRaises(AssertionError):
            ler(self.tela.mostra_menu, [9])


class TelaAtendimentoTest(unittest.TestCase):
    def test_alterar_mostra_os_valores_atuais(self):
        atuais = {"clinica": "Vida", "cpf_paciente": "11111111111",
                  "cpf_profissional": "33333333333", "data": date(2026, 10, 20),
                  "horario_inicio": time(9), "horario_fim": time(10), "tipo": "Consulta",
                  "valor": Decimal("150")}
        valor, _ = ler(lambda: TelaAtendimento().pega_dados_atendimento(atuais),
                       [{"valor": "200"}])
        self.assertEqual(valor, {**atuais, "valor": Decimal("200")})


class TelaPagamentoTest(unittest.TestCase):
    def test_forma_de_pagamento(self):
        self.assertEqual(ler(TelaPagamento().pega_forma, [TelaPagamento.PIX])[0],
                         TelaPagamento.PIX)
        with self.assertRaises(OperacaoCanceladaException):
            ler(TelaPagamento().pega_forma, [0])

    def test_numero_do_cartao(self):
        valor, mensagens = ler(TelaPagamento().pega_dados_cartao, [
            {"numero_cartao": "123", "bandeira": "Visa"},
            {"numero_cartao": "4111 1111 1111 1111"}])
        self.assertEqual(valor, {"numero_cartao": "4111111111111111", "bandeira": "Visa"})
        self.assertIn("Número de cartão inválido", mensagens)

    def test_dados_sem_atendimento(self):
        valor, _ = ler(lambda: TelaPagamento().pega_dados_pagamento(com_atendimento=False),
                       [{"data": "19/10/2026", "valor_pago": "50"}])
        self.assertEqual(valor, {"data": date(2026, 10, 19), "valor_pago": Decimal("50")})

    def test_valor_restante(self):
        tela = TelaPagamento()
        _, mensagens = ler(lambda: tela.mostra_valor_restante(Decimal("0")), [])
        self.assertIn("quitado", mensagens)
        _, mensagens = ler(lambda: tela.mostra_valor_restante(Decimal("10")), [])
        self.assertIn("R$ 10,00", mensagens)


if __name__ == "__main__":
    unittest.main()
