from django.urls import path
from . import views

urlpatterns = [
    #USER
    
    path('',views.home, name='home'),
    path('register/', views.register, name='register'),
    path('userlogin/', views.login_view, name='login'),
    path('userlogout/', views.logout_view, name='logout'),
    path('userdashboard/', views.user_dashboard, name='user_dashboard'),


    #worker

    path('workerregister/', views.worker_register, name='worker_register'),  # Worker registration
    path('workerlogin/', views.worker_login, name='worker_login'),  # Ensure this path exists
    path('workerdashboard/', views.worker_dashboard, name='worker_dashboard'),  # Worker dashboard
    path('workerlogout/', views.worker_logout, name='worker_logout'),



    #Admin

    path('admindashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('adminlogin/', views.admin_login, name='admin_login'),
    path('adminlogout/', views.admin_logout, name='admin_logout'),


    #Contractor

   path('contractorregister/', views.contractor_register, name='contractor_register'),
   path('login/', views.contractor_login, name='contractor_login'),
   path('contractordashboard/', views.contractor_dashboard, name='contractor_dashboard'),
]



