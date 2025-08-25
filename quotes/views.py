from django.core.paginator import Paginator
from django.db.models import F, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
import random

from .models import Quote, Source


def index(request: HttpRequest) -> HttpResponse:
    quote = None
    qs = Quote.objects.select_related('source').values_list('id', 'weight')
    quotes_list = list(qs)
    if quotes_list:
        ids = [q[0] for q in quotes_list]
        weights = [max(1, int(q[1] or 1)) for q in quotes_list]
        chosen_id = random.choices(ids, weights=weights, k=1)[0]
        quote = Quote.objects.select_related('source').get(pk=chosen_id)
        Quote.objects.filter(pk=quote.pk).update(views=F('views') + 1)
        quote.refresh_from_db(fields=['views'])
    return render(request, 'quotes/index.html', {'quote': quote})


@require_POST
def vote(request: HttpRequest, quote_id: int, action: str) -> HttpResponse:
    quote = get_object_or_404(Quote, pk=quote_id)
    session_key = f"voted_quote_{quote_id}"
    if not request.session.get(session_key):
        if action == 'like':
            Quote.objects.filter(pk=quote.pk).update(likes=F('likes') + 1)
        elif action == 'dislike':
            Quote.objects.filter(pk=quote.pk).update(dislikes=F('dislikes') + 1)
        request.session[session_key] = action
    return redirect(reverse('index'))


def add_quote(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        text = (request.POST.get('text') or '').strip()
        weight = int(request.POST.get('weight') or 1)
        source_name = (request.POST.get('source_name') or '').strip()
        source_type = request.POST.get('source_type') or 'other'

        if not text or not source_name:
            return render(request, 'quotes/add_quote.html', {'error': 'Заполните все поля.'})

        source, _ = Source.objects.get_or_create(name=source_name, defaults={'type': source_type})
        try:
            Quote.objects.create(text=text, source=source, weight=max(1, weight))
        except Exception as exc:
            return render(request, 'quotes/add_quote.html', {'error': str(exc)})
        return redirect('index')

    return render(request, 'quotes/add_quote.html')


def edit_weight(request: HttpRequest, quote_id: int) -> HttpResponse:
    quote = get_object_or_404(Quote, pk=quote_id)
    if request.method == 'POST':
        try:
            new_weight = int(request.POST.get('weight') or 1)
            quote.weight = max(1, new_weight)
            quote.save(update_fields=['weight', 'updated_at'])
            return redirect('index')
        except Exception as exc:
            return render(request, 'quotes/edit_weight.html', {'quote': quote, 'error': str(exc)})
    return render(request, 'quotes/edit_weight.html', {'quote': quote})


def top_quotes(request: HttpRequest) -> HttpResponse:
    top = Quote.objects.order_by('-likes', 'dislikes', '-views', '-weight', '-created_at')[:10]
    return render(request, 'quotes/top.html', {'quotes': top})


def list_quotes(request: HttpRequest) -> HttpResponse:
    query = (request.GET.get('q') or '').strip()
    source_type = (request.GET.get('type') or '').strip()
    ordering = request.GET.get('o') or '-likes'

    qs = Quote.objects.select_related('source').all()
    if query:
        qs = qs.filter(Q(text__icontains=query) | Q(source__name__icontains=query))
    if source_type in dict(Source.SOURCE_TYPES):
        qs = qs.filter(source__type=source_type)

    allowed_orderings = ['-likes', 'likes', '-views', 'views', '-weight', 'weight', '-created_at', 'created_at']
    if ordering not in allowed_orderings:
        ordering = '-likes'
    qs = qs.order_by(ordering, '-created_at')

    paginator = Paginator(qs, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'quotes/list.html', {
        'page_obj': page_obj,
        'query': query,
        'source_type': source_type,
        'ordering': ordering,
        'source_types': Source.SOURCE_TYPES,
    })