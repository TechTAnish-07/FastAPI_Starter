from fastapi import FastAPI
app = FastAPI()

@app.get("/")
async def root():
    return {"msg" : "hello fast"}
@app.get("/user/me")
async def return_user():
    return {"msg" : "my id"}
@app.get("/user/{user_id}")
async def return_user1(user_id :int):
    return {"msg" : user_id}
