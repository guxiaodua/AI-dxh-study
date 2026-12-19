from abc import ABC, abstractmethod
from typing import Optional
from langchain_core.embeddings import Embeddings
from langchain_openai import ChatOpenAI
from langchain_community.embeddings import DashScopeEmbeddings
from utils.config_handler import rag_config


class BaseModelFactory(ABC):
    @abstractmethod
    def generator(self) -> Optional[Embeddings | ChatOpenAI]:
        pass


class ChatModelFactory(BaseModelFactory):
    def generator(self) -> Optional[ChatOpenAI]:
        return ChatOpenAI(
            model=rag_config["chat_model_name"],
            api_key=rag_config["maas_api_key"],
            openai_api_base=rag_config["maas_base_url"]
        )


class EmbeddingsFactory(BaseModelFactory):
    def generator(self) -> Optional[Embeddings]:
        return DashScopeEmbeddings(
            model=rag_config["embedding_model_name"],
            dashscope_api_key=rag_config["dashscope_api_key"],
        )


chat_model = ChatModelFactory().generator()
embed_model = EmbeddingsFactory().generator()
