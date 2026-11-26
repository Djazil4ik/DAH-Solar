from django.contrib import admin
from django.utils.html import format_html
from modeltranslation.admin import TranslationAdmin, TranslationTabularInline
from .models import News, NewsCategory, NewsImage


class NewsImageInline(TranslationTabularInline):
    model = NewsImage
    extra = 1

@admin.register(NewsCategory)
class NewsCategoryAdmin(TranslationAdmin):
    list_display = ('category_name',)

@admin.register(News)
class NewsAdmin(TranslationAdmin):
    list_display = ('news_title', 'category', 'created_at', 'image_preview', 'slug')
    inlines = [NewsImageInline]

    def image_preview(self, obj):
        if obj.preview:
            return format_html('<img src="{}" width="180" height="auto" />', obj.preview.url)
        return "-"
