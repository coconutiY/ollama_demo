# 引入应用中的路由
from apps.modules.auth.api import auth_app
from apps.modules.record.api import record_app
from apps.modules.system.api import system_app

urlpatterns = [
    {"ApiRouter": auth_app, "prefix": "/api/auth", "tags": ["权限管理"]},
    {"ApiRouter": system_app, "prefix": "/api/sys", "tags": ["系统管理"]},
    {"ApiRouter": record_app, "prefix": "/api/record", "tags": ["日志管理"]},
]