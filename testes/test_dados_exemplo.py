"""Testes do modo com dados de exemplo (py main.py --exemplo)."""
import os
import unittest

import dados_exemplo
from controle.controlador_principal import ControladorPrincipal
from persistencia.dao import DAO
from testes.auxiliares import TesteComArquivos, executar_ate_sair


class DadosExemploTest(TesteComArquivos):
    def carregar(self):
        """Faz o mesmo que main.py --exemplo e sai pelo menu depois dos dados."""
        usuario = dados_exemplo.ativar(mostrar_resumo_ao_terminar=False)
        try:
            usuario.responder(0)
            with self.assertRaises(SystemExit):
                ControladorPrincipal().iniciar()
        finally:
            usuario.parar()
        return usuario

    def test_carrega_sem_erros(self):
        usuario = self.carregar()
        erros = [m for m in usuario.mensagens if m.startswith("Erro")]
        self.assertEqual(erros, [])
        self.assertEqual(usuario.respostas_restantes, 0)

    def test_apaga_os_dados_anteriores(self):
        self.carregar()
        self.carregar()   # na segunda vez não pode dar "já cadastrado"
        sistema = ControladorPrincipal()
        atendimentos = sistema._ControladorPrincipal__controlador_atendimento.atendimentos
        self.assertEqual(len(atendimentos), len(dados_exemplo.ATENDIMENTOS))

    def test_dados_ficam_salvos_e_os_relatorios_funcionam(self):
        self.carregar()
        for arquivo in ("pacientes.pkl", "atendimentos.pkl", "pagamentos.pkl"):
            self.assertTrue(os.path.exists(os.path.join(DAO.PASTA, arquivo)))
        codigo, usuario = executar_ate_sair(ControladorPrincipal().iniciar,
                                            [8, 1, 2, 3, 4, 0, 0])
        self.assertEqual(codigo, 0)
        ranking_clinicas, extremos, ranking_procedimentos, _ = usuario.tabelas
        self.assertEqual(len(ranking_clinicas["linhas"]), len(dados_exemplo.CLINICAS))
        self.assertEqual(extremos["linhas"][0][0], "Mais caro")
        self.assertEqual(ranking_procedimentos["linhas"][0][2], 2)


if __name__ == "__main__":
    unittest.main()
