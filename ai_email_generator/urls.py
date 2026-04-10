from django.urls import path, include

urlpatterns = [
    path('', include('ai_email_app.urls')),
]
