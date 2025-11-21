import os
from fastapi import FastAPI, BackgroundTasks, HTTPException
from pydantic import BaseModel, Field
import uuid
from typing import List, Dict
from src.database.mongo_client import get_db
from src.database import redis_client
from src.models.corrida_model import CorridaIn, CorridaDB
from src import producer

app = FastAPI(title='TransFlow')

@app.post('/corridas', status_code=201)
async def create_corrida(corrida: CorridaIn, background_tasks: BackgroundTasks):
    cdb = CorridaDB(**corrida.dict())
    # publish event to RabbitMQ in background
    background_tasks.add_task(producer.publish_corrida, cdb.to_mongo())
    return cdb.to_mongo()

@app.get('/corridas')
async def list_corridas():
    db = get_db()
    rows = []
    async for r in db['corridas'].find():
        rows.append(r)
    return rows

@app.get('/corridas/{forma_pagamento}')
async def filter_corridas(forma_pagamento: str):
    db = get_db()
    rows = []
    async for r in db['corridas'].find({'forma_pagamento': forma_pagamento}):
        rows.append(r)
    return rows

@app.get('/saldo/{motorista}')
async def get_saldo(motorista: str):
    r = get_redis()
    key = f"saldo:{motorista.lower()}"
    val = await r.get(key)
    if val is None:
        raise HTTPException(status_code=404, detail='Motorista não encontrado')
    return {"motorista": motorista, "saldo": float(val)}
