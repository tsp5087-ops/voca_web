from django.urls import path
from . import views

app_name = 'voca'

urlpatterns = [
    path('', views.word_list, name='word_list'),

    path('byungjun/', views.byungjun_dashboard, name='byungjun'),
    path('<int:word_id>/edit/', views.edit_word, name='edit_word'),
    path('<int:word_id>/delete/', views.delete_word, name='delete_word'),
    
    # 🌟 새로 추가할 길: "주소 뒤에 단어 번호/toggle/ 이 붙으면 상태 변경 두뇌를 실행해!"
    path('<int:word_id>/toggle/', views.toggle_memorized, name='toggle_memorized'),
]