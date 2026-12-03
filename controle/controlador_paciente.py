from datetime import date

from entidade.paciente import Paciente
from excecoes.ja_cadastrado_exception import JaCadastradoException
from excecoes.nao_encontrado_exception import NaoEncontradoException
from excecoes.operacao_cancelada_exception import OperacaoCanceladaException
from limite.tela_paciente import TelaPaciente
from persistencia.paciente_dao import PacienteDAO


class ControladorPaciente:
    def __init__(self):
        self.__dao = PacienteDAO()
        self.__tela_paciente = TelaPaciente()

    def incluir_paciente(self):
        dados = self.__tela_paciente.pega_dados_paciente()
        self.__valida_cpf_livre(dados["cpf"])
        self.__dao.add(Paciente(dados["nome"], dados["celular"],
                                dados["cpf"], dados["data_nascimento"]))
        self.__tela_paciente.mostra_mensagem("Paciente cadastrado com sucesso!")

    def alterar_paciente(self):
        paciente = self.buscar_por_cpf(self.__tela_paciente.pega_cpf())
        dados = self.__tela_paciente.pega_dados_paciente({
            "nome": paciente.nome, "celular": paciente.celular, "cpf": paciente.cpf,
            "data_nascimento": paciente.data_nascimento})
        if dados["cpf"] != paciente.cpf:
            self.__valida_cpf_livre(dados["cpf"])
        self.__dao.remove(paciente.cpf)
        paciente.nome = dados["nome"]
        paciente.celular = dados["celular"]
        paciente.cpf = dados["cpf"]
        paciente.data_nascimento = dados["data_nascimento"]
        self.__dao.add(paciente)
        self.__tela_paciente.mostra_mensagem("Paciente alterado com sucesso!")

    def excluir_paciente(self):
        paciente = self.buscar_por_cpf(self.__tela_paciente.pega_cpf())
        self.__dao.remove(paciente.cpf)
        self.__tela_paciente.mostra_mensagem("Paciente excluído com sucesso!")

    def buscar_por_cpf(self, cpf: str) -> Paciente:
        paciente = self.__dao.get(cpf)
        if paciente is not None:
            return paciente
        raise NaoEncontradoException(f"Paciente com CPF {cpf} não encontrado")

    def buscar_carregado(self, pessoa: Paciente) -> Paciente:
        """Devolve o objeto guardado no DAO com o mesmo CPF (ou o próprio, se não houver)."""
        return self.__dao.get(pessoa.cpf) or pessoa

    def salvar(self):
        self.__dao.salvar()

    def listar_paciente(self):
        if not self.__dao.get_all():
            self.__tela_paciente.mostra_mensagem("Nenhum paciente cadastrado.")
            return
        self.__tela_paciente.mostra_pacientes([{
            "nome": paciente.nome,
            "celular": paciente.celular,
            "cpf": paciente.cpf,
            "data_nascimento": paciente.data_nascimento,
            "idade": paciente.calcular_idade(date.today()),
        } for paciente in self.__dao.get_all()])

    def abrir_tela(self):
        opcoes = {1: self.incluir_paciente, 2: self.alterar_paciente,
                  3: self.excluir_paciente, 4: self.listar_paciente}
        while True:
            opcao = self.__tela_paciente.mostra_menu()
            if opcao == 0:
                return
            try:
                opcoes[opcao]()
            except OperacaoCanceladaException:
                pass
            except (JaCadastradoException, NaoEncontradoException) as e:
                self.__tela_paciente.mostra_mensagem(f"Erro: {e}")

    def __valida_cpf_livre(self, cpf: str):
        if self.__dao.get(cpf) is not None:
            raise JaCadastradoException(f"Já existe um paciente com o CPF {cpf}")
