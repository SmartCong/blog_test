from django import template

register = template.Library()

# 定义转化为字符串的过滤器
# 用途：在模板中将整数类型的 category.id 转换为字符串进行比较
@register.filter(name="to_str")
def to_str(value):
  """将任意值转换为字符串"""
  return str(value)


# 高亮选择搜索结果关键字
@register.filter(name="highlight")
def highlight(text,search):
  if search:
    text = text.replace(search,f'<span class="bg-secondary text-white">{search}</span>')
  return text