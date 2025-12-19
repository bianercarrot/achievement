# SSO 资源服务器 (Resource Server)

使用 Django 4.x + SQLite 实现的简易资源服务器示例，负责校验上游 SSO 颁发的 HS256 JWT 并提供受保护接口和页面。项目仅验证 Token，不包含登录功能。

## 快速开始

1. 安装依赖（需要可以访问 Python 包源）：
   ```bash
   pip install -r requirements.txt
   ```
   如果当前环境无法联网，请在可联网环境安装后将依赖复制到本地再运行。

2. 进行数据库迁移（仅使用默认 SQLite）：
   ```bash
   python manage.py migrate
   ```

3. 启动开发服务器：
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```

## 配置说明

- 在 `sso_resource/settings.py` 中配置 JWT 秘钥：
  ```python
  SSO_JWT_SECRET = 'change-this-secret-in-production'
  ```
  将其替换为与 SSO 服务器一致的 HS256 秘钥。
- 其他 Django 配置保持默认，可根据需要调整 `ALLOWED_HOSTS`、`DEBUG` 等。

## 功能与路由

- `GET /api/profile`：需要任意已认证用户，返回当前用户名、角色及全部 claims（JSON）。
- `GET /api/admin`：仅 `role=admin` 用户可访问，返回示例管理员数据（JSON）。
- `GET /ui/check`：状态检查页面，展示认证状态、用户名、角色、可访问接口。
- `GET /ui/401`：未认证提示页面。
- `GET /ui/403`：权限不足提示页面。

### JWT 要求

- Header：`Authorization: Bearer <JWT>`
- 算法：HS256
- 必需 payload：
  - `sub`：用户名
  - `role`：`user` 或 `admin`
  - `exp`：过期时间戳

## 测试示例

假设 `SSO_JWT_SECRET` 为 `change-this-secret-in-production`，可用 PyJWT 生成 token：
```python
import jwt, time
secret = 'change-this-secret-in-production'
payload = {"sub": "alice", "role": "admin", "exp": int(time.time()) + 3600}
token = jwt.encode(payload, secret, algorithm="HS256")
print(token)
```

使用 curl 访问接口：
```bash
# 替换 <TOKEN>
curl -H "Authorization: Bearer <TOKEN>" http://localhost:8000/api/profile
curl -H "Authorization: Bearer <TOKEN>" http://localhost:8000/api/admin
```

访问状态页：
```
http://localhost:8000/ui/check
```

## 目录结构

```
manage.py
sso_resource/
  core/
    auth.py
    middleware.py
    urls.py
    views.py
  settings.py
  urls.py
templates/
  base.html
  core/
    401.html
    403.html
    check.html
```
