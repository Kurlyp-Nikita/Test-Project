from django.contrib import admin
from .models import Source, Quote


@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'type', 'quotes_count')
    search_fields = ('name',)

    def quotes_count(self, obj):
        return obj.quotes.count()


@admin.register(Quote)
class QuoteAdmin(admin.ModelAdmin):
    list_display = ('id', 'short_text', 'source', 'weight', 'views', 'likes', 'dislikes', 'created_at')
    list_filter = ('source__type', 'source',)
    search_fields = ('text',)
    autocomplete_fields = ('source',)

    def short_text(self, obj):
        return (obj.text[:80] + '...') if len(obj.text) > 80 else obj.text
