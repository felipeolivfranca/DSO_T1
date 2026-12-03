"""Testes dos controladores: cada teste "clica" e preenche as janelas com um
usuário simulado e confere as regras de negócio, as mensagens e as tabelas."""
import unittest
from decimal import Decimal
from unittest.mock import patch

from controle.controlador_paciente import ControladorPaciente
from controle.controlador_principal import ControladorPrincipal
from entidade.pagamento_cartao_credito import PagamentoCartaoCredito
from entidade.pagamento_pix import PagamentoPix
from excecoes.ja_cadastrado_exception import JaCadastradoException
from excecoes.nao_encontrado_exception import NaoEncontradoException
from excecoes.operacao_cancelada_exception import OperacaoCanceladaException
from excecoes.operacao_invalida_exception import OperacaoInvalidaException
from excecoes.pagamento_invalido_exception import PagamentoInvalidoException
from testes.auxiliares import (CPF_ANA, CPF_BETO, CPF_BIA, CPF_CAIO, CPF_JOAO,
                               DATA_ATENDIMENTO, Sistema, TesteComArquivos,
                               executar, executar_ate_sair)
from usuario_simulado import CANCELAR, FECHAR


class ControladorPacienteTest(TesteComArquivos):
    def setUp(self):
        super().setUp()
        self.sistema = Sistema()
        self.sistema.cadastrar_paciente("João", CPF_JOAO, "01/01/1990")
        self.controlador = self.sistema.pacientes

    def test_incluir(self):
        self.assertEqual(self.controlador.buscar_por_cpf(CPF_JOAO).nome, "João")

    def test_cpf_duplicado(self):
        with self.assertRaises(JaCadastradoException):
            self.sistema.cadastrar_paciente("Outro", CPF_JOAO, "01/01/2000")

    def test_alterar_mostra_os_dados_atuais(self):
        # Só o nome e o CPF são trocados; os outros campos ficam como a janela mostrou.
        executar(self.controlador.alterar_paciente,
                 [CPF_JOAO, {"nome": "João Silva", "cpf": CPF_CAIO}])
        paciente = self.controlador.buscar_por_cpf(CPF_CAIO)
        self.assertEqual(paciente.nome, "João Silva")
        self.assertEqual(paciente.celular, "48999990000")
        with self.assertRaises(NaoEncontradoException):
            self.controlador.buscar_por_cpf(CPF_JOAO)

    def test_alterar_para_cpf_de_outro_paciente(self):
        self.sistema.cadastrar_paciente("Bia", CPF_BIA, "21/10/2010")
        with self.assertRaises(JaCadastradoException):
            executar(self.controlador.alterar_paciente, [CPF_JOAO, {"cpf": CPF_BIA}])

    def test_excluir(self):
        executar(self.controlador.excluir_paciente, [CPF_JOAO])
        with self.assertRaises(NaoEncontradoException):
            self.controlador.buscar_por_cpf(CPF_JOAO)

    def test_listar(self):
        usuario = executar(self.controlador.listar_paciente)
        self.assertEqual(usuario.ultima_tabela()["linhas"][0][:2], ["João", CPF_JOAO])
        executar(self.controlador.excluir_paciente, [CPF_JOAO])
        self.assertIn("Nenhum paciente", executar(self.controlador.listar_paciente).texto_mensagens())

    def test_cancelar_formulario(self):
        with self.assertRaises(OperacaoCanceladaException):
            executar(self.controlador.incluir_paciente, [CANCELAR])

    def test_menu_mostra_erro_e_continua(self):
        usuario = executar(self.controlador.abrir_tela, [
            1, {"nome": "Outro", "celular": "1", "cpf": CPF_JOAO, "data_nascimento": "01/01/2000"},
            3, CPF_BIA,
            1, CANCELAR,
            0])
        self.assertIn("Já existe um paciente", usuario.texto_mensagens())
        self.assertIn("não encontrado", usuario.texto_mensagens())


