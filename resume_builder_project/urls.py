from django.contrib import admin
from django.contrib.auth.views import LogoutView
from django.urls import include, path

from resumes import views

urlpatterns = [
    path('', views.landing_view, name='home'),
    path('health', views.health, name='health'),
    path('accounts/login/', views.LimitedLoginView.as_view(), name='login'),
    path('accounts/logout/', LogoutView.as_view(http_method_names=['post', 'options']), name='logout'),
    path('accounts/signup/', views.sign_up, name='signup'),
    path('app/', include('resumes.urls')),
    path('admin/', admin.site.urls),
]
