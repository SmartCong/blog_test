from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from taggit.managers import TaggableManager


# Create your models here.

class Profile(models.Model):
  """用户资料模型"""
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

  # tags = models.CharField('标签',max_length=200)
  tags = TaggableManager("标签")

  views = models.IntegerField('浏览数',default=0)
  flag = models.BooleanField('标记',default=False)
  status = models.CharField('状态',max_length=120,choices=STATUS_CHOICES,default='draft')

  updated = models.DateTimeField('更新时间',auto_now=True)
  created = models.DateTimeField('创建时间',auto_now_add=True)

  def __str__(self):
    return self.title
  
  def save(self, *args, **kwargs):
    # 如果slug为空，自动生成
    if not self.slug:
        # 先保存一次以获取ID（如果是新创建的对象）
        if not self.pk:
            super().save(*args, **kwargs)
        # 生成slug
        self.slug = f"article-{self.id}"
    
    super().save(*args, **kwargs)
  
  def get_absolute_url(self):
    """获取当前日志绝对地址"""
    # return reverse('details',args=[self.id])
    return reverse('details',args=[self.slug])   # 使用 slug  

  class Meta:
    verbose_name = '博文日志'
    verbose_name_plural = '博文日志'
    ordering = ('-created',)


class Comment(models.Model):
  """日志评论"""
  # 每段评论仅从属于一篇博文日志，而每篇博文日志可拥有多条评论
  # related_name="comments"：post 实例可以通过 post.comments.all()，Post（日志）模型反向查询到 Comment（评论）模型
  post = models.ForeignKey(Post, on_delete=models.CASCADE,related_name="comments",verbose_name="日志")
  name = models.CharField("用户名",max_length=120)
  ip = models.CharField("IP",max_length=50,blank=True)
  body = models.TextField("正文")

  active = models.BooleanField("有效",default=True)
  created = models.DateTimeField("评论时间",auto_now_add=True)

  def __str__(self):
    return f"<{self.name}> 针对 《{self.post}》 的评论"
  
  class Meta:
    ordering = ('-created',)
    verbose_name = '日志评论'
    verbose_name_plural = '日志评论'


class Slide(models.Model):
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