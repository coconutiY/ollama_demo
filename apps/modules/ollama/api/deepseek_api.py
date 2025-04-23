import httpx
import json
from fastapi import HTTPException, status, APIRouter
from starlette.responses import StreamingResponse, JSONResponse
from application.setting import OLLAMA_API_URL_LOCAL
from apps.modules.ollama.params.ollama import OllamaForm

app = APIRouter()


@app.post("/v1/chat/completions", summary="调用模型")
async def ollama_chat(data: OllamaForm):
    """
    Ollama 文本生成接口
    - 支持流式和非流式输出
    - 模型列表：通过 `ollama list` 查看本地已下载模型
    """

    try:
        # 构造 Ollama 请求参数
        payload = {
            "model": data.model,
            "prompt": data.prompt,
            "stream": data.stream,
            "options": {
                "temperature": data.temperature,
                "num_predict": data.max_tokens
            }
        }

        # 流式响应处理
        if data.stream:
            async def generate():
                async with httpx.AsyncClient() as client:
                    async with client.stream(
                            "POST",
                            OLLAMA_API_URL_LOCAL,
                            json=payload,
                            timeout=30.0
                    ) as response:
                        response.raise_for_status()
                        async for chunk in response.aiter_lines():
                            # 确保每个chunk是有效的JSON
                            try:
                                # 尝试解析JSON以验证格式
                                if chunk.strip():  # 忽略空行
                                    json.loads(chunk)
                                yield f"data: {chunk}\n\n"
                            except json.JSONDecodeError as e:
                                print(f"跳过无效的JSON: {chunk}, 错误: {str(e)}")
                                # 可选: 发送错误信息给客户端
                                # yield f"data: {{\"error\": \"无效的JSON响应\"}}\n\n"
                                continue

            return StreamingResponse(
                generate(),
                media_type="text/event-stream",
                headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
            )

        # 非流式响应
        else:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    OLLAMA_API_URL_LOCAL,
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                
                # 确保响应是有效的JSON
                try:
                    result = response.json()
                    return {"response": result}
                except json.JSONDecodeError:
                    # 记录错误的响应内容
                    error_text = response.text[:200] + "..." if len(response.text) > 200 else response.text
                    print(f"Ollama 返回了无效的JSON响应: {error_text}")
                    return JSONResponse(
                        content={"error": "服务返回了无效的JSON响应"},
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
                    )

    except httpx.ConnectTimeout:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="连接 Ollama 服务超时，请检查服务是否正常运行"
        )
    except httpx.ConnectError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Ollama 服务未启动，请运行 `ollama serve`"
        )
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ollama 错误: {e.response.text}"
        )
    except Exception as e:
        print(f"未预期的错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"服务错误: {str(e)}"
        )