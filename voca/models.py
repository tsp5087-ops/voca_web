from django.db import models
from django.conf import settings

class Word(models.Model):
    # 1. 이 단어장의 주인이 누구인지 연결 (유저가 탈퇴하면 단어도 같이 삭제됨)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    
    # 2. 영어 단어 (최대 100자 제한)
    english_word = models.CharField(max_length=100)
    
    # 3. 한글 뜻 (레거시: 기존 데이터/입력 호환용)
    korean_meaning = models.CharField(max_length=200)
    
    # 4. 단어를 다 외웠는지 체크하는 기능 (처음 추가할 땐 기본으로 '안 외움(False)' 상태)
    is_memorized = models.BooleanField(default=False)
    
    # 5. 단어를 추가한 날짜와 시간 (자동으로 기록됨)
    created_at = models.DateTimeField(auto_now_add=True)

    # 나중에 관리자 페이지에서 단어를 볼 때 'apple - 사과' 처럼 예쁘게 보이게 해주는 마법
    def __str__(self):
        return f"{self.english_word} - {self.korean_meaning}"


class Meaning(models.Model):
    word = models.ForeignKey(Word, on_delete=models.CASCADE, related_name='meanings')
    text = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['word', 'text'], name='unique_meaning_per_word'),
        ]

    def __str__(self):
        return self.text