class ControladorProfissionalTest(TesteComArquivos):
    def setUp(self):
        super().setUp()
        self.sistema = Sistema()
        self.sistema.cadastrar_profissional("Ana", CPF_ANA, "CRM1")
        self.controlador = self.sistema.profissionais

    def test_registro_duplicado_ignora_maiusculas(self):
        with self.assertRaises(JaCadastradoException):
            self.sistema.cadastrar_profissional("Beto", CPF_BETO, "crm1")

    def test_alterar_mantendo_o_proprio_registro(self):
        executar(self.controlador.alterar_profissional, [CPF_ANA, {"especialidade": "Pediatria"}])
        self.assertEqual(self.controlador.buscar_por_cpf(CPF_ANA).especialidade, "Pediatria")

    def test_excluir(self):
        executar(self.controlador.excluir_profissional, [CPF_ANA])
        with self.assertRaises(NaoEncontradoException):
            self.controlador.buscar_por_cpf(CPF_ANA)


class ControladorClinicaTest(TesteComArquivos):
    def setUp(self):
        super().setUp()
        self.sistema = Sistema().com_dados_basicos()
        self.controlador = self.sistema.clinicas

    def test_busca_ignora_maiusculas(self):
        self.assertEqual(self.controlador.buscar_por_nome("VIDA").nome, "Vida")

    def test_nome_duplicado(self):
        with self.assertRaises(JaCadastradoException):
            self.sistema.cadastrar_clinica("vida")

    def test_vincular_duas_vezes_e_desvincular(self):
        with self.assertRaises(JaCadastradoException):
            self.sistema.vincular("Vida", CPF_ANA)
        executar(self.controlador.desvincular_profissional, ["Vida", CPF_ANA])
        self.assertEqual(self.controlador.buscar_por_nome("Vida").profissionais, [])
        with self.assertRaises(NaoEncontradoException):
            executar(self.controlador.desvincular_profissional, ["Vida", CPF_ANA])

    def test_alterar(self):
        executar(self.controlador.alterar_clinica,
                 ["Vida", {"nome": "Vida Nova", "cidade": "Joinville"}])
        nova = self.controlador.buscar_por_nome("Vida Nova")
        self.assertEqual(nova.cidade, "Joinville")
        with self.assertRaises(NaoEncontradoException):
            self.controlador.buscar_por_nome("Vida")

    def test_nao_exclui_clinica_com_atendimentos(self):
        self.sistema.cadastrar_atendimento("Vida", CPF_JOAO)
        with self.assertRaises(OperacaoInvalidaException):
            executar(self.controlador.excluir_clinica, ["Vida"])

    def test_excluir(self):
        executar(self.controlador.excluir_clinica, ["Vida"])
        self.assertEqual(self.controlador.clinicas, [])

    def test_listar(self):
        linha = executar(self.controlador.listar_clinica).ultima_tabela()["linhas"][0]
        self.assertEqual(linha[0], "Vida")
        self.assertEqual(linha[3], "08:00 às 18:00")
        self.assertEqual(linha[4], "Ana")


class ControladorTipoAtendimentoTest(TesteComArquivos):
    def setUp(self):
        super().setUp()
        self.controlador = Sistema().tipos

    def test_tipos_iniciais(self):
        for descricao in ("consulta", "Exame", "RETORNO"):
            self.controlador.buscar_por_descricao(descricao)

    def test_incluir_duplicado(self):
        with self.assertRaises(JaCadastradoException):
            executar(self.controlador.incluir_tipo_atendimento, [{"descricao": "CONSULTA"}])

    def test_alterar_e_excluir(self):
        executar(self.controlador.alterar_tipo_atendimento, ["Retorno", {"descricao": "Revisão"}])
        self.assertEqual(self.controlador.buscar_por_descricao("revisão").descricao, "Revisão")
        executar(self.controlador.excluir_tipo_atendimento, ["Revisão"])
        with self.assertRaises(NaoEncontradoException):
            self.controlador.buscar_por_descricao("Revisão")


