from pydantic import BaseModel, Field
from typing import Dict
import uuid

class Passageiro(BaseModel):
    nome: str
    telefone: str

class Motorista(BaseModel):
    nome: str
    nota: float

class CorridaIn(BaseModel):
    passageiro: Passageiro
    motorista: Motorista
    origem: str
    destino: str
    valor_corrida: float
    forma_pagamento: str

class CorridaDB(CorridaIn):
    id_corrida: str = Field(default_factory=lambda: uuid.uuid4().hex)

    def to_mongo(self):
        return self.dict()
