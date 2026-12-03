from datetime import date

from controle.controlador_atendimento import ControladorAtendimento
from entidade.atendimento import Atendimento
from entidade.pagamento import Pagamento
from entidade.pagamento_cartao_credito import PagamentoCartaoCredito
from entidade.pagamento_dinheiro import PagamentoDinheiro
from entidade.pagamento_pix import PagamentoPix
from excecoes.ja_cadastrado_exception import JaCadastradoException
from excecoes.nao_encontrado_exception import NaoEncontradoException
from excecoes.operacao_cancelada_exception import OperacaoCanceladaException
from excecoes.pagamento_invalido_exception import PagamentoInvalidoException
from limite.tela_pagamento import TelaPagamento
from persistencia.pagamento_dao import PagamentoDAO


class ControladorPagamento:
    def __init__(self, controlador_atendimento: ControladorAtendimento):
        self.__dao = PagamentoDAO()
        self.__tela = TelaPagamento()
        self.__controlador_atendimento = controlador_atendimento

    def incluir_pagamento(self):
        forma = self.__tela.pega_forma()
        dados = self.__tela.pega_dados_pagamento()
        atendimento = self.__controlador_atendimento.buscar_por_id(dados["id_atendimento"])
        self.validar_data_pagamento(dados["data"], atendimento)
        extras = ()
        if forma == TelaPagamento.PIX:
            extras = (self.__tela.pega_dados_pix()["cpf_pagador"],)
        elif forma == TelaPagamento.CARTAO:
            cartao = self.__tela.pega_dados_cartao()
            extras = (cartao["numero_cartao"], cartao["bandeira"])
        # O id só é gerado depois de todos os dados lidos, para não "gastar" ids
        # quando o usuário cancela no meio do cadastro.
        argumentos = (self.__dao.gerar_id(), dados["data"], atendimento, atendimento.paciente,
                      dados["valor_pago"], *extras)
        if forma == TelaPagamento.PIX:
            pagamento = PagamentoPix(*argumentos)
        elif forma == TelaPagamento.CARTAO:
            pagamento = PagamentoCartaoCredito(*argumentos)
        else:
            pagamento = PagamentoDinheiro(*argumentos)
        atendimento.adicionar_pagamento(pagamento)
        self.__dao.add(pagamento)
        self.__controlador_atendimento.salvar()
        self.__tela.mostra_mensagem(f"Pagamento {pagamento.id} registrado com sucesso!")
        self.__tela.mostra_valor_restante(pagamento.calcular_valor_restante())

    def alterar_pagamento(self):
        pagamento = self.buscar_por_id(self.__tela.pega_id())
        dados = self.__tela.pega_dados_pagamento(com_atendimento=False, dados_atuais={
            "data": pagamento.data, "valor_pago": pagamento.valor_pago})
        atendimento = pagamento.atendimento
        self.validar_data_pagamento(dados["data"], atendimento)
        disponivel = atendimento.calcular_total_restante() + pagamento.valor_pago
        if dados["valor_pago"] <= 0:
            raise PagamentoInvalidoException("O valor pago deve ser maior que zero")
        if dados["valor_pago"] > disponivel:
            raise PagamentoInvalidoException(f"O valor pago excede o restante ({disponivel})")
        if isinstance(pagamento, PagamentoPix):
            pagamento.cpf_pagador = self.__tela.pega_dados_pix(
                {"cpf_pagador": pagamento.cpf_pagador})["cpf_pagador"]
        elif isinstance(pagamento, PagamentoCartaoCredito):
            cartao = self.__tela.pega_dados_cartao({"numero_cartao": pagamento.numero_cartao,
                                                    "bandeira": pagamento.bandeira})
            pagamento.numero_cartao = cartao["numero_cartao"]
            pagamento.bandeira = cartao["bandeira"]
        pagamento.data = dados["data"]
        pagamento.valor_pago = dados["valor_pago"]
        self.__dao.update(pagamento)
        self.__controlador_atendimento.salvar()
        self.__tela.mostra_mensagem("Pagamento alterado com sucesso!")
        self.__tela.mostra_valor_restante(pagamento.calcular_valor_restante())

    def excluir_pagamento(self):
        pagamento = self.buscar_por_id(self.__tela.pega_id())
        pagamento.atendimento.remover_pagamento(pagamento)
        self.__dao.remove(pagamento.id)
        self.__controlador_atendimento.salvar()
        self.__tela.mostra_mensagem("Pagamento excluído com sucesso!")

    def listar_pagamento(self):
        pagamentos = self.__dao.get_all()
        if not pagamentos:
            self.__tela.mostra_mensagem("Nenhum pagamento registrado.")
            return
        self.__tela.mostra_pagamentos([{
            "id": pagamento.id,
            "forma": pagamento.descrever_forma(),
            "id_atendimento": pagamento.atendimento.id,
            "paciente": pagamento.paciente.nome,
            "data": pagamento.data,
            "valor_pago": pagamento.valor_pago,
            "restante": pagamento.calcular_valor_restante(),
        } for pagamento in sorted(pagamentos, key=lambda p: p.id)])

    def abrir_tela(self):
        opcoes = {1: self.incluir_pagamento, 2: self.alterar_pagamento,
                  3: self.excluir_pagamento, 4: self.listar_pagamento,
                  5: self.consultar_valor_restante}
        while True:
            opcao = self.__tela.mostra_menu()
            if opcao == 0:
                return
            try:
                opcoes[opcao]()
            except OperacaoCanceladaException:
                pass
            except (JaCadastradoException, NaoEncontradoException,
                    PagamentoInvalidoException) as e:
                self.__tela.mostra_mensagem(f"Erro: {e}")

    def buscar_por_id(self, id: int) -> Pagamento:
        pagamento = self.__dao.get(id)
        if pagamento is not None:
            return pagamento
        raise NaoEncontradoException(f"Pagamento {id} não encontrado")

    def consultar_valor_restante(self):
        atendimento = self.__controlador_atendimento.buscar_por_id(
            self.__tela.pega_id("ID do atendimento"))
        self.__tela.mostra_valor_restante(atendimento.calcular_total_restante())

    def validar_data_pagamento(self, data: date, atendimento: Atendimento):
        if data > atendimento.data:
            raise PagamentoInvalidoException(
                "O pagamento deve ser realizado até a data do atendimento "
                f"({atendimento.data.strftime('%d/%m/%Y')})")

    def salvar(self):
        self.__dao.salvar()

    def religar_referencias(self):
        """O PagamentoDAO e o arquivo dos atendimentos guardam cópias um do outro.
        Ao abrir o programa, cada pagamento volta a apontar para o atendimento do
        AtendimentoDAO, e a lista de pagamentos do atendimento passa a usar os
        objetos do PagamentoDAO."""
        for pagamento in self.__dao.get_all():
            try:
                atendimento = self.__controlador_atendimento.buscar_por_id(
                    pagamento.atendimento.id)
            except NaoEncontradoException:
                continue
            pagamento.atendimento = atendimento
            if pagamento.paciente.cpf == atendimento.paciente.cpf:
                pagamento.paciente = atendimento.paciente
        for atendimento in self.__controlador_atendimento.atendimentos:
            atendimento.pagamentos[:] = [self.__dao.get(p.id) or p
                                         for p in atendimento.pagamentos]
