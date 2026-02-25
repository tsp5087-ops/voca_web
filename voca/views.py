from django.shortcuts import render, redirect, get_object_or_404  # redirect(새로고침) 기능 추가!
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from .models import Word, Meaning
from .forms import WordForm # 방금 만든 입력 양식 불러오기
from django.contrib.auth import get_user_model
import re


_MEANING_SPLIT_RE = re.compile(r"[;,/|\n]+")


def _parse_meanings(raw: str) -> list[str]:
    if raw is None:
        return []
    normalized = raw.replace("，", ",").replace("；", ";").replace("／", "/")
    parts = [p.strip() for p in _MEANING_SPLIT_RE.split(normalized)]
    parts = [p for p in parts if p]
    # 순서 유지하면서 중복 제거
    seen = set()
    unique = []
    for p in parts:
        if p in seen:
            continue
        seen.add(p)
        unique.append(p)
    return unique

@login_required
def word_list(request):
    # 만약 사용자가 '저장' 버튼을 눌러서(POST) 데이터를 보냈다면?
    if request.method == 'POST':
        form = WordForm(request.POST)
        if form.is_valid(): # 입력한 값이 규칙에 맞게 잘 들어왔는지 확인!
            english_word = form.cleaned_data['english_word'].strip()
            meanings_raw = form.cleaned_data['meanings']
            meanings = _parse_meanings(meanings_raw)

            word = Word.objects.create(
                user=request.user,
                english_word=english_word,
                # 레거시 필드에도 그대로 넣어둬서 관리/백업/호환에 사용
                korean_meaning="; ".join(meanings) if meanings else meanings_raw.strip(),
            )
            for m in meanings:
                Meaning.objects.get_or_create(word=word, text=m)
            return redirect('voca:word_list') # 저장 끝났으면 메인 화면 새로고침 해줘!
    
    # 그냥 처음 화면에 들어온 거라면(GET), 빈 입력창을 보여줘!
    else:
        form = WordForm()

    # DB에 있는 단어들 다 가져와서 화면에 같이 뿌려주기
    words = (
        Word.objects.filter(user=request.user)
        .prefetch_related('meanings')
        .order_by('-created_at')
    )
    return render(request, 'voca/word_list.html', {'words': words, 'form': form})

    # 🌟 새로 추가할 함수: 단어 암기 상태 바꾸기
@login_required
@require_POST
def toggle_memorized(request, word_id):
    # DB에서 word_id 번호를 가진 단어를 찾아와! (없으면 404 에러 띄워줘)
    word = get_object_or_404(Word, id=word_id, user=request.user)
    
    # 지금 상태가 True면 False로, False면 True로 스위치 켜고 끄듯이 반대로 휙 뒤집어줘!
    word.is_memorized = not word.is_memorized
    word.save() # 바뀐 상태를 DB에 저장!
    
    # 다 했으면 다시 메인 화면으로 돌아가!
    return redirect('voca:word_list')


@login_required
def edit_word(request, word_id):
    word = get_object_or_404(Word, id=word_id, user=request.user)

    if request.method == 'POST':
        form = WordForm(request.POST)
        if form.is_valid():
            english_word = form.cleaned_data['english_word'].strip()
            meanings_raw = form.cleaned_data['meanings']
            meanings = _parse_meanings(meanings_raw)

            word.english_word = english_word
            word.korean_meaning = (
                "; ".join(meanings) if meanings else meanings_raw.strip()
            )
            word.save()

            # 기존 뜻 전부 갈아끼우기
            word.meanings.all().delete()
            for m in meanings:
                Meaning.objects.get_or_create(word=word, text=m)

            return redirect('voca:word_list')
    else:
        # 초기값: 이미 저장된 Meaning 기준으로 문자열 복원
        existing = list(word.meanings.values_list('text', flat=True))
        if existing:
            meanings_initial = '; '.join(existing)
        else:
            meanings_initial = word.korean_meaning
        form = WordForm(
            initial={
                'english_word': word.english_word,
                'meanings': meanings_initial,
            }
        )

    return render(
        request,
        'voca/edit_word.html',
        {'form': form, 'word': word},
    )


@login_required
@require_POST
def delete_word(request, word_id):
    word = get_object_or_404(Word, id=word_id, user=request.user)
    word.delete()
    return redirect('voca:word_list')


@staff_member_required
def byungjun_dashboard(request):
    User = get_user_model()
    users = User.objects.all().order_by('username')
    words = (
        Word.objects.select_related('user').prefetch_related('meanings')
        .order_by('user__username', '-created_at')
    )
    words_by_user_id = {}
    for w in words:
        words_by_user_id.setdefault(w.user_id, []).append(w)
    user_word_groups = [(u, words_by_user_id.get(u.id, [])) for u in users]
    return render(
        request,
        'voca/byungjun.html',
        {'user_word_groups': user_word_groups},
    )