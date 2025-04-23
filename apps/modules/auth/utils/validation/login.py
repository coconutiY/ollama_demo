#!/usr/bin/python
# -*- coding: utf-8 -*-
# @version        : 1.0
# @File           : login.py
# @IDE            : PyCharm
# @desc           : 登录验证装饰器

from fastapi import Request
from pydantic import BaseModel, field_validator
from sqlalchemy.ext.asyncio import AsyncSession
import time
from datetime import datetime
from typing import List, Optional, Dict, Any

from apps.modules.auth.dal.user import UserDal
from utils.wx.oauth import WXOAuth
from core.database import redis_getter
from core.validator import vali_telephone
from utils.count import Count
from apps.modules.auth.utils.auth_deps import get_user_dal

from application.setting import DEFAULT_AUTH_ERROR_MAX_NUMBER, DEMO, REDIS_DB_ENABLE
from apps.modules.auth import schemas


class LoginForm(BaseModel):
    telephone: str
    password: str
    method: str = '0'  # 认证方式，0：密码登录，1：短信登录，2：微信一键登录
    platform: str = '0'  # 登录平台，0：PC端管理系统，1：移动端管理系统

    # 重用验证器：https://docs.pydantic.dev/dev-v2/usage/validators/#reuse-validators
    normalize_telephone = field_validator('telephone')(vali_telephone)


class WXLoginForm(BaseModel):
    telephone: str | None = None
    code: str
    method: str = '2'  # 认证方式，0：密码登录，1：短信登录，2：微信一键登录
    platform: str = '1'  # 登录平台，0：PC端管理系统，1：移动端管理系统


class LoginResult(BaseModel):
    status: bool | None = False
    user: schemas.UserPasswordOut | None = None
    msg: str | None = None

    class Config:
        arbitrary_types_allowed = True


class LoginValidation:

    """
    验证用户登录时提交的数据是否有效
    """

    def __init__(self, func):
        self.func = func

    async def __call__(self, data: LoginForm, db: AsyncSession, request: Request) -> LoginResult:
        self.result = LoginResult()
        if data.platform not in ["0", "1"] or data.method not in ["0", "1"]:
            self.result.msg = "无效参数"
            return self.result
        user = await UserDal(db).get_data(telephone=data.telephone, v_return_none=True)
        if not user:
            self.result.msg = "该手机号不存在！"
            return self.result

        result = await self.func(self, data=data, user=user, request=request)

        if REDIS_DB_ENABLE:
            count_key = f"{data.telephone}_password_auth" if data.method == '0' else f"{data.telephone}_sms_auth"
            count = Count(redis_getter(request), count_key)
        else:
            count = None

        if not result.status:
            self.result.msg = result.msg
            if not DEMO and count:
                number = await count.add(ex=86400)
                if number >= DEFAULT_AUTH_ERROR_MAX_NUMBER:
                    await count.reset()
                    # 如果等于最大次数，那么就将用户 is_active=False
                    user.is_active = False
                    await db.flush()
        elif not user.is_active:
            self.result.msg = "此手机号已被冻结！"
        elif data.platform in ["0", "1"] and not user.is_staff:
            self.result.msg = "此手机号无权限！"
        else:
            if not DEMO and count:
                await count.delete()
            self.result.msg = "OK"
            self.result.status = True
            self.result.user = schemas.UserPasswordOut.model_validate(user)
            await UserDal(db).update_login_info(user, request.client.host)
        return self.result

    @classmethod
    async def telephone_login(cls, form: LoginForm, request: Request, db: AsyncSession, user_id: int = None) -> LoginResult:
        """
        手机号密码登录
        :param form:
        :param request:
        :param db:
        :param user_id:
        :return:
        """
        telephone = form.telephone
        password = form.password
        
        # 使用auth_deps中的函数获取UserDal实例
        user_dal = await get_user_dal(db)
        
        if user_id:
            # 管理员重置，密码是明文，需要加密
            from apps.modules.auth.models import User
            user = await user_dal.get_data(id=user_id, is_active=True, v_return_none=True)
            if not user:
                return None
            User.validate_password(form.password, user.password)
        else:
            # 普通登录
            user = await user_dal.get_data(telephone=telephone, v_return_none=True)
            if not user:
                return None
            # 验证密码是否正确
            check_pwd = user.verify_password(password)
            if not check_pwd:
                return None
        # 获取用户登录信息
        return await cls.user_login_info(user, request, user_dal)

    @classmethod
    async def wx_login(cls, form: WXLoginForm, request: Request, db: AsyncSession, redis) -> Optional[LoginResult]:
        """
        微信登录
        :param form:
        :param request:
        :param db:
        :param redis:
        :return:
        """
        from apps.modules.auth.models import User
        
        # 使用auth_deps中的函数获取UserDal实例
        user_dal = await get_user_dal(db)
        
        wx = WXOAuth(redis, 1)
        openid = await wx.parsing_openid(form.code)
        if not openid:
            raise ValueError("无法获取微信授权信息！")
        user = await user_dal.get_data(is_active=True, wx_public_openid=openid, v_return_none=True)
        if not user:
            return None
        # 获取用户登录信息
        return await cls.user_login_info(user, request, user_dal)

    @classmethod
    async def user_login_info(cls, user, request, user_dal) -> LoginResult:
        """
        获取用户登录信息，生成token等信息
        :param user: 用户对象
        :param request: 请求对象
        :param user_dal: 用户数据访问层对象
        :return:
        """
        from core.auth.token import UserToken
        
        # 更新用户登录信息
        await user_dal.update_login_info(user, cls.get_request_ip(request))
        # 是否为手机号登录
        # 获取token
        expire_time, expire_time_format, token = UserToken.get_token(telephone=user.telephone, password=True)
        # 获取刷新token
        _, _, refresh_token = UserToken.get_token(telephone=user.telephone, is_refresh=True)
        # 获取用户基本信息
        userinfo = user.dict()
        # 移除 password
        userinfo.pop("password")
        # 获取客户端类型
        device = cls.get_request_device(request)
        # 获取终端信息
        return LoginResult(
            token=token,
            refresh_token=refresh_token,
            expire_time=expire_time,
            expire_time_format=expire_time_format,
            userinfo=userinfo,
            current={
                "login_time": time.time(),
                "login_time_format": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "ip": cls.get_request_ip(request),
                "device": device,
                "user_agent": str(request.headers.get("user-agent", "")),
            }
        )

    @classmethod
    def get_request_ip(cls, request: Request) -> str:
        """
        获取请求IP
        :param request:
        :return:
        """
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0]
        client = request.client
        client_host = getattr(client, "host", "127.0.0.1")
        return client_host

    @classmethod
    def get_request_device(cls, request: Request) -> List[str]:
        """
        获取设备信息
        :param request:
        :return:
        """
        from utils.tools import get_request_device
        return get_request_device(request.headers.get("user-agent", ""))
