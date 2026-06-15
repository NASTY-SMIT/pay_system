from fastapi import FastAPI

from app.routers import auth, users, admins, admin_users, webhook

app = FastAPI(title="Pay System", version="1.0.0")

app.include_router(auth.router)
# /users/me должен регистрироваться раньше /users/{user_id}
app.include_router(users.router)
app.include_router(admins.router)
app.include_router(admin_users.router)
app.include_router(webhook.router)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
