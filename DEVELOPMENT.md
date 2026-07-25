## 项目本地运行指南

### 1. 创建并激活虚拟环境
  ```bash
  cd blog_project
  python -m venv venv
  source venv/bin/activate
  ```
### 2. 安装 Python 依赖
  ```bash
  cd blog_project
  pip install -r requirements.txt
  ```
### 3. 安装前端依赖（Tailwind CSS）
  ```bash
  cd src/static
  npm install
  ``` 
### 4. 编译 Tailwind CSS（开启新终端并激活虚拟环境）
  ```bash
  cd src/static

  # 启动监听模式
  npm run watch-css
  ```
### 5. 配置环境变量
  #### 编辑 src/blog/settings.py 
  ```python
  # 天气API配置（申请免费API Key：https://www.seniverse.com/）
  WEATHER_API_KEY = "你的心知天气API密钥"
  WEATHER_CITY = "beijing"
  ```
### 6. 执行数据库迁移
  ```bash
  cd src
  python manage.py makemigrations
  python manage.py migrate
  ```
### 7. 导入数据
  ```bash
  cd src
  python manage.py loaddata blog_data.json
  ```
### 8. 启动项目
  ```bash
  cd src
  python manage.py runserver
  ```
#### 9. Admin 管理员账号和密码
  ```text
  账号：smartcong
  密码：qwe.123
  ```

## 网站部署指南

### 1. 购买云服务器并重置密码
  ```text
  （根据实际情况操作）
  ```
### 2. SSH 登录云服务器
  ```bash
  # 登录服务器（替换为你的实际 IP）
  ssh root@101.37.205.36

  # 更新系统软件包
  apt update && apt upgrade -y
  ```
### 3. 安装 MySQL 数据库
  #### 3.1 安装 MySQL
  ```bash
  apt-get install mysql-server -y
  ```
  #### 3.2 启动并验证服务
  ```bash
  # 启动 MySQL 服务
  systemctl start mysql.service

  # 查看服务状态
  systemctl status mysql.service
  
  # 查看端口监听状态，确认 3306 端口已启用
  netstat -tunlp  
  ```
### 4. 修改 MySQL root 密码并创建专用用户
  #### 4.1 登录 MySQL（初始无密码）
  ```bash
  mysql -u root -p
  # 提示输入密码时直接按 Enter 键
  ```
  #### 4.2 修改 root 密码并创建用户
  ```sql
  -- 修改本地 root 密码为 qwe.123，并设置密码永不过期
  ALTER USER 'root'@'localhost' identified by 'qwe.123' password expire never;

  -- 创建一个名为 smartcong、密码为 qwe.123 且只能从本机登录的数据库用户
  CREATE USER 'smartcong'@'localhost' identified by 'qwe.123' password expire never;

  -- 授予 smartcong 用户所有数据库、所有表的全部操作权限
  GRANT ALL PRIVILEGES ON *.* TO 'smartcong'@'localhost';

  -- 刷新权限使生效
  FLUSH PRIVILEGES;
  ```
### 5. 创建 blog 数据库
  ```sql
  --  创建 blog 数据库
  CREATE DATABASE blog CHARACTER SET utf8mb4;
  
  -- 授予 smartcong 对 blog 数据库的所有权限
  GRANT ALL PRIVILEGES ON blog.* TO 'smartcong'@'localhost';
 
  -- 刷新权限使生效
  FLUSH PRIVILEGES;

  -- 退出
  QUIT;
  ```
### 6. 开放 MySQL 远程连接（便于本地数据迁移）
  #### 6.1 修改配置文件
  ```bash
  vim /etc/mysql/mysql.conf.d/mysqld.cnf
  
  #将 bind-address 改成了 0.0.0.0，允许所有 IP 连接数据库
  ```
  #### 6.2 更新用户权限
  ```bash
  # 登录 MySQL
  mysql -u root -p
  # 输入密码：qwe.123
  ```
  ```sql
  -- 切换到系统数据库
  use mysql;

  -- 查看当前用户及主机
  select host, user from user;

  -- 允许所有用户从任意主机连接远程服务器的 MySQL 数据库
  UPDATE user set host = '%';

  -- 再次查看确认
  select host, user from user;

  -- 退出
  QUIT;
  ```
  #### 6.3 重启 MySQL 数据库服务
  ```bash
  systemctl restart mysql.service
  ```
### 7. 迁移本地 SQLite 数据到 MySQL(在本地开发环境执行)
  #### 7.1 调整时区配置
  #### 编辑 src/blog/settings.py，将 USE_TZ 设置为 False
  ```python
  # 本地开发时建议为 True，迁移时请改为 False
  USE_TZ = False
  ```
  #### 7.2 导出本地 SQLite 数据
  ```bash
  cd src
  python manage.py dumpdata --natural-foreign --natural-primary -e contenttypes -e auth.Permission --indent 4 > blog_data.json 
  ```
  #### 7.3 安装 MySQL 连接驱动
  ```bash
  pip install -U mysql-connector-python
  ```
  #### 7.4 修改数据库配置为远程 MySQL
  #### 编辑 src/blog/settings.py，将数据库配置切换为远程服务器信息
  ```python
  DATABASES = {
    'default': {
        # 本地配置
        # 'ENGINE': 'django.db.backends.sqlite3',
        # 'NAME': BASE_DIR / 'db.sqlite3',

        # 远程 MySQL 配置
        'ENGINE': 'mysql.connector.django',
        'NAME': 'blog',
        'USER':'smartcong',
        'PASSWORD':'qwe.123',
        'HOST':'101.37.205.36',  # 替换为你的服务器 IP
        'PORT':3306
    }
  }
  ```
  #### 7.5 迁移模型结构至远程 MySQL
  #### 执行 migrate 命令，在远程数据库中创建相应的数据表结构
  ```bash
  cd src

  # 创建表结构
  python manage.py migrate --verbosity=2
  ```
  #### 7.6 导入数据至远程 MySQL
  #### 将之前导出的 blog_data.json 数据载入远程 MySQL 数据库
  ```bash
  cd src

  # 导入数据
  python manage.py loaddata blog_data.json --verbosity 2
  ```
  #### 7.7 启动服务验证数据迁移
  ```bash
  # 运行开发服务器，此时网站数据来源于远程服务器的数据库，访问 http://localhost:8000 验证数据是否完整迁移

  python manage.py runserver 
  ```
### 8. 导出 Python 项目清单(在本地开发环境执行)
  ```bash
  cd blog_project
  pip freeze > requirements.txt
  ```
### 9. 通过 SFTP 上传本地项目文件到服务器
  #### 9.1 准备上传文件
  ```text
  在本地创建 upload 文件夹，放入 blog_projects 中的以下内容：
  1.src 目录（删除 src/static/node_modules 以减小体积）
  2.requirements.txt
  ```
  #### 9.2 使用 VSCode SFTP 上传
  #### VSCode 安装 SFTP 插件，配置 sftp.json，右键选择 Upload File 上传 src 和 requirements.txt
  ```javascript
  {
    "name": "Aliyun",
    "host": "101.37.205.36",
    "protocol": "sftp",
    "port": 22,
    "username": "root",
    "remotePath": "/projects/",
    "uploadOnSave": true,
    "useTempFile": false,
    "openSsh": false
  }
  ```
 #### 9.3 在远程服务器端创建项目目录和虚拟环境
  ```bash
  # 创建项目主目录
  mkdir /projects
  cd /projects

  # 创建虚拟环境
  apt install python3-venv -y
  python3 -m venv venv
  source venv/bin/activate

  # 安装项目依赖
  pip install -r requirements.txt
  ```
### 10. Web Server 开发环境配置
  #### 10.1 VSCode Remote-SSH 连接服务器，重命名项目目录
  ```bash
  cd /projects

  # 重命名项目目录
  mv src blog  
  ```
  #### 10.2 修改 Django 配置
  #### 编辑 blog/blog/settings.py
  ```python
  ALLOWED_HOSTS = [
    'localhost',
    '101.37.205.36', # 替换为你的服务器 IP
  ]
  ```
  #### 10.3 在虚拟环境中安装并测试 uWSGI
  ```bash
  # 安装 uWSGI
  pip install uwsgi

  # 在云服务器控制台的安全组中开放 8000 端口
  # 测试运行（访问 http://101.37.205.36:8000 验证）
  uwsgi --http :8000 --wsgi-file blog/wsgi.py --master
  ```
### 11. 开启生产模式
  #### 11.1 创建静态资源收集目录
  ```bash
  # Django 项目目录下
  cd /projects/blog  
  mkdir assets
  ```
  #### 11.2 编辑 blog/blog/settings.py
  ```python
  ...

  # DEBUG = True

  # 当 DEBUG=False 时，Django 完全关闭了内置的静态文件处理视图
  DEBUG = False

  ...

  # 开发环境配置（本地开发）
  if DEBUG:
      # Django 查找静态资源的顺序是：优先从 INSTALLED_APPS 中各个应用的 static/ 目录查找，找不到再去 STATICFILES_DIRS 指定的目录查找
      STATIC_URL = 'static/'  # 静态文件 URL（所有环境都需要！）
      STATICFILES_DIRS = [ BASE_DIR / "static" ]
  else:
      # 生产环境配置（服务器上）
      STATIC_URL = 'static/'  # 静态文件 URL（所有环境都需要！）
      # 生产环境下 Django 不处理静态文件，由 Nginx 等服务器从 STATIC_ROOT（collectstatic 收集的目标目录）读取返回
      STATICFILES_DIRS = [ BASE_DIR / "static" ]  # 除了注册的 app 下的 static 的额外来源
      STATIC_ROOT = BASE_DIR / 'assets'  # 最终发布后的静态资源目录，通过 collectstatic 指令收集复制到当前目录
  ```
  #### 11.3 收集静态资源
  ```python
  cd /projects/blog
  python manage.py collectstatic
  ```
### 12. uWSGI + Nginx 部署
  #### 12.1 安装 Nginx
  #### 在云服务器控制台的安全组中开放 80 端口
  ```bash
  apt install python3-dev libpq-dev curl nginx -y
  systemctl status nginx.service
  ```
  #### 12.3 修改 Nginx 配置
  #### 修改 /etc/nginx/nginx.conf（将 user 修改为 root）
  ```bash
  vim /etc/nginx/nginx.conf
  ```
  ```nginx
  ...
  user root;
  ...
  ```
  #### 12.4 创建 uwsgi_params 和 uwsgi.ini
  ```bash
  cd /projects/blog
  touch uwsgi_params
  touch uwsgi.ini
  vim uwsgi_params
  vim uwsgi.ini
  ```
  #### uwsgi_params：是 Nginx 用来将 HTTP 请求信息（如IP、URL）翻译成 uWSGI 协议参数的规则模板，通过 include 指令引入 Nginx 配置中
  ```text
  uwsgi_param QUERY_STRING           $query_string;
  uwsgi_param REQUEST_METHOD         $request_method;
  uwsgi_param CONTENT_TYPE           $content_type;
  uwsgi_param CONTENT_LENGTH         $content_length;

  uwsgi_param REQUEST_URI            $request_uri;
  uwsgi_param PATH_INFO              $document_uri;
  uwsgi_param DOCUMENT_ROOT          $document_root;
  uwsgi_param SERVER_PROTOCOL        $server_protocol;
  uwsgi_param REQUEST_SCHEME         $scheme;
  uwsgi_param HTTPS                  $https if_not_empty; 

  uwsgi_param REMOTE_ADDR            $remote_addr;
  uwsgi_param REMOTE_PORT            $remote_port;
  uwsgi_param SERVER_PORT            $server_port;
  uwsgi_param SERVER_NAME            $server_name;
  ```
  #### uwsgi.ini：是 uWSGI 应用服务器的启动配置文件，通过 uwsgi --ini uwsgi.ini 命令启动服务
  ```text
  [uwsgi]
  chdir           = /projects/blog
  module          = blog.wsgi:application
  home            = /projects/venv

  master          = true
  processes       = 10
  socket          = /projects/blog/blog.sock
  chmod-socket    = 666

  vacuum          = true
  daemonize       = /projects/blog/blog.log
  ```
  #### 12.5 配置 Nginx 站点
  ```bash
  touch /etc/nginx/sites-available/blog.conf
  vim /etc/nginx/sites-available/blog.conf
  ```
  #### blog.conf：
  ```nginx
  upstream django {
      server unix:///projects/blog/blog.sock;
  }

  server {
      listen 80;
      server_name 101.37.205.36;
      charset utf-8;

      client_max_body_size 75M;

      # 静态文件
      location /static {
          alias /projects/blog/assets;
      }

      # 媒体文件
      location /media {
          alias /projects/blog/media;
      }

      # 动态请求转发给 uWSGI
      location / {
          uwsgi_pass django;
          include /projects/blog/uwsgi_params;
      }
  }
  ```
  #### 12.6 创建软链接并重启 Nginx
  ```bash
  # 删除默认配置（重要！）
  rm -f /etc/nginx/sites-enabled/default

  # 创建软链接
  ln -s /etc/nginx/sites-available/blog.conf /etc/nginx/sites-enabled/

  # 测试配置
  nginx -t

  # 重启 Nginx
  systemctl restart nginx.service
  systemctl status nginx.service
  ```
  #### 12.7 通过 uWSGI 启动 Django 项目
  ```bash
  cd /projects/blog
  source /projects/venv/bin/activate

  # 运行成功以后访问 http://101.37.205.36，即可查看已部署的网站
  uwsgi --ini uwsgi.ini
  ```
  #### 12.8  重启 uWSGI 服务（代码更新后）
  ```bash
  # 停止 uWSGI
  pkill -f uwsgi
  ```
  ```bash
  # 重新启动
  cd /projects/blog
  source /projects/venv/bin/activate
  uwsgi --ini uwsgi.ini
  ```
