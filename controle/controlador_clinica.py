from controle.controlador_profissional import ControladorProfissional
from entidade.clinica import Clinica
from excecoes.ja_cadastrado_exception import JaCadastradoException
from excecoes.nao_encontrado_exception import NaoEncontradoException
from excecoes.operacao_cancelada_exception import OperacaoCanceladaException
from excecoes.operacao_invalida_exception import OperacaoInvalidaException
from limite.tela_clinica import TelaClinica
from persistencia.clinica_dao import ClinicaDAO


class ControladorClinica:
    def __init__(self, controlador_profissional: ControladorProfissional):
        self.__dao = ClinicaDAO()
        self.__tela = TelaClinica()
        self.__controlador_profissional = controlador_profissional

    @property
    def clinicas(self) -> list[Clinica]:
        return self.__dao.get_all()

    def incluir_clinica(self):
        dados = self.__tela.pega_dados_clinica()
        self.__valida_nome_livre(dados["nome"])
        self.__dao.add(Clinica(dados["nome"], dados["cidade"], dados["descricao"],
                               dados["horario_abertura"], dados["horario_fechamento"]))
        self.__tela.mostra_mensagem("Clínica cadastrada com sucesso!")

    def alterar_clinica(self):
        clinica = self.buscar_por_nome(self.__tela.pega_nome())
        dados = self.__tela.pega_dados_clinica({
            "nome": clinica.nome, "cidade": clinica.cidade, "descricao": clinica.descricao,
            "horario_abertura": clinica.horario_abertura,
            "horario_fechamento": clinica.horario_fechamento})
        if dados["nome"].lower() != clinica.nome.lower():
            self.__valida_nome_livre(dados["nome"])
        self.__dao.remove(clinica.nome.lower())
        clinica.nome = dados["nome"]
        clinica.cidade = dados["cidade"]
        clinica.descricao = dados["descricao"]
        clinica.horario_abertura = dados["horario_abertura"]
        clinica.horario_fechamento = dados["horario_fechamento"]
        self.__dao.add(clinica)
        self.__tela.mostra_mensagem("Clínica alterada com sucesso!")

    def excluir_clinica(self):
        clinica = self.buscar_por_nome(self.__tela.pega_nome())
        if clinica.total_atendimentos() > 0:
            raise OperacaoInvalidaException(
                f"A clínica {clinica.nome} possui atendimentos e não pode ser excluída")
        self.__dao.remove(clinica.nome.lower())
        self.__tela.mostra_mensagem("Clínica excluída com sucesso!")

    def listar_clinica(self):
        if not self.__dao.get_all():
            self.__tela.mostra_mensagem("Nenhuma clínica cadastrada.")
            return
        self.__tela.mostra_clinicas([{
            "nome": clinica.nome,
            "cidade": clinica.cidade,
            "descricao": clinica.descricao,
            "horario_abertura": clinica.horario_abertura,
            "horario_fechamento": clinica.horario_fechamento,
            "profissionais": [p.nome for p in clinica.profissionais],
            "total_atendimentos": clinica.total_atendimentos(),
        } for clinica in self.__dao.get_all()])

    def abrir_tela(self):
        opcoes = {1: self.incluir_clinica, 2: self.alterar_clinica,
                  3: self.excluir_clinica, 4: self.listar_clinica,
                  5: self.vincular_profissional, 6: self.desvincular_profissional}
        while True:
            opcao = self.__tela.mostra_menu()
            if opcao == 0:
                return
            try:
                opcoes[opcao]()
            except OperacaoCanceladaException:
                pass
            except (JaCadastradoException, NaoEncontradoException,
                    OperacaoInvalidaException) as e:
                self.__tela.mostra_mensagem(f"Erro: {e}")

    def buscar_por_nome(self, nome: str) -> Clinica:
        clinica = self.__dao.get(nome.lower())
        if clinica is not None:
            return clinica
        raise NaoEncontradoException(f"Clínica {nome} não encontrada")

    def buscar_carregado(self, clinica: Clinica) -> Clinica:
        return self.__dao.get(clinica.nome.lower()) or clinica

    def salvar(self):
        self.__dao.salvar()

    def religar_referencias(self):
        """O pickle grava uma cópia de cada profissional dentro do arquivo das
        clínicas. Ao abrir o programa, troca essas cópias pelos objetos do
        ProfissionalDAO, para que uma alteração no profissional apareça também
        na clínica."""
        for clinica in self.__dao.get_all():
            clinica.profissionais[:] = [
                self.__controlador_profissional.buscar_carregado(profissional)
                for profissional in clinica.profissionais]

    def vincular_profissional(self):
        clinica = self.buscar_por_nome(self.__tela.pega_nome())
        profissional = self.__controlador_profissional.buscar_por_cpf(
            self.__tela.pega_cpf_profissional())
        clinica.adicionar_profissional(profissional)
        self.__dao.update(clinica)
        self.__tela.mostra_mensagem(f"{profissional.nome} vinculado à clínica {clinica.nome}!")

    def desvincular_profissional(self):
        clinica = self.buscar_por_nome(self.__tela.pega_nome())
        profissional = self.__controlador_profissional.buscar_por_cpf(
            self.__tela.pega_cpf_profissional())
        clinica.remover_profissional(profissional)
        self.__dao.update(clinica)
        self.__tela.mostra_mensagem(
            f"{profissional.nome} desvinculado da clínica {clinica.nome}!")

    def __valida_nome_livre(self, nome: str):
        if self.__dao.get(nome.lower()) is not None:
            raise JaCadastradoException(f"Já existe uma clínica com o nome {nome}")
