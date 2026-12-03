from abc import ABC, abstractmethod
from datetime import date, datetime, time
from decimal import Decimal, InvalidOperation

import FreeSimpleGUI as sg

from excecoes.operacao_cancelada_exception import OperacaoCanceladaException


class Tela(ABC):
    """Base das telas gráficas (FreeSimpleGUI).

    Cada tela monta uma janela, lê o botão clicado e os valores dos componentes
    e fecha a janela. As regras de negócio ficam nos controladores.
    """

    TEMA = "LightBlue2"

    def __init__(self):
        self.__window = None
        sg.theme(self.TEMA)

    # ---------- janela ----------
    def open(self, titulo: str, layout: list):
        self.close()
        self.__window = sg.Window(titulo, layout, modal=True, finalize=True,
                                  element_justification="left")
        return self.__window.read()

    def close(self):
        if self.__window is not None:
            self.__window.close()
            self.__window = None

    # ---------- componentes reutilizáveis ----------
    def menu(self, titulo: str, opcoes: list) -> int:
        """Mostra botões numerados. `opcoes` = [(numero, texto), ...].
        O botão 0 (Voltar/Sair) é o retorno de fechar a janela."""
        layout = [[sg.Text(titulo, font=("Helvetica", 16))]]
        for numero, texto in opcoes:
            if numero != 0:
                layout.append([sg.Button(texto, key=numero, size=(34, 1))])
        zero = dict(opcoes).get(0, "Voltar")
        layout.append([sg.Button(zero, key=0, size=(34, 1))])
        botao, _ = self.open(titulo, layout)
        self.close()
        return 0 if botao in (None, sg.WIN_CLOSED) else botao

    def formulario(self, titulo: str, campos: list, valores: dict = None) -> dict:
        """Mostra um formulário e devolve um dict já convertido e validado.

        `campos` = [(chave, rotulo, tipo), ...] com tipo em
        texto, cpf, data, hora, decimal, inteiro.
        O layout é montado de novo a cada tentativa, porque o FreeSimpleGUI
        não permite reaproveitar componentes de uma janela anterior.
        """
        valores = valores or {}
        conversores = {"texto": self.__le_texto, "cpf": self.__le_cpf,
                       "data": self.__le_data, "hora": self.__le_hora,
                       "decimal": self.__le_decimal, "inteiro": self.__le_inteiro}
        while True:
            layout = self.__monta_layout_formulario(titulo, campos, valores)
            botao, lidos = self.open(titulo, layout)
            if botao != "gravar":
                self.close()
                raise OperacaoCanceladaException()
            try:
                resultado = {chave: conversores[tipo](lidos[chave], rotulo)
                             for chave, rotulo, tipo in campos}
            except ValueError as erro:
                self.mostra_mensagem(str(erro))
                valores = lidos
                continue
            self.close()
            return resultado

    def __monta_layout_formulario(self, titulo: str, campos: list, valores: dict) -> list:
        dicas = {"data": "dd/mm/aaaa", "hora": "hh:mm"}
        layout = [[sg.Text(titulo, font=("Helvetica", 14))]]
        for chave, rotulo, tipo in campos:
            sufixo = f" ({dicas[tipo]})" if tipo in dicas else ""
            layout.append([sg.Text(rotulo + sufixo, size=(28, 1)),
                           sg.InputText(valores.get(chave, ""), key=chave, size=(30, 1))])
        layout.append([sg.Button("Gravar", key="gravar"),
                       sg.Button("Cancelar", key="cancelar")])
        return layout

    def pergunta(self, titulo: str, rotulo: str, tipo: str = "texto"):
        """Formulário de um único campo (usado por pega_cpf, pega_nome...)."""
        return self.formulario(titulo, [("valor", rotulo, tipo)])["valor"]

    def tabela(self, titulo: str, cabecalhos: list, linhas: list):
        layout = [[sg.Text(titulo, font=("Helvetica", 14))],
                  [sg.Table(values=linhas, headings=cabecalhos, key="tabela",
                            auto_size_columns=True, justification="left",
                            num_rows=min(max(len(linhas), 3), 15),
                            expand_x=True, hide_vertical_scroll=len(linhas) <= 15)],
                  [sg.Button("Fechar", key="fechar")]]
        self.open(titulo, layout)
        self.close()

    def mostra_mensagem(self, mensagem: str):
        sg.popup(mensagem.strip(), title="Atendimento em Clínicas", modal=True)

    # ---------- leitura (compatíveis com as telas ainda em modo console) ----------
    def le_num_inteiro(self, mensagem: str, validos: list = None) -> int:
        while True:
            try:
                valor = self.pergunta("Informe o valor", mensagem.strip(), "inteiro")
                if validos and valor not in validos:
                    raise ValueError(f"Valores válidos: {', '.join(str(v) for v in validos)}")
                return valor
            except ValueError as erro:
                self.mostra_mensagem(str(erro))

    def le_texto(self, mensagem: str) -> str:
        return self.pergunta("Informe o valor", mensagem.strip(), "texto")

    def le_valor_decimal(self, mensagem: str) -> Decimal:
        return self.pergunta("Informe o valor", mensagem.strip(), "decimal")

    def le_data(self, mensagem: str) -> date:
        return self.pergunta("Informe o valor", mensagem.strip().split(" (")[0], "data")

    def le_hora(self, mensagem: str) -> time:
        return self.pergunta("Informe o valor", mensagem.strip().split(" (")[0], "hora")

    def le_cpf(self, mensagem: str) -> str:
        return self.pergunta("Informe o valor", mensagem.strip(), "cpf")

    # ---------- formatação ----------
    def formata_data(self, data: date) -> str:
        return data.strftime("%d/%m/%Y")

    def formata_hora(self, horario: time) -> str:
        return horario.strftime("%H:%M")

    def formata_valor(self, valor: Decimal) -> str:
        return "R$ " + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    # ---------- conversores com validação ----------
    def __le_texto(self, bruto: str, rotulo: str) -> str:
        texto = bruto.strip()
        if not texto:
            raise ValueError(f"O campo '{rotulo}' não pode ficar vazio.")
        return texto

    def __le_cpf(self, bruto: str, rotulo: str) -> str:
        cpf = bruto.strip().replace(".", "").replace("-", "")
        if not (cpf.isdigit() and len(cpf) == 11):
            raise ValueError("CPF inválido! Digite os 11 números do CPF.")
        return cpf

    def __le_data(self, bruto: str, rotulo: str) -> date:
        try:
            return datetime.strptime(bruto.strip(), "%d/%m/%Y").date()
        except ValueError:
            raise ValueError("Data inválida! Use o formato dd/mm/aaaa.")

    def __le_hora(self, bruto: str, rotulo: str) -> time:
        try:
            return datetime.strptime(bruto.strip(), "%H:%M").time()
        except ValueError:
            raise ValueError("Horário inválido! Use o formato hh:mm.")

    def __le_decimal(self, bruto: str, rotulo: str) -> Decimal:
        try:
            valor = Decimal(bruto.strip().replace(",", "."))
            if not valor.is_finite() or valor < 0:
                raise ValueError
            return valor
        except (InvalidOperation, ValueError):
            raise ValueError("Valor incorreto! Digite um número maior ou igual a zero (ex.: 150,00).")

    def __le_inteiro(self, bruto: str, rotulo: str) -> int:
        try:
            return int(bruto.strip())
        except ValueError:
            raise ValueError("Valor incorreto! Digite um número inteiro válido.")

    @abstractmethod
    def mostra_menu(self) -> int:
        pass