### 13. 修改天气模块图片链接 
  #### 13.1 准备图片
  #### 放一张 400×300 的图片到 /projects/blog/assets/img/（例如 sea.png）
  ```bash
  mkdir -p /projects/blog/assets/img
  # 使用 SFTP 上传图片到该目录
  ```
  #### 13.2 编辑模板
  #### 编辑 blog/templates/details.html
  ```html
  <!-- Weather -->
  <div class="mb-8 w-full relative">
    <img class="w-full shadow-md" src="{% static 'images/sea.png' %}" alt="Weather" />
    <div class="absolute top-6 left-12 text-white">
      <div class="text-xl mb-2">{{ city }} 天气</div>
      <div class="text-4xl mb-2 font-light">{{ text }}</div>
      <div class="text-2xl mb-2">{{ temperature }}℃</div>
    </div>
  </div>
  ```
  #### 13.3 重新收集静态资源
  ```bash
  cd /projects/blog
  python manage.py collectstatic
  ```
  #### 13.4 重启服务
  ```bash
  pkill -f uwsgi
  cd /projects/blog
  source /projects/venv/bin/activate

  # 运行成功以后访问 http://101.37.205.36，即可查看已部署的网站
  uwsgi --ini uwsgi.ini
  ```

# Django + Tailwind CSS 开发步骤记录

## 1. 环境搭建与项目初始化

### 1.1 Git 版本控制
  ```bash
  # 创建忽略文件
  touch .gitignore

  # 初始化仓库并切换到开发分支
  git init
  git checkout -b dev
  ```
### 1.2 创建虚拟环境并安装 Django
  ```bash
  # 创建虚拟环境
  python -m venv venv

  # 激活虚拟环境（macOS/Linux）
  source venv/bin/activate

  # 安装指定版本 Django
  pip install django==4.0.4
  ```
### 1.3 创建并配置 Django 项目
  #### 创建 Django 项目
  ```bash
  django-admin startproject blog

  # 将项目目录重命名为 src
  mv blog src
  ```
  #### 修改项目配置文件 src/blog/settings.py
  ```python
  # 语言与时区设置
  LANGUAGE_CODE = 'zh-hans'
  TIME_ZONE = 'Asia/Shanghai'
  ```
### 1.4 创建并注册 Django 应用
  #### 创建 Django 应用
  ```bash
  cd src
  python manage.py startapp core
  ```
  #### 注册 core 应用到 src/blog/settings.py
  ```python
  INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'core',  # 新增应用
  ]
  ```
### 1.5 全局模板配置
  #### 创建全局模板目录
  ```bash
  mkdir src/templates
  ```
  #### 修改 src/blog/settings.py 中的 TEMPLATES 配置
  ```python
  TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / "templates"],  # 全局模板路径
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
          },
        },
    ]
  ```
### 1.6 全局静态资源配置
  #### 创建静态资源目录
  ```bash
  cd src
  mkdir static
  cd src/static
  mkdir img css js
  ```
  #### 修改项目配置文件 src/blog/settings.py
  ```python 
  # 告诉 Django 我们把所有的静态资源都放在 BASE_DIR/static/ 目录下
  STATICFILES_DIRS = [
      BASE_DIR / "static"
  ]
  ```
### 1.7 数据库迁移并查看表结构 
  #### Django 默认使用 SQLite 数据库，首次使用前需执行迁移命令来创建数据表
  ```bash
  python manage.py migrate
  ```
  #### 进入 Django Shell 查看数据库表
  ```bash
  cd src
  python manage.py shell
  ```
  #### 在 Shell 中执行以下代码查看所有表
  ```python
  >>> from django.db import connection
  >>> tables = connection.introspection.table_names()
  >>> for table in tables:
  ...     print(table)
  ... 
  auth_group
  auth_group_permissions
  auth_permission
  auth_user
  auth_user_groups
  auth_user_user_permissions
  django_admin_log
  django_content_type
  django_migrations
  django_session
  ```
### 1.8 创建 Admin 后台管理员（超级用户）
  ```bash
  python manage.py createsuperuser
  ```

## 2. 集成 Tailwind CSS

### 2.1 安装 Tailwind CSS
  ```bash
  cd src/static
  npm install tailwindcss@3 postcss autoprefixer
  npx tailwindcss init -p
  ```
### 2.2 配置 Tailwind CSS 
  #### 修改配置文件 src/static/tailwind.config.js
  ```javascript
  /** @type {import('tailwindcss').Config} */
  module.exports = {
      content: ["../templates/**/*.html"],
      theme: {
          extend: {},
      },
      plugins: [],
  };
  ```
  #### 创建输入文件 src/static/input.css
  ```css
  @tailwind base;
  @tailwind components;
  @tailwind utilities;
  ```
### 2.3 配置编译脚本
  #### 修改 src/static/package.json 
  ```json
  {
    "dependencies": {
      "autoprefixer": "^10.5.0",
      "postcss": "^8.5.15",
      "tailwindcss": "^3.4.19"
    },
    "scripts": {
    "build-css": "npx tailwindcss -i ./input.css -o ./css/output.css",
    "watch-css": "npx tailwindcss -i ./input.css -o ./css/output.css --watch"
    }
  }
  ```
### 2.4 编译 Tailwind CSS 
  ```bash
  cd src/static

  # 单次编译
  npm run build-css

  # 监听模式（开发时使用）
  npm run watch-css
  ``` 

## 3. 在模板中使用 Tailwind CSS

### 3.1 创建 index 模板文件
  #### 创建 src/templates/index.html
  ```html
  {% load static %}
  <!doctype html>
  <html lang="en">
    <head>
      <meta charset="UTF-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1.0" />
      <title>Document</title>
      <link rel="stylesheet" href="{% static 'css/output.css' %}" />
    </head>
    <body>
      <h1 class="text-red-500">Home Page</h1>
    </body>
  </html>
  ```
### 3.2 配置 URL 路由与视图函数
  #### 创建 src/core/urls.py
  ```python
  from django.urls import path
  from . import views

  urlpatterns = [
    path('',view=views.index,name="index"),
  ]
  ```
  #### 修改 src/blog/urls.py
  ```python
  from django.contrib import admin
  from django.urls import path,include

  urlpatterns = [
      path('admin/', admin.site.urls),
      path('',include('core.urls'))
  ]
  ```
  #### 编辑 src/core/views.py
  ```python
  from django.shortcuts import render

  def index(request):
      return render(request, "index.html")
  ```
  
## 4. 编写博客网页

### 4.1 配置 Tailwind 主题
  #### 编辑 src/static/tailwind.config.js，配置内容扫描路径与主题样式
  ```javascript
  /** @type {import('tailwindcss').Config} */
  module.exports = {
    
    // 告诉 Tailwind 模板文件中的 Tailwind 类名，按需生成 CSS
    content: ["../templates/**/*.html"],

    // ==================== 主题配置 ====================
    theme: {
      // ----- 容器配置 -----
      // 用于控制 .container 类的行为
      container: {
        // 自动水平居中
        center: true,
        // 自定义不同屏幕尺寸下的最大宽度
        screens: {
          md: "1120px",     // 中等屏幕及以上最大宽度为 1120px
          lg: "1120px",     // 大屏幕也是 1120px（不放大）
          xl: "1120px",     // 超大屏幕保持 1120px
          "2xl": "1120px",  // 2倍超大屏幕仍然固定为 1120px
        },
      },

    // 自定义颜色扩展
    extend: {
      colors: {
        primary: "#E84545",   // 主色调（红）
        secondary: "#903749", // 辅助色（暗红）
        tertiary: "#522546",  // 三级色（紫红）
        "blog-dark": "#2B2E4A", // 深色主题背景
        },
      },
    },

    plugins: [],
  };
  ```
### 4.2 创建页面模板
  #### 在 src/templates/ 目录下创建以下两个 HTML 文件：
  #### index.html – 博客首页
  ```html
  {% load static %}
  <!doctype html>
  <html lang="zh-CN">
    <head>
      <meta charset="UTF-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1.0" />
      <title>博客首页</title>
      <link rel="stylesheet" href="{% static 'css/output.css' %}" />
    </head>
    <body>
      <!-- 首页内容将在此添加 -->
    </body>
  </html>
  ```
  #### about.html – 关于页面
  ```html
  {% load static %}
  <!doctype html>
  <html lang="zh-CN">
    <head>
      <meta charset="UTF-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1.0" />
      <title>关于我</title>
      <link rel="stylesheet" href="{% static 'css/output.css' %}" />
    </head>
    <body>
      <!-- 关于页面内容将在此添加 -->
    </body>
  </html>
  ```
### 4.3 添加多页面视图与 URL 路由
  #### 编辑 src/core/views.py
  ```python
  from django.shortcuts import render

  # Create your views here.
  def index(request):
    return render(request,"index.html")

  def about(request):
    return render(request,"about.html")
  ```
  #### 配置 URL 路由
  ```python
  # src/core/urls.py
  urlpatterns = [
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
  ]
  ```
  ```python
  # src/blog/urls.py
  from django.urls import path
  from . import views

  urlpatterns = [
    path('',view=views.index,name="index"),
    path('about/',view=views.about,name="about"),
  ]
  ```
### 4.4 启动开发服务器
  #### 运行终端 1 – 编译并监听 CSS 变化
  ```bash
  source venv/bin/activate
  cd src/static
  npm run watch-css
  ```
  #### 运行终端 2 – 启动 Django 服务
  ```bash
  source venv/bin/activate
  cd src
  python manage.py runserver
  ```
### 4.5 Profile 个人信息数据库模型管理
  #### 编辑 src/core/models.py，创建 Profile 个人信息数据模型
  ```python
  from django.db import models
  from django.contrib.auth.models import User

  # Create your models here.

  class Profile(models.Model):
    """
    用户资料模型
    
    在 Django 中，定义好模型（models）并执行数据库迁移（makemigrations + migrate），
    即可自动在数据库中生成对应的数据表
    之后，视图函数（views）可通过模型类或模型实例来操作数据库，完成数据的读取与写入 
    """

    # models.OneToOneField: Profile 与 User 建立一对一关联，用于存储用户的扩展信息
    # on_delete=models.CASCADE: 当关联的 User 被删除时，对应的 Profile 也会自动删除
    # related_name='profile': 通过 User 对象可以这样访问：user.profile
    user = models.OneToOneField(User,on_delete=models.CASCADE,related_name='profile',verbose_name='用户')
    fullname = models.CharField('全名',max_length=20,blank=True)
    title = models.CharField('头衔',max_length=120,blank=True)
    avatar = models.ImageField('头像',default='avatars/avatar.png',upload_to='avatars')
    phone = models.CharField('手机',max_length=50,blank=True)
    wechat = models.CharField('微信',max_length=50,blank=True)
    qq = models.CharField('QQ',max_length=50,blank=True)
    email = models.CharField('邮箱',max_length=120,blank=True)
    url= models.URLField('网站',max_length=250,blank=True)
    github = models.URLField('GitHub',max_length=250,blank=True)
    bio = models.TextField('简介',blank=True)
    hits = models.IntegerField('点击',default=0)
    created = models.DateTimeField('创建时间',auto_now_add=True)
    
    def __str__(self):
      return f"{self.user.username} 的个人资料" 
    
    class Meta:
      verbose_name = '个人资料'
      verbose_name_plural = '个人资料'
  ```
