from entidade.tipo_atendimento import TipoAtendimento
from excecoes.ja_cadastrado_exception import JaCadastradoException
from excecoes.nao_encontrado_exception import NaoEncontradoException
from excecoes.operacao_cancelada_exception import OperacaoCanceladaException
from limite.tela_tipo_atendimento import TelaTipoAtendimento
from persistencia.tipo_atendimento_dao import TipoAtendimentoDAO


class ControladorTipoAtendimento:
    def __init__(self):
        self.__dao = TipoAtendimentoDAO()
        if not self.__dao.get_all():
            for descricao in ("Consulta", "Exame", "Retorno"):
                self.__dao.add(TipoAtendimento(descricao))
        self.__tela = TelaTipoAtendimento()

    def incluir_tipo_atendimento(self):
        dados = self.__tela.pega_dados_tipo()
        self.__valida_descricao_livre(dados["descricao"])
        self.__dao.add(TipoAtendimento(dados["descricao"]))
        self.__tela.mostra_mensagem("Tipo de atendimento cadastrado com sucesso!")

    def alterar_tipo_atendimento(self):
        tipo = self.buscar_por_descricao(self.__tela.pega_descricao())
        dados = self.__tela.pega_dados_tipo()
        if dados["descricao"].lower() != tipo.descricao.lower():
            self.__valida_descricao_livre(dados["descricao"])
        self.__dao.remove(tipo.descricao.lower())
        tipo.descricao = dados["descricao"]
        self.__dao.add(tipo)
        self.__tela.mostra_mensagem("Tipo de atendimento alterado com sucesso!")

    def excluir_tipo_atendimento(self):
        tipo = self.buscar_por_descricao(self.__tela.pega_descricao())
        self.__dao.remove(tipo.descricao.lower())
        self.__tela.mostra_mensagem("Tipo de atendimento excluído com sucesso!")

    def buscar_carregado(self, tipo: TipoAtendimento) -> TipoAtendimento:
        return self.__dao.get(tipo.descricao.lower()) or tipo

    def salvar(self):
        self.__dao.salvar()

    def listar_tipo_atendimento(self):
        if not self.__dao.get_all():
            self.__tela.mostra_mensagem("Nenhum tipo de atendimento cadastrado.")
            return
        self.__tela.mostra_tipos([{"descricao": tipo.descricao} for tipo in self.__dao.get_all()])

    def abrir_tela(self):
        opcoes = {1: self.incluir_tipo_atendimento, 2: self.alterar_tipo_atendimento,
                  3: self.excluir_tipo_atendimento, 4: self.listar_tipo_atendimento}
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

    def buscar_por_descricao(self, descricao: str) -> TipoAtendimento:
        tipo = self.__dao.get(descricao.lower())
        if tipo is not None:
            return tipo
        raise NaoEncontradoException(f"Tipo de atendimento {descricao} não encontrado")

    def __valida_descricao_livre(self, descricao: str):
        if self.__dao.get(descricao.lower()) is not None:
            raise JaCadastradoException(f"O tipo de atendimento {descricao} já existe")
