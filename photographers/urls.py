"""
URL configuration for Hirelens project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from . import views

# urlpatterns = [
#     path('admin/', admin.site.urls),
#     path('view_dash', views.view_dash, name='view_dash'),
#     path('photographerreg/', views.photographerreg, name='photographerreg'),
#     path('save_photographerreg/', views.save_photographerreg, name='save_photographerreg'),
#     path('view_gallery/', views.view_gallery, name='view_gallery'),
#     # path('addimg/', views.addimg, name='addimg'),
#     path('photographers/', views.photographer_list, name='photographer_list'),
#     path('photographer/<int:photographer_id>/', views.photographer_detail, name='photographer_detail'),
#     path('portfolio/<int:photographer_id>/', views.view_portfolio, name='view_portfolio'),
# ]


# urlpatterns = [
#     path('admin/', admin.site.urls),
#     path('view_dash', views.view_dash, name='view_dash'),
#     path('register', views.photographerreg, name='photographerreg'),
#     path('save', views.save_photographerreg, name='save_photographerreg'),
#     path('gallery', views.view_gallery, name='view_gallery'),
#     path('add-image', views.addimg, name='addimg'),
#     path('delete-image/<int:image_id>', views.delete_image, name='delete_image'),
#     path('view_portfolio/<int:photographer_id>', views.view_portfolio, name='view_portfolio'),
#     path('bookings', views.booking_list, name='booking_list'),
#     path('bookings/<int:booking_id>/update', views.update_booking_status, name='update_booking_status'),
#     path('bookings/<int:booking_id>/read', views.mark_booking_read, name='mark_booking_read'),
#     path('edit_photographer/<int:id>', views.edit_photographer, name='edit_photographer'),
#     path('update_photographer/<int:id>', views.update_photographer, name='update_photographer'),
#     path('photographer_profile/<int:photographer_id>',views.photographer_profile,name='photographer_profile'),
#     # Post creation
#     path('create_post/', views.create_post, name='create_post'),

# ]

urlpatterns = [
    path('admin/', admin.site.urls),
    path('view_dash', views.view_dash, name='view_dash'),
    path('register', views.photographerreg, name='photographerreg'),
    path('save', views.save_photographerreg, name='save_photographerreg'),
    path('gallery', views.view_gallery, name='view_gallery'),
    path('add-image', views.addimg, name='addimg'),
    path('delete-image/<int:image_id>', views.delete_image, name='delete_image'),
    path('view_portfolio/<int:photographer_id>', views.view_portfolio, name='view_portfolio'),
    path('bookings', views.booking_list, name='booking_list'),
    path('bookings/<int:booking_id>/update', views.update_booking_status, name='update_booking_status'),
    path('bookings/<int:booking_id>/read', views.mark_booking_read, name='mark_booking_read'),
    path('edit_photographer/<int:id>', views.edit_photographer, name='edit_photographer'),
    path('update_photographer/<int:id>', views.update_photographer, name='update_photographer'),
    path('photographer_profile/<int:photographer_id>', views.photographer_profile, name='photographer_profile'),

    path('photographer_create_post', views.create_post, name='photographer_create_post'),
    
]