### 4.6 配置媒体文件目录（用于用户头像等上传文件）
  #### 创建媒体文件目录（例如 avatars 用于存放头像）
  ```bash
  mkdir -p src/media/avatars
  ```
  #### 编辑 src/blog/settings.p，配置 Django 媒体文件设置，
  ```python
  # 新增媒体文件配置（用于用户上传的文件）
  MEDIA_URL = '/media/'           # 媒体文件的 URL 访问前缀
  MEDIA_ROOT = BASE_DIR / 'media' # 媒体文件在服务器上的存储路径
  ```
### 4.7 执行数据库迁移
  ```bash
  cd src
  python manage.py makemigrations
  python manage.py migrate
  ```
### 4.8 注册 Profile 模型到后台管理
  #### 编辑 src/core/admin.py，将 Profile 模型注册到 Admin 后台，以便可视化管理
  ```python
  # src/core/admin.py
  from django.contrib import admin
  from .models import Profile

  # Register your models here.
  class ProfileAdmin(admin.ModelAdmin):
    """
    ProfileAdmin 是一个 Django 后台管理类，用于自定义 Profile 模型在 Django admin 后台的显示和交互方式

    若不注册，则无法通过 Django 后台可视化管理该模型数据
    """

    list_display = ('user','fullname','title','phone','created')
    ordering = ('-created',)

  admin.site.register(Profile,ProfileAdmin)
  ```
### 4.9 通过 Django Shell 查看管理 Profile 模型数据
  ```bash
  cd src
  python manage.py shell
  ```
  ```python
  >>> from core.models import *
  >>> from django.contrib.auth.models import User
  >>> Profile.objects.all()
  <QuerySet [<Profile: smartcong 的个人资料>]>
  >>> Profile.objects.get(id=1)
  <Profile: smartcong 的个人资料>
  >>> p = Profile.objects.get(id=1)
  >>> p.user.username
  'smartcong'
  >>> p.fullname
  'smartcong'
  >>> p.email
  '382716405@qq.com'
  >>> p.avatar
  <ImageFieldFile: avatars/avatar.png>
  >>> p.avatar.url
  '/media/avatars/avatar.png'
  ```
### 4.10 将数据库数据传递到前端模板
  #### 通过视图函数（views）查询数据库，并将数据传递给模板（templates）进行渲染
  #### 编辑 src/core/views.py
  ```python
  from django.shortcuts import render
  from .models import Profile
  # Create your views here.
  def index(request):
    return render(request,"index.html")

  from django.shortcuts import render
  from .models import Profile
  # Create your views here.
  def index(request):
    return render(request,"index.html")

  def about(request):
    # item 是Profile 模型定义的一个实例
    item = Profile.objects.get(id=1)
    item.hits += 1
    item.save()
    # {"item": item} 表示将上面查询到的 item 对象以变量名 item 传递给 about.html 模板
    return render(request,"about.html",context={"item":item})
  ``` 
  #### 编辑 src/templates/about.html，模版（templates）中使用数据库数据
  ```html
  <!-- 左侧边栏 -->
  <div class="w-full md:w-2/5 bg-white mb-4 md:mr-4 rounded-xl shadow-md overflow-hidden">
    <!-- 顶部背景区域 -->
    <div class="relative h-36 bg-gradient-to-r from-purple-500 to-pink-500">
      <div class="absolute left-6 -bottom-12 flex items-end space-x-5">
        <!-- 头像 -->
        <img src="{{item.avatar.url}}" class="w-24 h-24 rounded-full border-4 border-white shadow-md object-cover" alt="{{item.fullname}}">
        <!-- 姓名与头衔 -->
        <div class="text-white pb-2">
          <h1 class="text-2xl font-semibold leading-tight">{{item.fullname}}</h1>
          <p class="text-sm text-white/80">{{item.title}}</p>
          <div class="mt-2 bg-white/90 backdrop-blur-sm text-gray-700 text-xs rounded-full px-3 py-1 shadow-sm inline-flex items-center gap-3">
            <span><span class="font-bold text-purple-600">28</span> 篇文章</span>
            <span class="w-px h-3 bg-gray-300"></span>
            <span><span class="font-bold text-purple-600">{{item.hits|safe}}</span> 热度</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 简介区域 -->
    <div class="mt-14 px-6">
      <h2 class="text-lg font-medium text-gray-800 mb-2 flex items-center gap-2">
        <span class="inline-block w-1 h-5 bg-purple-500 rounded-full"></span>
        关于我
      </h2>
      <p class="text-gray-600 text-sm leading-relaxed">{{item.bio}}</p>
    </div>

    <!-- 联系方式列表 -->
    <ul class="mt-4 mb-6 mx-6 space-y-2 text-sm text-gray-600">
      <li class="flex items-center gap-3 bg-gray-50 p-3 rounded-lg">
        <i class="fa fa-phone w-5 text-purple-500"></i>
        <span>{{item.phone}}</span>
      </li>
      <li class="flex items-center gap-3 bg-gray-50 p-3 rounded-lg">
        <i class="fab fa-weixin w-5 text-purple-500"></i>
        <span>{{item.wechat}}</span>
      </li>
      <li class="flex items-center gap-3 bg-gray-50 p-3 rounded-lg">
        <i class="fab fa-qq w-5 text-purple-500"></i>
        <span>{{item.qq}}</span>
      </li>
      <li class="flex items-center gap-3 bg-gray-50 p-3 rounded-lg">
        <i class="fas fa-envelope w-5 text-purple-500"></i>
        <span>{{item.email}}</span>
      </li>
      <li class="flex items-center gap-3 bg-gray-50 p-3 rounded-lg">
        <i class="fas fa-home w-5 text-purple-500"></i>
        <span>{{item.url}}</span>
      </li>
      <li class="flex items-center gap-3 bg-gray-50 p-3 rounded-lg">
        <i class="fab fa-github w-5 text-purple-500"></i>
        <a target="_blank" href="{{item.github}}" class="text-purple-600 hover:underline truncate">{{item.github}}</a>
      </li>
    </ul>
  </div>
  ...
  ``` 
### 4.11 配置媒体文件路由（与头像有关）
  #### 编辑 src/blog/urls.py
  ```python
  from django.urls import path
  from django.conf import settings
  from . import views
  from django.conf.urls.static import static

  urlpatterns = [
    path('',view=views.index,name="index"),
    path('about/',view=views.about,name="about"),
  ]

  # 开发环境下提供媒体文件服务
  if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
  ``` 

## 5. 创建博文日志详情页（details.html）

### 5.1 创建博文日志详情页模版（details.html）
  #### 编辑 src/templates/details.html
  ```
  
  ```
### 5.2 创建 details 视图函数
  #### 编辑 src/core/views.py
  ```python
  from django.shortcuts import render
  from .models import Profile,Category,Post

  ...

  # pid 传递的参数
  def details(request,pid):
    # item 是从数据库中获取的 单篇博客文章对象
    item = Post.objects.get(id=pid)
    tags = item.tags.split(",")
    return render(request,"details.html",context={"item":item,"tags":tags})
  ```
### 5.3 配置 URL 路由
  #### 编辑 src/core/urls.py
  ```python
  from django.urls import path
  from django.conf.urls.static import static
  from django.conf import settings
  from . import views

  urlpatterns = [
    ...
    path('posts/<int:pid>/',view=views.details,name="details"),
  ]

  if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
  ```
### 5.4 创建 Category、Post 模型
  #### 编辑 src/core/models.py
  ```python
  from django.db import models
  from django.contrib.auth.models import User

  # Create your models here.

  class Profile(models.Model):
    """用户资料模型
    """
    # models.OneToOneField：Profile 与 User 建立一对一关联，用于存储用户的扩展信息
    # on_delete=models.CASCADE：当关联的 User 被删除时，对应的 Profile 也会自动删除
    # related_name='profile'：通过 User 对象可以这样访问：user.profile
    user = models.OneToOneField(User,on_delete=models.CASCADE,related_name='profile',verbose_name='用户')
    fullname = models.CharField('全名',max_length=20,blank=True)
    title = models.CharField('头衔',max_length=120,blank=True)
    avatar = models.ImageField(
      '头像',default='avatars/avatar.png',upload_to='avatars')
    phone = models.CharField('手机',max_length=50,blank=True)
    wechat = models.CharField('微信',max_length=50,blank=True)
    qq = models.CharField('QQ',max_length=50,blank=True)
    email = models.CharField('邮箱',max_length=120,blank=True)
    url= models.URLField('网站',max_length=250,blank=True)
    github = models.URLField('GitHub',max_length=250,blank=True)
    bio = models.TextField('简介',blank=True)
    hits = models.IntegerField('点击',default=0)
    created = models.DateTimeField('创建时间',auto_now_add=True)
    
    def __str__(self):
      return f"{self.user.username} 的个人资料" 
    
    class Meta:
      verbose_name = '个人资料'
      verbose_name_plural = '个人资料'

  class Category(models.Model):
    """日志分类模型"""
    # slug 就是把标题翻译成"干净"的网址格式
    slug = models.SlugField('地址缩写',max_length=120)
    name = models.CharField('名字',max_length=50)
    description = models.CharField('描述',max_length=250,blank=True)
    order = models.IntegerField('排序',default=0)
    
    def __str__(self):
      return self.name
    
    class Meta:
      ordering = ('-order','id')
      verbose_name = '日志分类'
      verbose_name_plural = '日志分类'

  class Post(models.Model):
    """博文日志模型"""
    STATUS_CHOICES = (
      ('draft','草稿'),
      ('published','已发布')
    )

    title = models.CharField('标题',max_length=250)
    slug = models.SlugField('地址缩写',max_length=120,unique_for_date='created')
    # category：外键关联 Category 实例，一篇文章属于一个分类
    category = models.ForeignKey(Category,on_delete=models.CASCADE,related_name='posts',verbose_name='分类')
    # author：外键关联 User 实例（Django内置用户），记录作者
    author = models.ForeignKey(User,on_delete=models.CASCADE,related_name='blog_posts',verbose_name='作者')
    img = models.ImageField('图片',upload_to='uploads',blank=True,null=True)
    summary = models.CharField('摘要',max_length=250,blank=True)
    body = models.TextField('正文')

    tags = models.CharField('标签',max_length=200)

    views = models.IntegerField('浏览数',default=0)
    flag = models.BooleanField('标记',default=False)
    status = models.CharField('状态',max_length=120,choices=STATUS_CHOICES,default='draft')

    updated = models.DateTimeField('更新时间',auto_now=True)
    created = models.DateTimeField('创建时间',auto_now_add=True)

    def __str__(self):
      return self.title
    
    class Meta:
      verbose_name = '博文日志'
      verbose_name_plural = '博文日志'
      ordering = ('-created',)
  ```
### 5.5 创建 uploads 目录（存放上传的博文图片）
  ```bash
  mkdir -p src/media/uploads
  ```
### 5.6 执行数据库迁移
  ```bash
  cd src
  python manage.py makemigrations
  python manage.py migrate
  ```
