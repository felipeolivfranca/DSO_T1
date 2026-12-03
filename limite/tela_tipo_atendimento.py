from limite.tela import Tela


class TelaTipoAtendimento(Tela):
    def mostra_menu(self) -> int:
        return self.menu("Tipos de atendimento", [
            (1, "Incluir tipo"),
            (2, "Alterar tipo"),
            (3, "Excluir tipo"),
            (4, "Listar tipos"),
            (0, "Voltar"),
        ])

    def pega_dados_tipo(self) -> dict:
        return self.formulario("Dados do tipo de atendimento", [
            ("descricao", "Descrição (ex.: consulta, exame, retorno)", "texto"),
        ])

    def pega_descricao(self) -> str:
        return self.pergunta("Tipo de atendimento", "Descrição do tipo de atendimento", "texto")

    def mostra_tipo(self, dados: dict):
        self.mostra_tipos([dados])

    def mostra_tipos(self, lista: list):
        self.tabela("Tipos de atendimento", ["Descrição"],
                    [[d["descricao"]] for d in lista])