class ControladorAtendimentoTest(TesteComArquivos):
    def setUp(self):
        super().setUp()
        self.sistema = Sistema().com_dados_basicos()
        self.controlador = self.sistema.atendimentos

    def test_incluir(self):
        self.sistema.cadastrar_atendimento("Vida", CPF_JOAO)
        atendimento_1 = self.controlador.buscar_por_id(1)
        self.assertEqual(atendimento_1.paciente.nome, "João")
        self.assertIsNone(atendimento_1.responsavel)
        self.assertEqual(self.sistema.clinicas.buscar_por_nome("Vida").total_atendimentos(), 1)

    def test_ids_sao_sequenciais(self):
        self.sistema.cadastrar_atendimento("Vida", CPF_JOAO)
        self.sistema.cadastrar_atendimento("Vida", CPF_JOAO, inicio="10:00", fim="11:00")
        self.assertEqual(sorted(a.id for a in self.controlador.atendimentos), [1, 2])

    def test_profissional_nao_vinculado_a_clinica(self):
        self.sistema.cadastrar_profissional("Beto", CPF_BETO, "CRM2")
        with self.assertRaises(OperacaoInvalidaException):
            self.sistema.cadastrar_atendimento("Vida", CPF_JOAO, cpf_profissional=CPF_BETO)

    def test_fora_do_horario_da_clinica(self):
        with self.assertRaises(OperacaoInvalidaException):
            self.sistema.cadastrar_atendimento("Vida", CPF_JOAO, inicio="17:00", fim="19:00")

    def test_inicio_igual_ao_fim(self):
        with self.assertRaises(OperacaoInvalidaException):
            self.sistema.cadastrar_atendimento("Vida", CPF_JOAO, inicio="09:00", fim="09:00")

    def test_menor_com_responsavel_adulto(self):
        self.sistema.cadastrar_atendimento("Vida", CPF_BIA, responsavel=CPF_JOAO)
        self.assertEqual(self.controlador.buscar_por_id(1).responsavel.nome, "João")

    def test_responsavel_pode_ser_profissional(self):
        self.sistema.cadastrar_atendimento("Vida", CPF_BIA, responsavel=CPF_ANA)
        self.assertEqual(self.controlador.buscar_por_id(1).responsavel.nome, "Ana")

    def test_responsavel_menor_de_idade(self):
        with self.assertRaises(OperacaoInvalidaException):
            self.sistema.cadastrar_atendimento("Vida", CPF_BIA, responsavel=CPF_CAIO)

    def test_paciente_como_proprio_responsavel(self):
        with self.assertRaises(OperacaoInvalidaException):
            self.sistema.cadastrar_atendimento("Vida", CPF_BIA, responsavel=CPF_BIA)

    def test_responsavel_nao_cadastrado(self):
        with self.assertRaises(NaoEncontradoException):
            self.sistema.cadastrar_atendimento("Vida", CPF_BIA, responsavel="99999999999")

    def test_paciente_ou_tipo_inexistente(self):
        with self.assertRaises(NaoEncontradoException):
            self.sistema.cadastrar_atendimento("Vida", "99999999999")
        with self.assertRaises(NaoEncontradoException):
            self.sistema.cadastrar_atendimento("Vida", CPF_JOAO, tipo="Cirurgia")

    def test_cancelar_nao_gasta_id(self):
        with self.assertRaises(OperacaoCanceladaException):
            executar(self.controlador.incluir_atendimento, [CANCELAR])
        self.sistema.cadastrar_atendimento("Vida", CPF_JOAO)
        self.controlador.buscar_por_id(1)

    def test_alterar_trocando_de_clinica(self):
        self.sistema.cadastrar_clinica("Noite", "22:00", "06:00")
        self.sistema.vincular("Noite", CPF_ANA)
        self.sistema.cadastrar_atendimento("Vida", CPF_JOAO)
        executar(self.controlador.alterar_atendimento, ["1", {
            "clinica": "Noite", "horario_inicio": "23:00", "horario_fim": "01:00",
            "tipo": "Exame", "valor": "150"}])
        alterado = self.controlador.buscar_por_id(1)
        self.assertEqual(alterado.clinica.nome, "Noite")
        self.assertEqual(alterado.valor, Decimal("150"))
        self.assertEqual(alterado.paciente.nome, "João")
        self.assertEqual(self.sistema.clinicas.buscar_por_nome("Vida").total_atendimentos(), 0)
        self.assertEqual(self.sistema.clinicas.buscar_por_nome("Noite").total_atendimentos(), 1)

    def test_alterar_data_para_antes_de_um_pagamento(self):
        self.sistema.cadastrar_atendimento("Vida", CPF_JOAO)
        self.sistema.pagar_dinheiro(1, DATA_ATENDIMENTO, "50")
        with self.assertRaises(OperacaoInvalidaException):
            executar(self.controlador.alterar_atendimento, ["1", {"data": "19/10/2026"}])

    def test_excluir(self):
        self.sistema.cadastrar_atendimento("Vida", CPF_JOAO)
        executar(self.controlador.excluir_atendimento, ["1"])
        self.assertEqual(self.controlador.atendimentos, [])
        self.assertEqual(self.sistema.clinicas.buscar_por_nome("Vida").total_atendimentos(), 0)

    def test_nao_exclui_atendimento_com_pagamentos(self):
        self.sistema.cadastrar_atendimento("Vida", CPF_JOAO)
        self.sistema.pagar_dinheiro(1, DATA_ATENDIMENTO, "50")
        with self.assertRaises(OperacaoInvalidaException):
            executar(self.controlador.excluir_atendimento, ["1"])

    def test_listar(self):
        self.sistema.cadastrar_atendimento("Vida", CPF_BIA, responsavel=CPF_JOAO)
        tabela = executar(self.controlador.listar_atendimento).ultima_tabela()
        linha = dict(zip(tabela["cabecalhos"], tabela["linhas"][0]))
        self.assertEqual(linha["Responsável"], "João")
        self.assertEqual(linha["Horário"], "09:00 às 10:00")
        self.assertEqual(linha["Restante"], "R$ 100,00")