### 5.7 将 Category 、Post 模型注册到后台
  #### 编辑 src/core/admin.py
  ```python
  from django.contrib import admin
  from .models import Profile,Category,Post
  from django import forms

  # Register your models here.

  # ----- Profile 管理 -----
  class ProfileAdmin(admin.ModelAdmin):
    """
    ProfileAdmin 是一个 Django 后台管理类，用于自定义 Profile 模型在 Django admin 后台的显示和交互方式

    若不注册，则无法通过 Django 后台可视化管理该模型数据
    """
    list_display = ('user','fullname','title','phone','created')
    ordering = ('-created',)

  admin.site.register(Profile,ProfileAdmin)


  # ----- Category 管理 -----
  # 将 description 字段的输入控件改为多行文本输入框（Textarea），而不是默认的单行输入框
  class CategoryAdminForm(forms.ModelForm): 
    """类别管理表单"""
    class Meta:
      model = Category
      fields = '__all__'
      widgets = {
        'description':forms.Textarea
      }

  @admin.register(Category)
  class CategoryAdmin(admin.ModelAdmin):
    """类别后台管理"""
    form = CategoryAdminForm
    list_display = ('slug','name','order')
    list_editable = ('order',) 


  # ----- Post 管理 -----
  # 将 summary 字段的输入控件改为多行文本输入框（Textarea），而不是默认的单行输入框
  class PostAdminForm(forms.ModelForm): 
    """日志管理表单"""
    class Meta:
      model = Post
      fields = '__all__'
      widgets = {
        'summary':forms.Textarea
      }

  @admin.register(Post)
  class PostAdmin(admin.ModelAdmin):
    """日志后台管理"""
    form = PostAdminForm
    list_display = ('title','slug','category','views','flag','status')
    search_fields = ('title','body')
    list_filter = ('category','flag','status')
    date_hierarchy = 'created'
    ordering = ('-created','status')
  ```
### 5.8 通过 Django Shell 插入模型数据
  #### 插入 Category 模型数据
  ```bash
  cd src
  python manage.py shell
  ```
  ```python
  >>> from core.models import *
  >>> c1 = Category()
  >>> c1.slug="Python"
  >>> c1.name="Python"
  >>> c1.save()
  >>> c2 = Category()
  >>> c2.slug="Django"
  >>> c2.name="Django"
  >>> c2.save()
  >>> c3=Category()
  >>> c3.slug="mood"
  >>> c3.name="心情随笔"
  >>> c3.order=10
  >>> c3.save()
  >>> c4=Category()
  >>> c4.slug="SQL"
  >>> c4.name="SQL"
  >>> c4.save()
  >>> Category.objects.all()
  <QuerySet [<Category: 心情随笔>, <Category: Python>, <Category: Django>, <Category: SQL>]>
  >>> categories = Category.objects.all()
  >>> for cat in categories:
  ...     print(f"ID: {cat.id}, Name: {cat.name}")
  ID: 3, Name: 心情随笔
  ID: 1, Name: Python
  ID: 2, Name: Django
  ID: 4, Name: SQL
  ```
  #### 插入 Post 模型数据
  ```bash
  cd src
  python manage.py shell
  ```
  ```python
  >>> import random
  >>> import datetime
  >>> from django.contrib.auth.models import User
  >>> from core.models import *
  >>> for i in range(1,36):
  ...     p = Post()
  ...     p.title=f"文章标题文本 {i}"
  ...     p.slug=f"article-{p.id}"
  ...     p.category=random.choice(Category.objects.all())
  ...     p.author=User.objects.get(username="smartcong")
  ...     p.summary=f"文章摘要内容文本{i}"*5
  ...     p.body=f"文章摘要内容文本{i}"*50
  ...     p.tags="django,python,mongodb"
  ...     p.views=random.randint(1,999)
  ...     p.flag=random.choice([True,False])
  ...     p.status="published"
  ...     p.save()
  >>> post = Post.objects.get(id=35)
  >>> item.img.url
  '/media/uploads/420-800x600.jpg'
  >>> Post.objects.all()
  <QuerySet [<Post: 文章标题文本 35>, <Post: 文章标题文本 34>, <Post: 文章标题文本 33>, <Post: 文章标题文本 32>, <Post: 文章标题文本 31>, <Post: 文章标题文本 30>, <Post: 文章标题文本 29>, <Post: 文章标题文本 28>, <Post: 文章标题文本 27>, <Post: 文章标题文本 26>, <Post: 文章标题文本 25>, <Post: 文章标题文本 24>, <Post: 文章标题文本 23>, <Post: 文章标题文本 22>, <Post: 文章标题文本 21>, <Post: 文章标题文本 20>, <Post: 文章标题文本 19>, <Post: 文章标题文本 18>, <Post: 文章标题文本 17>, <Post: 文章标题文本 16>, '...(remaining elements truncated)...']>
  ```
### 5.8 编辑视图函数
  #### 编辑 src/core/views.py
  ```python
  from django.shortcuts import render
  from .models import Profile,Category,Post
  
  # Create your views here.
  def index(request):
    return render(request,"index.html")

  def about(request):
    # item 是Profile 模型定义的一个实例
    item = Profile.objects.get(id=1)
    item.hits += 1
    item.save()
    # {"item": item} 表示将上面查询到的 item 对象以变量名 item 传递给 about.html 模板
    return render(request,"about.html",context={"item":item})

  # id 传递的参数
  def details(request,pid):
    # item 是从数据库中获取的 单篇博客文章对象
    item = Post.objects.get(id=pid)
    tags = item.tags.split(",")
    return render(request,"details.html",context={"item":item,"tags":tags})
  ```
### 5.9 模版中使用数据（details.html）
  #### 编辑 src/templates/details.html
  ```html
  <!-- 
    数据关联说明：
    - 文章（item）关联一个用户（User）作为作者
    - 每个用户（User）关联一个个人资料（Profile）
    - 文章（item）关联一个分类（Category）
  -->

  <div class="w-full bg-white p-2 md:w-3/4 md:mr-4">
    <p>
      <span class="bg-primary text-white py-1 px-4 text-sm"
        >{{item.category.name}}</span
      >
    </p>

    <!-- 标题 -->
    <h1 class="text-4xl font-light my-4">{{item.title}}</h1>

    <!-- 作者 & 时间 -->
    <div class="flex justify-between text-sm text-gray-400">
      <div class="flex items-center space-x-4">
        <img
          style="width: 30px; height: 30px"
          src="{{item.author.profile.avatar.url}}"
          alt="{{item.author.profile.fullname}}"
          class="rounded-full"
        />
        <span>{{item.author.profile.fullname}}</span>
        <span><i class="fas fa-clock">{{item.created}}</i></span>
      </div>
      <div>
        <span class="mr-4"><i class="fas fa-comment"></i>25</span>
        <span class="mr-4"><i class="fas fa-eye"></i>{{item.views}}</span>
      </div>
    </div>

    <!-- 正文 -->
    <div class="my-6 space-y-4">
      {% if item.img %}
      <img src="{{item.img.url}}" alt="{{item.title}}" />
      {% endif %}
      <img src="http://picsum.photos/800/400" alt="" />
      <div>{{item.body|safe}}</div>
    </div>

    <!-- 文章标签 -->
    <div class="my-4 border-y py-6 space-x-2 text-sm">
      <span><i class="fas fa-tag"></i>标签：</span>
      {% for tag in tags %}
      <span class="py-1 px-2 bg-blog-dark text-white uppercase">{{tag}}</span>
      {% endfor %}
    </div>
  </div>
  ...
  ```

## 6. 集成 Django Summernote 富文本编辑器

### 6.1 安装 Django Summernote 
  ```bash
  pip install django-summernote
  ```
### 6.2 将 django_summernote 添加到应用列表
  #### 编辑 src/blog/settings.py
  ```python
  # Application definition

  INSTALLED_APPS = [
    ...
    'django_summernote',
  ]
  ```
### 6.3 媒体文件配置（用于图片上传）
  #### 编辑 src/blog/settings.py
  ```python
  # 新增媒体文件配置（用于用户上传的文件）
  MEDIA_URL = '/media/'           # 媒体文件的 URL 访问前缀
  MEDIA_ROOT = BASE_DIR / 'media' # 媒体文件在服务器上的存储路径
  ```
### 6.4 配置 URL 路由
  #### 编辑 src/blog/urls.py
  ```python
  from django.urls import include, path

  urlpatterns = [
      ...
      path('summernote/', include('django_summernote.urls')),
]
  ```
### 6.5 执行数据库迁移
  ```bash
  cd src
  python manage.py makemigrations
  python manage.py migrate
  ```
### 6.6 在 Admin 中使用 Summernote 
  #### 编辑 src/core/admin.py
  ```python
  from django.contrib import admin
  from .models import Profile,Category,Post
  from django import forms

  from django_summernote.admin import SummernoteModelAdmin
  from django_summernote.widgets import SummernoteWidget,SummernoteInplaceWidget

  # ----- Post 管理 -----
  # 将 summary 字段的输入控件改为多行文本输入框（Textarea），而不是默认的单行输入框
  class PostAdminForm(forms.ModelForm): 
    """日志管理表单"""
    class Meta:
      model = Post
      fields = '__all__'
      widgets = {
        'summary':forms.Textarea, # Post 摘要用普通多行文本
        'body':SummernoteWidget(),  # Post 正文用富文本编辑器
      }

  @admin.register(Post)
  class PostAdmin(admin.ModelAdmin):
    """日志后台管理"""
    form = PostAdminForm
    list_display = ('title','slug','category','views','flag','status')
    search_fields = ('title','body')
    list_filter = ('category','flag','status')
    date_hierarchy = 'created'
    ordering = ('-created','status')
  ```

## 7. 日志详情页（details.html）的快速链接(上一篇/下一篇)

### 7.1 视图函数
  #### 编辑 src/core/views.py
  ```python
  from django.shortcuts import render
  from .models import Profile,Category,Post

  ...

  # id 传递的参数
  def details(request,pid):
    # item 是从数据库中获取的 单篇博客文章对象
    item = Post.objects.get(id=pid)
    tags = item.tags.split(",")

    try:
      prev_post = item.get_previous_by_created()
    except Post.DoesNotExist:
      prev_post = None
    
    try:
      next_post = item.get_next_by_created()
    except Post.DoesNotExist:
      next_post = None
    
    return render(request,"details.html",
                  context={
                          "item":item,
                          "tags":tags,
                          "prev_post":prev_post,
                          'next_post':next_post
                        })
  ``` 
### 7.2 更新日志详情页模板（details.html）
  #### 在 src/templates/details.html 中添加
  ```html
  ...

  <!-- 上一篇/下一篇导航 -->
  <div class="my-6 flex flex-col md:flex-row justify-between">
    <div class="flex w-full md:w-1/2 justify-between items-center space-x-2 md:border-r">
      <div class="w-1/4">
        {% if prev_post %}
        <img
          class="rounded-md"
          style="width: 140px"
          src="{% if prev_post.img %}{{ prev_post.img.url }}{% else %}https://picsum.photos/140/125{% endif %}"
          alt="{{prev_post.title}}"
        />
        {% endif %}
      </div>
      <div class="w-3/4">
        <div class="text-sm">
          <i class="fas fa-caret-left text-primary"></i>
          上一篇
        </div>
        {% if prev_post %}
        <!-- URL 路由反向解析 -->
        <h4><a href="{% url 'details' prev_post.id %}">{{prev_post.title}}</a></h4>
        {% else %}
        <h4>没有了</h4>
        {% endif %}
      </div>
    </div>

    <div class="flex w-full md:w-1/2 justify-between items-center space-x-2">
      <div class="w-3/4 md:justify-end md:text-right">
        <div class="text-sm">
          下一篇
          <i class="fas fa-caret-right text-primary"></i>
        </div>
        {% if next_post %}
        <!-- URL 路由反向解析 -->
        <h4><a href="{% url 'details' next_post.id %}">{{next_post.title}}</a></h4>
        {% else %}
        <h4>没有了</h4>
        {% endif %}
      </div>
      <div class="w-1/4">
        {% if next_post %}
        <img
          class="rounded-md"    
          style="width: 140px"
          src="{% if next_post.img %}{{ next_post.img.url }}{% else %}https://picsum.photos/140/125{% endif %}"
          alt="{{next_post.title}}"
        />
        {% endif %}
      </div>
    </div>
  </div>
  
  ...

  ```

