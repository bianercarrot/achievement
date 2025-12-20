# 简化版 Django SSO 教学示例

本仓库包含 3 个独立的 Django 4.x 项目，演示“认证中心 - 客户端 - 资源服务器”基于 JWT 的单点登录流程，适合课程作业或课堂展示。

## 项目结构
- `idp_server/`：认证中心（Identity Provider），负责用户名密码登录与 JWT 颁发。
- `client_app/`：业务门户，负责跳转到认证中心、接收 token、向资源服务器带 Token 请求资源。
- `resource_server/`：资源服务器，负责从 `Authorization: Bearer <JWT>` 读取并校验权限。
- `requirements.txt`：Django、PyJWT、requests 依赖。

三个项目默认使用同一个对称密钥 `demo-shared-secret`（定义在各自 `settings.py`），便于演示。

## 快速启动
1. 安装依赖
   ```bash
   pip install -r requirements.txt
   ```
2. 分别初始化数据库（3 个项目都需要）
   ```bash
   python idp_server/manage.py migrate
   python client_app/manage.py migrate
   python resource_server/manage.py migrate
   ```
3. 启动三个服务（建议开 3 个终端窗口）：
   ```bash
   python idp_server/manage.py runserver 8000
   python client_app/manage.py runserver 8001
   python resource_server/manage.py runserver 8002
   ```

## 访问顺序
1. 打开客户端首页：http://localhost:8001/
2. 点击“去认证中心登录”跳转到 IdP：http://localhost:8000/login/
3. 使用演示账号登录：
   - 普通用户：`alice/password123` 或 `bob/password123`
   - 管理员：`admin/adminpass`
4. 登录成功后 IdP 颁发 JWT 并重定向回客户端的 `/callback/`；客户端保存 token 并在主页展示用户信息。
5. 在客户端点击按钮访问资源服务器：
   - `/api/profile`：登录即可访问
   - `/api/admin`：仅 `admin` 角色
   - `/ui/check`：资源服务器提供的页面，用于查看当前请求携带的 token 是否有效。

## SSO 思路简述
- **统一登录**：客户端把用户导向 IdP 登录页，IdP 负责验证用户名密码并生成 JWT。
- **凭证传递**：IdP 登录成功后把 JWT 通过重定向参数 `token` 传给客户端回调地址，客户端将其保存到 session。
- **资源访问**：客户端访问资源服务器时在请求头添加 `Authorization: Bearer <JWT>`，资源服务器用共享密钥验证签名、签发时间与过期时间，根据 `role` 做鉴权。
- **退出**：客户端清理本地 session；IdP 提供 `/logout/` 清理其会话。

## 主要文件一览
- IdP：`idp_server/core/views.py` 登录、颁发、登出；`idp_server/templates/` 登录和 token 展示页面。
- Client：`client_app/core/views.py` 处理回调、保存 token、转发请求；`client_app/templates/` 客户端 UI。
- Resource：`resource_server/core/auth.py` JWT 校验装饰器；`resource_server/core/views.py` API 与 UI；`resource_server/templates/` 展示 token 校验结果和 401/403 页面。

## 教学提示
- 逻辑清晰但未实现完整 OAuth2/OIDC，仅用于理解“单点登录 + JWT”的基本流程。
- 所有密钥、用户列表均写在配置中，实际项目需改为安全存储并使用 HTTPS。

## 快速测试 JWT（curl 示例）
1. 先在 IdP 登录拿到 token（浏览器访问 http://localhost:8000/login/ 登录后复制 token）。
2. 调用资源服务器：
   ```bash
   TOKEN="<复制的token>"
   curl -i -H "Authorization: Bearer $TOKEN" http://localhost:8002/api/profile
   curl -i -H "Authorization: Bearer $TOKEN" http://localhost:8002/api/admin
   ```
   若使用普通用户 token 访问 `/api/admin` 会返回 403，管理员 token 才能通过。
