from django.urls import path
from . import views

urlpatterns = [
    path('',              views.index,          name='index'),
    path('generate-email/', views.generate_email, name='generate_email'),
    path('send-email/',     views.send_email,     name='send_email'),
]
