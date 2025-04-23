"""
DAL层依赖工厂模块
用于解决DAL层之间的循环导入问题
"""
from sqlalchemy.ext.asyncio import AsyncSession


async def get_role_dal(db: AsyncSession):
    """
    获取RoleDal实例的工厂函数
    
    :param db: 数据库会话
    :return: RoleDal实例
    """
    from apps.modules.auth.dal.role import RoleDal
    return RoleDal(db)


async def get_dept_dal(db: AsyncSession):
    """
    获取DeptDal实例的工厂函数
    
    :param db: 数据库会话
    :return: DeptDal实例
    """
    from apps.modules.auth.dal.dept import DeptDal
    return DeptDal(db)


async def get_menu_dal(db: AsyncSession):
    """
    获取MenuDal实例的工厂函数
    
    :param db: 数据库会话
    :return: MenuDal实例
    """
    from apps.modules.auth.dal.menu import MenuDal
    return MenuDal(db)


async def get_user_dal(db: AsyncSession):
    """
    获取UserDal实例的工厂函数
    
    :param db: 数据库会话
    :return: UserDal实例
    """
    from apps.modules.auth.dal.user import UserDal
    return UserDal(db) 