## 8. 创建博文日志列表页（post-list.html）

### 8.1 创建博文日志列表页模版（post-list.html）
  #### 创建 src/templates/post-list.html
  ```html

  ```
### 8.2 创建博文日志列表页（post-list.html）的视图函数
  #### 编辑 src/core/views.py
  ```python
  from django.shortcuts import render
  from .models import Profile,Category,Post

  ...

  def posts(request):
    items = Post.objects.filter(status='published')[:10]
    categories = Category.objects.all()
    return render(request,"post-list.html",{
      "items":items,
      "categories":categories
    })
  ```
### 8.3 配置博文日志列表页（post-list.html）的 URL

  #### 编辑 src/core/urls.py
  ```python
  from django.urls import path
  from django.conf.urls.static import static
  from django.conf import settings
  from . import views

  urlpatterns = [
    ...
    path('posts/',view=views.posts,name="posts"),
  ]

  if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
  ```

## 9. 配置 index 首页菜单按钮链接
  #### 编辑 src/templates/base.html
  ```html
  ...

  <div class="flex justify-between items-center">
    <a class="mr-4 py-3" href="/">
      <img class="w-10" src="{% static 'img/logo.svg'%}" alt="Blog" />
    </a>
    <span>优特编程</span>
  </div>
  <div class="hidden md:flex items-center space-x-5">
    <a class="py-5 px-3 text-blog-dark" href="/">
      <i class="fa fa-home text-primary"></i>
      首 页
    </a>
    <a class="py-5 px-3 text-blog-dark" href="{% url 'posts' %}">
      <i class="fa fa-newspaper text-primary"></i>
      博文日志
    </a>
    <a class="py-5 px-3 text-blog-dark" href="{% url 'about' %}">
      <i class="fa fa-laptop-code text-primary"></i>
      关于我
    </a>
  </div>

  ...

  <!-- Mobile Menu -->
  <div class="mobile-menu hidden md:hidden">
    <a class="block py-2 px-4 text-sm hover:bg-blog-dark hover:text-white" href="/">博文日志</a>
    <a class="block py-2 px-4 text-sm hover:bg-blog-dark hover:text-white" href="{% url 'posts' %}">关于我</a>
    <a class="block py-2 px-4 text-sm hover:bg-blog-dark hover:text-white" href="{% url 'about' %}">首页</a>
  </div>

  ...
  ```

## 10. 实现 index 首页模版与数据库数据绑定

### 10.1 视图函数
  #### 编辑 src/core/views.py
  ```python
  from django.shortcuts import render
  from .models import Profile,Category,Post


  # Create your views here.
  def index(request):
    # 过滤出状态为发布的最新10篇日志
    items = Post.objects.filter(status='published')[:10]
    return render(request,"index.html",context={"items":items})
  ```
### 10.2 在模版中实现数据绑定
  #### 编辑 src/templates/post-list.html
  ```html
  ...

  {% for item in items %}
  <!-- Article Item -->
  <div class="flex flex-col md:flex-row justify-between items-center mb-2">
    <div class="w-full md:w-1/4 md:mr-4 relative">
      <img
        class="object-cover w-full md:w-60"
        src="{% if item.img %}{{ item.img.url }}{% else %}https://picsum.photos/id/110/240/160{% endif %}"
        alt="{{item.title}}"
      />
      <span class="absolute bg-primary text-white text-sm px-2 top-2 right-2">{{item.category.name}}</span>
    </div>
    <!-- Title & Summary -->
    <div class="md:w-3/4 mt-2">
      <h3 class="text-lg"><a href="{% url 'details' item.id %}">{{item.title}}</a></h3>
      <p class="text-sm mt-1">
        <i class="fa fa-clock"></i>
        {{item.created}}
      </p>
      <p class="my-1">{{item.summary|safe}}</p>
      <div class="text-sm flex justify-between">
        <div class="flex items-center justify-between space-x-4">
          <img class="w-7 rounded-full" src="{{item.author.profile.avatar.url}}" alt="{{item.author.profile.fullname}}" />
          <span>{{item.author.profile.fullname}}</span>
        </div>
        <div class="flex space-x-4">
          <span>
            <i class="fa fa-comment"></i>
            229
          </span>
          <span>
            <i class="fa fa-eye"></i>
            {{item.views}}
          </span>
        </div>
      </div>  
    </div>
  </div>
  {% endfor %}

  ...
  ```

## 11. 创建博文日志列表页（post-list.html）

### 11.1 创建博文日志列表页模版（post-list.html）
  #### 创建 src/templates/post-list.html
  ```
  
  ```
### 11.2 视图函数
  #### 编辑 src/core/views.py
  ```python
  from django.shortcuts import render
  from .models import Profile,Category,Post

  ...

  def posts(request):
    items = Post.objects.filter(status='published')[:10]
    categories = Category.objects.all()
    return render(request,"post-list.html",{
      "items":items,
      "categorires":categories,
    })
  ```
### 11.3 配置 URL 路由
  #### 编辑 src/core/urls.py
  ```python
  from django.urls import path
  from django.conf.urls.static import static
  from django.conf import settings
  from . import views

  urlpatterns = [
    ...
    path('posts/',view=views.posts,name="posts"),
  ]

  if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
  ```
### 11.4 博文日志列表页（post-list.html）添加 上/下 页按钮
  #### 编辑 src/templates/post-list.html，更新模板添加分页按钮
  ```html
  ···

  <!-- 分页按钮 -->
  <div class="container flex justify-center mx-auto py-4">
    <ul class="flex">
      {% if items.has_previous %}
      <!-- <li><a href="?page={{items.previous_page_number}}" class="align-middle mx-4 h-10 py-3 px-5 text-blog-dark bg-white border border-blog-dark">前页</a></li> -->
      <li><a href="{% url 'posts' %}?page={{items.previous_page_number}}" class="align-middle mx-4 h-10 py-3 px-5 text-blog-dark bg-white border border-blog-dark">前页</a></li>
      {% endif %}
      {% if items.has_next %}
      <!-- <li><a href="?page={{items.next_page_number}}" class="align-middle mx-4 h-10 py-3 px-5 text-blog-dark bg-white border border-blog-dark">后页</a></li> -->
      <li><a href="{% url 'posts' %}?page={{items.next_page_number}}" class="align-middle mx-4 h-10 py-3 px-5 text-blog-dark bg-white border border-blog-dark">后页</a></li>
      {% endif %}
    </ul>
  </div>

  ···
  ```
  #### 编辑 src/core/views.py，更新 posts 视图函数实现分页功能
  ```python
  from django.shortcuts import render
  from .models import Profile,Category,Post
  from django.core.paginator import Paginator,EmptyPage,PageNotAnInteger

  ...

  def posts(request):

    # 过滤出状态为发布的日志
    # items = Post.objects.filter(status='published')[:10]

    items = Post.objects.all()
    paginator = Paginator(items,10) # 分页器
    page = request.GET.get('page')  # 地址栏获取查询字符串页码   

    try:
      items = paginator.page(page)  # 获得 page 页的结果集
    except PageNotAnInteger:
      items = paginator.page(1)     # 获取页码异常就转跳到第一页
    except EmptyPage:
      items = paginator.page(paginator.num_pages) # 页码超出范围就跳转到最后一页

    categories = Category.objects.all()
    return render(request,"post-list.html",{
      "items":items,                # items 就是第 page 页的内容
      "categories":categories
    })
  ```

## 12. 博文标签功能

### 12.1 安装 django-taggit
  ```bash
  pip install django-taggit
  ```
### 12.2 将 django-taggit 添加到应用列表
  ##### 编辑 src/blog/settings.py
  ```python
  # Application definition

  INSTALLED_APPS = [
    ...
    'taggit', # 新增标签应用
  ]
  ```
### 12.3 修改 Post 模型的 tags 字段
  #### 编辑 src/core/models.py
  ```python
  ...
  from taggit.managers import TaggableManager

  class Post(models.Model):
    """博文日志模型"""
    # ... 其他字段 ...
    
    # 注释掉原来的 CharField
    # tags = models.CharField('标签', max_length=200)
    
    # 使用 TaggableManager
    tags = TaggableManager("标签")
    
    # ... 其他方法 ...
  ```
### 12.4 执行数据库迁移
  ```bash
  cd src
  python manage.py makemigrations
  python manage.py migrate
  ```
### 12.5 在 Admin 后台添加标签
  #### 登录 Django Admin 后台，在博文日志编辑页面添加标签（多个标签用逗号分隔）：
  ```text
  标签：JavaScript, django, python
  ```
  #### 查看标签数据
  ```bash
  cd src
  python manage.py shell
  ```
  ```python
  >>> from core.models import Post
  >>> for p in Post.objects.all():
  ...     if len(p.tags.all()) > 0:
  ...             print(p.title, [tag.name for tag in p.tags.all()])
  ... 
  Python 函数定义 ['JavaScript', 'django', 'c++', 'ipython']
  Python 必知必会技巧 ['django', '网站', 'ipython']
  Lambda 表达式妙用 ['JavaScript', 'c++', 'django', 'ipython']
  文章标题文本 31 ['日记']
  文章标题文本 30 ['日记']
  文章标题文本 26 ['Jinjia', 'Vue', 'ipython']
  文章标题文本 13 ['Flask', 'SQL', 'Vue', 'ipython']
  ```
### 12.6 更新 details 视图函数
  #### 编辑 src/core/views.py，注释 tags
  ```python
  from django.shortcuts import render
  from .models import Profile,Category,Post
  from django.core.paginator import Paginator,EmptyPage,PageNotAnInteger

  # id 传递的参数
  def details(request,pid):
    # item 是从数据库中获取的 单篇博客文章对象
    item = Post.objects.get(id=pid)

    # 不再需要手动分割 tags，django-taggit 会自动处理
    # tags = item.tags.split(",")

    # 获取上一篇博文（按创建时间）
    try:
      prev_post = item.get_next_by_created()
    except Post.DoesNotExist:
      prev_post = None
    
    # 获取上一篇博文（按创建时间）
    try:
      next_post = item.get_previous_by_created()
    except Post.DoesNotExist:
      next_post = None
    
    return render(request,"details.html",
                  context={
                          "item":item,
                          # "tags":tags,
                          "prev_post":prev_post,
                          'next_post':next_post
          })
  ```
### 12.7 更新日志详情页（details.html）模版
  #### 编辑 src/templates/details.py
  ```html
  ...

  <!-- 文章标签 -->
  <div class="my-4 border-y py-6 space-x-2 text-sm">
    <span>
      <i class="fas fa-tag"></i>
      标签：
    </span>
    <!-- item 是从数据库中获取的 单篇博客文章对象 -->
    <!-- item.tags.all 由 django-taggit 提供 -->
    {% for tag in item.tags.all %}
    <span class="py-1 px-2 bg-blog-dark text-white uppercase">{{tag}}</span>
    {% endfor %}
  </div>

  ...
  ```
