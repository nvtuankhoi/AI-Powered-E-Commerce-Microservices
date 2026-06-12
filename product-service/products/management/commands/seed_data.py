from django.core.management.base import BaseCommand
from django.db import transaction
from slugify import slugify

from products.models import (
    Automotive,
    Beauty,
    Book,
    Category,
    Electronics,
    Fashion,
    Food,
    HomeAppliance,
    Product,
    Review,
    Sports,
    Stationery,
    Toys,
)


CATEGORY_DEFINITIONS = [
    {
        'name': 'Books',
        'slug': 'books',
        'description': 'Kho sách giáo trình, tiểu thuyết và self-help chọn lọc dành cho học tập và phát triển bản thân.',
        'icon_url': 'https://img.icons8.com/color/96/book.png',
    },
    {
        'name': 'Electronics',
        'slug': 'electronics',
        'description': 'Thiết bị công nghệ chính hãng gồm laptop, điện thoại và tai nghe cho nhu cầu làm việc, giải trí.',
        'icon_url': 'https://img.icons8.com/color/96/laptop.png',
    },
    {
        'name': 'Fashion',
        'slug': 'fashion',
        'description': 'Thời trang nam nữ và unisex với thiết kế hiện đại, phù hợp phong cách sống đô thị.',
        'icon_url': 'https://img.icons8.com/color/96/t-shirt.png',
    },
    {
        'name': 'Food',
        'slug': 'food',
        'description': 'Đặc sản, thực phẩm thiết yếu và đồ uống chất lượng cao cho bữa ăn hằng ngày của gia đình Việt.',
        'icon_url': 'https://img.icons8.com/color/96/ingredients.png',
    },
    {
        'name': 'Sports',
        'slug': 'sports',
        'description': 'Dụng cụ tập luyện và phụ kiện thể thao hỗ trợ rèn luyện sức khỏe tại nhà và ngoài trời.',
        'icon_url': 'https://img.icons8.com/color/96/dumbbell.png',
    },
    {
        'name': 'Toys',
        'slug': 'toys',
        'description': 'Đồ chơi giáo dục và giải trí an toàn, kích thích sáng tạo cho trẻ em nhiều độ tuổi.',
        'icon_url': 'https://img.icons8.com/color/96/teddy-bear.png',
    },
    {
        'name': 'HomeAppliance',
        'slug': 'home-appliance',
        'description': 'Thiết bị gia dụng tiện ích giúp tối ưu sinh hoạt, nấu nướng và chăm sóc không gian sống.',
        'icon_url': 'https://img.icons8.com/color/96/washing-machine.png',
    },
    {
        'name': 'Beauty',
        'slug': 'beauty',
        'description': 'Mỹ phẩm chăm sóc da và trang điểm từ các thương hiệu được ưa chuộng tại Việt Nam.',
        'icon_url': 'https://img.icons8.com/color/96/lipstick.png',
    },
    {
        'name': 'Stationery',
        'slug': 'stationery',
        'description': 'Văn phòng phẩm và dụng cụ học tập bền đẹp, phù hợp cho học sinh, sinh viên và dân văn phòng.',
        'icon_url': 'https://img.icons8.com/color/96/pencil.png',
    },
    {
        'name': 'Automotive',
        'slug': 'automotive',
        'description': 'Phụ tùng và phụ kiện ô tô, xe máy phục vụ bảo dưỡng, nâng cấp và vận hành an toàn.',
        'icon_url': 'https://img.icons8.com/color/96/car-service.png',
    },
]


