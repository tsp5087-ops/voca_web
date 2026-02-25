from django.contrib import admin
from .models import Word, Meaning #단어장 설계도 불러오기

class MeaningInline(admin.TabularInline):
    model = Meaning
    extra = 0


@admin.register(Word)
class WordAdmin(admin.ModelAdmin):
    list_display = ('english_word', 'user', 'is_memorized', 'created_at')
    list_filter = ('is_memorized', 'user')
    search_fields = ('english_word', 'korean_meaning', 'user__username')
    inlines = [MeaningInline]


@admin.register(Meaning)
class MeaningAdmin(admin.ModelAdmin):
    list_display = ('text', 'word', 'created_at')
    search_fields = ('text', 'word__english_word', 'word__user__username')