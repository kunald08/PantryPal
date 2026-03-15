from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta


class Category(models.Model):
    """
    Food categories for organizing pantry items.
    Examples: Dairy, Vegetables, Fruits, Grains, Meat, Spices, Beverages, Snacks.
    
    These are shared across all users (not per-user).
    """
    name = models.CharField(max_length=100, unique=True)
    icon = models.CharField(
        max_length=50,
        default='bi-box',
        help_text="Bootstrap Icon class name (e.g., bi-egg-fried, bi-cup-hot)"
    )
    color = models.CharField(
        max_length=7,
        default='#6c757d',
        help_text="Hex color code for the category badge"
    )

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name
    

class PantryItem(models.Model):
    """
    A single food item in a user's pantry.
    
    Key Features:
    - Tracks quantity and unit (e.g., 2 liters of milk)
    - Tracks expiry date
    - Calculates freshness status (fresh/expiring/expired)
    - Belongs to one user and one category
    """

    # ── Unit Choices ──
    UNIT_CHOICES = [
        ('pcs', 'Pieces'),
        ('kg', 'Kilograms'),
        ('g', 'Grams'),
        ('l', 'Liters'),
        ('ml', 'Milliliters'),
        ('oz', 'Ounces'),
        ('lb', 'Pounds'),
        ('cups', 'Cups'),
        ('tbsp', 'Tablespoons'),
        ('tsp', 'Teaspoons'),
        ('dozen', 'Dozen'),
        ('pack', 'Pack'),
        ('can', 'Can'),
        ('bottle', 'Bottle'),
        ('bag', 'Bag'),
        ('box', 'Box'),
        ('bunch', 'Bunch'),
        ('loaf', 'Loaf'),
    ]

    # ── Fields ──
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='pantry_items'
    )
    name = models.CharField(max_length=200)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,   # If category deleted, item stays but category = NULL
        null=True,
        blank=True,
        related_name='items'
    )
    quantity = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=1
    )
    unit = models.CharField(
        max_length=10,
        choices=UNIT_CHOICES,
        default='pcs'
    )
    purchase_date = models.DateField(
        default=timezone.now,
        help_text="When did you buy this item?"
    )
    expiry_date = models.DateField(
        null=True,
        blank=True,
        help_text="When does this item expire? Leave blank if non-perishable."
    )
    notes = models.TextField(
        blank=True,
        help_text="Any notes (e.g., 'opened on Monday', 'store in fridge')"
    )
    is_consumed = models.BooleanField(
        default=False,
        help_text="Mark as consumed/used up (for waste tracking)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['expiry_date', 'name']   # Show soonest-expiring first
        verbose_name = 'Pantry Item'
        verbose_name_plural = 'Pantry Items'

    def __str__(self):
        return f"{self.name} ({self.quantity} {self.get_unit_display()})"

    # ── Properties (computed fields, not stored in DB) ──

    @property
    def days_until_expiry(self):
        """
        Calculate days until this item expires.
        Returns:
          Positive number = days remaining
          0 = expires today
          Negative number = expired X days ago
          None = no expiry date set
        """
        if not self.expiry_date:
            return None
        delta = self.expiry_date - timezone.now().date()
        return delta.days

    @property
    def freshness_status(self):
        """
        Returns a status string based on expiry:
        - 'fresh'     → More than 7 days until expiry
        - 'warning'   → 3-7 days until expiry
        - 'danger'    → 0-2 days until expiry
        - 'expired'   → Past expiry date
        - 'no_expiry' → Non-perishable item
        """
        days = self.days_until_expiry
        if days is None:
            return 'no_expiry'
        elif days < 0:
            return 'expired'
        elif days <= 2:
            return 'danger'
        elif days <= 7:
            return 'warning'
        else:
            return 'fresh'

    @property
    def freshness_badge(self):
        """Returns a Bootstrap badge class and text for the UI."""
        status_map = {
            'fresh': ('bg-success', 'Fresh'),
            'warning': ('bg-warning text-dark', 'Use Soon'),
            'danger': ('bg-danger', 'Expiring!'),
            'expired': ('bg-dark', 'Expired'),
            'no_expiry': ('bg-secondary', 'No Expiry'),
        }
        return status_map.get(self.freshness_status, ('bg-secondary', 'Unknown'))

    @property
    def is_expired(self):
        """Boolean check: is this item past its expiry date?"""
        if not self.expiry_date:
            return False
        return self.expiry_date < timezone.now().date()
    

class ShoppingItem(models.Model):
    """
    An item on the user's shopping list.
    Can be manually added or auto-generated from low/expired pantry items.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='shopping_items'
    )
    name = models.CharField(max_length=200)
    quantity = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g., '2 liters', '1 dozen', '500g'"
    )
    is_purchased = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['is_purchased', '-created_at']

    def __str__(self):
        status = "✓" if self.is_purchased else "○"
        return f"{status} {self.name}"