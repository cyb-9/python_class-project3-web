# Blog：Django 用户博客

课程项目 19-1 Blog / 19-5 Protected Blog。

仓库：https://github.com/cyb-9/python_class-project3-web

## 当前完成范围

- Django 配置包 `Blog`，业务应用 `blogs`。
- `BlogPost` 包含标题、正文、创建时间、必填作者（关联 Django 用户）。
- 管理后台发布与编辑文章；新增文章自动关联当前管理员，修改时保留作者。
- 游客可阅读所有作者的文章，按创建时间由早到晚排列，同一时间按主键排序。
- 首页展示作者、时间和完整正文，支持空列表及窄屏布局。
- 后台普通 staff 用户只能访问自己的文章；超级用户保留全站管理能力。

**后续阶段：** 普通用户注册、登录、退出，以及前台新增/编辑表单和作者权限检查尚未实现。目前普通注册用户不能通过前台发文。本阶段使用 Django 管理后台录入文章。

## 环境与安装

本机验证环境：Windows、Python 3.14.6、Django 6.1.4、SQLite。
依赖完整版本见 `requirements.txt`，虚拟环境和本机数据库不纳入 Git。

以下命令均在仓库根目录执行（PowerShell）：

```powershell
python -m venv web_py_env
.\web_py_env\Scripts\python.exe -m pip install -r requirements.txt
.\web_py_env\Scripts\python.exe manage.py migrate
.\web_py_env\Scripts\python.exe manage.py createsuperuser
.\web_py_env\Scripts\python.exe manage.py runserver
```

如果已经有可用的 `web_py_env`，直接复用，不必重复创建。
访问首页 <http://127.0.0.1:8000/>，后台 <http://127.0.0.1:8000/admin/>。

## 创建必要演示数据

1. 运行迁移，使用 `createsuperuser` 自行设置用户名和密码。
2. 登录 `/admin/`，在“博客文章”中点击“增加”。
3. 填写标题和正文并保存，作者自动记录为当前账号，时间自动生成。
4. 重复操作创建第二篇短文，退出登录，打开首页确认两篇文章均可阅读且排序正确。
5. 在后台编辑一篇文章，回到首页确认内容更新，创建时间和作者保持不变。

示例标题可以使用“我的第一篇博客”和“学习 Django 的记录”；正文任意填写几句真实短文即可。无需下载外部数据。

本机若存在 `.local/admin-credentials.txt`，其中是本地演示账号信息；该目录被 Git 忽略，其他人克隆后应自行创建账号。

## 结构

```text
Blog/                     项目配置、根路由、ASGI/WSGI 入口
blogs/
  models.py               文章与用户关系
  admin.py                后台录入及作者处理
  views.py / urls.py      公开首页
  migrations/             可重建数据库的迁移
  templates/blogs/        首页模板
  static/blogs/           页面样式
  tests.py                公开访问、排序、后台录入与权限验证
manage.py                 Django 命令入口
requirements.txt          依赖清单
paper/                    原有实验报告模板，本阶段未修改
```

## 验证

```powershell
.\web_py_env\Scripts\python.exe manage.py check
.\web_py_env\Scripts\python.exe manage.py makemigrations --check --dry-run
.\web_py_env\Scripts\python.exe manage.py test blogs
```

测试使用独立测试数据库，不修改本地演示文章。

当前配置用于本地课程演示：`DEBUG=True`，仅使用本地开发服务器。
`DJANGO_SECRET_KEY` 环境变量可覆盖开发密钥。正式部署需要另行配置密钥、主机、调试开关和静态资源服务。
