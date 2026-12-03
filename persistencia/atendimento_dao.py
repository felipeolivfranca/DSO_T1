from entidade.atendimento import Atendimento
from persistencia.dao import DAO


class AtendimentoDAO(DAO):
    """Persistência de Atendimento, indexado por id."""

    def __init__(self):
        super().__init__("atendimentos.pkl")

    @staticmethod
    def chave(obj: Atendimento):
        return obj.id

    def add(self, obj: Atendimento):
        if isinstance(obj, Atendimento):
            super().add(self.chave(obj), obj)

    def update(self, obj: Atendimento):
        if isinstance(obj, Atendimento):
            super().update(self.chave(obj), obj)
