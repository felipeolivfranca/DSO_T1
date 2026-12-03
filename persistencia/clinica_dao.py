from entidade.clinica import Clinica
from persistencia.dao import DAO


class ClinicaDAO(DAO):
    """Persistência de Clinica, indexado por nome (sem diferenciar maiúsculas)."""

    def __init__(self):
        super().__init__("clinicas.pkl")

    @staticmethod
    def chave(obj: Clinica):
        return obj.nome.lower()

    def add(self, obj: Clinica):
        if isinstance(obj, Clinica):
            super().add(self.chave(obj), obj)

    def update(self, obj: Clinica):
        if isinstance(obj, Clinica):
            super().update(self.chave(obj), obj)
