"""
URL configuration for icx project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from dialogic import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.loginPage, name='login'),
    path('signup/', views.SignupPage, name='signup'),
    path('home/', views.HomePage, name='home'),
    path('logout/', views.LogoutPage, name='logout'),
    path('domestic/', views.DomesticPage, name='domestic'),
    path('domestic/export/', views.export_domestic, name='domestic_export'),
    path('cdr/', views.CdrPage, name='cdr'),
    path('intinc/', views.IntIncPage, name='intinc'),
    path('intinc/export/', views.export_intinc, name='intinc_export'),
    path('intout/', views.IntOutPage, name='intout'),
    path('intout/export/', views.export_intout, name='intout_export'),
    path('settings/', views.SettingPage, name='settings'),
    path('performance/', views.PerformancePage, name='performance'),
    path('domesticperformancepartner/', views.domperformancepartner, name='dom_performance_partner'),
    path('domesticperformanceip/', views.domperformanceip, name='dom_performance_ip'),
    path('intincperformancepartner/', views.intincperformancepartner, name='inc_performance_partner'),
    path('intincperformanceip/', views.intincperformanceip, name='inc_performance_ip'),
    path('intoutperformancepartner/', views.intoutperformancepartner, name='out_performance_partner'),
    path('intoutperformanceip/', views.intoutperformanceip, name='out_performance_ip'),
    path('countrywiseperformance/', views.countrywiseperformance, name='country_wise_performance'),
]
