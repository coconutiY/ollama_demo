"""
 短信接口
"""

from redis.asyncio import Redis
from fastapi import Depends

from apps.modules.system.api import system_app as app
from apps.modules.auth.dal import UserDal
from apps.modules.auth.utils.current import OpenAuth
from apps.modules.auth.utils.validation import Auth
from core.database import redis_getter
from utils.response import ErrorResponse, SuccessResponse
from utils.sms.code import CodeSMS


@app.post("/sms/send", summary="发送短信验证码（阿里云服务）")
async def sms_send(telephone: str, rd: Redis = Depends(redis_getter), auth: Auth = Depends(OpenAuth())):
    user = await UserDal(auth.db).get_data(telephone=telephone, v_return_none=True)
    if not user:
        return ErrorResponse("手机号不存在！")
    sms = CodeSMS(telephone, rd)
    return SuccessResponse(await sms.main_async())