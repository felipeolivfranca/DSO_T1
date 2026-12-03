from limite.tela import Tela


class TelaClinica(Tela):
    def mostra_menu(self) -> int:
        return self.menu("Clínicas", [
            (1, "Incluir clínica"),
            (2, "Alterar clínica"),
            (3, "Excluir clínica"),
            (4, "Listar clínicas"),
            (5, "Vincular profissional"),
            (6, "Desvincular profissional"),
            (0, "Voltar"),
        ])

    def pega_dados_clinica(self, dados_atuais: dict = None) -> dict:
        return self.formulario("Dados da clínica", [
            ("nome", "Nome", "texto"),
            ("cidade", "Cidade", "texto"),
            ("descricao", "Descrição", "texto"),
            ("horario_abertura", "Horário de abertura", "hora"),
            ("horario_fechamento", "Horário de fechamento", "hora"),
        ], self.__como_texto(dados_atuais))

    def pega_nome(self) -> str:
        return self.pergunta("Clínica", "Nome da clínica", "texto")

    def pega_cpf_profissional(self) -> str:
        return self.pergunta("Profissional", "CPF do profissional", "cpf")

    def mostra_clinica(self, dados: dict):
        self.mostra_clinicas([dados])

    def mostra_clinicas(self, lista: list):
        self.tabela("Clínicas",
                    ["Nome", "Cidade", "Descrição", "Funcionamento",
                     "Profissionais", "Atendimentos"],
                    [[d["nome"], d["cidade"], d["descricao"],
                      f"{self.formata_hora(d['horario_abertura'])} às "
                      f"{self.formata_hora(d['horario_fechamento'])}",
                      ", ".join(d["profissionais"]) or "nenhum",
                      d["total_atendimentos"]]
                     for d in lista])

    def __como_texto(self, dados: dict) -> dict:
        if not dados:
            return {}
        return {**dados,
                "horario_abertura": self.formata_hora(dados["horario_abertura"]),
                "horario_fechamento": self.formata_hora(dados["horario_fechamento"])}
