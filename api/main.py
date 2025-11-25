from fastapi import FastAPI
from api.routers.carteira_router import router as carteiras_router
from api.routers.saldo_router import router as saldo_router
from api.routers.transacao_router import router as transacao_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="Carteira Digital API",
        version="1.0.0",
        description="API educacional de carteira digital com SQL puro e FastAPI.",
    )

    app.include_router(carteiras_router)
    app.include_router(saldo_router)
    app.include_router(transacao_router)

    return app


app = create_app()


