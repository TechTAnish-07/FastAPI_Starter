from fastapi import FastAPI
from enum import StrEnum
app = FastAPI()
class ModelName(StrEnum):
    name = "Tanish"
    rollnumber = "231161"


@app.get("/")
async def root():
    return {"msg" : "hello fast"}
@app.get("/model/{model_name}")
async def get_model(model_name: ModelName):
    return {"model_name" : ModelName.rollnumber }
