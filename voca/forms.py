from django import forms


class WordForm(forms.Form):
    english_word = forms.CharField(max_length=100, label='영어 단어')
    meanings = forms.CharField(
        max_length=500,
        label='한글 뜻(여러 개 가능)',
        help_text="여러 뜻은 ';' 또는 ',' 또는 '/'로 구분해 주세요. 예) 신청하다; 지원하다",
    )