from fastapi import APIRouter, Depends
from starlette.responses import StreamingResponse

from app.api.dependencies import get_query_service
from app.api.schemas.query_schema import QuerySchema
from app.services.query_service import QueryService

query_router = APIRouter(tags=["问数提问"])


@query_router.post("/api/query")
async def query(query_schema: QuerySchema,query_service:QueryService = Depends(get_query_service)):
    # 调用业务层
    # query_service = QueryService()
    # 返回SSE流式响应（text/event-stream为SSE协议标准媒体类型）
    return StreamingResponse(query_service.query_answer(query_schema.query), media_type="text/event-stream")
