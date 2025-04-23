from typing import Any

from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.strategy_options import _AbstractLoad, joinedload
from sqlalchemy import select
from apps.modules.auth.models import Role
from apps.modules.auth.schemas import RoleSimpleOut, RoleIn, RoleOptionsOut
from core.crud import DalBase
from core.exception import CustomException


class RoleDal(DalBase):

    def __init__(self, db: AsyncSession):
        super(RoleDal, self).__init__()
        self.db = db
        self.model = Role
        self.schema = RoleSimpleOut

    async def create_data(
            self,
            data: RoleIn,
            options: list[_AbstractLoad] = None,
            return_obj: bool = False,
            schema: Any = None
    ) -> Any:
        """
        创建数据
        :param data:
        :param options:
        :param return_obj:
        :param schema:
        :return:
        """
        obj = self.model(**data.model_dump(exclude={'menu_ids', 'dept_ids'}))
        if data.menu_ids:
            from apps.modules.auth.dal.menu import MenuDal
            menus = await MenuDal(db=self.db).get_datas(limit=0, id=("in", data.menu_ids), return_objs=True)
            for menu in menus:
                obj.menus.add(menu)
        if data.dept_ids:
            from apps.modules.auth.dal.dept import DeptDal
            depts = await DeptDal(db=self.db).get_datas(limit=0, id=("in", data.dept_ids), return_objs=True)
            for dept in depts:
                obj.depts.add(dept)
        await self.flush(obj)
        return await self.out_dict(obj, options, return_obj, schema)

    async def put_data(
            self,
            data_id: int,
            data: RoleIn,
            options: list[_AbstractLoad] = None,
            return_obj: bool = False,
            schema: Any = None
    ) -> Any:
        """
        更新单个数据
        :param data_id:
        :param data:
        :param options:
        :param return_obj:
        :param schema:
        :return:
        """
        obj = await self.get_data(data_id, options=[joinedload(self.model.menus), joinedload(self.model.depts)])
        obj_dict = jsonable_encoder(data)
        for key, value in obj_dict.items():
            if key == "menu_ids":
                if value:
                    from apps.modules.auth.dal.menu import MenuDal
                    menus = await MenuDal(db=self.db).get_datas(limit=0, id=("in", value), return_objs=True)
                    if obj.menus:
                        obj.menus.clear()
                    for menu in menus:
                        obj.menus.add(menu)
                continue
            elif key == "dept_ids":
                if value:
                    from apps.modules.auth.dal.dept import DeptDal
                    depts = await DeptDal(db=self.db).get_datas(limit=0, id=("in", value), return_objs=True)
                    if obj.depts:
                        obj.depts.clear()
                    for dept in depts:
                        obj.depts.add(dept)
                continue
            setattr(obj, key, value)
        await self.flush(obj)
        return await self.out_dict(obj, None, return_obj, schema)

    async def get_role_menu_tree(self, role_id: int) -> list:
        role = await self.get_data(role_id, options=[joinedload(self.model.menus)])
        return [i.id for i in role.menus]

    async def get_select_datas(self) -> list:
        """
        获取选择数据，全部数据
        :return:
        """
        sql = select(self.model)
        queryset = await self.db.scalars(sql)
        return [RoleOptionsOut.model_validate(i).model_dump() for i in queryset.all()]

    async def delete_datas(self, ids: list[int], soft: bool = False, **kwargs) -> None:
        """
        删除多个角色，硬删除
        如果存在用户关联则无法删除
        :param ids: 数据集
        :param soft: 是否执行软删除
        :param kwargs: 其他更新字段
        """
        from apps.modules.auth.dal.user import UserDal
        user_dal = UserDal(self.db)
        
        user_count = await user_dal.get_count(join=[["roles"]], where=[Role.id.in_(ids)])
        if user_count > 0:
            raise CustomException("无法删除存在用户关联的角色", code=400)
        return await super(RoleDal, self).delete_datas(ids, soft, **kwargs)