# 引入应用中的路由
from apps.modules.auth.api.login_api import app as login_app
from apps.modules.auth.api.menu_api import app as menu_app
from apps.modules.auth.api.role_api import app as role_app
from apps.modules.auth.api.dept_api import app as dept_app
from apps.modules.auth.api.user_api import app as user_app
from apps.modules.record.api.record_api import app as record_app
from apps.modules.system.api.dict_api import app as dict_app
from apps.modules.system.api.file_api import app as file_app
from apps.modules.system.api.settings_api import app as setting_app
from apps.modules.system.api.sms_api import app as sms_app
from apps.modules.system.api.task_api import app as task_app
from apps.modules.ollama.api.deepseek_api import app as r1_app


urlpatterns = [
    {"ApiRouter": login_app, "prefix": "/api/login", "tags": ["登录"]},
    {"ApiRouter": menu_app, "prefix": "/api/menu", "tags": ["菜单管理"]},
    {"ApiRouter": role_app, "prefix": "/api/role", "tags": ["角色管理"]},
    {"ApiRouter": dept_app, "prefix": "/api/dept", "tags": ["部门管理"]},
    {"ApiRouter": user_app, "prefix": "/api/user", "tags": ["用户管理"]},
    {"ApiRouter": dict_app, "prefix": "/api/dict", "tags": ["字典管理"]},
    {"ApiRouter": file_app, "prefix": "/api/file", "tags": ["文件管理"]},
    {"ApiRouter": setting_app, "prefix": "/api/setting", "tags": ["配置管理"]},
    {"ApiRouter": sms_app, "prefix": "/api/sms", "tags": ["短信管理"]},
    {"ApiRouter": task_app, "prefix": "/api/task", "tags": ["定时任务"]},
    {"ApiRouter": record_app, "prefix": "/api/record", "tags": ["日志管理"]},
    {"ApiRouter": r1_app, "prefix": "/api/r1", "tags": ["deepseek-r1"]},
]