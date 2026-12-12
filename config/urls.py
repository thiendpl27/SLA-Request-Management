from django.urls import path
from django.contrib.auth.views import LogoutView
from django.views.i18n import set_language
from rms import views as v
urlpatterns=[
 path('',v.dashboard),path('login/',v.Login.as_view(),name='login'),
 path('logout/',LogoutView.as_view()),path('language/',set_language),
 path('profile/',v.Profile.as_view()),
]
