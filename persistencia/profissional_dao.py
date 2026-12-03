from entidade.profissional_saude import ProfissionalSaude
from persistencia.dao import DAO


class ProfissionalDAO(DAO):
    """Persistência de ProfissionalSaude, indexado por CPF."""

    def __init__(self):
        super().__init__("profissionais.pkl")

    @staticmethod
    def chave(obj: ProfissionalSaude):
        return obj.cpf

    def add(self, obj: ProfissionalSaude):
        if isinstance(obj, ProfissionalSaude):
            super().add(self.chave(obj), obj)

    def update(self, obj: ProfissionalSaude):
        if isinstance(obj, ProfissionalSaude):
            super().update(self.chave(obj), obj)