class ControladorProcedimentoTest(TesteComArquivos):
    def setUp(self):
        super().setUp()
        self.sistema = Sistema().com_dados_basicos()
        self.sistema.cadastrar_atendimento("Vida", CPF_JOAO)
        self.sistema.cadastrar_procedimento(1, "ECG", "50")
        self.controlador = self.sistema.procedimentos
        self.atendimento = self.sistema.atendimentos.buscar_por_id(1)

    def test_incluir(self):
        self.assertEqual(self.controlador.buscar_por_id(1).descricao, "ECG")
        self.assertEqual(self.atendimento.calcular_valor_total(), Decimal("150"))

    def test_incluir_em_atendimento_inexistente(self):
        with self.assertRaises(NaoEncontradoException):
            executar(self.controlador.incluir_procedimento, ["99"])

    def test_alterar(self):
        executar(self.controlador.alterar_procedimento,
                 ["1", {"descricao": "ECG completo", "custo": "70"}])
        self.assertEqual(self.atendimento.calcular_valor_total(), Decimal("170"))
        self.assertEqual(self.controlador.buscar_por_id(1).profissional.nome, "Ana")

    def test_excluir(self):
        executar(self.controlador.excluir_procedimento, ["1"])
        self.assertEqual(self.atendimento.procedimentos, [])
        with self.assertRaises(NaoEncontradoException):
            self.controlador.buscar_por_id(1)

    def test_listar(self):
        linha = executar(self.controlador.listar_procedimento).ultima_tabela()["linhas"][0]
        self.assertEqual(linha, [1, 1, "ECG", "R$ 50,00", "Ana"])


