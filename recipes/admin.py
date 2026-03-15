from django.contrib import admin
from .models import Cuisine, Recipe, RecipeIngredient


class RecipeIngredientInline(admin.TabularInline):
    """
    TabularInline: Lets you add/edit ingredients directly on the Recipe edit page.
    Instead of going to a separate page, ingredients appear as rows in a table.
    """
    model = RecipeIngredient
    extra = 3   # Show 3 empty rows for new ingredients


@admin.register(Cuisine)
class CuisineAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ['title', 'created_by', 'cuisine', 'difficulty',
                    'prep_time', 'cook_time', 'is_public', 'created_at']
    list_filter = ['difficulty', 'cuisine', 'is_public']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [RecipeIngredientInline]   # Inline ingredient editing
    list_per_page = 25