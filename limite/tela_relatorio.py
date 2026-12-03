from limite.tela import Tela


class TelaRelatorio(Tela):
    def mostra_menu(self) -> int:
        return self.menu("Relatórios", [
            (1, "Clínicas com maior número de atendimentos"),
            (2, "Atendimentos mais caros e mais baratos"),
            (3, "Procedimentos mais realizados"),
            (4, "Procedimentos mais caros e mais baratos"),
            (0, "Voltar"),
        ])

    def mostra_ranking_clinicas(self, ranking: list):
        self.tabela("Clínicas com maior número de atendimentos",
                    ["Posição", "Clínica", "Cidade", "Atendimentos"],
                    [[f"{posicao}º", item["nome"], item["cidade"], item["total"]]
                     for posicao, item in enumerate(ranking, start=1)])

    def mostra_extremos_atendimentos(self, maior: dict, menor: dict):
        self.tabela("Atendimentos mais caros e mais baratos",
                    ["", "Atendimento", "Paciente", "Clínica", "Data", "Valor total"],
                    [self.__linha_atendimento("Mais caro", maior),
                     self.__linha_atendimento("Mais barato", menor)])

    def mostra_ranking_procedimentos(self, ranking: list):
        self.tabela("Procedimentos mais realizados",
                    ["Posição", "Procedimento", "Quantidade"],
                    [[f"{posicao}º", item["descricao"], item["quantidade"]]
                     for posicao, item in enumerate(ranking, start=1)])

    def mostra_extremos_procedimentos(self, maior: dict, menor: dict):
        self.tabela("Procedimentos mais caros e mais baratos",
                    ["", "Procedimento", "Atendimento", "Profissional", "Custo"],
                    [self.__linha_procedimento("Mais caro", maior),
                     self.__linha_procedimento("Mais barato", menor)])

    def __linha_atendimento(self, rotulo: str, dados: dict) -> list:
        return [rotulo, dados["id"], dados["paciente"], dados["clinica"],
                self.formata_data(dados["data"]), self.formata_valor(dados["valor_total"])]

    def __linha_procedimento(self, rotulo: str, dados: dict) -> list:
        return [rotulo, f"{dados['id']} - {dados['descricao']}", dados["id_atendimento"],
                dados["profissional"], self.formata_valor(dados["custo"])]