class ControladorPagamentoTest(TesteComArquivos):
    def setUp(self):
        super().setUp()
        self.sistema = Sistema().com_dados_basicos()
        self.sistema.cadastrar_atendimento("Vida", CPF_JOAO, valor="150")
        self.controlador = self.sistema.pagamentos
        self.atendimento = self.sistema.atendimentos.buscar_por_id(1)

    def pagar(self, forma, data, valor, *extras):
        return executar(self.controlador.incluir_pagamento, [
            forma, {"id_atendimento": 1, "data": data, "valor_pago": valor}, *extras])

    def test_pagamentos_parciais_nas_tres_formas(self):
        self.sistema.pagar_dinheiro(1, "18/10/2026", "50")
        self.pagar(2, "19/10/2026", "50", {"cpf_pagador": CPF_JOAO})
        usuario = self.pagar(3, DATA_ATENDIMENTO, "50",
                             {"numero_cartao": "123", "bandeira": "Visa"},
                             {"numero_cartao": "4111 1111 1111 1111"})
        self.assertIsInstance(self.controlador.buscar_por_id(2), PagamentoPix)
        cartao = self.controlador.buscar_por_id(3)
        self.assertIsInstance(cartao, PagamentoCartaoCredito)
        self.assertEqual(cartao.numero_cartao, "4111111111111111")
        self.assertTrue(self.atendimento.esta_quitado())
        self.assertIn("Número de cartão inválido", usuario.texto_mensagens())
        self.assertIn("Atendimento quitado", usuario.texto_mensagens())

    def test_cancelar_na_escolha_da_forma(self):
        with self.assertRaises(OperacaoCanceladaException):
            executar(self.controlador.incluir_pagamento, [0])
        with self.assertRaises(OperacaoCanceladaException):
            executar(self.controlador.incluir_pagamento, [FECHAR])

    def test_pagamento_depois_do_atendimento(self):
        with self.assertRaises(PagamentoInvalidoException):
            self.sistema.pagar_dinheiro(1, "21/10/2026", "50")

    def test_pagamento_maior_que_o_restante(self):
        with self.assertRaises(PagamentoInvalidoException):
            self.sistema.pagar_dinheiro(1, DATA_ATENDIMENTO, "150,01")

    def test_alterar_considera_o_valor_antigo(self):
        self.sistema.pagar_dinheiro(1, DATA_ATENDIMENTO, "100")
        executar(self.controlador.alterar_pagamento, ["1", {"valor_pago": "150"}])
        self.assertTrue(self.atendimento.esta_quitado())
        with self.assertRaises(PagamentoInvalidoException):
            executar(self.controlador.alterar_pagamento, ["1", {"valor_pago": "151"}])

    def test_alterar_dados_do_pix(self):
        self.pagar(2, DATA_ATENDIMENTO, "50", {"cpf_pagador": CPF_JOAO})
        executar(self.controlador.alterar_pagamento,
                 ["1", {"valor_pago": "60"}, {"cpf_pagador": CPF_BIA}])
        pagamento = self.controlador.buscar_por_id(1)
        self.assertEqual(pagamento.cpf_pagador, CPF_BIA)
        self.assertEqual(pagamento.valor_pago, Decimal("60"))

    def test_excluir_devolve_o_valor_ao_restante(self):
        self.sistema.pagar_dinheiro(1, DATA_ATENDIMENTO, "100")
        executar(self.controlador.excluir_pagamento, ["1"])
        self.assertEqual(self.atendimento.calcular_total_restante(), Decimal("150"))
        with self.assertRaises(NaoEncontradoException):
            self.controlador.buscar_por_id(1)

    def test_consultar_valor_restante(self):
        self.sistema.pagar_dinheiro(1, DATA_ATENDIMENTO, "40")
        usuario = executar(self.controlador.consultar_valor_restante, ["1"])
        self.assertIn("R$ 110,00", usuario.texto_mensagens())

    def test_listar(self):
        self.pagar(2, DATA_ATENDIMENTO, "50", {"cpf_pagador": CPF_JOAO})
        linha = executar(self.controlador.listar_pagamento).ultima_tabela()["linhas"][0]
        self.assertEqual(linha[2:], [1, "João", "20/10/2026", "R$ 50,00", "R$ 100,00"])


