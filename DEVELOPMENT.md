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
  ```bash
  # 创建项目
  django-admin startproject blog

  # 将项目目录重命名为 src
  mv blog src
  ```
  #### 修改项目配置文件 `src/blog/settings.py`
  ```python
  # 语言与时区设置
  LANGUAGE_CODE = 'zh-hans'
  TIME_ZONE = 'Asia/Shanghai'
  ```
### 1.4 创建并注册 Django 应用
  ```bash
  cd src
  python manage.py startapp core
  ```
  #### 注册应用到 src/blog/settings.py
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
  ```bash
  # 创建全局模板目录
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
  ```bash
  # 创建静态资源目录
  cd src/static
  mkdir img css js
  ```
  #### 修改项目配置文件 `src/blog/settings.py`
  ```python 
  # 添加 STATICFILES_DIRS 配置项，用于指定全局静态资源的存放路径
  STATICFILES_DIRS = [
      BASE_DIR / "static"
  ]
  ```
### 1.7 数据库迁移并创建超级用户 
  ```bash
  # 步骤1. 执行迁移，创建数据库表
  python manage.py migrate

  # 步骤2. 创建后台超级用户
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

### 3.1 创建模板文件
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
### 3.2 配置路由与视图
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
  #### 编写视图 src/core/views.py
  ```python
  from django.shortcuts import render

  def index(request):
      return render(request, "index.html")
  ```
  








