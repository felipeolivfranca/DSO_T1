import os
import pickle
from abc import ABC, abstractmethod


class DAO(ABC):
    """DAO abstrato: guarda os objetos de uma entidade em um arquivo pickle.

    Os objetos ficam num dicionário em memória (cache) indexado por uma chave
    (CPF, nome, id...). Toda alteração grava o arquivo de novo, então os dados
    continuam lá quando o programa é fechado e aberto.

    O arquivo também guarda o próximo id da entidade, para que os ids de
    Atendimento, Procedimento e Pagamento não reiniciem em 1.
    """

    PASTA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dados")

    @abstractmethod
    def __init__(self, nome_arquivo: str):
        self.__datasource = os.path.join(self.PASTA, nome_arquivo)
        self.__cache = {}
        self.__proximo_id = 1
        try:
            self.__load()
        except FileNotFoundError:
            self.__dump()

    def __dump(self):
        os.makedirs(os.path.dirname(self.__datasource), exist_ok=True)
        with open(self.__datasource, "wb") as arquivo:
            pickle.dump({"objetos": self.__cache, "proximo_id": self.__proximo_id}, arquivo)

    def __load(self):
        with open(self.__datasource, "rb") as arquivo:
            dados = pickle.load(arquivo)
        self.__cache = dados["objetos"]
        self.__proximo_id = dados["proximo_id"]

    def add(self, key, obj):
        self.__cache[key] = obj
        self.__dump()

    def update(self, key, obj):
        if key in self.__cache:
            self.__cache[key] = obj
            self.__dump()

    def get(self, key):
        return self.__cache.get(key)

    def remove(self, key):
        if self.__cache.pop(key, None) is not None:
            self.__dump()

    def get_all(self) -> list:
        return list(self.__cache.values())

    def gerar_id(self) -> int:
        """Devolve um id novo e já grava o contador no arquivo."""
        novo_id = self.__proximo_id
        self.__proximo_id += 1
        self.__dump()
        return novo_id

    def salvar(self):
        """Grava o arquivo de novo (usado depois de alterar um objeto já guardado)."""
        self.__dump()