### 12.8 实现按标签和分类过滤
  #### 编辑 src/core/views.py，更新 posts 视图函数
  ```python
  ...
  from taggit.models import Tag # 新增导入

  def posts(request):

    # 过滤出状态为发布的日志
    # items = Post.objects.filter(status='published')[:10]

    # 获取所有博文
    items = Post.objects.all()

    # ----- 按标签过滤 -----
    # 从地址栏获取 tag 参数（http://127.0.0.1:8000/posts/?tag=python）
    tag = request.GET.get('tag',None) # tag 是地址栏的传值（http://127.0.0.1:8000/posts/?tag=python）, tag 是下方的标签
    
    if tag:
      tag_obj = Tag.objects.get(slug=tag)
      items = items.filter(tags__in=[tag_obj]) # tag_obj in tags

    # ----- 按分类过滤 -----
    # 从地址栏获取 cat 参数（http://127.0.0.1:8000/posts/?cat=1）
    cat = request.GET.get('cat',None) # cat 是地址栏的传值（http://127.0.0.1:8000/posts/?cat=1）, cat 是上方的标签
    
    if cat:
      items = items.filter(category__id=cat)    # 过滤属于该分类的文章

    ...
  ```
  #### 编辑 src/templates/details.html，让日志详情页（details.html）标签列表具有点击过滤的功能
  ```html 
  ...

  <!-- 文章标签 -->
  <div class="my-4 border-y py-6 space-x-2 text-sm">
    <span><i class="fas fa-tag"></i>标签：</span>
    <!-- item 是从数据库中获取的 单篇博客文章对象 -->
    {% for tag in item.tags.all %}
    <span class="py-1 px-2 bg-blog-dark text-white uppercase">
      <!-- 点击标签跳转到博文列表页并过滤该标签 -->
      <a href="{% url 'posts' %}?tag={{tag.slug}}">{{tag}}</a>
    </span>
    {% endfor %}
  </div>

  ...
  ```
  #### 编辑 src/templates/post-list.html，让博文日志列表页（post-list.html）分类导航标签具有点击过滤的功能
  ```html
  ...
  
  <!-- 博文日志分类导航标签栏 -->
  <div class="w-full my-4 border-b-2 border-b-primary">
    <ul class="flex items-center flex-row space-x-1">
      <!-- 全部链接 -->
      {% if not request.GET.cat %}
      <l class="bg-primary text-white py-1 px-3"><a href="{% url 'posts' %}">全部</a></l>
      {% else %}
      <l class="bg-gray-100 text-white py-1 px-3"><a href="{% url 'posts' %}">全部</a></l>
      {% endif %}

      <!-- 各分类链接 -->
      {% for category in categories %}
      {% if request.GET.cat == cat.id|to_str %}
      <!-- 点击标签跳转到博文列表页并过滤该标签 -->
      <l class="bg-primary text-white py-1 px-3"><a href="{% url 'posts' %}?cat={{category.id}}">{{category.name}}</a></l>
      {% else %}
      <l class="bg-gray-100 text-black py-1 px-3"><a href="{% url 'posts' %}?cat={{category.id}}">{{category.name}}</a></l>
      {% endif %}
      {% endfor %}
    </ul>
  </div>
  
  ...
  ```
  #### 创建自定义模版标签（用于类型转换）
  ```bash
  cd src/core
  mkdir -p templatetags
  touch templatetags/__init__.py
  touch templatetags/core_extras.py
  ```
  #### 编辑 src/core/templatetags/core_extras.py
  ```python
  from django import template

  register = template.Library()

  # 定义转化为字符串的过滤器
  # 用途：在模板中将整数类型的 category.id 转换为字符串进行比较
  @register.filter(name="to_str")
  def to_str(value):
    """将任意值转换为字符串"""  
    return str(value)
  ```
  #### 编辑 src/templates/post-list.html，在 post-list.html 模板中加载自定义标签
  ```html
  {% load core_extras %}  <!-- 在模板顶部添加自定义模板标签 -->
  ```     

## 13. 博文日志详情页（details.html）评论功能

### 13.1 创建 Comment 模型并完成数据库迁移
  #### 编辑 src/core/models.py
  ```python
  class Comment(models.Model):
  """日志评论"""
  # 每段评论仅从属于一篇博文日志，而每篇博文日志可拥有多条评论
  post = models.ForeignKey(Post,on_delete=models.CASCADE,related_name="comments",verbose_name="日志")
  name = models.CharField("用户名",max_length=120)
  ip = models.CharField("IP",max_length=50,blank=True)
  body = models.TextField("正文")

  active = models.BooleanField("有效",default=True)
  created = models.DateTimeField("评论时间",auto_created=True)

  def __str__(self):
    return f"<{self.name}> 针对 《{self.post}》 的评论"
  
  class Meta:
    ordering = ('-created',)
    verbose_name = '日志评论'
    verbose_name_plural = '日志评论'
  ```
  #### 执行数据库迁移
  ```bash
  cd src
  python manage.py makemigrations
  python manage.py migrate
  ```
  #### 删除迁移文件并回滚数据库
  ```bash
  # 1. 先回滚到第三次迁移
  python manage.py migrate app_name 0003

  # 2. 删除第四次迁移文件
  rm app_name/migrations/0004_*.py

  # 3. 重新生成迁移
  python manage.py makemigrations

  # 4. 应用新的迁移
  python manage.py migrate
  ```
### 13.2 将 Comment 模型注册到 Admin  后台
  #### 编辑 src/core/admin.py
  ```python
  # 注册日志评论管理
  @admin.register(Comment)
  class CommentAdmin(admin.ModelAdmin):
    list_display = ('post','name','ip','active','created')
    list_filter = ('active','created')
    ordering = ('-created',)
  ```
### 13.3 通过 Django Shell 插入 Comment 模型数据
  ```bash
  cd src
  python manage.py shell
  ```
  ```python
  >>> from core.models import *
  >>> p35 = Post.objects.get(id=35)
  >>> p35
  <Post: 文章标题文本 35>
  >>> for i in range(1,8):
  ...     c = Comment()
  ...     c.post = p35
  ...     c.name = f"用户{i}"
  ...     c.ip = "202.141.4.33"
  ...     c.body = "不错的文章，期待新作。" * 5
  ...     c.save()
  >>> for c in Comment.objects.all():
  ...     print(c)
  ... 
  <用户7> 针对 《文章标题文本 35》 的评论
  <用户6> 针对 《文章标题文本 35》 的评论
  <用户5> 针对 《文章标题文本 35》 的评论
  <用户4> 针对 《文章标题文本 35》 的评论
  <用户3> 针对 《文章标题文本 35》 的评论
  <用户2> 针对 《文章标题文本 35》 的评论
  <用户1> 针对 《文章标题文本 35》 的评论
  ```
### 13.4 在日志详情页（details.html）添加评论模块
  #### 编辑 src/templates/details.py，在模板文件中添加评论展示区域和评论表单
  ```html
  ...

  <!-- 日志评论模块开始 -->
  <div class="my-6">
    <!-- 评论表单 -->
    <div>
      <form action="">
        <p class="mb-2">
          <input class="border rounded-md p-2 text-sm" placeholder="姓名" type="text" name="name" id="name" />
        </p>
        <p>
          <textarea
            class="w-full border rounded-md p-2 text-sm"
            name="body"
            id="body"
            cols="30"
            rows="3"
            placeholder="留下您的评论"
          ></textarea>
        </p>
        <div class="text-right my-2">
          <input
            type="submit"
            value="提交"
            class="bg-primary py-1 px-4 text-sm text-white rounded-full cursor-pointer"
          />
          <input type="reset" value="取消" class="border py-1 px-4 text-sm rounded-full cursor-pointer" />
        </div>
      </form>
    </div>

    <!-- 评论列表 -->
    <h4 class="text-xl border-b py-4 mb-4"><span class="border-b-4 border-b-primary py-4">精彩评论</span></h4>
    {% for comment in item.comments.all %} 
    {% if comment.active %}
    <div class="flex my-4">
      <div class="mr-4">
        <img src="https://picsum.photos/40" class="rounded-full w-full" alt="{{comment.name}}" />
      </div>
      <div>
        <h4>{{comment.name}}</h4>
        <p class="text-sm space-x-4">
          <span>{{comment.created}}</span>
          <span>{{comment.ip}}</span>
        </p>
        <p class="my-2 text-sm">{{comment.body}}</p>
        <hr />
      </div>
    </div>
    {% endif %} 
    {% endfor %}
  </div>
  <!-- 日志评论模块结束 -->
  ...
  ```
### 13.5 实现日志详情页（details.html）评论区的提交功能
  #### 编辑 src/templates/details.html
  ```html
  ...
  <!-- 评论表单 -->
  <div>
    <form action="" method="POST">
      {% csrf_token %}
      <p class="mb-2">
        <input class="border rounded-md p-2 text-sm" placeholder="姓名" type="text" name="name" id="name" />
      </p>
      <textarea
        class="w-full border rounded-md p-2 text-sm"
        name="body"
        id="body"
        cols="30"
        rows="3"
        placeholder="留下您的评论"
      ></textarea>
      <div class="text-right my-2">
        <input
          type="submit"
          value="提交"
          class="bg-primary py-1 px-4 text-sm text-white rounded-full cursor-pointer"
        />
        <input type="reset" value="取消" class="border py-1 px-4 text-sm rounded-full cursor-pointer" />
      </div>
    </form>
  </div>

  ...
  ```
  #### 编辑 src/core/views.py
  ```python
  from django.shortcuts import render,redirect
  from .models import Profile,Category,Post,Comment
  from django.http import HttpResponse

  ...

  def get_client_ip(request):
    """获取客户端真实IP"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
      ip = x_forwarded_for.split(',')[0]
    else:
      ip = request.META.get('REMOTE_ADDR')
    return ip

  # id 传递的参数
  def details(request,pid):
    # 从数据库中获取指定 ID 的单篇博客文章对象
    item = Post.objects.get(id=pid)

    ...
    
    if request.method == "POST":
      # 从 POST 表单数据中手动获取评论者姓名和评论内容
      name = request.POST.get('name',None)
      body = request.POST.get('body',None)
      # 通过评论区 post 提交的参数构建 Comment 实例
      if name and body:
        comment = Comment()
        comment.post = item
        comment.name = name
        comment.body = body
        comment.ip = get_client_ip(request)
        comment.save()

      # return HttpResponse(f"POST 提交 Name:{name}, Body:{body}")
      # 评论保存成功后重定向到当前文章的详情页
      return redirect(item.get_absolute_url())  

    return render(request,"details.html",
                context={
                        "item":item,
                        # "tags":tags,
                        "prev_post":prev_post,
                        'next_post':next_post
                      })
  ```
### 13.6 使用 Django Form 类重构评论功能
  #### 创建 Form 文件
  ```bash
  cd src/core
  touch forms.py
  ```
  #### 编辑 src/core/forms.py
  ```python
  from django import forms
  from django.core import validators
  from .models import Comment

  # class CommentForm(forms.Form):
  #   """手动声明表单类"""
  #   name = forms.CharField(max_length=50,label='姓名',validators=[validators.MinLengthValidator(3,'姓名长度不得少于3个字符！')])
  #   body = forms.CharField(label='正文')


  # Form 类在前端页面和后台视图函数中架起桥梁，即可以在前端渲染元素，也可以在后台接受处理前端页面提交的数据
  class CommentForm(forms.ModelForm):
    """评论表单 - 基于 Comment 模型生成，支持评论的提交和数据验证"""

    # 显式定义 name 字段并添加验证器
    name = forms.CharField(
        validators=[validators.MinLengthValidator(3, '姓名长度不得少于3个字符！')],
        widget=forms.TextInput(attrs={
            'class': 'border rounded-md p-2 text-sm',
            'placeholder': '姓名',
        })
    )

    class Meta:
      model = Comment            # 关联Comment模型，Django将根据模型字段自动生成表单字段
      fields = ('name','body')  # 指定表单包含哪些字段

      # 指定字段由什么控件呈现
      widgets = {
        "body":forms.Textarea(attrs={
          'class':'w-full border rounded-md p-2 text-sm',
          'rows':3,
          'placeholder':'留下您的评论...',
        }),
      }
  ```
  #### 在 Django Shell 添加、验证表单数据
  ```bash
  cd src
  python manage.py shell
  ```
  ```python
  >>> from core.forms import *
  >>> data1 = {'name':'Jerry','body':'Good job'}
  >>> f1 = CommentForm(data1)
  >>> f1
  <CommentForm bound=True, valid=Unknown, fields=(name;body)>
  >>> f1.is_valid()
  True
  >>> f1.cleaned_data
  {'name': 'Jerry', 'body': 'Good job'}
  >>> f1.errors
  {}
  >>> data2 = {'name':'Je','body':'Good job'}
  >>> f2 = CommentForm(data2)
  >>> f2.is_valid()
  False
  >>> f2.cleaned_data
  {'body': 'Good job'}
  >>> f2.errors
  {'name': ['姓名长度不得少于3个字符！']}
  ```
  #### 编辑 src/core/views.py，更新 details 视图函数使用表单类
  ```python
  from django.shortcuts import render,redirect
  from .models import Profile,Category,Post,Comment
  from .forms import CommentForm
  ...

  def details(request,pid):
    # 从数据库中获取指定ID的单篇博客文章对象
    item = Post.objects.get(id=pid)

    # GET 请求的时候会构建一个空的 form 表单，并返回给前端模版（details）
    form = CommentForm()

    ...

    # 当用户点击提交，发出 POST 请求时，前端的 HTML 表单元素提交到后台的视图函数
    if request.method == "POST":
      # 从 CommentForm 实例获取数据
      comment_form = Comment(data=request.POST)
      if comment_form.is_valid():
        # 通过 CommentForm 的数据创建 Comment 实例并保存
        # commit=False 表示暂不保存到数据库，允许我们补充额外字段
        comment = comment_form.save(commit=False)
        comment.post = item
        comment.ip = get_client_ip(request)
        comment.save()
      
      # return HttpResponse(f"POST 提交 Name:{name}, Body:{body}")

      # 评论保存成功后重定向到当前文章的详情页
      return redirect(item.get_absolute_url())
    
    return render(request,"details.html",
                context={
                        "item":item,
                        # "tags":tags,
                        "prev_post":prev_post,
                        'next_post':next_post,
                        'form':form # 新增
                      })
  ```
  #### 编辑 src/templates/details.html，更新评论区模版,使用表单渲染
  ```html
  ...

  <form action="" method="POST">
    {% csrf_token %}
    <p class="mb-2">
      {{form.name}}
    </p>
    <p>
      {{form.body}}
    </p>
    <div class="text-right my-2">
      <input
        type="submit"
        value="提交"
        class="bg-primary py-1 px-4 text-sm text-white rounded-full cursor-pointer"
      />
      <input type="reset" value="取消" class="border py-1 px-4 text-sm rounded-full cursor-pointer" />
    </div>
  </form>

  ...
  ```
  #### 更新评论数量显示（index.html、post-list.html、details）
  ```html
  <div class="flex space-x-4">
    <span>
      <i class="fa fa-comment"></i>
      <!-- 229 -->
      {{item.comments.all|length}}
    </span>
    <span>
      <i class="fa fa-eye"></i>
      {{item.views}}
    </span>
  </div>
  ```
