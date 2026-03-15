from django.core.management.base import BaseCommand
from pantry.models import Category
from recipes.models import Cuisine


class Command(BaseCommand):
    help = 'Seeds the database with initial categories and cuisines'

    def handle(self, *args, **kwargs):
        # ── Categories ──
        categories = [
            {'name': 'Dairy', 'icon': 'bi-cup-straw', 'color': '#ffc107'},
            {'name': 'Vegetables', 'icon': 'bi-flower1', 'color': '#28a745'},
            {'name': 'Fruits', 'icon': 'bi-apple', 'color': '#dc3545'},
            {'name': 'Grains & Cereals', 'icon': 'bi-grid-3x3', 'color': '#d4a76a'},
            {'name': 'Meat & Poultry', 'icon': 'bi-moisture', 'color': '#c0392b'},
            {'name': 'Seafood', 'icon': 'bi-water', 'color': '#3498db'},
            {'name': 'Spices & Herbs', 'icon': 'bi-stars', 'color': '#e67e22'},
            {'name': 'Beverages', 'icon': 'bi-cup-hot', 'color': '#8e44ad'},
            {'name': 'Snacks', 'icon': 'bi-cookie', 'color': '#f39c12'},
            {'name': 'Frozen Foods', 'icon': 'bi-snow', 'color': '#2980b9'},
            {'name': 'Bakery', 'icon': 'bi-bread-slice', 'color': '#d4a76a'},
            {'name': 'Condiments & Sauces', 'icon': 'bi-droplet', 'color': '#e74c3c'},
            {'name': 'Oils & Fats', 'icon': 'bi-droplet-half', 'color': '#f1c40f'},
            {'name': 'Eggs', 'icon': 'bi-egg', 'color': '#fdebd0'},
            {'name': 'Canned Goods', 'icon': 'bi-archive', 'color': '#95a5a6'},
            {'name': 'Other', 'icon': 'bi-box', 'color': '#6c757d'},
        ]

        for cat_data in categories:
            obj, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={'icon': cat_data['icon'], 'color': cat_data['color']}
            )
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f"  {status}: {obj.name}")

        self.stdout.write(self.style.SUCCESS(f'\n✓ {len(categories)} categories processed'))

        # ── Cuisines ──
        cuisines = [
            'Indian', 'Italian', 'Mexican', 'Chinese', 'Japanese',
            'Thai', 'French', 'Mediterranean', 'American', 'Korean',
            'Middle Eastern', 'African', 'British', 'Greek', 'Other',
        ]

        for name in cuisines:
            obj, created = Cuisine.objects.get_or_create(name=name)
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f"  {status}: {obj.name}")

        self.stdout.write(self.style.SUCCESS(f'✓ {len(cuisines)} cuisines processed'))
        self.stdout.write(self.style.SUCCESS('\n✅ Database seeded successfully!'))