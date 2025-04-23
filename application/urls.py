# 引入应用中的路由
from apps.modules.auth.api.login_api import app as login_app
from apps.modules.auth.api.menu_api import app as menu_app
from apps.modules.auth.api.role_api import app as role_app
from apps.modules.auth.api.dept_api import app as dept_app
from apps.modules.auth.api.user_api import app as user_app
from apps.modules.record.api import record_app
from apps.modules.system.api import system_app

urlpatterns = [
    {"ApiRouter": login_app, "prefix": "/api/login", "tags": ["登录"]},
    {"ApiRouter": menu_app, "prefix": "/api/login", "tags": ["菜单管理"]},
    {"ApiRouter": role_app, "prefix": "/api/role", "tags": ["角色管理"]},
    {"ApiRouter": dept_app, "prefix": "/api/dept", "tags": ["部门管理"]},
    {"ApiRouter": user_app, "prefix": "/api/user", "tags": ["用户管理"]},
    {"ApiRouter": system_app, "prefix": "/api/sys", "tags": ["系统管理"]},
    {"ApiRouter": record_app, "prefix": "/api/record", "tags": ["日志管理"]},
]