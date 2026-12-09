from django.urls import path
from . import views

urlpatterns = [
    # Landing
    path('', views.index, name='index'),

    # Admin
    path('admin/login/',               views.admin_login,      name='admin_login'),
    path('admin/logout/',              views.admin_logout,     name='admin_logout'),
    path('admin/dashboard/',           views.admin_dashboard,  name='admin_dashboard'),

    # Stations
    path('admin/stations/',            views.stations_list,    name='stations_list'),
    path('admin/stations/add/',        views.station_add,      name='station_add'),
    path('admin/stations/<int:pk>/edit/',   views.station_edit,   name='station_edit'),
    path('admin/stations/<int:pk>/delete/', views.station_delete, name='station_delete'),

    # Officers (admin manages)
    path('admin/officers/',            views.officers_list,    name='officers_list'),
    path('admin/officers/add/',        views.officer_add,      name='officer_add'),
    path('admin/officers/<int:pk>/edit/',   views.officer_edit,   name='officer_edit'),
    path('admin/officers/<int:pk>/delete/', views.officer_delete, name='officer_delete'),

    # Criminals
    path('admin/criminals/',           views.criminals_list,   name='criminals_list'),
    path('admin/criminals/add/',       views.criminal_add,     name='criminal_add'),
    path('admin/criminals/<int:pk>/edit/',   views.criminal_edit,   name='criminal_edit'),
    path('admin/criminals/<int:pk>/delete/', views.criminal_delete, name='criminal_delete'),

    # Officer portal
    path('officer/login/',             views.officer_login,        name='officer_login'),
    path('officer/otp/',               views.officer_otp_verify,   name='officer_otp_verify'),
    path('officer/logout/',            views.officer_logout,       name='officer_logout'),
    path('officer/dashboard/',         views.officer_dashboard,    name='officer_dashboard'),
    path('officer/search/',            views.criminal_search,      name='criminal_search'),
    path('officer/profile/',           views.officer_profile,      name='officer_profile'),
    path('officer/criminal/<int:pk>/', views.criminal_detail,      name='criminal_detail'),
]