class ControladorRelatorioTest(TesteComArquivos):
    def setUp(self):
        super().setUp()
        self.sistema = Sistema().com_dados_basicos()
        self.controlador = self.sistema.relatorios

    def test_relatorios_sem_dados(self):
        for relatorio in (self.controlador.atendimentos_mais_caros_e_baratos,
                          self.controlador.procedimentos_mais_realizados,
                          self.controlador.procedimentos_mais_caros_e_baratos):
            with self.assertRaises(NaoEncontradoException):
                executar(relatorio)

    def test_relatorios(self):
        self.sistema.cadastrar_clinica("Noite", "22:00", "06:00")
        self.sistema.vincular("Noite", CPF_ANA)
        self.sistema.cadastrar_atendimento("Noite", CPF_JOAO, inicio="23:00", fim="00:00",
                                           valor="100")
        self.sistema.cadastrar_atendimento("Noite", CPF_JOAO, inicio="01:00", fim="02:00",
                                           valor="300")
        self.sistema.cadastrar_atendimento("Vida", CPF_JOAO, valor="200")
        self.sistema.cadastrar_procedimento(1, "ECG", "30")
        self.sistema.cadastrar_procedimento(2, "ecg", "40")
        self.sistema.cadastrar_procedimento(3, "Raio-X", "80,50")

        linhas = executar(self.controlador.clinicas_com_mais_atendimentos).ultima_tabela()["linhas"]
        self.assertEqual([linha[:2] for linha in linhas], [["1º", "Noite"], ["2º", "Vida"]])

        linhas = executar(self.controlador.atendimentos_mais_caros_e_baratos).ultima_tabela()["linhas"]
        self.assertEqual((linhas[0][0], linhas[0][1], linhas[0][5]), ("Mais caro", 2, "R$ 340,00"))
        self.assertEqual((linhas[1][0], linhas[1][1]), ("Mais barato", 1))

        linhas = executar(self.controlador.procedimentos_mais_realizados).ultima_tabela()["linhas"]
        self.assertEqual(linhas, [["1º", "ECG", 2], ["2º", "Raio-X", 1]])

        linhas = executar(self.controlador.procedimentos_mais_caros_e_baratos).ultima_tabela()["linhas"]
        self.assertEqual(linhas[0][:2], ["Mais caro", "3 - Raio-X"])
        self.assertEqual(linhas[1][:2], ["Mais barato", "1 - ECG"])

    def test_menu_mostra_aviso_sem_dados(self):
        usuario = executar(self.controlador.abrir_tela, [2, 0])
        self.assertIn("Não há dados para o relatório", usuario.texto_mensagens())


class ControladorPrincipalTest(TesteComArquivos):
    def test_sair_pelo_menu(self):
        codigo, usuario = executar_ate_sair(ControladorPrincipal().iniciar, [0])
        self.assertEqual(codigo, 0)
        self.assertIn("Sistema encerrado", usuario.texto_mensagens())

    def test_fechar_a_janela_principal_encerra(self):
        codigo, _ = executar_ate_sair(ControladorPrincipal().iniciar, [FECHAR])
        self.assertEqual(codigo, 0)

    def test_ctrl_c_encerra_o_sistema(self):
        codigo, _ = executar_ate_sair(ControladorPrincipal().iniciar, [KeyboardInterrupt()])
        self.assertEqual(codigo, 0)

    def test_navega_por_todos_os_menus(self):
        respostas = [1, 4, 0, 2, 4, 0, 3, 4, 0, 4, 4, 0, 5, 4, 0, 6, 4, 0, 7, 4, 0, 8, 1, 0, 0]
        codigo, usuario = executar_ate_sair(ControladorPrincipal().iniciar, respostas)
        self.assertEqual(codigo, 0)
        self.assertNotIn("Erro inesperado", usuario.texto_mensagens())
        for titulo in ("Pacientes", "Profissionais de saúde", "Clínicas", "Tipos de atendimento",
                       "Atendimentos", "Procedimentos", "Pagamentos", "Relatórios"):
            self.assertIn(titulo, usuario.janelas)

    def test_cancelar_volta_para_o_submenu(self):
        codigo, usuario = executar_ate_sair(ControladorPrincipal().iniciar,
                                            [5, 1, CANCELAR, 0, 0])
        self.assertEqual(codigo, 0)
        self.assertEqual(usuario.janelas.count("Atendimentos"), 2)

    def test_erro_inesperado_nao_derruba_o_sistema(self):
        with patch.object(ControladorPaciente, "abrir_tela",
                          side_effect=ZeroDivisionError("falha simulada")):
            codigo, usuario = executar_ate_sair(ControladorPrincipal().iniciar, [1, 0])
        self.assertEqual(codigo, 0)
        self.assertIn("Erro inesperado: falha simulada", usuario.texto_mensagens())


if __name__ == "__main__":
    unittest.main()
