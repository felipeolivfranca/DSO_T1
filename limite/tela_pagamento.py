from decimal import Decimal

from excecoes.operacao_cancelada_exception import OperacaoCanceladaException
from limite.tela import Tela


class TelaPagamento(Tela):
    DINHEIRO = 1
    PIX = 2
    CARTAO = 3

    def mostra_menu(self) -> int:
        return self.menu("Pagamentos", [
            (1, "Incluir pagamento"),
            (2, "Alterar pagamento"),
            (3, "Excluir pagamento"),
            (4, "Listar pagamentos"),
            (5, "Consultar valor restante de um atendimento"),
            (0, "Voltar"),
        ])

    def pega_forma(self) -> int:
        forma = self.menu("Forma de pagamento", [
            (self.DINHEIRO, "Dinheiro"),
            (self.PIX, "PIX"),
            (self.CARTAO, "Cartão de crédito"),
            (0, "Cancelar"),
        ])
        if forma == 0:
            raise OperacaoCanceladaException()
        return forma

    def pega_dados_pagamento(self, com_atendimento: bool = True,
                             dados_atuais: dict = None) -> dict:
        campos = [("data", "Data do pagamento", "data"),
                  ("valor_pago", "Valor pago (R$)", "decimal")]
        if com_atendimento:
            campos.insert(0, ("id_atendimento", "ID do atendimento", "inteiro"))
        return self.formulario("Dados do pagamento", campos, self.__como_texto(dados_atuais))

    def pega_dados_pix(self, dados_atuais: dict = None) -> dict:
        return self.formulario("Pagamento por PIX", [
            ("cpf_pagador", "CPF do pagador", "cpf"),
        ], dados_atuais)

    def pega_dados_cartao(self, dados_atuais: dict = None) -> dict:
        valores = dados_atuais
        while True:
            dados = self.formulario("Pagamento com cartão de crédito", [
                ("numero_cartao", "Número do cartão", "texto"),
                ("bandeira", "Bandeira", "texto"),
            ], valores)
            dados["numero_cartao"] = dados["numero_cartao"].replace(" ", "")
            if dados["numero_cartao"].isdigit() and 13 <= len(dados["numero_cartao"]) <= 19:
                return dados
            self.mostra_mensagem("Número de cartão inválido! Digite de 13 a 19 números.")
            valores = dados

    def pega_id(self, rotulo: str = "ID do pagamento") -> int:
        return self.pergunta("Pagamento", rotulo, "inteiro")

    def mostra_pagamento(self, dados: dict):
        self.mostra_pagamentos([dados])

    def mostra_pagamentos(self, lista: list):
        self.tabela("Pagamentos",
                    ["ID", "Forma", "Atendimento", "Paciente", "Data", "Valor pago",
                     "Restante do atendimento"],
                    [[d["id"], d["forma"], d["id_atendimento"], d["paciente"],
                      self.formata_data(d["data"]), self.formata_valor(d["valor_pago"]),
                      self.formata_valor(d["restante"])]
                     for d in lista])

    def mostra_valor_restante(self, valor: Decimal):
        if valor <= 0:
            self.mostra_mensagem("Atendimento quitado.")
        else:
            self.mostra_mensagem(f"Valor restante: {self.formata_valor(valor)}")

    def __como_texto(self, dados: dict) -> dict:
        if not dados:
            return {}
        return {"data": self.formata_data(dados["data"]),
                "valor_pago": f"{dados['valor_pago']:.2f}".replace(".", ",")}
