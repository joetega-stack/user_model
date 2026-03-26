from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from routes import users_routes,tasks_routes,auth_routes
from db import Base,engine
Base.metadata.create_all(bind=engine)
# Base.metadata.drop_all(bind=engine)


app = FastAPI()
app.include_router(tasks_routes.router)
app.include_router(users_routes.router)
app.include_router(auth_routes.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def check_health(response: Response):
    response.status_code= 200
    return {"message": "Server is healthy"}

