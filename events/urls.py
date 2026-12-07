from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('events/<str:event_id>/comments/', views.comments, name='comments'),
    path('comments/<int:comment_id>/edit/', views.edit_comment, name='edit_comment'),
    path('comments/<int:comment_id>/delete/', views.delete_comment, name='delete_comment'),
]
