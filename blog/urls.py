from django.urls import path
from . import views

urlpatterns = [
    path("api/posts/", views.post_list_create, name="post-list-create"),
    path("api/posts/<int:pk>/", views.post_detail, name="post-detail"),
]
