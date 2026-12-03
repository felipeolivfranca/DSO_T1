from entidade.procedimento import Procedimento
from persistencia.dao import DAO


class ProcedimentoDAO(DAO):
    """Persistência de Procedimento, indexado por id."""

    def __init__(self):
        super().__init__("procedimentos.pkl")

    @staticmethod
    def chave(obj: Procedimento):
        return obj.id

    def add(self, obj: Procedimento):
        if isinstance(obj, Procedimento):
            super().add(self.chave(obj), obj)

    def update(self, obj: Procedimento):
        if isinstance(obj, Procedimento):
            super().update(self.chave(obj), obj)
