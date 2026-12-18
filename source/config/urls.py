from rms import template_admin
from django.contrib.auth.views import LogoutView
from django.urls import path
from django.views.i18n import set_language

from rms import catalog as c
from rms import exports as e
from rms import requests as req
from rms import views as v

urlpatterns = [
    path("settings/network/", template_admin.save_network),
    path("", v.dashboard),
    path("login/", v.Login.as_view(), name="login"),
    path("logout/", LogoutView.as_view()),
    path("language/", set_language),
    path("profile/", v.Profile.as_view()),
]

urlpatterns += [
    path("catalog/PR/<int:pk>/delete/", c.delete_equipment),
    path("catalog/MR/<int:pk>/delete/", c.delete_material),
    path("catalog/<kind>/<int:pk>/stock/", c.update_stock),
    path("catalog/<kind>/", c.catalog),
    path("catalog/<kind>/add/", c.manage),
    path("catalog/<kind>/<int:pk>/", c.manage),
    path("lookup/<kind>/", c.lookup),
    path("photo/<kind>/<int:pk>/", c.photo),
]

urlpatterns += [
    path("new/<kind>/", req.edit),
    path("drafts/", req.listing, {"own_drafts": True}),
    path("requests/", req.listing),
    path("requests/unread/", req.unread_comments),
    path("requests/<int:pk>/", req.detail),
    path("requests/<int:pk>/edit/", req.edit),
    path("requests/<int:pk>/state/", req.transition),
]

urlpatterns += [
    path("settings/", template_admin.setup),
    path("settings/template/<kind>/", template_admin.download),
    path("export/", e.daily),
    path("history/", e.history),
    path("history/<int:pk>/", e.download),
]
