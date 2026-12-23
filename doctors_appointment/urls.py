from django.contrib import admin
from django.urls import path
from app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('base', views.BASE, name='base'),
    path('', views.home, name='home'),

    # Appointments
    path('add-appointment/', views.add_appointment, name='add_appointment'),
    path('all-appointments/', views.all_appointments, name='all_appointments'),
    path('delete-appointment/<int:pk>/', views.delete_appointment, name='delete_appointment'),

    # Patients
    path('add-patient/', views.add_patient, name='add_patient'),
    path('all-patients/', views.all_patients, name='all_patients'),
    path('delete-patient/<int:pk>/', views.delete_patient, name='delete_patient'),
    path('edit-patient/<int:pk>/', views.edit_patient, name='edit_patient'),

    # Doctors
    path('add-doctor/', views.add_doctor, name='add_doctor'),
    path('all-doctors/', views.all_doctors, name='all_doctors'),
    path('delete-doctor/<int:pk>/', views.delete_doctor, name='delete_doctor'),
    path('edit-doctor/<int:pk>/', views.edit_doctor, name='edit_doctor'),

    # Payments
    path('add-payment/', views.add_payment, name='add_payment'),
    path('all-payments/', views.all_payments, name='all_payments'),
    path('delete-payment/<int:pk>/', views.delete_payment, name='delete_payment'),
    path('patient/<int:pk>/', views.patient_detail, name='patient_detail'),

    # Room Allotment
    path('all-rooms/', views.all_rooms, name='all_rooms'),
    path('add-room/', views.add_room, name='add_room'),
    path('edit-room/<int:pk>/', views.edit_room, name='edit_room'),
    path('delete-room/<int:pk>/', views.delete_room, name='delete_room'),

    # AUTHENTICARION
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
]