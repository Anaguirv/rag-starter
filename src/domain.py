from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional, Any

@dataclass
class Doc:
    id: str
    title: str
    text: str
    meta: Optional[Dict[str, Any]] = None

class IVectorStore(ABC):
    @abstractmethod
    def index(self, docs: List[Doc]) -> None: ...
    @abstractmethod
    def search(self, query: str, k: int = 3) -> List[Tuple[Doc, float]]: ...

class IRAGService(ABC):
    @abstractmethod
    def answer(self, question: str, k: int = 4, threshold: float = 0.12) -> Dict[str, Any]: ...
