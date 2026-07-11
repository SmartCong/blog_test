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

  # 直接覆盖 name 字段，添加验证器
  name = forms.CharField(
      max_length=50,
      label='姓名',
      validators=[validators.MinLengthValidator(3, '姓名长度不得少于3个字符！')]
  )
    

  class Meta:
    model = Comment            # 关联Comment模型，Django将根据模型字段自动生成表单字段
    fields = ('name','body')  # 指定表单包含哪些字段

    widgets = {
      "name": forms.TextInput(attrs={
        'class': 'border rounded-md p-2 text-sm',
        'placeholder': '姓名',
      }),
      # 指定字段由什么控件呈现
      "body":forms.Textarea(attrs={
        'class':'w-full border rounded-md p-2 text-sm',
        'rows':3,
        'placeholder':'留下您的评论...',
      }),
    }

    # 为字段添加验证器
    validators = {
        'name': [validators.MinLengthValidator(3, '姓名长度不得少于3个字符！')]
    }
