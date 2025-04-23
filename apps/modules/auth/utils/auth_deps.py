"""
用户认证依赖模块
此模块作为中间层，避免循环导入问题
"""
from sqlalchemy.ext.asyncio import AsyncSession
from apps.modules.auth.models import User
from core.database import db_getter


async def get_user_dal(db: AsyncSession = db_getter()):
    """
    获取UserDal的工厂函数
    为了避免循环导入问题，在运行时导入UserDal
    
    :param db: 数据库会话
    :return: UserDal实例
    """
    from apps.modules.auth.dal.user import UserDal
    return UserDal(db)


async def get_recursion_dept_ids(user: User, db: AsyncSession):
    """
    获取用户递归部门ID的辅助函数
    
    :param user: 用户对象
    :param db: 数据库会话
    :return: 部门ID列表
    """
    user_dal = await get_user_dal(db)
    return await user_dal.recursion_get_dept_ids(user) 