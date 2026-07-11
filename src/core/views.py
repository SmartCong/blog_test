from django.shortcuts import render,redirect
from .models import Profile,Category,Post,Comment,Slide
from django.core.paginator import Paginator,EmptyPage,PageNotAnInteger
from taggit.models import Tag
from django.http import HttpResponse
from .forms import CommentForm
from django.urls import reverse


# Create your views here.
def index(request):
  # 过滤出状态为发布的日志
  items = Post.objects.filter(status='published')[:10]
  slides = Slide.objects.all()   # 获取所有启用的轮播图
  return render(request,"index.html",context={
    "items":items,
    "slides":slides,
  })


def get_client_ip(request):
  """获取客户端真实IP"""
  x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
  if x_forwarded_for:
    ip = x_forwarded_for.split(',')[0]
  else:
    ip = request.META.get('REMOTE_ADDR')
  return ip


def about(request):
  # item 是Profile 模型定义的一个实例
  item = Profile.objects.get(id=1)
  item.hits += 1
  item.save()
  # {"item": item} 表示将上面查询到的 item 对象以变量名 item 传递给 about.html 模板
  return render(request,"about.html",context={"item":item})



# id 传递的参数
# def details(request,pid):

# 按 slug 查询
def details(request,slug):

  # 从数据库中获取指定 ID 的单篇博客文章对象
  # item = Post.objects.get(id=pid)

  # 从数据库中获取指定 slug 的单篇博客文章对象
  item = Post.objects.get(slug=slug)

  # 不再需要手动分割 tags，django-taggit 会自动处理
  # tags = item.tags.split(",")

  # GET 请求的时候会构建一个空的 form 表单，并返回给前端模版（details）
  form = CommentForm()

  # 获取上一篇博文（按创建时间）
  try:
    prev_post = item.get_next_by_created()
  except Post.DoesNotExist:
    prev_post = None
  
  # 获取下一篇博文（按创建时间）
  try:
    next_post = item.get_previous_by_created()
  except Post.DoesNotExist:
    next_post = None
  
  # 当用户点击提交，发出 POST 请求时，前端的 HTML 表单元素提交到后台的视图函数
  if request.method == "POST":
    # 从POST表单数据中手动获取评论者姓名和评论内容
    # name = request.POST.get('name',None)
    # body = request.POST.get('body',None)
    # 通过评论区 post 提交的参数构建 Comment 实例
    # if name and body:
    #   comment = Comment()
    #   comment.post = item
    #   comment.name = name
    #   comment.body = body
    #   comment.ip = get_client_ip(request)
    #   comment.save()

    # 从提交的表单获取数据构建 Comment_form 实例，然后创建 Comment 实例
    comment_form = CommentForm(data=request.POST)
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
                        'form':form
                      })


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

  # ----- 分页处理 -----    
  paginator = Paginator(items,10) # 分页器
  page = request.GET.get('page')  # 地址栏获取查询字符串页码   

  try:
    items = paginator.page(page)  # 获得 page 页的结果集
  except PageNotAnInteger:
    items = paginator.page(1)     # 获取页码异常就转跳到第一页
  except EmptyPage:
    items = paginator.page(paginator.num_pages) # 页码超出范围就跳转到最后一页

  # 获取所有分类（用于分类导航）
  # categories = Category.objects.all()

  return render(request,"post-list.html",{
    "items":items,                # items 就是第 page 页的内容
    # "categories":categories     # 不再需要传递 categories 等数据
  })


def search_posts(request):
  """搜索文章视图"""

  items = Post.objects.filter(status='published') # 只搜索已发布的文章
  
  q = request.GET.get('q',None) # 获取搜索关键词（与表单 input name="q" 匹配）
  if q.strip():
    items = items.filter(title__contains=q) # 不区分大小写搜索
  else:
    return redirect(reverse('posts'))

  # ----- 分页处理 -----    
  paginator = Paginator(items,10) # 分页器
  page = request.GET.get('page')  # 地址栏获取查询字符串页码   

  try:
    posts = paginator.page(page)  # 获得 page 页的结果集
  except PageNotAnInteger:
    posts = paginator.page(1)     # 获取页码异常就转跳到第一页
  except EmptyPage:
    posts = paginator.page(paginator.num_pages) # 页码超出范围就跳转到最后一页

  return render(request,"post-search.html",{"page":page,"items":posts})