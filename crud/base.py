"""
@File:base.py
@Version:1.0
@Description:封装数据库增删改查方法
"""
from typing import Any, Dict, Generic, List, Optional, Type, TypeVar, Union

from pydantic import BaseModel
from sqlalchemy import select, insert, update, desc, delete
from sqlalchemy.ext.asyncio import AsyncSession

from models import base

ModelType = TypeVar("ModelType", bound=base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CrudDbBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """CRUD增删改查"""

    def __init__(self, model: Type[ModelType]):
        self.model = model

    async def getById(self, db: AsyncSession, id: Any) -> Optional[ModelType]:
        """通过ID获取对象"""
        sql = select(self.model).where(self.model.id == id)
        result = await db.scalar(sql)
        await db.close()  # 释放会话
        return result

    async def getPage(self, db: AsyncSession, page: int = 1, size: int = 10) -> List[ModelType]:
        """分页查询"""
        if page == -1 and size == -1:
            sql = select(self.model).order_by(desc(self.mode.id))
        else:
            sql = select(self.model).offset((page - 1) * size).limit(size).order_by(desc(self.model.id))
        result = await db.scalar(sql)
        await db.close()
        return result

    async def baseSql(self, sql, db: AsyncSession):
        """抽离公共代码块"""
        result = await db.execute(sql)
        await db.commit()
        await db.close()
        return result.rowcount

    async def create(self, db: AsyncSession, objIn: CreateSchemaType) -> int:
        """添加对象"""
        sql = insert(self.model).values(objIn.dict())
        await self.baseSql(sql, db)

    async def updateById(self, db: AsyncSession, id: int, objIn: Union[UpdateSchemaType, Dict[str, Any]]) -> int:
        """通过id更新对象"""
        if isinstance(objIn, dict):  # 判断对象是否为字典类型(更新部分字段)
            obj_data = objIn
        else:
            obj_data = objIn.dict()
        sql = update(self.model).where(self.model.id == id).values(obj_data)
        await self.baseSql(sql, db)

    async def remove(self, db: AsyncSession, id: int) -> int:
        """通过Id删除对象"""
        sql = delete(self.model).where(self.model.id == id)
        result = await db.execute(sql)
        await self.baseSql(sql, db)

    async def batchRemove(self, db: AsyncSession, IdList: list):
        """同时删除多个对象"""
        id_list = [int(item) for item in IdList]
        sql = delete(self.model).where(self.model.id.in_(id_list))
        await self.baseSql(sql)
