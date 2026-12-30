# Blog：Django 用户博客

课程项目 19-1 Blog / 19-5 Protected Blog。

仓库：https://github.com/cyb-9/python_class-project3-web

## 当前完成范围

- Django 配置包 `Blog`，业务应用 `blogs`。
- `BlogPost` 包含标题、正文、创建时间、必填作者（关联 Django 用户）。
- 管理后台发布与编辑文章；新增文章自动关联当前管理员，修改时保留作者。
- 游客可阅读所有作者的文章，按创建时间由早到晚排列，同一时间按主键排序。
- 首页展示作者、时间和正文摘要，详情页公开显示全文、配图和评论。
- 广场支持按标题、正文和作者搜索，关键词可与标签筛选组合。
- 登录后可在“我的手记”管理本人文章，在“收藏”中查看和取消本人收藏。
- 登录用户可评论和删除自己的评论，管理员可在后台管理评论及标签。
- 详情页可复制文章链接，支持 Web Share 的浏览器还可打开系统分享菜单。
- 后台普通 staff 用户只能访问自己的文章；超级用户保留全站管理能力。
- 普通用户可以注册、登录、退出；注册成功自动登录，新账号没有后台管理权限。
- 登录后通过前台发布文章；标题和正文必填，标题最多 200 字，作者由后端自动记录。
- 首页仅显示本人文章的编辑入口；前台编辑视图在处理表单前检查作者，其他用户的 GET/POST 请求均返回 403（包括超级用户）。
- 新增与编辑成功后返回首页并显示提示；无效表单保留输入并显示错误。
- 退出使用带 CSRF 令牌的 POST 表单；登录后可返回原先请求的编辑页面。

19-1 和 19-5 的博客功能已实现。实验报告仍保留原有模板，尚未编写。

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

## 前台使用与权限验收

| 地址 | 功能 | 权限 |
| --- | --- | --- |
| `/` | 阅读全部文章 | 所有人 |
| `/accounts/register/` | 注册并自动登录 | 游客 |
| `/accounts/login/` | 登录 | 所有人 |
| `/accounts/logout/` | 退出（POST） | 当前会话 |
| `/posts/new/` | 新增文章 | 已登录用户 |
| `/posts/<id>/edit/` | 编辑文章 | 仅文章作者 |
| `/posts/<id>/` | 阅读全文、配图、评论和分享 | 所有人 |
| `/me/posts/` | 查看自己的文章 | 已登录用户 |
| `/me/favorites/` | 查看和取消自己的收藏 | 已登录用户 |
| `/admin/` | Django 管理后台 | 有后台权限的管理员 |

1. 注册账号 A，点击“写文章”，填写标题、正文并发布，首页显示作者 A。
2. 点击这篇文章下的“编辑文章”，修改后保存，确认正文更新，作者和创建时间不变。
3. 退出后仍可阅读文章，但不能新增或编辑，访问编辑网址会跳转登录。
4. 注册账号 B，确认看不到 A 的编辑入口；直接打开 A 的编辑网址得到 403。
5. 以 A 登录后分别提交空标题、空正文或过长标题，确认表单显示错误且没有保存。

前台不开放作者和创建时间字段。即使自行构造请求提交这些字段，后端也不会使用它们改写归属或时间。超级用户在管理后台仍具有站点管理权限；在前台同样只能编辑本人文章。

如果本机存在 `.local/demo-credentials.txt`，可用其中的两个普通演示账号复现上述流程；该文件不会上传仓库。

## 社区功能与图片

更新项目后，重新安装 `requirements.txt` 中的依赖并运行 `manage.py migrate`。迁移保留已有文章并加入五个初始标签。管理员可在后台维护标签。

1. 写文章时选择标签，并可添加一张 JPEG、PNG 或 WebP 静态配图及简短描述。图片上限为 5 MB 和 1600 万像素，上传后以最长边不超过 1800 像素的 WebP 保存。编辑页可以保留、替换或清除配图。
2. 在广场搜索标题、正文或作者，也可同时选一个标签。点击文章标题进入详情，在“分享文章”中复制链接。本地链接只能在运行该网站的电脑上打开，跨设备分享需要可访问的站点地址。
3. 用第二个账号收藏同一篇文章、写一条评论，再退出查看公开详情。重新登录后可在“收藏”中取消收藏，或在原文章下删除自己的评论。

上传文件保存在 `media/`，数据库与图片目录需一并备份。开发服务器负责本地图片访问，部署时由网站的媒体服务提供 `MEDIA_URL`。

## 页面设计

界面主题为“校园手记”：冷白背景、松绿主色、浅绿与淡黄辅助色，使用本机宋体类标题与无衬线正文。首页采用文章阅读区与社区说明侧栏，账号页使用插画与表单双栏布局，写作页提供独立编辑区、字数提示及发布说明。403/404 页面和后台品牌也保持一致。

手机端自动变为单栏；装饰性笔记本由本地 CSS 绘制，无外部图片、字体 CDN 或前端构建依赖。表单支持键盘操作、可见焦点、错误提示及减少动态效果的系统偏好。标题与正文字数提示由 `editor.js` 增强，禁用 JavaScript 后仍可正常提交。

设计时使用了 [frontend-design 技能](https://github.com/anthropics/skills/tree/main/skills/frontend-design)，技能安装在本机 Codex 目录，不属于应用运行依赖。

## 结构

```text
Blog/                     项目配置、根路由、ASGI/WSGI 入口
blogs/
  models.py               文章与用户关系
  admin.py                后台录入及作者处理
  forms.py                发布与编辑表单、图片校验、评论表单
  views.py / urls.py      首页、注册、登录、退出、新增及编辑
  migrations/             可重建数据库的迁移
  templates/blogs/        公共布局、首页、用户及文章表单
  templates/403.html      无权编辑提示
  templates/404.html      页面不存在提示（DEBUG=False 时）
  templates/admin/        保留原后台功能的品牌样式覆盖
  static/blogs/           页面样式
  tests.py                用户流程、文章表单、权限、CSRF 与后台验证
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

自动测试覆盖公开阅读与排序、搜索与标签、账号与发文流程、收藏隔离、评论权限、文章归属、图片上传与替换、后台操作和 CSRF 校验。

当前配置用于本地课程演示：`DEBUG=True`，仅使用本地开发服务器。
`DJANGO_SECRET_KEY` 环境变量可覆盖开发密钥。正式部署需要另行配置密钥、主机、调试开关和静态资源服务。
