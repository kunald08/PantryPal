from django.contrib import admin
from .models import Category, PantryItem, ShoppingItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'color']
    search_fields = ['name']


@admin.register(PantryItem)
class PantryItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'category', 'quantity', 'unit', 'expiry_date',
                    'freshness_status', 'is_consumed']
    list_filter = ['category', 'is_consumed', 'unit']
    search_fields = ['name', 'user__username']
    list_editable = ['is_consumed']
    date_hierarchy = 'expiry_date'
    list_per_page = 25

    def freshness_status(self, obj):
        return obj.freshness_status
    freshness_status.short_description = 'Status'


@admin.register(ShoppingItem)
class ShoppingItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'quantity', 'is_purchased', 'created_at']
    list_filter = ['is_purchased']
    list_editable = ['is_purchased']