from limite.tela import Tela


class TelaProfissional(Tela):
    def mostra_menu(self) -> int:
        return self.menu("Profissionais de saúde", [
            (1, "Incluir profissional"),
            (2, "Alterar profissional"),
            (3, "Excluir profissional"),
            (4, "Listar profissionais"),
            (0, "Voltar"),
        ])

    def pega_dados_profissional(self, dados_atuais: dict = None) -> dict:
        return self.formulario("Dados do profissional", [
            ("nome", "Nome", "texto"),
            ("celular", "Celular", "texto"),
            ("cpf", "CPF", "cpf"),
            ("data_nascimento", "Data de nascimento", "data"),
            ("especialidade", "Especialidade", "texto"),
            ("registro_profissional", "Registro profissional (ex.: CRM)", "texto"),
        ], self.__como_texto(dados_atuais))

    def pega_cpf(self) -> str:
        return self.pergunta("Profissional", "CPF do profissional", "cpf")

    def mostra_profissional(self, dados: dict):
        self.mostra_profissionais([dados])

    def mostra_profissionais(self, lista: list):
        self.tabela("Profissionais de saúde",
                    ["Nome", "CPF", "Celular", "Nascimento", "Especialidade", "Registro"],
                    [[d["nome"], d["cpf"], d["celular"],
                      self.formata_data(d["data_nascimento"]),
                      d["especialidade"], d["registro_profissional"]]
                     for d in lista])

    def __como_texto(self, dados: dict) -> dict:
        if not dados:
            return {}
        return {**dados, "data_nascimento": self.formata_data(dados["data_nascimento"])}
