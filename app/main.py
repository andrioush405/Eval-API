from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from strawberry.fastapi import GraphQLRouter

from .errors import NotFoundError
from .graphql_api import get_context, schema
from .rest import router as rest_router

app = FastAPI(title="Eval API", version="0.1.0")


@app.exception_handler(NotFoundError)
async def handle_not_found(_: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"error": exc.message})


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


app.include_router(rest_router)

graphql_router = GraphQLRouter(schema, context_getter=get_context)
app.include_router(graphql_router, prefix="/graphql")
