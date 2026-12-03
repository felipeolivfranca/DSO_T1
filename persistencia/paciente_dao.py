from entidade.paciente import Paciente
from persistencia.dao import DAO


class PacienteDAO(DAO):
    """Persistência de Paciente, indexado por CPF."""

    def __init__(self):
        super().__init__("pacientes.pkl")

    @staticmethod
    def chave(obj: Paciente):
        return obj.cpf

    def add(self, obj: Paciente):
        if isinstance(obj, Paciente):
            super().add(self.chave(obj), obj)

    def update(self, obj: Paciente):
        if isinstance(obj, Paciente):
            super().update(self.chave(obj), obj)