class Command(BaseCommand):
    help = 'Seed product categories, products and domain extensions for the product service.'

    def handle(self, *args, **options):
        with transaction.atomic():
            categories = self._seed_categories()
            created_products = 0
            updated_products = 0
            for category in categories.values():
                builder = getattr(self, f"_build_{category.slug.replace('-', '_')}_product")
                created, updated = self._seed_products_for_category(category, builder)
                created_products += created
                updated_products += updated

        self.stdout.write(
            self.style.SUCCESS(
                f'Seed completed successfully: {len(categories)} categories, '
                f'{created_products} products created, {updated_products} products updated.'
            )
        )

    def _seed_categories(self):
        categories = {}
        for definition in CATEGORY_DEFINITIONS:
            category, created = Category.objects.get_or_create(
                slug=definition['slug'],
                defaults={
                    'name': definition['name'],
                    'description': definition['description'],
                    'icon_url': definition['icon_url'],
                },
            )
            if not created:
                changed_fields = []
                for field in ('name', 'description', 'icon_url'):
                    value = definition[field]
                    if getattr(category, field) != value:
                        setattr(category, field, value)
                        changed_fields.append(field)
                if changed_fields:
                    category.save(update_fields=changed_fields)
            categories[definition['slug']] = category
        return categories

    def _seed_products_for_category(self, category, builder):
        created = 0
        updated = 0
        for index in range(50):
            product_data, extension_model, extension_data = builder(category, index)
            is_created = self._upsert_product(product_data, extension_model, extension_data)
            if is_created:
                created += 1
            else:
                updated += 1
        return created, updated

    def _value_in_range(self, minimum, maximum, index, multiplier=7919, offset=0):
        span = maximum - minimum + 1
        return minimum + ((index * multiplier + offset) % span)

    def _stock(self, index):
        return 8 + (index * 9) % 160

    def _rating(self, index):
        return round(3.8 + ((index * 3) % 12) * 0.1, 1)

    def _review_count(self, index):
        return 12 + index * 4

    def _original_price(self, price, index, bonus):
        if index % 4 == 0:
            return None
        return price + bonus

    def _variant_name(self, base_names, suffixes, index):
        base_index = index % len(base_names)
        suffix_index = index // len(base_names)
        return f"{base_names[base_index]} {suffixes[suffix_index]}".strip(), base_index, suffix_index

    def _product_payload(self, category, name, price, original_price, description, index):
        return {
            'name': name,
            'slug': slugify(name)[:50],
            'price': price,
            'original_price': original_price,
            'stock': self._stock(index),
            'category': category,
            'description': description,
            'image_url': '',
            'rating': self._rating(index),
            'review_count': self._review_count(index),
            'is_active': True,
        }

    def _upsert_product(self, product_data, extension_model, extension_data):
        slug = product_data['slug']
        product, created = Product.objects.get_or_create(slug=slug, defaults=product_data)
        if not created:
            changed_fields = []
            for field, value in product_data.items():
                if getattr(product, field) != value:
                    setattr(product, field, value)
                    changed_fields.append(field)
            if changed_fields:
                product.save(update_fields=changed_fields)

        image_url = f'https://picsum.photos/seed/{product.id}/400/400'
        if product.image_url != image_url:
            product.image_url = image_url
            product.save(update_fields=['image_url'])

        extension_instance, extension_created = extension_model.objects.get_or_create(
            product=product,
            defaults=extension_data,
        )
        if not extension_created:
            changed_fields = []
            for field, value in extension_data.items():
                if getattr(extension_instance, field) != value:
                    setattr(extension_instance, field, value)
                    changed_fields.append(field)
            if changed_fields:
                extension_instance.save(update_fields=changed_fields)
        
        self._seed_reviews_for_product(product)
        return created

    def _seed_reviews_for_product(self, product):
        # Only seed if no reviews exist for this product yet
        if product.reviews.exists():
            return

        import random
        N = product.review_count
        R = product.rating

        if N <= 0:
            return

        names = [
            'Nguyễn Văn An', 'Trần Thị Bình', 'Lê Hoàng Cường', 'Phạm Minh Đức', 
            'Đỗ Thanh Hải', 'Hoàng Ngọc Khánh', 'Vũ Anh Tuấn', 'Ngô Quốc Bảo',
            'Bùi Thị Mai', 'Phan Văn Nam', 'Dương Hồng Ngọc', 'Lý Gia Hưng',
            'Nguyễn Thị Kim Anh', 'Trần Bảo Long', 'Lê Khánh Chi', 'Phạm Tiến Dũng'
        ]
        comments = [
            'Sản phẩm dùng rất tốt, đóng gói cẩn thận và giao hàng nhanh.',
            'Chất lượng tuyệt vời, đúng như mô tả. Rất đáng tiền mua.',
            'Dùng thử thấy ổn áp phết, sẽ tiếp tục ủng hộ shop lâu dài.',
            'Giao hàng nhanh chóng, đóng gói kỹ càng, sản phẩm tốt.',
            'Thiết kế đẹp mắt, công năng sử dụng hoàn hảo.',
            'Hàng chính hãng dùng rất yên tâm, chất lượng cực tốt.',
            'Sản phẩm đẹp, đóng gói siêu cẩn thận luôn, 5 sao nhé.',
            'Giá cả hợp lý, giao hàng nhanh, nhân viên thân thiện.',
            'Sản phẩm dùng tốt, nhưng giao hàng hơi lâu một tí.',
            'Chất lượng tốt so với tầm giá, khuyên mọi người nên mua.'
        ]

        target_sum = int(round(R * N))
        ratings = [3] * N
        current_sum = 3 * N

        # Balancer loop to ensure the average matches target rating exactly
        max_attempts = 100000
        attempts = 0
        while current_sum != target_sum and attempts < max_attempts:
            attempts += 1
            idx = random.randint(0, N - 1)
            if current_sum < target_sum:
                if ratings[idx] < 5:
                    ratings[idx] += 1
                    current_sum += 1
            else:
                if ratings[idx] > 1:
                    ratings[idx] -= 1
                    current_sum -= 1

        review_objects = []
        for i in range(N):
            user_id = 1000 + i  # simulate unique user_ids
            name_base = names[i % len(names)]
            name = name_base if i < len(names) else f"{name_base} {i // len(names)}"
            comment = comments[random.randint(0, len(comments) - 1)]

            if ratings[i] <= 2:
                comment = "Chất lượng sản phẩm ở mức trung bình, hi vọng shop cải tiến thêm."

            review_objects.append(Review(
                product=product,
                user_id=user_id,
                user_name=name,
                rating=ratings[i],
                comment=comment
            ))

        Review.objects.bulk_create(review_objects)

    def _build_books_product(self, category, index):
        base_names = [
            'Giáo trình Lập trình Python Cơ bản',
            'Giáo trình Cấu trúc dữ liệu và Giải thuật',
            'Giáo trình Phân tích Thiết kế Hệ thống',
            'Giáo trình Marketing Số Thực Chiến',
            'Tiểu thuyết Mùa hè không tên',
            'Tiểu thuyết Thành phố dưới mưa',
            'Tiểu thuyết Hành trình phương Nam',
            'Sách self-help Tư duy kỷ luật',
            'Sách self-help Quản lý thời gian hiệu quả',
            'Sách self-help Nghệ thuật giao tiếp thông minh',
        ]
        suffixes = ['Tập 1', 'Tập 2', 'Ấn bản 2024', 'Bìa cứng', 'Bản đặc biệt']
        authors = [
            'Nguyễn Minh Trí',
            'Trần Hoài Nam',
            'Lê Thu Hà',
            'Phạm Gia Hưng',
            'Đỗ Nhật Quang',
            'Võ An Nhiên',
            'Ngô Khánh Linh',
            'Bùi Phương Thảo',
            'Trương Đức Tài',
            'Hoàng Anh Khoa',
        ]
        publishers = [
            'NXB Trẻ',
            'NXB Lao Động',
            'NXB Tổng Hợp TP.HCM',
            'NXB Đại Học Quốc Gia TP.HCM',
            'NXB Kim Đồng',
        ]
        genres = [
            'Giáo trình',
            'Giáo trình',
            'Giáo trình',
            'Giáo trình',
            'Tiểu thuyết',
            'Tiểu thuyết',
            'Tiểu thuyết',
            'Self-help',
            'Self-help',
            'Self-help',
        ]
        name, base_index, suffix_index = self._variant_name(base_names, suffixes, index)
        price = self._value_in_range(45000, 280000, index, multiplier=4517, offset=17000)
        description = f'{name} là đầu sách nổi bật trong danh mục Books, phù hợp cho độc giả Việt muốn học tập và phát triển bản thân.'
        product_data = self._product_payload(category, name, price, self._original_price(price, index, 25000), description, index)
        extension_data = {
            'author': authors[base_index],
            'publisher': publishers[(base_index + suffix_index) % len(publishers)],
            'isbn': f'9786041{index:06d}',
            'pages': 180 + base_index * 22 + suffix_index * 18,
            'language': 'Tiếng Việt',
            'genre': genres[base_index],
        }
        return product_data, Book, extension_data

    def _build_electronics_product(self, category, index):
        base_names = [
            'Laptop ASUS Vivobook 15 i5 16GB 512GB',
            'Laptop Dell Inspiron 14 i7 16GB 512GB',
            'Laptop HP Pavilion 15 Ryzen 5 16GB 512GB',
            'Laptop ASUS TUF Gaming F15 RTX 4050',
            'iPhone 13 128GB',
            'iPhone 15 128GB',
            'Samsung Galaxy A55 5G 256GB',
            'Samsung Galaxy S24 256GB',
            'Tai nghe Sony WH-CH720N',
            'Tai nghe Sony WF-C700N',
        ]
        suffixes = ['Màu Đen', 'Màu Bạc', 'Phiên bản 2024', 'Bản Quốc tế', 'Hàng Chính Hãng']
        laptop_specs = [
            {'cpu': 'Intel Core i5', 'ram': '16GB', 'storage': '512GB SSD'},
            {'cpu': 'Intel Core i7', 'ram': '16GB', 'storage': '512GB SSD'},
            {'cpu': 'AMD Ryzen 5', 'ram': '16GB', 'storage': '512GB SSD'},
            {'cpu': 'Intel Core i7', 'ram': '16GB', 'storage': '1TB SSD'},
        ]
        phone_specs = [
            {'screen': '6.1 inch', 'battery': '3349mAh', 'connectivity': '5G'},
            {'screen': '6.1 inch', 'battery': '3349mAh', 'connectivity': '5G'},
            {'screen': '6.6 inch', 'battery': '5000mAh', 'connectivity': '5G'},
            {'screen': '6.2 inch', 'battery': '4000mAh', 'connectivity': '5G'},
        ]
        audio_specs = [
            {'driver': '30mm', 'noise_cancelling': True, 'battery': '35 giờ'},
            {'driver': '5mm', 'noise_cancelling': True, 'battery': '15 giờ'},
        ]
        name, base_index, suffix_index = self._variant_name(base_names, suffixes, index)
        price = self._value_in_range(500000, 50000000, index, multiplier=935813, offset=700000)
        description = f'{name} là sản phẩm công nghệ chính hãng, đáp ứng tốt nhu cầu làm việc, học tập và giải trí.'
        product_data = self._product_payload(category, name, price, self._original_price(price, index, 1500000), description, index)

        if base_index < 4:
            brand = ['ASUS', 'Dell', 'HP', 'ASUS'][base_index]
            specs = {**laptop_specs[base_index], 'display': '15.6 inch', 'os': 'Windows 11'}
        elif base_index < 8:
            brand = 'Apple' if base_index in (4, 5) else 'Samsung'
            specs = phone_specs[(base_index - 4) % len(phone_specs)]
        else:
            brand = 'Sony'
            specs = audio_specs[base_index - 8]
        extension_data = {
            'brand': brand,
            'model_number': f'{brand[:3].upper()}-{base_index + 1:02d}-{suffix_index + 1:02d}',
            'warranty_months': 12 + suffix_index * 6,
            'specs': specs,
            'color_options': ['Đen', 'Bạc', 'Xanh navy'] if base_index < 8 else ['Đen', 'Trắng', 'Xanh pastel'],
        }
        return product_data, Electronics, extension_data

    def _build_fashion_product(self, category, index):
        base_names = [
            'Áo polo nam cotton basic',
            'Quần jean nam ống đứng',
            'Váy đầm nữ công sở dáng chữ A',
            'Giày sneaker unisex cổ thấp',
            'Áo sơ mi nữ tay dài',
            'Quần kaki nam slim fit',
            'Đầm maxi hoa nhí',
            'Giày sneaker chạy bộ nhẹ',
            'Áo khoác bomber unisex',
            'Chân váy xếp ly nữ',
        ]
        suffixes = ['Màu Đen', 'Màu Trắng', 'Màu Xanh Navy', 'Phiên bản Xuân Hè', 'Phiên bản Thu Đông']
        brands = ['Routine', 'Yody', 'Canifa', 'Coolmate', 'MLB', 'Owen', 'IVY moda', 'Biti\'s', 'Local Brand', 'Lining']
        materials = ['Cotton', 'Denim', 'Polyester', 'Da tổng hợp', 'Linen', 'Kaki', 'Voan', 'Mesh', 'Nỉ', 'Tuyết mưa']
        genders = ['male', 'male', 'female', 'unisex', 'female', 'male', 'female', 'unisex', 'unisex', 'female']
        seasons = ['Xuân', 'Hè', 'Thu', 'Đông', 'Quanh năm']
        name, base_index, suffix_index = self._variant_name(base_names, suffixes, index)
        price = self._value_in_range(150000, 2000000, index, multiplier=55321, offset=130000)
        description = f'{name} có thiết kế hợp xu hướng, chất liệu dễ mặc và phù hợp cho nhu cầu sử dụng hằng ngày.'
        product_data = self._product_payload(category, name, price, self._original_price(price, index, 180000), description, index)
        extension_data = {
            'brand': brands[base_index],
            'sizes': ['S', 'M', 'L', 'XL'] if genders[base_index] != 'female' else ['M', 'L', 'XL'],
            'colors': ['Đen', 'Trắng', 'Xanh navy', 'Be'],
            'material': materials[base_index],
            'gender': genders[base_index],
            'season': seasons[suffix_index],
        }
        return product_data, Fashion, extension_data

    def _build_food_product(self, category, index):
        base_names = [
            'Hạt điều rang muối Bình Phước',
            'Trà xanh Thái Nguyên thượng hạng',
            'Mì Hảo Hảo tôm chua cay',
            'Nước mắm Phú Quốc 40 độ đạm',
            'Cà phê rang xay Đắk Lắk',
            'Mật ong hoa nhãn Hưng Yên',
            'Yến mạch nguyên cám nhập khẩu',
            'Bánh gạo lứt vị rong biển',
            'Nước ép trái cây mix nhiệt đới',
            'Hạt óc chó nhập khẩu Mỹ',
        ]
        suffixes = ['Gói 250g', 'Gói 500g', 'Hộp 750g', 'Combo gia đình', 'Phiên bản hữu cơ']
        origins = ['Bình Phước', 'Thái Nguyên', 'TP.HCM', 'Phú Quốc', 'Đắk Lắk', 'Hưng Yên', 'Úc', 'Đồng Nai', 'Lâm Đồng', 'Mỹ']
        ingredients = [
            'Hạt điều, muối biển',
            '100% búp trà xanh',
            'Bột mì, dầu cọ, gia vị tôm chua cay',
            'Cá cơm, muối biển',
            '100% hạt cà phê Arabica và Robusta',
            'Mật ong nguyên chất',
            'Yến mạch cán dẹt',
            'Gạo lứt, rong biển, mè',
            'Nước ép xoài, dứa, cam',
            'Hạt óc chó tách vỏ',
        ]
        weights = [250, 500, 750, 1000, 1200]
        name, base_index, suffix_index = self._variant_name(base_names, suffixes, index)
        price = self._value_in_range(20000, 500000, index, multiplier=9713, offset=9000)
        description = f'{name} là thực phẩm được tuyển chọn kỹ, phù hợp cho khẩu vị và nhu cầu dự trữ của gia đình Việt.'
        product_data = self._product_payload(category, name, price, self._original_price(price, index, 35000), description, index)
        extension_data = {
            'weight_g': weights[suffix_index],
            'expiry_days': 90 + base_index * 12,
            'ingredients': ingredients[base_index],
            'is_organic': suffix_index == 4,
            'origin': origins[base_index],
            'nutrition': {
                'energy_kcal': 80 + base_index * 18,
                'protein_g': round(2.5 + base_index * 0.8, 1),
                'fat_g': round(1.0 + suffix_index * 0.7, 1),
            },
        }
        return product_data, Food, extension_data

    def _build_sports_product(self, category, index):
        base_names = [
            'Dây nhảy thể dục có đếm số',
            'Tạ tay bọc cao su 5kg',
            'Giày chạy bộ nam đệm êm',
            'Thảm yoga chống trượt 6mm',
            'Băng bảo vệ đầu gối thể thao',
            'Xe đạp tập tại nhà mini',
            'Bộ dây kháng lực 5 mức',
            'Vợt cầu lông carbon nhẹ',
            'Bóng đá da PU tiêu chuẩn',
            'Bình nước thể thao 1 lít',
        ]
        suffixes = ['Cơ bản', 'Nâng cao', 'Chuyên nghiệp', 'Phiên bản tập gym', 'Phiên bản ngoài trời']
        brands = ['Xiaomi', 'MDBuddy', 'Nike', 'Adidas', 'Aolikes', 'Kingsport', 'LiveUp', 'Yonex', 'Molten', 'LocknLock']
        materials = ['PVC', 'Cao su', 'Mesh', 'TPE', 'Neoprene', 'Thép', 'Latex', 'Carbon', 'PU', 'Tritan']
        sport_types = ['Cardio', 'Gym', 'Running', 'Yoga', 'Fitness', 'Cardio', 'Fitness', 'Badminton', 'Football', 'Outdoor']
        dimensions = ['2.8m', '20x10cm', 'Size 42', '183x61cm', 'M-L', '90x45cm', '120cm', '675mm', 'Size 5', '1L']
        name, base_index, suffix_index = self._variant_name(base_names, suffixes, index)
        price = self._value_in_range(100000, 5000000, index, multiplier=120913, offset=45000)
        description = f'{name} hỗ trợ tập luyện hiệu quả, phù hợp cho người mới bắt đầu đến người chơi chuyên nghiệp.'
        product_data = self._product_payload(category, name, price, self._original_price(price, index, 250000), description, index)
        extension_data = {
            'brand': brands[base_index],
            'sport_type': sport_types[base_index],
            'material': materials[base_index],
            'suitable_age': 'Từ 12 tuổi trở lên',
            'dimensions': dimensions[base_index],
        }
        return product_data, Sports, extension_data

    def _build_toys_product(self, category, index):
        base_names = [
            'Bộ xếp hình LEGO City cứu hỏa',
            'Búp bê Barbie thời trang dạ hội',
            'Xe điều khiển địa hình 4 bánh',
            'Bộ đồ chơi nấu ăn mini',
            'Robot biến hình siêu anh hùng',
            'Bộ lắp ráp khủng long thông minh',
            'Nhà búp bê gỗ 3 tầng',
            'Bộ đất nặn sáng tạo nhiều màu',
            'Xe lửa đồ chơi chạy pin',
            'Bộ cờ cá ngựa gia đình',
        ]
        suffixes = ['Chủ đề thành phố', 'Chủ đề không gian', 'Bản có đèn', 'Bản cao cấp', 'Phiên bản giới hạn']
        brands = ['LEGO', 'Barbie', 'Rastar', 'Play-Doh', 'Hasbro', 'LEGO', 'Hape', 'Play-Doh', 'Tomy', 'OEM']
        materials = ['Nhựa ABS', 'Nhựa cao cấp', 'Kim loại và nhựa', 'Nhựa PP', 'Nhựa ABS', 'Nhựa ABS', 'Gỗ tự nhiên', 'Bột mì an toàn', 'Nhựa ABS', 'Giấy cứng']
        age_ranges = [(6, 12), (3, 10), (8, 14), (3, 8), (5, 12), (6, 12), (4, 10), (3, 8), (4, 10), (5, 99)]
        piece_counts = [320, 1, 1, 18, 1, 240, 1, 12, 1, 1]
        name, base_index, suffix_index = self._variant_name(base_names, suffixes, index)
        price = self._value_in_range(200000, 3000000, index, multiplier=73111, offset=120000)
        description = f'{name} giúp trẻ phát triển khả năng sáng tạo, phối hợp tay mắt và kỹ năng tương tác.'
        product_data = self._product_payload(category, name, price, self._original_price(price, index, 120000), description, index)
        age_min, age_max = age_ranges[base_index]
        extension_data = {
            'brand': brands[base_index],
            'age_min': age_min,
            'age_max': age_max,
            'safety_cert': 'QCVN 3:2019/BKHCN',
            'material': materials[base_index],
            'num_pieces': piece_counts[base_index] + suffix_index * 5,
        }
        return product_data, Toys, extension_data

    def _build_home_appliance_product(self, category, index):
        base_names = [
            'Nồi cơm điện tử Sharp 1.8L',
            'Máy giặt cửa trước LG 9kg',
            'Điều hòa inverter Daikin 1HP',
            'Máy lọc không khí Xiaomi Smart Air',
            'Lò vi sóng Panasonic 25L',
            'Máy hút bụi cầm tay Philips',
            'Quạt điều hòa Kangaroo 60W',
            'Bếp từ đôi Sunhouse',
            'Máy xay sinh tố Toshiba 700W',
            'Bình nước nóng Ariston 30L',
        ]
        suffixes = ['Bản tiêu chuẩn', 'Bản tiết kiệm điện', 'Bản cao cấp', 'Phiên bản 2024', 'Bản gia đình']
        brands = ['Sharp', 'LG', 'Daikin', 'Xiaomi', 'Panasonic', 'Philips', 'Kangaroo', 'Sunhouse', 'Toshiba', 'Ariston']
        power = [860, 2000, 920, 38, 800, 450, 60, 2200, 700, 2500]
        dimensions = ['40x30x25cm', '60x56x85cm', '80x25x29cm', '24x24x52cm', '48x38x28cm', '120x24x22cm', '35x35x78cm', '73x43cm', '18x20x38cm', '70x35x35cm']
        energy = ['A', 'A++', '5 sao', 'A+', 'A', 'A', 'A', 'A+', 'A', 'A+']
        name, base_index, suffix_index = self._variant_name(base_names, suffixes, index)
        price = self._value_in_range(500000, 20000000, index, multiplier=427117, offset=210000)
        description = f'{name} là thiết bị gia dụng bền bỉ, hỗ trợ tối ưu công việc nội trợ và chăm sóc gia đình.'
        product_data = self._product_payload(category, name, price, self._original_price(price, index, 650000), description, index)
        extension_data = {
            'brand': brands[base_index],
            'power_watt': power[base_index],
            'warranty_months': 12 + suffix_index * 6,
            'dimensions': dimensions[base_index],
            'energy_rating': energy[base_index],
        }
        return product_data, HomeAppliance, extension_data

    def _build_beauty_product(self, category, index):
        base_names = [
            'Son MAC Ruby Woo',
            'Kem chống nắng Anessa Perfect UV SPF50+',
            'Serum vitamin C 15%',
            'Sữa rửa mặt dịu nhẹ cho da dầu',
            'Nước tẩy trang micellar sạch sâu',
            'Kem dưỡng ẩm phục hồi ban đêm',
            'Mặt nạ đất sét thải độc',
            'Phấn nước cushion che phủ tự nhiên',
            'Toner cấp ẩm HA',
            'Serum niacinamide 10%',
        ]
        suffixes = ['Phiên bản chuẩn', 'Cho da nhạy cảm', 'Bản dưỡng ẩm', 'Phiên bản nâng cấp', 'Dung tích lớn']
        brands = ['MAC', 'Anessa', 'The Ordinary', 'Cetaphil', 'Bioderma', 'CeraVe', 'Innisfree', 'Laneige', 'Hada Labo', 'The Ordinary']
        skin_types = ['Mọi loại da', 'Da hỗn hợp', 'Da xỉn màu', 'Da dầu', 'Da nhạy cảm', 'Da khô', 'Da dầu', 'Da thường', 'Da thiếu ẩm', 'Da dầu mụn']
        volumes = [3, 60, 30, 125, 500, 50, 100, 15, 170, 30]
        ingredients = [
            'Sáp ong, bột màu khoáng',
            'Aqua Booster EX, Zinc Oxide',
            'Vitamin C, Ferulic Acid',
            'Niacinamide, Ceramide',
            'Micellar Water, Glycerin',
            'Ceramide, Hyaluronic Acid',
            'Đất sét kaolin, trà xanh',
            'Pigment khoáng, glycerin',
            'Hyaluronic Acid, Panthenol',
            'Niacinamide, Zinc PCA',
        ]
        origins = ['Mỹ', 'Nhật Bản', 'Canada', 'Pháp', 'Pháp', 'Mỹ', 'Hàn Quốc', 'Hàn Quốc', 'Nhật Bản', 'Canada']
        name, base_index, suffix_index = self._variant_name(base_names, suffixes, index)
        price = self._value_in_range(200000, 2000000, index, multiplier=45491, offset=85000)
        description = f'{name} là sản phẩm làm đẹp được ưa chuộng, hỗ trợ chăm sóc da và trang điểm hằng ngày.'
        product_data = self._product_payload(category, name, price, self._original_price(price, index, 160000), description, index)
        extension_data = {
            'brand': brands[base_index],
            'skin_type': skin_types[base_index],
            'volume_ml': volumes[base_index] + suffix_index * (0 if base_index == 0 else 5),
            'ingredients': ingredients[base_index],
            'expiry_months': 24 + suffix_index * 6,
            'origin': origins[base_index],
        }
        return product_data, Beauty, extension_data

    def _build_stationery_product(self, category, index):
        base_names = [
            'Bút Pilot G2 nét 0.5mm',
            'Vở Campus 200 trang',
            'Bút chì 2B Staedtler',
            'Hồ khô văn phòng không độc hại',
            'Giấy note màu pastel',
            'Kéo học sinh lưỡi bo tròn',
            'Compa kim loại chính xác',
            'Thước kẻ nhựa dẻo 30cm',
            'Bìa hồ sơ nút bấm A4',
            'Màu sáp 24 màu cho bé',
        ]
        suffixes = ['Gói 1', 'Gói 3', 'Gói 5', 'Bản văn phòng', 'Bản học sinh']
        brands = ['Pilot', 'Campus', 'Staedtler', 'Thiên Long', 'Deli', 'Maped', 'Compass', 'Deli', 'Plus', 'Crayola']
        materials = ['Nhựa và kim loại', 'Giấy', 'Gỗ', 'Keo PVA', 'Giấy', 'Thép không gỉ', 'Kim loại', 'Nhựa dẻo', 'Nhựa PP', 'Sáp màu']
        colors = ['Xanh dương', 'Trắng', 'Đen', 'Trắng', 'Hồng pastel', 'Xanh mint', 'Xám', 'Cam', 'Trong suốt', 'Nhiều màu']
        dimensions = ['14cm', '17x24cm', '17.5cm', '21g', '7.5x7.5cm', '13cm', '18cm', '30cm', 'A4', '9x9cm']
        name, base_index, suffix_index = self._variant_name(base_names, suffixes, index)
        price = self._value_in_range(5000, 200000, index, multiplier=3911, offset=2500)
        description = f'{name} là văn phòng phẩm tiện dụng, phục vụ tốt cho học tập, ghi chép và công việc hằng ngày.'
        product_data = self._product_payload(category, name, price, self._original_price(price, index, 12000), description, index)
        extension_data = {
            'brand': brands[base_index],
            'pack_quantity': [1, 3, 5, 10, 12][suffix_index],
            'material': materials[base_index],
            'color': colors[base_index],
            'dimensions': dimensions[base_index],
        }
        return product_data, Stationery, extension_data

    def _build_automotive_product(self, category, index):
        base_names = [
            'Lọc dầu Toyota Vios chính hãng',
            'Gương chiếu hậu Honda Vision',
            'Bugi NGK cho xe máy phổ thông',
            'Camera hành trình 70mai Full HD',
            'Nước làm mát động cơ cao cấp',
            'Má phanh trước Yamaha Exciter',
            'Thảm lót sàn ô tô 5 chỗ',
            'Ắc quy GS 12V 45Ah',
            'Đèn LED pha xe máy siêu sáng',
            'Máy bơm lốp mini ô tô',
        ]
        suffixes = ['Phiên bản tiêu chuẩn', 'Phiên bản nâng cấp', 'Bản chống nước', 'Bản cao cấp', 'Bản tiết kiệm']
        brands = ['Toyota', 'Honda', 'NGK', '70mai', 'Castrol', 'Yamaha', '3M', 'GS', 'Osram', 'Michelin']
        materials = ['Thép', 'Nhựa ABS', 'Hợp kim', 'Nhựa ABS', 'Dung dịch chuyên dụng', 'Hợp kim và gốm', 'Da PU', 'Chì kín khí', 'Hợp kim nhôm', 'Nhựa ABS']
        compatibility = [
            'Phù hợp Toyota Vios 2018-2024',
            'Phù hợp Honda Vision 2020-2024',
            'Phù hợp nhiều dòng xe số và tay ga 110cc-150cc',
            'Phù hợp ô tô 4 chỗ và 7 chỗ',
            'Phù hợp mọi loại ô tô sử dụng nước làm mát xanh',
            'Phù hợp Yamaha Exciter 150 và 155',
            'Phù hợp sedan 5 chỗ phổ biến',
            'Phù hợp ô tô động cơ xăng 12V',
            'Phù hợp xe máy dùng chân H4',
            'Phù hợp lốp ô tô gia đình và SUV cỡ nhỏ',
        ]
        name, base_index, suffix_index = self._variant_name(base_names, suffixes, index)
        price = self._value_in_range(200000, 5000000, index, multiplier=98113, offset=90000)
        description = f'{name} giúp phương tiện vận hành ổn định hơn, phù hợp cho nhu cầu bảo dưỡng và nâng cấp định kỳ.'
        product_data = self._product_payload(category, name, price, self._original_price(price, index, 220000), description, index)
        extension_data = {
            'brand': brands[base_index],
            'compatibility': compatibility[base_index],
            'material': materials[base_index],
            'part_number': f'{brands[base_index][:3].upper()}-{base_index + 1:02d}{suffix_index + 1:02d}',
            'warranty_months': 6 + suffix_index * 3,
        }
        return product_data, Automotive, extension_data
