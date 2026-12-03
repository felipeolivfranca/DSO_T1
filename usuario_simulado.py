"""Simula uma pessoa usando as janelas do sistema.

Usado pelos testes automatizados e pelo modo com dados de exemplo
(`py main.py --exemplo`). As respostas passam pelas telas, controladores e DAOs
de verdade, com as mesmas validações de quem usa o programa; só a janela em si
não é desenhada.

Cada resposta da lista atende uma janela, na ordem em que elas abrem:
- número (int): botão clicado num menu;
- dict: campos preenchidos num formulário, seguido de "Gravar". Campos que
  não aparecem no dict ficam com o valor que a janela já mostrava;
- texto (str): o único campo de uma pergunta (CPF, nome, ID...), seguido de "Gravar";
- CANCELAR: clica em "Cancelar";
- FECHAR: fecha a janela no X;
- uma exceção (ex.: KeyboardInterrupt()): é lançada quando a janela abre.

Mensagens (popups) e tabelas não consomem respostas; ficam guardadas em
`mensagens` e `tabelas` para conferência, e os títulos das janelas em `janelas`.
"""
from unittest.mock import patch

import FreeSimpleGUI as sg

from limite.tela import Tela

CANCELAR = object()
FECHAR = object()


class RespostasAcabaram(EOFError):
    """Abriu uma janela e não havia mais resposta para ela."""


class UsuarioSimulado:
    def __init__(self, respostas: list = (), continuar_de_verdade: bool = False,
                 ao_terminar=None):
        """Se `continuar_de_verdade`, quando as respostas acabam as janelas voltam
        a ser mostradas para uma pessoa de verdade (usado pelos dados de exemplo);
        antes disso chama `ao_terminar(usuario)`, se informado."""
        self.__ao_terminar = ao_terminar
        self.__respostas = list(respostas)
        self.__continuar_de_verdade = continuar_de_verdade
        self.__open_original = Tela.open
        self.__patches = []
        self.mensagens = []
        self.janelas = []
        self.tabelas = []

    @property
    def respostas_restantes(self) -> int:
        return len(self.__respostas)

    def responder(self, *respostas):
        self.__respostas.extend(respostas)

    def texto_mensagens(self) -> str:
        return "\n".join(self.mensagens)

    def ultima_tabela(self) -> dict:
        return self.tabelas[-1]

    def __enter__(self):
        usuario = self
        self.__patches = [
            patch.object(Tela, "open", lambda tela, titulo, layout:
                         usuario.__abrir(tela, titulo, layout)),
            patch.object(Tela, "mostra_mensagem", lambda tela, mensagem:
                         usuario.__mensagem(tela, mensagem)),
            patch.object(Tela, "tabela", lambda tela, titulo, cabecalhos, linhas:
                         usuario.__tabela(tela, titulo, cabecalhos, linhas)),
        ]
        for p in self.__patches:
            p.start()
        return self

    def __exit__(self, *erro):
        self.parar()
        return False

    def parar(self):
        for p in self.__patches:
            p.stop()
        self.__patches = []

    def __abrir(self, tela, titulo, layout):
        if not self.__respostas:
            if self.__continuar_de_verdade:
                self.parar()
                if self.__ao_terminar:
                    self.__ao_terminar(self)
                return self.__open_original(tela, titulo, layout)
            raise RespostasAcabaram(f"Sem resposta para a janela '{titulo}'")
        resposta = self.__respostas.pop(0)
        self.janelas.append(titulo)
        if isinstance(resposta, BaseException):
            raise resposta
        botoes, campos = self.__componentes(layout)
        if resposta is CANCELAR:
            return "cancelar", {}
        if resposta is FECHAR:
            return sg.WIN_CLOSED, {}
        if isinstance(resposta, int) and not isinstance(resposta, bool):
            if resposta not in botoes:
                raise AssertionError(f"A janela '{titulo}' não tem o botão {resposta}")
            return resposta, {}
        if not isinstance(resposta, dict):
            resposta = {"valor": resposta}
        desconhecidos = set(resposta) - set(campos)
        if desconhecidos:
            raise AssertionError(f"A janela '{titulo}' não tem os campos {desconhecidos}")
        return "gravar", {**campos, **{chave: str(valor) for chave, valor in resposta.items()}}

    def __mensagem(self, tela, mensagem):
        self.mensagens.append(mensagem.strip())

    def __tabela(self, tela, titulo, cabecalhos, linhas):
        self.tabelas.append({"titulo": titulo, "cabecalhos": cabecalhos,
                             "linhas": [list(linha) for linha in linhas]})

    @staticmethod
    def __componentes(layout) -> tuple[set, dict]:
        """Botões (chaves) e campos de texto (chave -> valor mostrado) da janela."""
        botoes, campos = set(), {}
        for linha in layout:
            for elemento in linha:
                if isinstance(elemento, sg.Button):
                    botoes.add(elemento.Key)
                elif isinstance(elemento, sg.InputText):
                    campos[elemento.Key] = elemento.DefaultText or ""
        return botoes, campos
