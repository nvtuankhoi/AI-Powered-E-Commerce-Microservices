"""
Management command: seed_from_catalog
Seeds the product database from the AI service's product_catalog.csv,
preserving the catalog product_id as the Django DB id so that AI
recommendations route to the correct product detail pages.

Usage:
    python manage.py seed_from_catalog --catalog /path/to/product_catalog.csv
"""
import csv
import os

from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from slugify import slugify

from products.models import Category, Product


CATEGORY_SLUG_MAP = {
    "Book": "books",
    "Electronics": "electronics",
    "Fashion": "fashion",
    "Food": "food",
    "Sports": "sports",
    "Toys": "toys",
    "HomeAppliance": "home-appliance",
    "Beauty": "beauty",
    "Stationery": "stationery",
    "Automotive": "automotive",
}

CATEGORY_META = {
    "books": {
        "name": "Books",
        "description": "Kho sách giáo trình, tiểu thuyết và self-help chọn lọc.",
        "icon_url": "https://img.icons8.com/color/96/book.png",
    },
    "electronics": {
        "name": "Electronics",
        "description": "Thiết bị công nghệ chính hãng: laptop, điện thoại, tai nghe.",
        "icon_url": "https://img.icons8.com/color/96/laptop.png",
    },
    "fashion": {
        "name": "Fashion",
        "description": "Thời trang nam nữ và unisex với thiết kế hiện đại.",
        "icon_url": "https://img.icons8.com/color/96/t-shirt.png",
    },
    "food": {
        "name": "Food",
        "description": "Đặc sản, thực phẩm thiết yếu và đồ uống chất lượng cao.",
        "icon_url": "https://img.icons8.com/color/96/ingredients.png",
    },
    "sports": {
        "name": "Sports",
        "description": "Dụng cụ tập luyện và phụ kiện thể thao.",
        "icon_url": "https://img.icons8.com/color/96/dumbbell.png",
    },
    "toys": {
        "name": "Toys",
        "description": "Đồ chơi giáo dục và giải trí an toàn cho trẻ em.",
        "icon_url": "https://img.icons8.com/color/96/teddy-bear.png",
    },
    "home-appliance": {
        "name": "HomeAppliance",
        "description": "Thiết bị gia dụng tiện ích cho sinh hoạt hằng ngày.",
        "icon_url": "https://img.icons8.com/color/96/washing-machine.png",
    },
    "beauty": {
        "name": "Beauty",
        "description": "Mỹ phẩm chăm sóc da và trang điểm chất lượng cao.",
        "icon_url": "https://img.icons8.com/color/96/lipstick.png",
    },
    "stationery": {
        "name": "Stationery",
        "description": "Văn phòng phẩm và dụng cụ học tập bền đẹp.",
        "icon_url": "https://img.icons8.com/color/96/pencil.png",
    },
    "automotive": {
        "name": "Automotive",
        "description": "Phụ tùng và phụ kiện ô tô, xe máy.",
        "icon_url": "https://img.icons8.com/color/96/car-service.png",
    },
}


class Command(BaseCommand):
    help = (
        "Seed products from product_catalog.csv, preserving catalog IDs as DB IDs "
        "so AI recommendations link correctly to product detail pages."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--catalog",
            default="/app/datasets/product_catalog.csv",
            help="Path to product_catalog.csv",
        )
        parser.add_argument(
            "--clear",
            action="store_true",
            default=False,
            help="Clear existing products before seeding (CAUTION: deletes all products)",
        )

    def handle(self, *args, **options):
        catalog_path = options["catalog"]
        if not os.path.exists(catalog_path):
            raise CommandError(f"Catalog file not found: {catalog_path}")

        self.stdout.write(f"Reading catalog from: {catalog_path}")

        with transaction.atomic():
            # Ensure categories exist
            categories = self._ensure_categories()

            if options["clear"]:
                self.stdout.write(self.style.WARNING("Clearing existing products..."))
                Product.objects.all().delete()
                # Reset auto-increment sequence
                with connection.cursor() as cursor:
                    if connection.vendor == "postgresql":
                        cursor.execute("SELECT setval('products_product_id_seq', 1, false)")
                    elif connection.vendor == "sqlite":
                        cursor.execute("DELETE FROM sqlite_sequence WHERE name='products_product'")

            # Read and seed catalog
            created = 0
            updated = 0
            skipped = 0

            with open(catalog_path, encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                rows = list(reader)

            self.stdout.write(f"Processing {len(rows)} products...")

            for row in rows:
                catalog_id = int(row["product_id"])
                cat_key = row.get("category", "").strip()
                slug_key = CATEGORY_SLUG_MAP.get(cat_key)

                if slug_key not in categories:
                    self.stdout.write(
                        self.style.WARNING(f"  Skipping unknown category '{cat_key}' for id={catalog_id}")
                    )
                    skipped += 1
                    continue

                category = categories[slug_key]
                name = row["name"].strip()
                # Ensure slug fits in varchar(50): base max 44 chars + "-" + up to 5 digit id
                base_slug = slugify(name)[:44]
                slug = f"{base_slug}-{catalog_id}"

                try:
                    price = float(row.get("price", 0) or 0)
                    stock = int(row.get("stock", 0) or 0)
                    rating = float(row.get("rating", 4.0) or 4.0)
                    review_count = int(row.get("review_count", 0) or 0)
                except (ValueError, TypeError):
                    price, stock, rating, review_count = 0, 0, 4.0, 0

                image_url = row.get("image_url", "").strip() or f"https://picsum.photos/seed/{catalog_id}/400/400"
                description = row.get("description", f"{name} - sản phẩm chất lượng cao.").strip()

                # Try to get existing product with this catalog_id as PK
                try:
                    product = Product.objects.get(pk=catalog_id)
                    # Update existing
                    product.name = name
                    product.slug = slug
                    product.price = price
                    product.stock = stock
                    product.category = category
                    product.description = description
                    product.image_url = image_url
                    product.rating = rating
                    product.review_count = review_count
                    product.is_active = True
                    product.save()
                    updated += 1
                except Product.DoesNotExist:
                    # Create with explicit ID matching catalog_id
                    product = Product(
                        id=catalog_id,
                        name=name,
                        slug=slug,
                        price=price,
                        stock=stock,
                        category=category,
                        description=description,
                        image_url=image_url,
                        rating=rating,
                        review_count=review_count,
                        is_active=True,
                    )
                    product.save(force_insert=True)
                    created += 1

            # Reset the auto-increment sequence to max_id + 1 to avoid conflicts
            max_id = Product.objects.order_by("-id").values_list("id", flat=True).first() or 0
            with connection.cursor() as cursor:
                if connection.vendor == "postgresql":
                    cursor.execute(
                        f"SELECT setval(pg_get_serial_sequence('products_product', 'id'), %s)",
                        [max_id],
                    )

        self.stdout.write(
            self.style.SUCCESS(
                f"\nDone! Created: {created}, Updated: {updated}, Skipped: {skipped}"
            )
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"Products now have IDs matching the AI catalog (1–{max_id})."
            )
        )

    def _ensure_categories(self):
        categories = {}
        for slug, meta in CATEGORY_META.items():
            cat, _ = Category.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": meta["name"],
                    "description": meta["description"],
                    "icon_url": meta["icon_url"],
                },
            )
            categories[slug] = cat
        self.stdout.write(f"Ensured {len(categories)} categories.")
        return categories
