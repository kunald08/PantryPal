from django.db import models
from django.contrib.auth.models import User


class Cuisine(models.Model):
    """
    Cuisine types: Indian, Italian, Mexican, Chinese, etc.
    """
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Recipe(models.Model):
    """
    A cooking recipe with title, instructions, and metadata.
    
    Relationships:
    - belongs to one User (who created it)
    - belongs to one Cuisine
    - has many RecipeIngredients (through a separate model)
    - can be favorited by many Users (ManyToMany)
    """

    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(
        help_text="A short description of the recipe"
    )
    instructions = models.TextField(
        help_text="Step-by-step cooking instructions"
    )
    cuisine = models.ForeignKey(
        Cuisine,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='recipes'
    )
    difficulty = models.CharField(
        max_length=10,
        choices=DIFFICULTY_CHOICES,
        default='medium'
    )
    prep_time = models.PositiveIntegerField(
        help_text="Preparation time in minutes"
    )
    cook_time = models.PositiveIntegerField(
        help_text="Cooking time in minutes"
    )
    servings = models.PositiveIntegerField(default=2)
    image = models.ImageField(
        upload_to='recipes/',
        blank=True,
        null=True,
        help_text="Upload a photo of the finished dish"
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='recipes'
    )
    favorited_by = models.ManyToManyField(
        User,
        blank=True,
        related_name='favorite_recipes'
    )
    is_public = models.BooleanField(
        default=True,
        help_text="Public recipes are visible to all users"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def total_time(self):
        """Total cooking time = prep + cook."""
        return self.prep_time + self.cook_time

    @property
    def total_time_display(self):
        """Human-readable total time."""
        total = self.total_time
        if total >= 60:
            hours = total // 60
            minutes = total % 60
            if minutes:
                return f"{hours}h {minutes}m"
            return f"{hours}h"
        return f"{total} min"

    @property
    def favorite_count(self):
        return self.favorited_by.count()


class RecipeIngredient(models.Model):
    """
    An ingredient needed for a recipe.
    
    Why a separate model instead of a TextField?
    → Because we need to MATCH ingredients against pantry items.
      A TextField like "2 cups flour, 1 egg, 1 cup milk" is just text.
      With a separate model, each ingredient is a row we can query:
      
      RecipeIngredient: recipe=Pancakes, name="flour",  quantity=2, unit="cups"
      RecipeIngredient: recipe=Pancakes, name="egg",    quantity=1, unit="pcs"
      RecipeIngredient: recipe=Pancakes, name="milk",   quantity=1, unit="cups"
      
      Now we can search: "What recipes can I make with flour and eggs?"
    """
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name='ingredients'     # recipe.ingredients.all()
    )
    name = models.CharField(
        max_length=200,
        help_text="Ingredient name (e.g., flour, milk, chicken breast)"
    )
    quantity = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Amount needed (leave blank for 'to taste')"
    )
    unit = models.CharField(
        max_length=50,
        blank=True,
        help_text="Unit (cups, grams, pieces, etc.)"
    )
    is_optional = models.BooleanField(
        default=False,
        help_text="Can this ingredient be skipped?"
    )

    class Meta:
        ordering = ['name']

    def __str__(self):
        if self.quantity and self.unit:
            return f"{self.quantity} {self.unit} {self.name}"
        elif self.quantity:
            return f"{self.quantity} {self.name}"
        return self.name