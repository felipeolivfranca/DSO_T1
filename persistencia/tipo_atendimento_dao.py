from entidade.tipo_atendimento import TipoAtendimento
from persistencia.dao import DAO


class TipoAtendimentoDAO(DAO):
    """Persistência de TipoAtendimento, indexado por descrição (sem diferenciar maiúsculas)."""

    def __init__(self):
        super().__init__("tipos_atendimento.pkl")

    @staticmethod
    def chave(obj: TipoAtendimento):
        return obj.descricao.lower()

    def add(self, obj: TipoAtendimento):
        if isinstance(obj, TipoAtendimento):
            super().add(self.chave(obj), obj)

    def update(self, obj: TipoAtendimento):
        if isinstance(obj, TipoAtendimento):
            super().update(self.chave(obj), obj)
