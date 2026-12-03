from limite.tela import Tela


class TelaPrincipal(Tela):
    def mostra_menu(self) -> int:
        return self.menu("Atendimento em Clínicas", [
            (1, "Pacientes"),
            (2, "Profissionais de saúde"),
            (3, "Clínicas"),
            (4, "Tipos de atendimento"),
            (5, "Atendimentos"),
            (6, "Procedimentos"),
            (7, "Pagamentos"),
            (8, "Relatórios"),
            (0, "Sair"),
        ])
