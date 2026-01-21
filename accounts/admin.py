from django.contrib import admin
from django.utils.html import format_html
from .models import *



class FoodAdmin(admin.ModelAdmin):
    list_display = ('title','price_original','price_discounted','image','created_at', 'updated_at')

    search_fields = ('title','price_original')
    list_filter = ('created_at','updated_at')
    # prepopulated_fields = ('title')

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="60" height="40" style="object-fit:cover;" />',obj.image.url)
        return "No Image"

    image_preview.short_description = "Preview"


admin.site.register(Food,FoodAdmin)