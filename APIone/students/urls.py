from django.urls import path
from . import views

urlpatterns = [
    path('students', views.students_collection),
    path('students/', views.students_collection),
    path('students/top-wizard', views.top_wizard),
    path('students/top-wizard/', views.top_wizard),
    path('students/weakest-wizard', views.weakest_wizard),
    path('students/weakest-wizard/', views.weakest_wizard),
    path('students/count', views.students_count),
    path('students/count/', views.students_count),
    path('students/house-stats', views.house_stats),
    path('students/house-stats/', views.house_stats),
    path('students/average-power', views.average_power),
    path('students/average-power/', views.average_power),
    path('students/<int:student_id>', views.student_detail),
    path('students/<int:student_id>/', views.student_detail),
]
