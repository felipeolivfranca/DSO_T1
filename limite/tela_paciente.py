from limite.tela import Tela


class TelaPaciente(Tela):
    def mostra_menu(self) -> int:
        return self.menu("Pacientes", [
            (1, "Incluir paciente"),
            (2, "Alterar paciente"),
            (3, "Excluir paciente"),
            (4, "Listar pacientes"),
            (0, "Voltar"),
        ])

    def pega_dados_paciente(self, dados_atuais: dict = None) -> dict:
        return self.formulario("Dados do paciente", [
            ("nome", "Nome", "texto"),
            ("celular", "Celular", "texto"),
            ("cpf", "CPF", "cpf"),
            ("data_nascimento", "Data de nascimento", "data"),
        ], self.__como_texto(dados_atuais))

    def pega_cpf(self) -> str:
        return self.pergunta("Paciente", "CPF do paciente", "cpf")

    def mostra_paciente(self, dados: dict):
        self.mostra_pacientes([dados])

    def mostra_pacientes(self, lista: list):
        self.tabela("Pacientes", ["Nome", "CPF", "Celular", "Nascimento", "Idade"],
                    [[d["nome"], d["cpf"], d["celular"],
                      self.formata_data(d["data_nascimento"]), d["idade"]]
                     for d in lista])

    def __como_texto(self, dados: dict) -> dict:
        if not dados:
            return {}
        return {**dados, "data_nascimento": self.formata_data(dados["data_nascimento"])}
