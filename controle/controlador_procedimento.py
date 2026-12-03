from controle.controlador_atendimento import ControladorAtendimento
from controle.controlador_profissional import ControladorProfissional
from entidade.atendimento import Atendimento
from entidade.procedimento import Procedimento
from excecoes.ja_cadastrado_exception import JaCadastradoException
from excecoes.nao_encontrado_exception import NaoEncontradoException
from excecoes.operacao_cancelada_exception import OperacaoCanceladaException
from limite.tela_procedimento import TelaProcedimento
from persistencia.procedimento_dao import ProcedimentoDAO


class ControladorProcedimento:
    def __init__(self, controlador_atendimento: ControladorAtendimento,
                 controlador_profissional: ControladorProfissional):
        self.__dao = ProcedimentoDAO()
        self.__tela = TelaProcedimento()
        self.__controlador_atendimento = controlador_atendimento
        self.__controlador_profissional = controlador_profissional

    def incluir_procedimento(self):
        atendimento = self.__controlador_atendimento.buscar_por_id(
            self.__tela.pega_id_atendimento())
        dados = self.__tela.pega_dados_procedimento()
        profissional = self.__controlador_profissional.buscar_por_cpf(dados["cpf_profissional"])
        procedimento = Procedimento(dados["descricao"], dados["custo"], profissional,
                                    self.__dao.gerar_id())
        atendimento.adicionar_procedimento(procedimento)
        self.__dao.add(procedimento)
        self.__controlador_atendimento.salvar()
        self.__tela.mostra_mensagem(
            f"Procedimento {procedimento.id} registrado no atendimento {atendimento.id}!")

    def alterar_procedimento(self):
        procedimento = self.buscar_por_id(self.__tela.pega_id())
        dados = self.__tela.pega_dados_procedimento({
            "descricao": procedimento.descricao,
            "custo": procedimento.custo,
            "cpf_profissional": procedimento.profissional.cpf,
        })
        profissional = self.__controlador_profissional.buscar_por_cpf(dados["cpf_profissional"])
        procedimento.descricao = dados["descricao"]
        procedimento.custo = dados["custo"]
        procedimento.profissional = profissional
        self.__dao.update(procedimento)
        self.__controlador_atendimento.salvar()
        self.__tela.mostra_mensagem("Procedimento alterado com sucesso!")

    def excluir_procedimento(self):
        atendimento, procedimento = self.__buscar_com_atendimento(self.__tela.pega_id())
        atendimento.remover_procedimento(procedimento)
        self.__dao.remove(procedimento.id)
        self.__controlador_atendimento.salvar()
        self.__tela.mostra_mensagem("Procedimento excluído com sucesso!")

    def listar_procedimento(self):
        lista = [{
            "id": procedimento.id,
            "id_atendimento": atendimento.id,
            "descricao": procedimento.descricao,
            "custo": procedimento.custo,
            "profissional": procedimento.profissional.nome,
        } for atendimento, procedimento in self.__todos_com_atendimento()]
        if not lista:
            self.__tela.mostra_mensagem("Nenhum procedimento registrado.")
            return
        self.__tela.mostra_procedimentos(sorted(lista, key=lambda d: d["id"]))

    def abrir_tela(self):
        opcoes = {1: self.incluir_procedimento, 2: self.alterar_procedimento,
                  3: self.excluir_procedimento, 4: self.listar_procedimento}
        while True:
            opcao = self.__tela.mostra_menu()
            if opcao == 0:
                return
            try:
                opcoes[opcao]()
            except OperacaoCanceladaException:
                pass
            except (JaCadastradoException, NaoEncontradoException) as e:
                self.__tela.mostra_mensagem(f"Erro: {e}")

    def buscar_por_id(self, id: int) -> Procedimento:
        return self.__buscar_com_atendimento(id)[1]

    def salvar(self):
        self.__dao.salvar()

    def religar_referencias(self):
        """Cada atendimento guarda cópias dos seus procedimentos no arquivo dos
        atendimentos. Ao abrir o programa, troca essas cópias pelos objetos do
        ProcedimentoDAO e religa o profissional responsável. Procedimentos de
        atendimentos que já foram excluídos saem do DAO."""
        usados = set()
        for atendimento in self.__controlador_atendimento.atendimentos:
            atendimento.procedimentos[:] = [self.__dao.get(p.id) or p
                                            for p in atendimento.procedimentos]
            usados.update(p.id for p in atendimento.procedimentos)
        for procedimento in self.__dao.get_all():
            if procedimento.id not in usados:
                self.__dao.remove(procedimento.id)
            else:
                procedimento.profissional = self.__controlador_profissional.buscar_carregado(
                    procedimento.profissional)

    def __todos_com_atendimento(self) -> list[tuple[Atendimento, Procedimento]]:
        return [(atendimento, procedimento)
                for atendimento in self.__controlador_atendimento.atendimentos
                for procedimento in atendimento.procedimentos]

    def __buscar_com_atendimento(self, id: int) -> tuple[Atendimento, Procedimento]:
        for atendimento, procedimento in self.__todos_com_atendimento():
            if procedimento.id == id:
                return atendimento, procedimento
        raise NaoEncontradoException(f"Procedimento {id} não encontrado")
