from django.contrib import admin
from .models import Profile,Category,Post,Comment,Slide
from django import forms

from django_summernote.admin import SummernoteModelAdmin
from django_summernote.widgets import SummernoteWidget,SummernoteInplaceWidget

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

  
# 注册日志评论管理
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
  list_display = ('post','name','ip','active','created')
  list_filter = ('active','created')
  ordering = ('-created',)



@admin.register(Slide)
class SlideAdmin(admin.ModelAdmin):
  list_display = ('title','sub_title','link','order')
  link_fields = ('title')
  list_editable = ('order',)
  ordering = ('-order','id')