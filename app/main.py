from fastapi import FastAPI

from app.routers import activities, buildings, organizations

app = FastAPI(
    title="Organization Directory API",
    description=(
        "REST API для справочника Организаций, Зданий и Деятельности.\n\n"
        "**Аутентификация**: передайте заголовок `X-API-Key` с вашим ключом."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(organizations.router)
app.include_router(buildings.router)
app.include_router(activities.router)


@app.get("/", tags=["Health"])
def health():
    return {"status": "ok"}
