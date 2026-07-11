from django.urls import path
from django.conf.urls.static import static
from django.conf import settings
from . import views

urlpatterns = [
  path('',view=views.index,name="index"),
  path('about/',view=views.about,name="about"),
  # path('posts/<int:pid>/',view=views.details,name="details"),
  path('posts/<slug:slug>/',view=views.details,name="details"), # 改为 slug 类型
  path('posts/',view=views.posts,name="posts"),
  path('search/',view=views.search_posts,name="search_posts"),
]

if settings.DEBUG:
  urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)