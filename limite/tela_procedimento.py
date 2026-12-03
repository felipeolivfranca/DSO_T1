from limite.tela import Tela


class TelaProcedimento(Tela):
    def mostra_menu(self) -> int:
        return self.menu("Procedimentos", [
            (1, "Incluir procedimento"),
            (2, "Alterar procedimento"),
            (3, "Excluir procedimento"),
            (4, "Listar procedimentos"),
            (0, "Voltar"),
        ])

    def pega_dados_procedimento(self, dados_atuais: dict = None) -> dict:
        return self.formulario("Dados do procedimento", [
            ("descricao", "Descrição", "texto"),
            ("custo", "Custo (R$)", "decimal"),
            ("cpf_profissional", "CPF do profissional responsável", "cpf"),
        ], self.__como_texto(dados_atuais))

    def pega_id(self) -> int:
        return self.pergunta("Procedimento", "ID do procedimento", "inteiro")

    def pega_id_atendimento(self) -> int:
        return self.pergunta("Procedimento", "ID do atendimento", "inteiro")

    def mostra_procedimento(self, dados: dict):
        self.mostra_procedimentos([dados])

    def mostra_procedimentos(self, lista: list):
        self.tabela("Procedimentos",
                    ["ID", "Atendimento", "Descrição", "Custo", "Profissional responsável"],
                    [[d["id"], d["id_atendimento"], d["descricao"],
                      self.formata_valor(d["custo"]), d["profissional"]]
                     for d in lista])

    def __como_texto(self, dados: dict) -> dict:
        if not dados:
            return {}
        return {**dados, "custo": f"{dados['custo']:.2f}".replace(".", ",")}