### 13.7 按 Slug 检索日志详情页，使用更具语义化的 slug 字段代替数字 id 作为 URL 标识
  #### 编辑 src/core/views.py，更新视图
  ```python
  # id 传递的参数
  # def details(request,pid):

  # 按 slug 查询
  def details(request,slug):

    # 从数据库中获取指定 ID 的单篇博客文章对象
    # item = Post.objects.get(id=pid)

    # 从数据库中获取指定 slug 的单篇博客文章对象
    item = Post.objects.get(slug=slug)

  ...
  ```
  #### 编辑 src/core/urls.py，更新 URL 配置
  ```python
  ...

  urlpatterns = [
    ...
    # path('posts/<int:pid>/',view=views.details,name="details"),
    path('posts/<slug:slug>/',view=views.details,name="details"), # 改为 slug 类型
    ...
  ]

  ...
  ```
  #### 编辑 src/core/models.py，更新模型的 get_absolute_url 方法
  ```python
  class Post(models.Model):
    """博文日志模型"""
    
    ...
    
    def get_absolute_url(self):
      """获取当前日志绝对地址"""
      # return reverse('details',args=[self.id])
      return reverse('details',args=[self.slug])   # 使用 slug
  ```
  #### 编辑 src/templates/post-list.html，更新模板中的链接
  ```html
  <!-- Title & Summary -->
  <div class="md:w-3/4 mt-2">
    <!-- <h3 class="text-lg"><a href="{% url 'details' item.id %}">{{item.title}}</a></h3> -->
    <h3 class="text-lg"><a href="{% url 'details' item.slug %}">{{item.title}}</a></h3>
    <p class="text-sm mt-1">
      <i class="fa fa-clock"></i>
      {{item.created}}
    </p>
  ```
  #### 编辑 src/templates/details.html，更新模板中的链接
  ```html
  ...

  <!-- 上一篇/下一篇导航 -->
  <div class="my-6 flex flex-col md:flex-row justify-between">
    <div class="flex w-full md:w-1/2 justify-between items-center space-x-2 md:border-r">
      <div class="w-1/4">
        {% if prev_post %}
        <img
          class="rounded-md"
          style="width: 140px"
          src="{% if prev_post.img %}{{ prev_post.img.url }}{% else %}https://picsum.photos/140/125{% endif %}"
          alt="{{prev_post.title}}"
        />
        {% endif %}
      </div>
      <div class="w-3/4">
        <div class="text-sm">
          <i class="fas fa-caret-left text-primary"></i>
          上一篇
        </div>
        {% if prev_post %}
        <!-- URL 路由反向解析 -->
        <!-- <h4><a href="{% url 'details' prev_post.id %}">{{prev_post.title}}</a></h4> -->
        <h4><a href="{% url 'details' prev_post.slug %}">{{ prev_post.title }}</a></h4>
        {% else %}
        <h4>没有了</h4>
        {% endif %}
      </div>
    </div>

    <div class="flex w-full md:w-1/2 justify-between items-center space-x-2">
      <div class="w-3/4 md:justify-end md:text-right">
        <div class="text-sm">
          下一篇
          <i class="fas fa-caret-right text-primary"></i>
        </div>
        {% if next_post %}
        <!-- URL 路由反向解析 -->
        <!-- <h4><a href="{% url 'details' next_post.id %}">{{next_post.title}}</a></h4> -->
        <h4><a href="{% url 'details' next_post.slug %}">{{ next_post.title }}</a></h4>
        {% else %}
        <h4>没有了</h4>
        {% endif %}
      </div>
      <div class="w-1/4">
        {% if next_post %}
        <img
          class="rounded-md"
          style="width: 140px"
          src="{% if next_post.img %}{{ next_post.img.url }}{% else %}https://picsum.photos/140/125{% endif %}"
          alt="{{next_post.title}}"
        />
        {% endif %}
      </div>
    </div>
  </div>

  ...
  ```
  #### 编辑 src/templates/index.html，更新模板中的链接
  ```html
  ...

  <!-- Title & Summary -->
  <div class="md:w-3/4 mt-2">
    <!-- <h3 class="text-lg"><a href="{% url 'details' item.id %}">{{item.title}}</a></h3> -->
    <h3 class="text-lg"><a href="{% url 'details' item.slug %}">{{item.title}}</a></h3>
    <p class="text-sm mt-1">
      <i class="fa fa-clock"></i>
      {{ item.created }}
    </p class="my-1">{{item.summary|safe}}</p>
    <div class="text-sm flex justify-between">
      <div class="flex items-center justify-between space-x-4">
        <img class="w-7 rounded-full" src="{{item.author.profile.avatar.url}}" alt="{{item.author.profile.fullname}}" />
        <span>{{item.author.profile.fullname}}</span>
      </div>
      <div class="flex space-x-4">
        <span>
          <i class="fa fa-comment"></i>
          {{item.comments.all|length}}
        </span>
        <span>
          <i class="fa fa-eye"></i>
          {{item.views}}
        </span>
      </div>
    </div>  
  </div>

  ...
  ```
  #### 或者前端模版统一使用模型 model 定义的绝对地址（index、post-list、details）
  ```html
  <!-- URL 路由反向解析 -->
  <a href="{% url 'details' item.slug %}">

  
  <!-- 模型定义的绝对地址 -->
  <a href="{{item.get_absolute_url}}">
  ```

## 14. 多模版共享组件优化
  #### 许多模板（如首页、文章列表、详情页）都共享侧边栏的数据（如分类、标签、最新文章等）。为避免在每个视图函数中重复传递这些数据，可以使用上下文处理器实现全局共享。
### 14.1 创建全局上下文处理器
  #### 创建 src/core/context_processors.py
  ```bash
  cd src/core
  touch context_processors.py
  ```
  #### 编辑 src/core/context_processors.py
  ```python
  from .models import *

  def post_processor(request):
    """
    全局上下文处理器，为所有模板提供共享数据。
    """
    # 上下文处理器返回一个字典（dict），字典中的键值对会成为所有模板的全局变量
    return {
      "CATEGORIES":Category.objects.all(),
      "TAGS":...,
      "LATEST_POST":...,
      "CHOSE_POSTS":...,
    }
  ```
### 14.2 注册上下文处理器
  #### 编辑 src/blog/settings.py，注册自己写的上下文处理器
  ```python
  TEMPLATES = [
    {
        ...

        'OPTIONS': {
            'context_processors': [
                # ... 默认处理器 ...
                'core.context_processors.post_processor', # 注册自定义处理器
              ],
          },
      },
  ]
  ```
### 14.3 简化视图函数
  #### 编辑 src/core/views.py，从视图函数中移除重复的上下文数据（注释 categories ）
  ```python
  ...

  def posts(request):

    ...

    # 获取所有分类（用于分类导航）
    # categories = Category.objects.all()

    return render(request,"post-list.html",{
      "items":items,                # items 就是第 page 页的内容
      # "categories":categories     # 不再需要传递 categories 等数据
    })

  ...
  ```
### 14.4 更新模板使用上下文变量
  #### 编辑 src/tempaltes/post-list、index、details.html，将原来的变量名替换为上下文处理器提供的变量
  ```html
  ...
  
  <!-- Categories -->
  <div class="mb-8">
    <h2 class="text-xl mb-3 border-b py-2">
      <span class="border-b-4 border-b-primary py-2">文章分类</span>
    </h2>
    <ul class="mb-6">
      <!-- 使用上下文处理器提供的 CATEGORIES -->
      <!-- {% for cat in categories（原视图函数返回） %}  -->
      {% for item in CATEGORIES %}
      <li class="mb-2 border-b border-dotted pb-2">
        <a class="flex justify-between items-center" href="{% url 'posts' %}?cat={{item.id}}">
          <span>{{item.name}}</span>
          <span class="bg-primary items-center py-1 px-2 rounded-md text-white">{{item.posts__count}}</span>
        </a>
      </li>
      {% endfor %}
    </ul>
  </div>

  ...

  <!-- Latest posts -->
  <div class="w-1/4">
    <h4 class="font-bold mb-3">最新文章</h4>
    <ul class="space-y-1">
      {% for item in LATEST_POSTS%}
      <li>
        <i class="fa fa-chevron-right mr-2"></i>
        <a href="{{item.get_absolute_url}}">{{item.title}}</a>
      </li>
      {% endfor %}
    </ul>
  </div>

  ...

  <!-- Chosen posts -->
  <div class="w-1/4">
    <h4 class="font-bold mb-3">推荐阅读</h4>
    <ul class="space-y-1">
      {% for item in CHOSE_POSTS%}
      <li>
        <i class="fa fa-chevron-right mr-2"></i>
        <a href="{{item.get_absolute_url}}">{{item.title}}</a>
      </li>
      {% endfor %}
    </ul>
  </div>
  
  ...

  <!-- Tags -->
  <div class="mb-2">
    <h2 class="text-xl mb-3 border-b py-2">
      <span class="border-b-4 border-b-primary py-2">标签云集</span>
    </h2>
    <div class="my-4 text-xs text-white flex flex-wrap uppercase">
      {% for tag in TAGS %}
      <span class="bg-blog-dark p-2 m-1"><a href="{% url 'posts' %}?tag={{tag.slug}}">{{tag.name}}</a></span>
      {% endfor %}
    </div>
  </div>

  ...
  ```

## 15. 日志搜索功能实现

