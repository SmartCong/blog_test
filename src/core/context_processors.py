from .models import *
from django.db.models import Count
from taggit.models import Tag

from django.conf import settings 
import requests

def post_processor(request):
  """
  全局上下文处理器，为所有模板提供共享数据。
  """
  # 上下文处理器返回一个字典（dict），字典中的键值对会成为所有模板的全局变量
  return {
    "CATEGORIES":Category.objects.values('id','name').annotate(Count('posts')),
    "LATEST_POSTS":Post.objects.filter(status='published')[:5],
    "CHOSE_POSTS": Post.objects.filter(status='published').filter(flag=True)[:5],
    "TAGS":Post.tags.all(),
    "BIO":Profile.objects.first().bio,
  }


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