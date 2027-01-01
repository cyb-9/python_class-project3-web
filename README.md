# 校园手记 · Django 博客系统

校园手记是一个面向校园阅读与写作的博客网站。用户可以发布文字与照片，记录课堂随想、读书笔记和活动见闻，并通过点赞、收藏和评论参与交流。

[GitHub 项目仓库](https://github.com/cyb-9/python_class-project3-web)

## 项目功能

| 模块 | 功能 |
| --- | --- |
| 文章广场 | 公开展示摘要、作者昵称、头像、时间及互动数量，按创建时间从早到晚排列 |
| 搜索与标签 | 按标题、正文、用户名或昵称搜索，支持同时按标签筛选 |
| 文章详情 | 展示完整正文、配图、标签、互动状态和评论 |
| 文章管理 | 登录后新增文章，在“我的手记”中查看和编辑自己的文章 |
| 图片上传 | 每篇文章可添加一张 JPEG、PNG 或 WebP 配图，支持替换、清除及图片描述 |
| 读者互动 | 点赞、取消点赞、收藏、取消收藏、发表评论和删除自己的评论 |
| 分享 | 复制链接、复制文字摘要、下载 PNG 卡片，兼容的浏览器可调用系统分享菜单 |
| 用户账号 | 注册、登录、退出，设置公开昵称、头像和密码 |
| 管理后台 | 超级用户管理文章、标签和评论，录入文章时自动关联作者 |
| 页面呈现 | 校园手记主题、手机端布局、写作字数提示及支持减少动态效果的首页动效 |

游客可阅读全部公开文章。前台新增文章需要登录，编辑时由视图核验作者身份。文章作者、点赞用户、收藏用户和评论作者均由当前登录账号确定。

## 技术与依赖

项目使用 Django 模板组织页面，以 CSS 和 JavaScript 实现交互，SQLite 保存数据，Pillow 处理上传图片。已验证的运行环境为 Python 3.14.6 和 Django 6.1.4，依赖版本统一记录在 `requirements.txt` 中。

| 依赖 | 版本 | 用途 |
| --- | --- | --- |
| Django | 6.1.4 | Web 框架、认证、表单、ORM 和后台 |
| Pillow | 12.3.0 | 图片读取、缩放与 WebP 转码 |
| asgiref | 3.13.0 | Django 异步接口支持 |
| sqlparse | 0.6.1 | SQL 解析 |
| tzdata | 2026.6 | 时区数据 |

## 获取源码并运行

```bash
git clone https://github.com/cyb-9/python_class-project3-web.git
cd python_class-project3-web
python -m venv .venv
```

Windows PowerShell 激活虚拟环境。

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS 或 Linux 激活虚拟环境。

```bash
source .venv/bin/activate
```

激活后，在仓库根目录执行。

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

首页为 <http://127.0.0.1:8000/>，管理后台为 <http://127.0.0.1:8000/admin/>。终端会显示开发服务器的实际访问地址。

## 数据与示例内容

运行 `python manage.py migrate` 后，系统建立数据表并初始化课堂笔记、校园日常、阅读随笔、活动见闻和学习心得五个标签。管理员可在后台维护标签。

文章与互动数据通过网站操作创建，可按以下步骤准备演示内容。

1. 使用 `createsuperuser` 创建管理员，登录后台增加两篇短文。示例标题可以使用“我的第一篇博客”和“学习 Django 的记录”，正文自行填写。
2. 从注册页创建普通账号 A，点击“写文章”，填写标题和正文，选择标签，上传一张照片并填写图片描述，然后发布。
3. 退出账号后打开文章详情，查看公开正文和配图。
4. 注册账号 B，给 A 的文章点赞、收藏并发表评论，再从“收藏”页回看文章。
5. 用 A 登录，进入“我的手记”修改文章。用 B 访问同一编辑地址时，页面返回 HTTP 403。

| 相对路径 | 内容与生成方式 |
| --- | --- |
| `db.sqlite3` | SQLite 数据库，运行迁移后建立 |
| `media/posts/` | 文章配图，由发布或编辑表单保存 |
| `media/avatars/` | 用户头像，由“我的信息”页面保存 |
| `blogs/migrations/` | 数据库结构与初始标签，随源码提供 |

演示文章和图片可以自行准备，无需下载专用数据集。数据库与上传文件可通过上述步骤重建，已有站点备份时应同时保存 `db.sqlite3` 和 `media/`。

## 图片与分享

配图和头像接受大小不超过 5 MB、像素总量不超过 1600 万的静态图片。上传后统一转为 WebP，文章配图最长边不超过 1800 像素，头像最长边不超过 512 像素。

详情页提供链接、文字摘要和 PNG 卡片三种分享方式。摘要和卡片可直接转发，文章链接指向当前网站。跨设备打开全文时，使用接收方能够访问的网站地址。

## 代码结构

```text
.
├── Blog/
│   ├── settings.py           # 项目设置、数据库、认证与媒体配置
│   ├── urls.py               # 根路由与开发环境媒体路由
│   ├── asgi.py               # ASGI 入口
│   └── wsgi.py               # WSGI 入口
├── blogs/
│   ├── models.py             # 文章、标签、资料、点赞、收藏与评论
│   ├── forms.py              # 文章、图片、资料和评论表单
│   ├── views.py              # 阅读、搜索、账号设置、写作与互动处理
│   ├── urls.py               # 博客业务路由
│   ├── admin.py              # 后台注册、文章录入及作者关联
│   ├── migrations/           # 数据库迁移和初始标签
│   ├── templates/
│   │   ├── blogs/            # 公共布局、列表、详情、写作与账号页面
│   │   ├── admin/            # 后台品牌样式
│   │   ├── 403.html          # 权限提示
│   │   └── 404.html          # 页面未找到提示
│   ├── static/blogs/         # 样式、首页动效、字数提示与分享脚本
│   ├── tests.py              # 用户流程、文章权限与后台测试
│   └── test_community.py     # 搜索、互动、图片、资料与密码测试
├── manage.py                 # Django 命令入口
├── requirements.txt          # Python 依赖清单
├── .gitignore                # Git 忽略规则
└── paper/                    # 实验报告 LaTeX 文件目录
```

## 主要页面

| 地址 | 功能 |
| --- | --- |
| `/` | 文章广场、搜索和标签筛选 |
| `/accounts/register/` | 注册并自动登录 |
| `/accounts/login/` | 登录 |
| `/accounts/logout/` | 退出，以 POST 提交 |
| `/posts/new/` | 新增文章 |
| `/posts/<id>/` | 文章详情、互动和分享 |
| `/posts/<id>/edit/` | 编辑本人文章 |
| `/me/posts/` | 我的手记 |
| `/me/favorites/` | 我的收藏 |
| `/me/profile/` | 我的信息 |
| `/me/profile/password/` | 修改密码 |
| `/admin/` | 管理后台 |

## 检查与测试

在已激活虚拟环境的仓库根目录运行。

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test blogs
```

测试使用独立测试数据库，覆盖公开阅读与排序、组合搜索、注册与登录、发文与编辑权限、点赞与收藏、评论权限、图片上传与替换、资料修改、密码修改、后台操作和 CSRF 校验。

## 运行配置

仓库提供本地开发配置，启动后可进行功能演示。`DJANGO_SECRET_KEY` 环境变量可设置站点密钥。部署时按访问域名配置 `ALLOWED_HOSTS`，设置 `DEBUG=False`，并配置静态资源与媒体文件服务。