### 15.1 关键词搜索功能
  #### 创建 scr/templates/post-search.html，创建搜索页面模板
  ```bash
  cd src/templates
  touch post-search.html
  ```
  #### 编辑 src/templates/post-search.html
  ```

  ```
  #### 编辑 src/core/views.py
  ```python
  ...
  from django.urls import reverse

  ...

  def search_posts(request):
    """搜索文章视图"""
    items = Post.objects.filter(status='published') # 只搜索已发布的文章

    q = request.GET.get('q',None) # 获取搜索关键词（与表单 input name="q" 匹配）
    if q.strip()::
      items = items.filter(title__contains=q) # 不区分大小写搜索
    else:
      return redirect(reverse('posts')) # 无搜索词时重定向到文章列表

    # ----- 分页处理 -----    
    paginator = Paginator(items,10) # 分页器
    page = request.GET.get('page')  # 地址栏获取查询字符串页码   

    try:
      posts = paginator.page(pag  e)  # 获得 page 页的结果集
    except PageNotAnInteger:
      posts = paginator.page(1)     # 获取页码异常就转跳到第一页
    except EmptyPage:
      posts = paginator.page(paginator.num_pages) # 页码超出范围就跳转到最后一页

    return render(request,"post-search.html",{"page":page,"items":posts})
  ```
  #### 编辑 src/core/urls.py，配置URL路由
  ```python
  urlpatterns = [
    # ... 其他路由 ...
    path('search/',view=views.search_posts,name="search_posts"),
  ]
  ```
  #### 编辑 src/templates/base.html，更新搜索表单，确保与搜索视图匹配
  ```html
  ...
  
  <!-- 输入框的name="q"属性与Django视图中的参数名q匹配 -->
  <div class="hidden md:flex items-center space-x-4">
    <!-- action 指向逻辑所匹配的地址 -->
    <form action="{% url 'search_posts' %}">
      <div class="relative text-blog-dark">
        <input
          class="bg-white h-10 px-5 pr-10 rounded-full text-sm focus:outline-none"
          type="search"
          name="q"
          id="q"
          value="{{request.GET.q}}"
          autocomplete="false"
          placeholder="搜索"
        />
        <button class="absolute right-0 top-0 mt-3 mr-4" type="submit">
          <img class="w-4 h-4" src="{% static 'img/search.svg' %}" alt="Search" />
        </button>
      </div>
    </form>
    <div>
      <a href="#" class="bg-primary text-white text-sm py-2 px-4 rounded-full hover:bg-secondary">
        <i class="fa fa-keyboard mr-3"></i>
        写文章
      </a>
    </div>
  </div>

  ...
  ```
### 15.2 关键词高亮
  #### 编辑 src/core/templatetags/core_extras.py,创建模板过滤器
  ```python
  ...

  # 高亮选择搜索结果关键字
  @register.filter(name="highlight")
  def highlight(text,search):
    if search:
      text = text.replace(search,f'<span class="bg-secondary text-white">{search}</span>')
    return text
  ```
  #### 编辑 src/templates/post-search.html,在模板中使用高亮过滤器
  ```html
  {% load core_extras %}

  ...

  <!-- Title & Summary -->
  <div class="md:w-3/4 mt-2">
    <!-- <h3 class="text-lg"><a href="{% url 'details' item.id %}">{{item.title}}</a></h3> -->
    <h3 class="text-lg"><a href="{% url 'details' item.slug %}">{{item.title|highlight:request.GET.q|safe}}</a></h3>

  ```

## 16. 实时天气功能实现

### 16.1 安装 request 依赖包
  ```bash
  pip install requests -i https://pypi.doubanio.com/simple
  python manage.py shell
  ```
### 16.2 测试API接口
  ```python
  >>> import requests
  >>> URL = "https://api.seniverse.com/v3/weather/now.json"
  >>> KEY = "YOUR_API_KEY"  # 请替换为自己的API密钥
  >>> CITY = "beijing"
  >>> payload = {'key':KEY,'location':CITY}
  >>> r = requests.get(URL,params=payload)
  >>> r.url
  'https://api.seniverse.com/v3/weather/now.json?key=YOUR_API_KEY&location=beijing'
  >>> r.status_code
  200
  >>> r.json()
  {'results': [{'location': {'id': 'WX4FBXXFKE4F', 'name': '北京', 'country': 'CN', 'path': '北京,北京,中国', 'timezone': 'Asia/Shanghai', 'timezone_offset': '+08:00'}, 'now': {'text': '晴', 'code': '0', 'temperature': '29'}, 'last_update': '2026-07-01T18:47:24+08:00'}]}
  ```
### 16.3 配置项目设置
  #### 编辑 src/blog/settings.py
  ```python
  # 天气API配置
  WEATHER_API_URL = "https://api.seniverse.com/v3/weather/now.json"
  WEATHER_API_URL = ""YOUR_API_KEY" "
  WEATHER_CITY = "beijing"
  ```
### 16.4 创建天气上下文处理器
  #### 编辑 src/core/context_processors.py
  ```python
  ...
  from django.conf import settings 
  import requests

  def weather_processor(request):
    """
    全局上下文处理器，获取心知天气数据
    """
    # 初始化天气数据
    weather = {
        'city': '未知',
        'text': '未知',
        'temperature': '未知'
    }

    payload = {
        'key': settings.WEATHER_API_KEY,
        'location': settings.WEATHER_CITY,
    }

    # 发送请求
    r = requests.get(settings.WEATHER_API_URL, params=payload, timeout=5)
    
    if r.status_code == 200:
      data = r.json()
      weather['city'] = data['results'][0]['location']['name']
      weather['text'] = data['results'][0]['now']['text']
      weather['temperature'] = data['results'][0].get('now').get('temperature')

    # 上下文处理器返回一个字典（dict），字典中的键值对会成为所有模板的全局变量
    return weather
  ```
### 16.5 注册天气上下文处理器
  #### 编辑 src/blog/settings.py
  ```python
  TEMPLATES = [
      {
          'BACKEND': 'django.template.backends.django.DjangoTemplates',
          'DIRS': [BASE_DIR / "templates"],
          'APP_DIRS': True,
          'OPTIONS': {
              'context_processors': [
                  ...
                  'core.context_processors.weather_processor',   # 注册天气处理器
              ],
          },
      },
  ]
  ```
### 16.6 在模板中显示天气
  #### 编辑 src/templates/index、post-list、details.html
  ```html
  <!-- Weather -->
  <div class="mb-8 w-full relative">
    <img class="w-full shadow-md" src="https://picsum.photos/id/1041/400/300" alt="Weather" />
    <div class="absolute top-6 left-12 text-white">
      <div class="text-xl mb-2">{{ city }} 天气</div>
      <div class="text-4xl mb-2 font-light">{{ text }}</div>
      <div class="text-2xl mb-2">{{ temperature }}℃</div>
    </div>
  </div>
  ```

## 17. 首页轮播图功能

### 17.1 创建 Slide 轮播图模型
  #### 编辑 src/core/models.py
  ```python
  class Slide(models.Mode):
    """首页轮播图"""
    title = models.CharField('标题',max_length=120)
    sub_title = models.CharField('副标题',max_length=120,blank=True)
    description = models.TextField('描述',blank=True)
    link = models.URLField('链接',max_length=120,blank=True)
    img = models.ImageField('图片',upload_to='uploads',blank=True)
    order = models.IntegerField('排序',default=0)

    def __str__(self):
      return self.title
    
    class Meta:
      ordering = ('-order','id')
      verbose_name = '首页轮播图'
      verbose_name_plural = '首页轮播图'
  ```
### 17.2 将 Slide 模型注册到 Admin 后台
  #### 编辑 src/core/admin.py
  ```python
  ...
  from .models import Profile,Category,Post,Comment,Slide
  

  @admin.register(Slide)
  class SlideAdmin(admin.ModelAdmin):
    list_display = ('title','sub_title','link','order')
    link_fields = ('title')
    list_editable = ('order')
    ordering = ('-order','id')
  ```
### 17.3 执行数据库迁移
  ```bash
  cd src
  python manage.py makemigrations
  python manage.py migrate
  ```
### 17.4 在 Admin 后台添加轮播图数据
  ```bash
  cd src
  python manage.py shell
  ```
  ```python
  from core.models import Slide

  # 创建示例轮播图
  slides_data = [
      {
          'title': 'Python函数编程',
          'sub_title': '掌握函数式编程思想',
          'link': 'http://127.0.0.1:8000/posts/python-function/',
          'order': 1
      },
      {
          'title': 'SQL必知必会',
          'sub_title': '数据库查询优化指南',
          'link': 'http://127.0.0.1:8000/posts/sql-must-know/',
          'order': 2
      },
      {
          'title': 'Lambda表达式',
          'sub_title': '函数式编程的精髓',
          'link': 'http://127.0.0.1:8000/posts/lambda/',
          'order': 3
      }
  ]

  for data in slides_data:
      Slide.objects.create(**data)
  ```
  ```python
  >>> from core.models import *
  >>> for slide in slides:
  ...     print(slide.img.url)
  ... 
  /media/uploads/575-1120x360_AjzwOKD.jpg
  /media/uploads/1044-1120x360_9qyiNKJ.jpg
  /media/uploads/670-1120x360.jpg
  >>> for slide in slides:
  ...     print(slide.link)
  ... 
  http://127.0.0.1:8000/posts/python-function/
  http://127.0.0.1:8000/posts/sql-must-know/
  http://127.0.0.1:8000/posts/lambda/
  ```
### 17.5 让轮播图动起来
  #### 编辑 src/core/views.py
  ```python
  from .models import Profile,Category,Post,Comment,Slide
  ...

  # Create your views here.
  def index(request):
    # 过滤出状态为发布的最新10篇日志
    items = Post.objects.filter(status='published')[:10]
    slides = Slide.objects.all()   # 获取所有启用的轮播图
    return render(request,"index.html",context={
      "items":items,
      "slides":slides,
    })
  ```
  #### 编辑 src/templates/index.html，实现轮播图模板
  ```html
  ...

  <!-- Slider Placeholder -->
  <section class="container mx-auto mt-4 overflow-hidden">
    <!-- <img src="https://picsum.photos/id/124/1120/360" alt="Slider" /> -->
    <div id="slider" class="w-full h-[300px] md:h-full relative">
      <div class="swiper-wrapper">
        {% for slide in slides %}
        <!-- 轮播图列表项 -->
        <div class="swiper-slide w-full relative">
          <img class="w-full h-full object-cover" src="{{slide.img.url}}" alt="{{slide.title}}">
          <div class="absolute top-1/3 md:left-20 left-2 font-light text-white">
            <div class="text-4xl"><a href="{{slide.link}}">{{slide.title}}</a></div>
            <div class="text-2xl">{{slide.sub_title}}</div>
          </div>
        </div>
        {% endfor %}
      </div>
      <div class="swiper-button-next"></div>
      <div class="swiper-button-prev"></div>
      <div class="swiper-pagination"></div>
    </div>
  </section>

  ...

  {% block scripts %}
  <script src="https://cdn.jsdelivr.net/npm/swiper@12/swiper-bundle.min.js"></script>
  <script>
    const swiper = new Swiper('#slider',{
      loop:true,
      autoplay:true,
      speed:500,
      pagination:{
        el:".swiper-pagination"
      },
      navigation:{
        nextEl:".swiper-button-next",
        prevEl:".swiper-button-prev",
      }
    })
  </script>
  {% endblock scripts %}
  ```
### 17.6 完善全局配置
  #### 编辑 scr/core/context_processors.py，添加个人简介到全局上下文
  ```python
  ...

  def post_processor(request):
  """
  全局上下文处理器，为所有模板提供共享数据。
  """
  # 上下文处理器返回一个字典（dict），字典中的键值对会成为所有模板的全局变量
  return {
    ...
    "BIO":Profile.objects.first().bio,
  }
  ```
  #### 编辑 scr/templates/base.html，更新基础模版
  ```html
  <div class="w-1/4">
    <div class="flex items-center space-x-4">
      <a href="/">
        <img class="w-10" src="{% static 'img/logo.svg' %}" alt="Blog" />
      </a>
      <span>优特编程</span>
    </div>
    <p class="mt-4">{{BIO|safe}}</p>
  </div>

  ...

  <div>
    <a
      href="/admin/core/post/add/"
      class="bg-primary text-white text-sm py-2 px-4 rounded-full hover:bg-secondary"
    >
      <i class="fa fa-keyboard mr-3"></i>写文章
    </a>
  </div>
  ``` 
  #### 导出 Python 依赖包
  ```bash
  cd blog_project
  pip freeze > requirements.txt
  ```
  #### 将 Django 项目中的数据库数据导出为 JSON 格式的固定数据
  ```bash 
  cd src
  python manage.py dumpdata --natural-foreign --natural-primary -e contenttypes -e auth.Permission --indent 4 > blog_data.json 
  ```

