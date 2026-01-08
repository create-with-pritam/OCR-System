from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from bills import views as bill_views

urlpatterns = [
    path('admin/', admin.site.register),
    path('accounts/', include('django.contrib.auth.urls')),
    path('', bill_views.dashboard_redirect, name='dashboard_redirect'),
    path('employee/dashboard/', bill_views.employee_dashboard, name='employee_dashboard'),
    path('employee/upload/', bill_views.upload_bill, name='upload_bill'),
    path('admin/dashboard/', bill_views.admin_dashboard, name='admin_dashboard'),
    path('bill/<int:bill_id>/', bill_views.view_bill, name='view_bill'),
    path('bill/<int:bill_id>/report/', bill_views.download_report, name='download_report'),
    path('item/<int:item_id>/override/', bill_views.override_item, name='override_item'),
    path('bill/<int:bill_id>/ask/', bill_views.ask_question, name='ask_question'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
