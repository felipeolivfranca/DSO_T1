from entidade.pagamento import Pagamento
from persistencia.dao import DAO


class PagamentoDAO(DAO):
    """Persistência de Pagamento, indexado por id."""

    def __init__(self):
        super().__init__("pagamentos.pkl")

    @staticmethod
    def chave(obj: Pagamento):
        return obj.id

    def add(self, obj: Pagamento):
        if isinstance(obj, Pagamento):
            super().add(self.chave(obj), obj)

    def update(self, obj: Pagamento):
        if isinstance(obj, Pagamento):
            super().update(self.chave(obj), obj)
