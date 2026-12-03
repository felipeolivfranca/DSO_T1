from limite.tela import Tela


class TelaAtendimento(Tela):
    def mostra_menu(self) -> int:
        return self.menu("Atendimentos", [
            (1, "Incluir atendimento"),
            (2, "Alterar atendimento"),
            (3, "Excluir atendimento"),
            (4, "Listar atendimentos"),
            (0, "Voltar"),
        ])

    def pega_dados_atendimento(self, dados_atuais: dict = None) -> dict:
        return self.formulario("Dados do atendimento", [
            ("clinica", "Nome da clínica", "texto"),
            ("cpf_paciente", "CPF do paciente", "cpf"),
            ("cpf_profissional", "CPF do profissional", "cpf"),
            ("data", "Data", "data"),
            ("horario_inicio", "Horário de início", "hora"),
            ("horario_fim", "Horário de fim", "hora"),
            ("tipo", "Tipo de atendimento", "texto"),
            ("valor", "Valor (R$)", "decimal"),
        ], self.__como_texto(dados_atuais))

    def pega_cpf_atendimento(self) -> str:
        return self.pergunta("Responsável pelo paciente",
                             "CPF do responsável (paciente ou profissional cadastrado)", "cpf")

    def pega_id(self) -> int:
        return self.pergunta("Atendimento", "ID do atendimento", "inteiro")

    def mostra_atendimento(self, dados: dict):
        self.mostra_atendimentos([dados])

    def mostra_atendimentos(self, lista: list):
        self.tabela("Atendimentos",
                    ["ID", "Tipo", "Clínica", "Paciente", "Responsável", "Profissional",
                     "Data", "Horário", "Procedimentos", "Valor", "Total", "Pago", "Restante"],
                    [[d["id"], d["tipo"], d["clinica"], d["paciente"], d["responsavel"] or "-",
                      d["profissional"], self.formata_data(d["data"]),
                      f"{self.formata_hora(d['horario_inicio'])} às "
                      f"{self.formata_hora(d['horario_fim'])}",
                      ", ".join(d["procedimentos"]) or "nenhum",
                      self.formata_valor(d["valor"]), self.formata_valor(d["valor_total"]),
                      self.formata_valor(d["total_pago"]),
                      "quitado" if d["quitado"] else self.formata_valor(d["restante"])]
                     for d in lista])

    def __como_texto(self, dados: dict) -> dict:
        """Converte os valores atuais para o texto que aparece nos campos ao alterar."""
        if not dados:
            return {}
        return {**dados,
                "data": self.formata_data(dados["data"]),
                "horario_inicio": self.formata_hora(dados["horario_inicio"]),
                "horario_fim": self.formata_hora(dados["horario_fim"]),
                "valor": f"{dados['valor']:.2f}".replace(".", ",")}
