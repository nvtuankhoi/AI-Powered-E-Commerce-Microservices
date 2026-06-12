import os
import random
import json
import uuid
from itertools import combinations
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
from faker import Faker


RANDOM_SEED = 42
TARGET_USER_BEHAVIOR_ROWS = 10_000
TOTAL_USERS = 200
TOTAL_PRODUCTS = 500

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)
Faker.seed(RANDOM_SEED)
fake = Faker("vi_VN")

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
NOW = datetime.now()
START_DATE = NOW - timedelta(days=180)

CATEGORIES = [
    "Book",
    "Electronics",
    "Fashion",
    "Food",
    "Sports",
    "Toys",
    "HomeAppliance",
    "Beauty",
    "Stationery",
    "Automotive",
]

PRICE_RANGES = {
    "Book": (45_000, 280_000),
    "Electronics": (500_000, 50_000_000),
    "Fashion": (150_000, 2_000_000),
    "Food": (20_000, 500_000),
    "Sports": (100_000, 5_000_000),
    "Toys": (200_000, 3_000_000),
    "HomeAppliance": (500_000, 20_000_000),
    "Beauty": (200_000, 2_000_000),
    "Stationery": (5_000, 200_000),
    "Automotive": (200_000, 5_000_000),
}

STOCK_RANGES = {
    "Book": (30, 240),
    "Electronics": (5, 60),
    "Fashion": (12, 120),
    "Food": (25, 260),
    "Sports": (8, 90),
    "Toys": (10, 110),
    "HomeAppliance": (4, 55),
    "Beauty": (15, 160),
    "Stationery": (40, 300),
    "Automotive": (6, 85),
}

CATEGORY_DESCRIPTIONS = {
    "Book": "{name} có nội dung mạch lạc, bám sát nhu cầu học tập và đọc hiểu của người Việt. Sách được in rõ nét, giấy tốt và phù hợp để tự học, nghiên cứu hoặc làm quà tặng.",
    "Electronics": "{name} mang lại hiệu năng ổn định cho nhu cầu học tập, làm việc và giải trí hằng ngày. Sản phẩm có thiết kế hiện đại, bảo hành chính hãng và dễ sử dụng trong nhiều tình huống thực tế.",
    "Fashion": "{name} được may với chất liệu dễ chịu, form dáng tôn người và hợp xu hướng hiện nay. Mẫu thiết kế phù hợp để đi học, đi làm hoặc phối đồ hằng ngày một cách linh hoạt.",
    "Food": "{name} được tuyển chọn kỹ, hương vị quen thuộc và phù hợp khẩu vị của nhiều gia đình Việt. Sản phẩm đóng gói sạch sẽ, tiện bảo quản và thích hợp dùng hằng ngày hoặc làm quà biếu.",
    "Sports": "{name} hỗ trợ luyện tập hiệu quả với độ bền tốt và cảm giác sử dụng chắc chắn. Thiết kế phù hợp cho người mới bắt đầu lẫn người tập luyện thường xuyên tại nhà hoặc phòng gym.",
    "Toys": "{name} có màu sắc bắt mắt, chi tiết an toàn và giúp trẻ phát triển khả năng sáng tạo. Sản phẩm phù hợp để vui chơi tại nhà, làm quà sinh nhật hoặc đồng hành trong các hoạt động cuối tuần.",
    "HomeAppliance": "{name} giúp tối ưu công việc gia đình với thao tác sử dụng đơn giản và hiệu quả ổn định. Thiết bị có kiểu dáng gọn gàng, tiết kiệm điện và phù hợp với nhiều không gian sống hiện đại.",
    "Beauty": "{name} có kết cấu dễ dùng, cảm giác dễ chịu trên da và phù hợp với nhu cầu chăm sóc cá nhân hằng ngày. Sản phẩm được nhiều người yêu thích nhờ hiệu quả ổn định và thiết kế tiện mang theo.",
    "Stationery": "{name} có hoàn thiện chắc chắn, thao tác mượt và đáp ứng tốt nhu cầu học tập, làm việc văn phòng. Sản phẩm gọn gàng, dễ bảo quản và tiện dùng trong nhiều tình huống hằng ngày.",
    "Automotive": "{name} được thiết kế phù hợp cho nhu cầu bảo dưỡng và nâng cấp xe một cách an toàn. Sản phẩm có độ hoàn thiện tốt, dễ lắp đặt và giúp người dùng yên tâm hơn khi vận hành xe.",
}

QUERY_SUFFIXES = {
    "Book": ["bản mới", "dễ hiểu", "cho sinh viên", "tái bản đẹp"],
    "Electronics": ["chính hãng", "giá tốt", "bảo hành dài", "pin bền"],
    "Fashion": ["mặc đẹp", "form chuẩn", "giá mềm", "hot trend"],
    "Food": ["đặc sản", "mua online", "giá tốt", "loại ngon"],
    "Sports": ["tập tại nhà", "độ bền cao", "giá tốt", "cho người mới"],
    "Toys": ["cho bé", "quà sinh nhật", "chính hãng", "giá tốt"],
    "HomeAppliance": ["tiết kiệm điện", "giá tốt", "bảo hành hãng", "dễ dùng"],
    "Beauty": ["da nhạy cảm", "chính hãng", "review tốt", "bán chạy"],
    "Stationery": ["học sinh", "văn phòng", "giá tốt", "dùng mượt"],
    "Automotive": ["cho xe gia đình", "bền", "giá tốt", "chính hãng"],
}


def build_book_items():
    textbook_subjects = [
        "Kinh Tế Vi Mô",
        "Kinh Tế Vĩ Mô",
        "Toán Cao Cấp",
        "Xác Suất Thống Kê",
        "Lập Trình Python",
        "Cấu Trúc Dữ Liệu",
        "Marketing Căn Bản",
        "Nguyên Lý Kế Toán",
        "Tài Chính Doanh Nghiệp",
        "Quản Trị Nhân Sự",
        "Tiếng Anh Thương Mại",
        "Pháp Luật Đại Cương",
        "Hóa Hữu Cơ",
        "Vật Lý Đại Cương",
        "Sinh Học Phân Tử",
        "Logistics Và Chuỗi Cung Ứng",
        "Thiết Kế Đồ Họa",
        "Phân Tích Dữ Liệu Với Excel",
        "Khởi Nghiệp Tinh Gọn",
        "Kỹ Thuật Điện Cơ Bản",
    ]
    novels = [
        "Mùa Hè Trên Phố Cũ",
        "Thành Phố Sau Cơn Mưa",
        "Gió Qua Hiên Nhà",
        "Lời Hẹn Bên Bờ Sông",
        "Người Giữ Đèn Hải Đăng",
        "Dấu Chân Trên Cát Mịn",
        "Ngày Mai Có Nắng",
        "Con Đường Hoa Giấy",
        "Bản Tình Ca Của Biển",
        "Khói Bếp Mùa Đông",
        "Khi Lá Bàng Thay Màu",
        "Những Ô Cửa Mở Ra",
        "Chuyến Tàu Cuối Chiều",
        "Bên Kia Mùa Gió",
        "Giấc Mơ Trong Hẻm Nhỏ",
    ]
    self_help_topics = [
        "Quản Lý Thời Gian",
        "Giao Tiếp Tự Tin",
        "Làm Việc Sâu",
        "Tư Duy Phản Biện",
        "Kỷ Luật Cá Nhân",
        "Lãnh Đạo Nhóm",
        "Thuyết Trình Cuốn Hút",
        "Quản Lý Tài Chính Cá Nhân",
        "Lập Kế Hoạch Sự Nghiệp",
        "Tăng Hiệu Suất Học Tập",
        "Xây Dựng Thói Quen Tốt",
        "Đàm Phán Hiệu Quả",
        "Sống Tối Giản",
        "Cân Bằng Công Việc Cuộc Sống",
        "Giữ Vững Động Lực",
    ]

    items = []
    for subject in textbook_subjects:
        items.append(
            {
                "name": f"Giáo Trình {subject} Dành Cho Sinh Viên",
                "subcategory": "textbook",
                "query_seed": subject.lower(),
            }
        )
    for title in novels:
        items.append(
            {
                "name": f"Tiểu Thuyết {title}",
                "subcategory": "novel",
                "query_seed": title.lower(),
            }
        )
    for topic in self_help_topics:
        items.append(
            {
                "name": f"Sách Kỹ Năng {topic} Thực Chiến",
                "subcategory": "self_help",
                "query_seed": topic.lower(),
            }
        )
    assert len(items) == 50
    return items


def build_electronics_items():
    laptops = [
        "Laptop ASUS VivoBook 15 OLED A1505ZA i5 16GB 512GB",
        "Laptop ASUS TUF Gaming F15 FX507ZC4 i7 16GB 512GB",
        "Laptop ASUS Zenbook 14 OLED UX3405MA Ultra 5 16GB 1TB",
        "Laptop Dell Inspiron 15 3520 i5 8GB 512GB",
        "Laptop Dell Vostro 14 3430 i5 16GB 512GB",
        "Laptop Dell Latitude 5440 i7 16GB 512GB",
        "Laptop HP 15s fq5229TU i5 8GB 512GB",
        "Laptop HP Pavilion 14 dv2074TU i7 16GB 512GB",
        "Laptop HP Victus 15 fa1089TX i5 RTX3050 16GB 512GB",
        "Laptop Lenovo IdeaPad Slim 3 15IRH8 i5 16GB 512GB",
        "Laptop Lenovo Yoga Slim 6 14IRH8 i7 16GB 1TB",
        "Laptop Lenovo Legion 5 15ARP8 Ryzen 7 16GB 512GB",
        "Laptop Acer Aspire 7 A715 76G i5 RTX3050 16GB 512GB",
        "Laptop Acer Swift Go 14 OLED SFG14 Ultra 7 16GB 1TB",
        "Laptop MSI Modern 14 C13M i5 16GB 512GB",
        "Laptop MSI GF63 Thin 12UC i7 RTX3050 16GB 512GB",
        "Laptop Gigabyte G5 KF5 i5 RTX4060 16GB 512GB",
        "Laptop LG gram 16 2024 Ultra 7 16GB 1TB",
        "Laptop MacBook Air 13 M2 8GB 256GB",
        "Laptop MacBook Pro 14 M3 18GB 512GB",
    ]
    phones = [
        "Điện thoại iPhone 15 128GB",
        "Điện thoại iPhone 15 Pro 256GB",
        "Điện thoại iPhone 14 128GB",
        "Điện thoại Samsung Galaxy S24 256GB",
        "Điện thoại Samsung Galaxy A55 5G 128GB",
        "Điện thoại Samsung Galaxy Z Flip5 256GB",
        "Điện thoại Xiaomi Redmi Note 13 Pro 8GB 256GB",
        "Điện thoại Xiaomi 13T 12GB 256GB",
        "Điện thoại OPPO Reno11 F 5G 256GB",
        "Điện thoại OPPO A79 5G 256GB",
        "Điện thoại vivo V30 5G 256GB",
        "Điện thoại realme 12 Pro Plus 256GB",
        "Điện thoại Google Pixel 8 128GB",
        "Điện thoại Honor 90 256GB",
        "Điện thoại Nokia G42 5G 128GB",
    ]
    accessories = [
        "Tai nghe Sony WH-CH720N chống ồn",
        "Tai nghe Sony WF-C700N true wireless",
        "Tai nghe JBL Tune 770NC",
        "Loa Bluetooth JBL Flip 6",
        "Tai nghe Apple AirPods 3",
        "Tai nghe Apple AirPods Pro 2 USB-C",
        "Tai nghe Samsung Galaxy Buds FE",
        "Loa Sony SRS-XB100",
        "Máy tính bảng iPad Gen 10 WiFi 64GB",
        "Máy tính bảng Samsung Galaxy Tab S9 FE 128GB",
        "Đồng hồ Samsung Galaxy Watch6 40mm",
        "Đồng hồ Apple Watch SE 2023 GPS 40mm",
        "Chuột không dây Logitech Pebble 2 M350s",
        "Bàn phím cơ Logitech K835 TKL",
        "Sạc dự phòng Anker 737 24000mAh",
    ]

    items = []
    for name in laptops:
        items.append({"name": name, "subcategory": "laptop", "query_seed": "laptop"})
    for name in phones:
        items.append({"name": name, "subcategory": "phone", "query_seed": "điện thoại"})
    subcats = [
        "headphone",
        "headphone",
        "headphone",
        "speaker",
        "earbuds",
        "earbuds",
        "earbuds",
        "speaker",
        "tablet",
        "tablet",
        "smartwatch",
        "smartwatch",
        "mouse",
        "keyboard",
        "power_bank",
    ]
    seeds = [
        "tai nghe sony",
        "tai nghe sony",
        "tai nghe jbl",
        "loa bluetooth jbl",
        "airpods",
        "airpods pro",
        "galaxy buds",
        "loa sony",
        "ipad",
        "tablet samsung",
        "galaxy watch",
        "apple watch",
        "chuột logitech",
        "bàn phím cơ logitech",
        "sạc dự phòng anker",
    ]
    for name, subcategory, query_seed in zip(accessories, subcats, seeds):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    assert len(items) == 50
    return items


def build_fashion_items():
    polos = [
        "Áo polo nam cotton Pique màu trắng form regular",
        "Áo polo nam cá sấu 4 chiều màu đen phối viền cổ",
        "Áo polo nam coolmax màu xanh navy thêu logo nhỏ",
        "Áo polo nam cotton compact màu xám ghi cổ bo mềm",
        "Áo polo nam thể thao Dry-Fit màu xanh rêu thấm hút tốt",
        "Áo polo nữ cotton Pique màu kem form ôm nhẹ",
        "Áo polo nữ thun lạnh màu hồng pastel tay bo gọn",
        "Áo polo nữ cotton phối cổ màu đen nẹp 3 nút",
        "Áo polo nữ len mỏng màu be dáng croptop",
        "Áo polo unisex cotton basic màu xanh dương nhạt form rộng",
        "Áo polo nam vải dệt kim màu đỏ đô cổ zip",
        "Áo polo nữ thun co giãn màu nâu mocha phối sọc",
    ]
    jeans = [
        "Quần jean nam slim fit wash xanh đậm",
        "Quần jean nam straight fit màu xanh nhạt",
        "Quần jean nam ống đứng màu đen basic",
        "Quần jean nam rách gối nhẹ wash xám",
        "Quần jean nam ống suông màu xanh vintage",
        "Quần jean nữ ống suông wash xanh sáng",
        "Quần jean nữ ống rộng lưng cao màu xanh bạc",
        "Quần jean nữ skinny co giãn màu đen",
        "Quần jean nữ baggy wash xám khói",
        "Quần jean nữ flare lưng cao màu xanh trung tính",
        "Quần jean nữ mom fit xanh đậm đường may nổi",
        "Quần jean unisex carpenter màu xanh rêu nhạt",
        "Quần jean nam ống côn màu xanh stone wash",
    ]
    dresses = [
        "Đầm hoa nhí cổ vuông dáng midi màu kem",
        "Đầm lụa hai dây dáng suông màu champagne",
        "Đầm sơ mi nữ tay ngắn màu xanh pastel",
        "Đầm công sở cổ tròn dáng chữ A màu đen",
        "Đầm maxi voan bèo tầng họa tiết lá xanh",
        "Đầm ôm body tay dài màu nâu đất",
        "Đầm xòe cổ V chấm bi màu đỏ rượu",
        "Đầm linen dáng midi màu be nhạt",
        "Đầm dạ tweed cộc tay màu hồng phấn",
        "Đầm ren dự tiệc màu navy sang trọng",
        "Đầm wrap dress họa tiết hoa bản nhỏ",
        "Đầm babydoll cotton màu trắng ngà",
        "Đầm cổ yếm xếp ly màu xanh ngọc",
    ]
    sneakers = [
        "Giày sneaker unisex đế êm màu trắng kem",
        "Giày sneaker nam da tổng hợp màu đen trắng",
        "Giày sneaker nữ đế cao màu hồng be",
        "Giày sneaker chạy bộ nhẹ màu xám bạc",
        "Giày sneaker cổ thấp canvas màu xanh navy",
        "Giày sneaker chunky phối màu trắng xanh",
        "Giày sneaker nữ casual màu kem nâu",
        "Giày sneaker nam basic đế cao su màu trắng",
        "Giày sneaker thể thao unisex màu đen xám",
        "Giày sneaker thời trang nữ phối pastel",
        "Giày sneaker vải lưới thoáng khí màu xanh mint",
        "Giày sneaker da mềm màu trắng sữa",
    ]

    items = []
    for name in polos:
        items.append({"name": name, "subcategory": "polo", "query_seed": "áo polo"})
    for name in jeans:
        items.append({"name": name, "subcategory": "jeans", "query_seed": "quần jean"})
    for name in dresses:
        items.append({"name": name, "subcategory": "dress", "query_seed": "đầm nữ"})
    for name in sneakers:
        items.append({"name": name, "subcategory": "sneaker", "query_seed": "giày sneaker"})
    assert len(items) == 50
    return items


def build_food_items():
    cashews = [
        "Hạt điều rang muối Bình Phước hộp 250g",
        "Hạt điều tách vỏ lụa Bình Phước gói 500g",
        "Hạt điều rang bơ mật ong hộp 300g",
        "Hạt điều wasabi lon 220g",
        "Hạt điều rang củi loại đặc biệt 1kg",
        "Hạt điều vị phô mai gói 250g",
        "Hạt điều organic nguyên hạt 400g",
        "Hạt điều rang muối ít mặn hộp thiếc 350g",
        "Hạt điều vỡ đôi làm bánh 500g",
        "Hạt điều quà biếu túi zip 750g",
    ]
    teas = [
        "Trà xanh Thái Nguyên Tân Cương đặc sản 100g",
        "Trà xanh Thái Nguyên nõn tôm thượng hạng 200g",
        "Trà xanh Thái Nguyên móc câu hộp thiếc 250g",
        "Trà xanh Thái Nguyên truyền thống gói 500g",
        "Trà xanh Thái Nguyên đinh ngọc hộp quà 100g",
        "Trà xanh Thái Nguyên ướp sen túi lọc 25 gói",
        "Trà xanh Thái Nguyên hữu cơ 150g",
        "Trà xanh Thái Nguyên vị cốm non 200g",
        "Trà xanh Thái Nguyên premium 300g",
        "Trà xanh Thái Nguyên pha lạnh chai cô đặc 500ml",
    ]
    noodles = [
        "Thùng mì Hảo Hảo tôm chua cay 30 gói",
        "Thùng mì Hảo Hảo sa tế hành tím 30 gói",
        "Thùng mì Hảo Hảo sườn heo tỏi phi 30 gói",
        "Mì ly Hảo Hảo tôm chua cay lốc 12 ly",
        "Mì Hảo Hảo xào chua ngọt lốc 5 gói",
        "Mì Hảo Hảo chay rau nấm lốc 10 gói",
        "Mì Hảo Hảo gà vàng lốc 10 gói",
        "Mì Hảo Hảo hải sản chua cay lốc 10 gói",
        "Mì Hảo Hảo tôm hành gói đại 85g lốc 10",
        "Mì Hảo Hảo trộn tôm xốt chua ngọt lốc 5 gói",
    ]
    fish_sauces = [
        "Nước mắm Phú Quốc Khải Hoàn 40 độ đạm 500ml",
        "Nước mắm Phú Quốc Khải Hoàn 43 độ đạm 750ml",
        "Nước mắm Nam Ngư đệ nhị chai 900ml",
        "Nước mắm Chinsu cá cơm biển Đông 500ml",
        "Nước mắm Phan Thiết truyền thống 35 độ đạm 500ml",
        "Nước mắm Liên Thành nhãn vàng 650ml",
        "Nước mắm Phú Quốc cá cơm than chai thủy tinh 700ml",
        "Nước mắm Hạnh Phúc 40N chai 500ml",
        "Nước mắm Cát Hải đặc biệt 1 lít",
        "Nước mắm Thuận Phát nhĩ cá cơm 500ml",
    ]
    beverages = [
        "Cà phê rang xay Trung Nguyên Sáng Tạo 8 340g",
        "Cà phê hòa tan G7 3in1 hộp 21 gói",
        "Cà phê hạt Arabica Đà Lạt túi 500g",
        "Cà phê phin giấy tiện lợi hộp 20 gói",
        "Mật ong hoa cà phê Đắk Lắk chai 500ml",
        "Mật ong rừng Tây Nguyên chai 700ml",
        "Bột ngũ cốc hạt sen hạnh nhân 500g",
        "Yến mạch cán dẹt nguyên chất 1kg",
        "Socola đen hạnh nhân thanh 85g",
        "Trái cây sấy tổng hợp hộp quà 300g",
    ]

    items = []
    for name in cashews:
        items.append({"name": name, "subcategory": "cashew", "query_seed": "hạt điều Bình Phước"})
    for name in teas:
        items.append({"name": name, "subcategory": "tea", "query_seed": "trà xanh Thái Nguyên"})
    for name in noodles:
        items.append({"name": name, "subcategory": "noodles", "query_seed": "mì Hảo Hảo"})
    for name in fish_sauces:
        items.append({"name": name, "subcategory": "fish_sauce", "query_seed": "nước mắm Phú Quốc"})
    beverage_seeds = [
        "cà phê Trung Nguyên",
        "cà phê G7",
        "cà phê Arabica Đà Lạt",
        "cà phê phin giấy",
        "mật ong Đắk Lắk",
        "mật ong rừng",
        "bột ngũ cốc",
        "yến mạch",
        "socola hạnh nhân",
        "trái cây sấy",
    ]
    beverage_subcategories = [
        "coffee",
        "coffee",
        "coffee",
        "coffee",
        "honey",
        "honey",
        "cereal",
        "cereal",
        "snack",
        "snack",
    ]
    for name, subcategory, query_seed in zip(beverages, beverage_subcategories, beverage_seeds):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    assert len(items) == 50
    return items


def build_sports_items():
    ropes = [
        "Dây nhảy thể lực lõi thép tay cầm chống trượt",
        "Dây nhảy tốc độ chỉnh độ dài cho boxing",
        "Dây nhảy đếm số điện tử màn hình LED",
        "Dây nhảy trẻ em cán gỗ phối màu",
        "Dây nhảy bọc PVC màu xanh navy",
        "Dây nhảy tập cardio dây nặng 450g",
        "Dây nhảy crossfit bạc đạn đôi",
        "Dây nhảy thể thao nữ màu hồng pastel",
        "Dây nhảy dây dù siêu bền cho phòng gym",
        "Dây nhảy thể lực gập gọn bỏ túi",
    ]
    dumbbells = [
        "Tạ tay bọc cao su 2kg cặp đôi",
        "Tạ tay bọc cao su 3kg cặp đôi",
        "Tạ tay bọc cao su 5kg cặp đôi",
        "Tạ tay lục giác 7.5kg một chiếc",
        "Tạ tay lục giác 10kg một chiếc",
        "Bộ tạ tay điều chỉnh 20kg",
        "Bộ tạ tay điều chỉnh 30kg kèm đòn nối",
        "Tạ ấm kettlebell 8kg phủ sơn tĩnh điện",
        "Tạ ấm kettlebell 12kg tay cầm rộng",
        "Tạ cổ tay tập aerobic 1kg cặp",
    ]
    shoes = [
        "Giày chạy bộ nam đệm êm màu đen đỏ",
        "Giày chạy bộ nữ siêu nhẹ màu trắng hồng",
        "Giày chạy bộ địa hình đế bám màu xám cam",
        "Giày tập gym nam lưới thoáng khí màu xanh đen",
        "Giày tennis nữ hỗ trợ cổ chân màu trắng tím",
        "Giày bóng bàn đế gum màu xanh dương",
        "Giày cầu lông nam đệm EVA màu trắng xanh",
        "Giày cầu lông nữ ôm chân màu trắng cam",
        "Giày chạy bộ unisex phản quang màu bạc",
        "Giày tập HIIT đế thấp màu đen xám",
    ]
    rackets = [
        "Vợt cầu lông Yonex Astrox 100 Game",
        "Vợt cầu lông Lining Turbo Charging 75C",
        "Vợt tennis Wilson Clash 100L V2",
        "Vợt tennis Babolat Pure Drive Lite",
        "Bóng đá số 5 da PU khâu máy",
        "Bóng rổ cao su tiêu chuẩn số 7",
        "Bàn bóng bàn MDF gấp gọn 18mm",
        "Bộ vợt bóng bàn 2 cây kèm 3 bóng",
        "Ống cầu lông lông vũ thi đấu 12 quả",
        "Lưới cầu lông gia đình khung thép",
    ]
    equipment = [
        "Thảm yoga TPE dày 8mm màu tím",
        "Thảm yoga định tuyến PU cao cấp màu xanh rêu",
        "Con lăn massage foam roller 33cm",
        "Máy tập bụng con lăn hai bánh",
        "Dây kháng lực bộ 5 mức lực",
        "Xà đơn treo cửa tải trọng 150kg",
        "Ghế tập tạ đa năng điều chỉnh độ dốc",
        "Máy chạy bộ gấp gọn cho gia đình 2.5HP",
        "Xe đạp tập trong nhà kháng lực từ",
        "Bảo hộ gối tay chân trượt patin trẻ em",
    ]

    items = []
    for name in ropes:
        items.append({"name": name, "subcategory": "jump_rope", "query_seed": "dây nhảy thể dục"})
    for name in dumbbells:
        items.append({"name": name, "subcategory": "dumbbell", "query_seed": "tạ tay tập gym"})
    for name in shoes:
        items.append({"name": name, "subcategory": "running_shoes", "query_seed": "giày chạy bộ"})
    racket_subcats = [
        "badminton_racket",
        "badminton_racket",
        "tennis_racket",
        "tennis_racket",
        "ball",
        "ball",
        "ping_pong_table",
        "ping_pong_set",
        "shuttlecock",
        "net",
    ]
    racket_queries = [
        "vợt cầu lông",
        "vợt cầu lông",
        "vợt tennis",
        "vợt tennis",
        "bóng đá",
        "bóng rổ",
        "bàn bóng bàn",
        "vợt bóng bàn",
        "cầu lông lông vũ",
        "lưới cầu lông",
    ]
    for name, subcategory, query_seed in zip(rackets, racket_subcats, racket_queries):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    equipment_subcats = [
        "yoga_mat",
        "yoga_mat",
        "foam_roller",
        "ab_wheel",
        "resistance_band",
        "pull_up_bar",
        "bench",
        "treadmill",
        "exercise_bike",
        "protective_gear",
    ]
    equipment_queries = [
        "thảm yoga",
        "thảm yoga",
        "foam roller",
        "con lăn tập bụng",
        "dây kháng lực",
        "xà đơn treo cửa",
        "ghế tập tạ",
        "máy chạy bộ",
        "xe đạp tập",
        "bảo hộ thể thao",
    ]
    for name, subcategory, query_seed in zip(equipment, equipment_subcats, equipment_queries):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    assert len(items) == 50
    return items


def build_toys_items():
    lego = [
        "LEGO Technic Xe Đua McLaren Formula 1",
        "LEGO Technic Máy Xúc Điều Khiển",
        "LEGO Technic Xe Mô Tô Ducati Panigale V4",
        "LEGO Classic Hộp Gạch Sáng Tạo 790 Chi Tiết",
        "LEGO City Trạm Cứu Hỏa Trung Tâm",
        "LEGO City Tàu Hỏa Chở Hàng Điều Khiển",
        "LEGO Friends Quán Cà Phê Mèo",
        "LEGO Ninjago Robot Rồng Xanh",
        "LEGO Creator Nhà Phố 3 Trong 1",
        "LEGO Marvel Người Nhện Và Xe Cứu Hộ",
    ]
    barbie = [
        "Búp bê Barbie nghề bác sĩ kèm phụ kiện",
        "Búp bê Barbie thời trang dạo phố váy hồng",
        "Búp bê Barbie Dreamtopia nàng tiên biển",
        "Búp bê Barbie đầu bếp kèm bếp mini",
        "Búp bê Barbie giáo viên mầm non",
        "Búp bê Barbie cưỡi ngựa phong cách đồng quê",
        "Búp bê Barbie du lịch vali hồng pastel",
        "Búp bê Barbie thời trang dạ tiệc ánh kim",
        "Búp bê Barbie bé chăm em kèm nôi ngủ",
        "Bộ nhà bếp Barbie mini có tủ lạnh",
    ]
    rc = [
        "Xe điều khiển RC địa hình tỉ lệ 1:16 màu đỏ",
        "Xe điều khiển RC drift tỉ lệ 1:18 màu xanh",
        "Xe địa hình RC leo dốc pin sạc USB",
        "Xe điều khiển RC cảnh sát có đèn nháy",
        "Xe điều khiển RC tốc độ cao 4WD",
        "Xe tải công trình RC ben nâng hạ",
        "Thuyền điều khiển RC mini chống nước",
        "Máy bay trực thăng RC cảm biến giữ độ cao",
        "Xe đua RC phong cách Formula màu cam",
        "Xe điều khiển RC monster truck bánh lớn",
    ]
    robots_puzzles = [
        "Robot lắp ráp biến hình chiến binh xanh",
        "Robot thông minh biết hát và nhảy",
        "Bộ ghép hình 1000 mảnh phong cảnh Đà Lạt",
        "Bộ ghép hình 500 mảnh bản đồ Việt Nam",
        "Bộ xếp hình nam châm sáng tạo 64 chi tiết",
        "Bảng vẽ điện tử tự xóa cho bé",
        "Đồ chơi slime tự làm hộp 12 màu",
        "Đồ chơi nấu ăn nhà bếp mini bằng gỗ",
        "Bộ bác sĩ đồ chơi vali kéo 18 món",
        "Bộ tàu hỏa gỗ ray tròn cho bé",
    ]
    boardgames = [
        "Boardgame Cờ Tỷ Phú Việt Nam phiên bản du lịch",
        "Boardgame Uno Flip thẻ nhựa bền",
        "Boardgame Dobble phản xạ nhanh",
        "Boardgame Mèo Nổ tiếng Việt",
        "Boardgame Catan Junior cho gia đình",
        "Boardgame Rút Gỗ Jenga 54 thanh",
        "Boardgame Cờ Cá Ngựa gấp gọn",
        "Boardgame Cờ Vua nam châm hộp gỗ",
        "Boardgame Cờ Tướng nam châm cao cấp",
        "Boardgame Truy Tìm Kho Báu cho trẻ em",
    ]

    items = []
    for name in lego:
        items.append({"name": name, "subcategory": "lego", "query_seed": "lego technic"})
    for name in barbie:
        items.append({"name": name, "subcategory": "barbie", "query_seed": "búp bê Barbie"})
    for name in rc:
        items.append({"name": name, "subcategory": "rc_car", "query_seed": "xe điều khiển RC"})
    rp_subcats = [
        "robot",
        "robot",
        "puzzle",
        "puzzle",
        "magnetic_blocks",
        "drawing_board",
        "slime",
        "kitchen_toy",
        "doctor_set",
        "wood_train",
    ]
    rp_queries = [
        "robot đồ chơi",
        "robot đồ chơi",
        "ghép hình 1000 mảnh",
        "ghép hình Việt Nam",
        "xếp hình nam châm",
        "bảng vẽ điện tử cho bé",
        "slime đồ chơi",
        "đồ chơi nhà bếp",
        "bộ bác sĩ đồ chơi",
        "tàu hỏa gỗ",
    ]
    for name, subcategory, query_seed in zip(robots_puzzles, rp_subcats, rp_queries):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    bg_queries = [
        "cờ tỷ phú",
        "uno flip",
        "boardgame dobble",
        "mèo nổ tiếng việt",
        "catan junior",
        "rút gỗ jenga",
        "cờ cá ngựa",
        "cờ vua nam châm",
        "cờ tướng nam châm",
        "truy tìm kho báu",
    ]
    for name, query_seed in zip(boardgames, bg_queries):
        items.append({"name": name, "subcategory": "boardgame", "query_seed": query_seed})
    assert len(items) == 50
    return items


def build_home_appliance_items():
    rice_cookers = [
        "Nồi cơm điện Sharp 1.8L KS-NR191STV",
        "Nồi cơm điện Cuckoo 1.8L CR-1021",
        "Nồi cơm điện Toshiba 1L RC-18NMFVN",
        "Nồi cơm điện Philips 1.8L HD4515",
        "Nồi cơm điện Tiger 1L JBV-A10W",
        "Nồi cơm điện Panasonic 1.8L SR-MVN187LRA",
        "Nồi cơm điện Sunhouse 1.8L SHD8602",
        "Nồi cơm điện tử Kangaroo 1.5L KG18R1",
        "Nồi cơm điện LocknLock 1.2L EJR356",
        "Nồi cơm cao tần Toshiba 1.8L RC-18IX1PV",
    ]
    washing_machines = [
        "Máy giặt LG Inverter 9kg FV1409S4W",
        "Máy giặt LG Inverter 10.5kg FV1450S3W",
        "Máy giặt Samsung Inverter 9kg WW90T3040WW",
        "Máy giặt Samsung Inverter 12kg WA12CG5886BVSV",
        "Máy giặt Panasonic Inverter 9.5kg NA-FD95X1LRV",
        "Máy giặt Panasonic Inverter 11.5kg NA-V115FA1LVT",
        "Máy giặt Toshiba Inverter 8.5kg TW-BK95S3V",
        "Máy giặt Toshiba Inverter 10kg AW-DUK1100JV",
        "Máy giặt Electrolux Inverter 10kg EWF1024D3WB",
        "Máy giặt Aqua Inverter 9kg AQD-A902J BK",
    ]
    air_conditioners = [
        "Máy lạnh Panasonic Inverter 1 HP CU/CS-U9ZKH-8",
        "Máy lạnh Panasonic Inverter 1.5 HP CU/CS-U12ZKH-8",
        "Máy lạnh Daikin Inverter 1 HP FTKY25ZVMV",
        "Máy lạnh Daikin Inverter 1.5 HP FTKY35ZVMV",
        "Máy lạnh LG Inverter 1 HP V10WIN1",
        "Máy lạnh LG Inverter 1.5 HP V13WIN1",
        "Máy lạnh Toshiba Inverter 1 HP RAS-H10E2KCVG-V",
        "Máy lạnh Casper Inverter 1 HP GC-09IB36",
        "Máy lạnh Sharp Inverter 1 HP AH-X10ZEW",
        "Máy lạnh Mitsubishi Heavy Inverter 1.5 HP SRK13YXS-W5",
    ]
    kitchen_appliances = [
        "Nồi chiên không dầu LocknLock 5.2L EJF296BLK",
        "Nồi chiên không dầu Philips 6.2L NA130",
        "Máy xay sinh tố Philips HR2221",
        "Máy xay sinh tố Panasonic MX-MG5351WRA",
        "Lò vi sóng Sharp 23L R-G223VN-S",
        "Lò vi sóng Electrolux 20L EMM20K18GW",
        "Ấm siêu tốc Sunhouse 1.8L SHD1182",
        "Ấm siêu tốc Philips 1.7L HD9350",
        "Bếp từ đôi Kangaroo KG499N",
        "Bếp điện từ Sunhouse Mama MMB9200DIH",
    ]
    cleaning_water = [
        "Máy hút bụi cầm tay Deerma DX700S",
        "Robot hút bụi lau nhà Xiaomi Vacuum E10",
        "Máy lọc nước Karofi 10 lõi KAD-D66",
        "Máy lọc nước AO Smith C1",
        "Máy lọc không khí Sharp FP-J40E-W",
        "Máy lọc không khí Xiaomi Smart Air Purifier 4",
        "Bàn ủi hơi nước Philips DST3040",
        "Cây lau nhà phun sương LocknLock ETM472",
        "Máy sấy tóc Panasonic EH-ND11",
        "Máy nước nóng Ariston 30 lít SL2 30 RS",
    ]

    items = []
    for name in rice_cookers:
        items.append({"name": name, "subcategory": "rice_cooker", "query_seed": "nồi cơm điện"})
    for name in washing_machines:
        items.append({"name": name, "subcategory": "washing_machine", "query_seed": "máy giặt inverter"})
    for name in air_conditioners:
        items.append({"name": name, "subcategory": "air_conditioner", "query_seed": "máy lạnh Panasonic" if "Panasonic" in name else "máy lạnh inverter"})
    kitchen_subcats = [
        "air_fryer",
        "air_fryer",
        "blender",
        "blender",
        "microwave",
        "microwave",
        "kettle",
        "kettle",
        "induction_cooker",
        "induction_cooker",
    ]
    kitchen_queries = [
        "nồi chiên không dầu",
        "nồi chiên không dầu",
        "máy xay sinh tố",
        "máy xay sinh tố",
        "lò vi sóng",
        "lò vi sóng",
        "ấm siêu tốc",
        "ấm siêu tốc",
        "bếp từ đôi",
        "bếp điện từ",
    ]
    for name, subcategory, query_seed in zip(kitchen_appliances, kitchen_subcats, kitchen_queries):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    cleaning_subcats = [
        "vacuum",
        "robot_vacuum",
        "water_purifier",
        "water_purifier",
        "air_purifier",
        "air_purifier",
        "steam_iron",
        "cleaning_tool",
        "hair_dryer",
        "water_heater",
    ]
    cleaning_queries = [
        "máy hút bụi",
        "robot hút bụi",
        "máy lọc nước",
        "máy lọc nước",
        "máy lọc không khí",
        "máy lọc không khí",
        "bàn ủi hơi nước",
        "cây lau nhà phun sương",
        "máy sấy tóc Panasonic",
        "máy nước nóng",
    ]
    for name, subcategory, query_seed in zip(cleaning_water, cleaning_subcats, cleaning_queries):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    assert len(items) == 50
    return items


def build_beauty_items():
    lipsticks = [
        "Son MAC Powder Kiss 314 Mull It Over",
        "Son MAC Retro Matte Ruby Woo",
        "Son 3CE Velvet Lip Tint Daffodil",
        "Son 3CE Blur Water Tint Double Wind",
        "Son Black Rouge Air Fit Velvet A06",
        "Son Romand Juicy Lasting Tint 06 Figfig",
        "Son Maybelline SuperStay Matte Ink 80 Ruler",
        "Son Dior Addict Lip Glow 001 Pink",
        "Son YSL Rouge Pur Couture 1966",
        "Son Merzy The First Velvet Tint V6",
    ]
    sunscreens = [
        "Kem chống nắng Anessa Perfect UV Sunscreen Skincare Milk 60ml",
        "Kem chống nắng La Roche-Posay Anthelios UVMune 400 50ml",
        "Kem chống nắng Skin Aqua Tone Up UV Essence Lavender 80g",
        "Kem chống nắng Vichy Capital Soleil Dry Touch 50ml",
        "Kem chống nắng Biore UV Aqua Rich Watery Essence 70g",
        "Kem chống nắng Cell Fusion C Laser Sunscreen 50ml",
        "Kem chống nắng L'Oréal UV Defender Bright and Clear 50ml",
        "Kem chống nắng Avene Very High Protection 50ml",
        "Kem chống nắng Innisfree Hyaluron Moist 50ml",
        "Kem chống nắng Eucerin Sun Dry Touch 50ml",
    ]
    serums = [
        "Serum La Roche-Posay Hyalu B5 30ml",
        "Serum Vichy Mineral 89 50ml",
        "Serum The Ordinary Niacinamide 10% + Zinc 1% 30ml",
        "Serum L'Oreal Revitalift Hyaluronic Acid 30ml",
        "Serum Klairs Freshly Juiced Vitamin Drop 35ml",
        "Serum Timeless Vitamin C + E Ferulic 30ml",
        "Serum Some By Mi AHA BHA PHA 50ml",
        "Serum Hada Labo Premium HA 30ml",
        "Serum Kiehl's Clearly Corrective Dark Spot 30ml",
        "Serum Torriden Dive-In 50ml",
    ]
    cleansers_toners = [
        "Sữa rửa mặt Cetaphil Gentle Skin Cleanser 500ml",
        "Sữa rửa mặt CeraVe Foaming Cleanser 473ml",
        "Sữa rửa mặt Senka Perfect Whip 120g",
        "Sữa rửa mặt Simple Refreshing Facial Wash 150ml",
        "Toner Klairs Supple Preparation Unscented 180ml",
        "Toner Some By Mi AHA BHA PHA Miracle 150ml",
        "Toner Hada Labo Gokujyun Premium 170ml",
        "Toner Cocoon bí đao giảm dầu 140ml",
        "Nước tẩy trang Bioderma Sensibio H2O 500ml",
        "Nước tẩy trang Garnier Micellar Water hồng 400ml",
    ]
    masks_hair = [
        "Mặt nạ ngủ Laneige Water Sleeping Mask 70ml",
        "Mặt nạ đất sét Kiehl's Rare Earth 125ml",
        "Mặt nạ giấy Mediheal N.M.F Aquaring hộp 10 miếng",
        "Kem dưỡng ẩm Neutrogena Hydro Boost 50g",
        "Kem dưỡng ẩm Embryolisse Lait Creme Concentre 75ml",
        "Dầu gội Tsubaki Premium Moist 490ml",
        "Dầu gội Dove phục hồi hư tổn 640g",
        "Xịt khoáng Vichy Eau Thermale 150ml",
        "Nước hoa hồng hoa cúc Kiehl's 250ml",
        "Kem dưỡng tay Innisfree Jeju Life Perfumed 30ml",
    ]

    items = []
    for name in lipsticks:
        items.append({"name": name, "subcategory": "lipstick", "query_seed": "son môi"})
    for name in sunscreens:
        items.append({"name": name, "subcategory": "sunscreen", "query_seed": "kem chống nắng"})
    for name in serums:
        items.append({"name": name, "subcategory": "serum", "query_seed": "serum dưỡng da"})
    cleanser_subcats = [
        "cleanser",
        "cleanser",
        "cleanser",
        "cleanser",
        "toner",
        "toner",
        "toner",
        "toner",
        "micellar_water",
        "micellar_water",
    ]
    cleanser_queries = [
        "sữa rửa mặt dịu nhẹ",
        "sữa rửa mặt cerave",
        "sữa rửa mặt senka",
        "sữa rửa mặt simple",
        "toner klairs",
        "toner some by mi",
        "toner hada labo",
        "toner cocoon",
        "nước tẩy trang bioderma",
        "nước tẩy trang garnier",
    ]
    for name, subcategory, query_seed in zip(cleansers_toners, cleanser_subcats, cleanser_queries):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    mask_subcats = [
        "mask",
        "mask",
        "mask",
        "moisturizer",
        "moisturizer",
        "shampoo",
        "shampoo",
        "mist",
        "toner",
        "hand_cream",
    ]
    mask_queries = [
        "mặt nạ ngủ laneige",
        "mặt nạ đất sét kiehls",
        "mặt nạ giấy mediheal",
        "kem dưỡng ẩm",
        "kem dưỡng embryolisse",
        "dầu gội tsubaki",
        "dầu gội dove",
        "xịt khoáng vichy",
        "nước hoa hồng kiehls",
        "kem dưỡng tay innisfree",
    ]
    for name, subcategory, query_seed in zip(masks_hair, mask_subcats, mask_queries):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    assert len(items) == 50
    return items


def build_stationery_items():
    pens = [
        "Bút bi Pilot Acroball 0.7mm mực xanh",
        "Bút bi Pilot Super Grip 0.5mm mực đen",
        "Bút gel Pilot Juice 0.5mm màu xanh navy",
        "Bút gel Uni-ball Signo UM-151 0.38mm",
        "Bút lông kim Micron Sakura 005",
        "Bút bi Thiên Long TL-027 mực xanh",
        "Bút gel Zebra Sarasa Clip 0.5mm màu đen",
        "Bút máy Lamy Safari thân xanh mint",
        "Bút chì bấm Pentel 0.5mm thân đen",
        "Bút xóa kéo Plus mini 5mm",
    ]
    notebooks = [
        "Tập Campus B5 200 trang kẻ ngang",
        "Tập Campus A5 120 trang chấm bi",
        "Sổ tay Campus soft ring A6 màu kem",
        "Tập Hồng Hà 4 ô ly 96 trang",
        "Tập Hồng Hà 200 trang bìa kraft",
        "Sổ lò xo Morning Glory A5 màu xanh",
        "Sổ tay planner tuần không ngày B6",
        "Sổ tay da PU màu nâu 160 trang",
        "Tập vẽ A4 giấy dày 160gsm",
        "Tập hồ sơ học sinh bìa cứng 100 trang",
    ]
    rulers_erasers = [
        "Thước kẻ nhựa dẻo 20cm trong suốt",
        "Thước kẻ nhôm 30cm màu bạc",
        "Thước eke bộ 2 chiếc 45 và 60 độ",
        "Compa học sinh kèm bút chì kim loại",
        "Tẩy Pentel Hi-Polymer trắng mềm",
        "Tẩy Campus Dust Free màu trắng",
        "Chuốt bút chì 2 lỗ thân nhựa xanh",
        "Gôm tẩy điện mini dùng pin",
        "Thước đo góc bán nguyệt 180 độ",
        "Bộ thước kỹ thuật 4 món cho sinh viên",
    ]
    markers = [
        "Bút dạ quang Stabilo Boss màu vàng",
        "Bút dạ quang Zebra Mildliner màu beige",
        "Bút highlight 2 đầu Pastel set 6 màu",
        "Bút viết bảng Thiên Long WB-03 màu đen",
        "Bút viết bảng Thiên Long WB-03 màu đỏ",
        "Bút lông dầu Artline EK-70 màu đen",
        "Bút cọ màu Tombow ABT N15 đen",
        "Bút brush pen Pentel sign brush màu xám",
        "Mực dấu Shiny 28ml màu xanh",
        "Bộ bút màu nước 24 sắc cho sketch",
    ]
    desk_tools = [
        "Bấm kim số 10 Deli màu đen",
        "Kim bấm số 10 hộp 1000 ghim",
        "Kẹp bướm đen 32mm hộp 12 cái",
        "Kẹp giấy tam giác hộp 100 cái",
        "File hồ sơ 12 ngăn màu xám",
        "Bìa lá A4 trong suốt bộ 50 cái",
        "Máy tính Casio FX-580VN X",
        "Kéo văn phòng lưỡi thép 8 inch",
        "Keo khô Pritt 22g",
        "Băng keo trong 2cm lõi lớn",
    ]

    items = []
    for name in pens:
        items.append({"name": name, "subcategory": "pen", "query_seed": "bút pilot" if "Pilot" in name else "bút viết"})
    for name in notebooks:
        items.append({"name": name, "subcategory": "notebook", "query_seed": "sổ tay campus" if "Campus" in name else "tập vở học sinh"})
    ruler_subcats = [
        "ruler",
        "ruler",
        "ruler",
        "compass",
        "eraser",
        "eraser",
        "sharpener",
        "eraser",
        "ruler",
        "ruler",
    ]
    ruler_queries = [
        "thước kẻ 20cm",
        "thước nhôm 30cm",
        "thước eke",
        "compa học sinh",
        "tẩy pentel",
        "tẩy campus",
        "chuốt bút chì",
        "gôm tẩy điện",
        "thước đo góc",
        "bộ thước kỹ thuật",
    ]
    for name, subcategory, query_seed in zip(rulers_erasers, ruler_subcats, ruler_queries):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    marker_subcats = [
        "highlighter",
        "highlighter",
        "highlighter",
        "marker",
        "marker",
        "marker",
        "brush_pen",
        "brush_pen",
        "ink",
        "color_set",
    ]
    marker_queries = [
        "bút dạ quang Stabilo",
        "bút dạ quang Mildliner",
        "highlight pastel",
        "bút viết bảng",
        "bút viết bảng đỏ",
        "bút lông dầu",
        "brush pen",
        "brush pen pentel",
        "mực dấu xanh",
        "bút màu nước",
    ]
    for name, subcategory, query_seed in zip(markers, marker_subcats, marker_queries):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    desk_subcats = [
        "stapler",
        "staple",
        "clip",
        "clip",
        "file",
        "folder",
        "calculator",
        "scissors",
        "glue",
        "tape",
    ]
    desk_queries = [
        "bấm kim deli",
        "kim bấm số 10",
        "kẹp bướm",
        "kẹp giấy",
        "file hồ sơ",
        "bìa lá a4",
        "máy tính casio",
        "kéo văn phòng",
        "keo khô pritt",
        "băng keo trong",
    ]
    for name, subcategory, query_seed in zip(desk_tools, desk_subcats, desk_queries):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    assert len(items) == 50
    return items


def build_automotive_items():
    filters = [
        "Lọc dầu động cơ Toyota Vios 90915-YZZE1",
        "Lọc dầu động cơ Toyota Fortuner máy dầu 90915-30002",
        "Lọc dầu động cơ Honda City 15400-RTA-003",
        "Lọc dầu động cơ Honda CR-V 15400-PLM-A02",
        "Lọc dầu động cơ Mazda 3 PE01-14-302A",
        "Lọc dầu động cơ Hyundai Accent 26300-35505",
        "Lọc dầu động cơ Kia Seltos 26300-35505",
        "Lọc gió động cơ Toyota Corolla Cross 17801-0Y040",
        "Lọc gió điều hòa Honda Civic 80292-TBA-A01",
        "Dầu nhớt tổng hợp Motul 8100 Eco-lite 5W30 1L",
    ]
    mirrors_lights = [
        "Gương chiếu hậu Honda City chỉnh điện bên trái",
        "Gương chiếu hậu Toyota Vios có xi nhan bên phải",
        "Gương chiếu hậu Mazda 3 gập điện bên trái",
        "Gương chiếu hậu Hyundai Accent sơn đen bóng",
        "Đèn pha LED Toyota Fortuner 2021 bên trái",
        "Đèn hậu Honda CR-V 2020 bên phải",
        "Đèn sương mù Kia Morning bộ 2 chiếc",
        "Đèn xi nhan gương Mazda CX-5",
        "Chụp gương chiếu hậu Toyota Corolla Cross",
        "Gương cầu lồi hỗ trợ quan sát điểm mù",
    ]
    tires = [
        "Lốp Michelin Primacy 4 185/65R15",
        "Lốp Bridgestone Turanza T005A 205/55R16",
        "Lốp Goodyear Assurance Triplemax 2 195/65R15",
        "Lốp Continental UltraContact UC6 215/55R17",
        "Lốp Maxxis Bravo AT 265/65R17",
        "Lốp Yokohama BluEarth GT AE51 205/60R16",
        "Lốp Dunlop SP Sport LM705 225/45R17",
        "Lốp Pirelli Cinturato P7 225/50R17",
        "Lốp dự phòng gấp gọn 125/80R16",
        "Cảm biến áp suất lốp van trong bộ 4 bánh",
    ]
    cameras_wipers = [
        "Camera hành trình VietMap KC01",
        "Camera hành trình 70mai A500S",
        "Camera hành trình DDPAI Mini Pro",
        "Gạt mưa Bosch AeroTwin 24 inch",
        "Gạt mưa Bosch AeroTwin 16 inch",
        "Gạt mưa Denso Hybrid 22 inch",
        "Bơm lốp ô tô mini Baseus 150PSI",
        "Giá đỡ điện thoại gắn taplo ô tô",
        "Sạc nhanh ô tô Anker PowerDrive PD+2",
        "Máy hút bụi ô tô cầm tay Xiaomi",
    ]
    accessories = [
        "Thảm lót sàn ô tô 5D cho Toyota Vios",
        "Thảm lót sàn ô tô 6D cho Honda City",
        "Bọc vô lăng da microfiber màu đen",
        "Nước rửa kính ô tô đậm đặc 1 lít",
        "Ắc quy GS 12V 45Ah cho xe sedan",
        "Ắc quy Delkor 12V 60Ah cọc nghịch",
        "Bugi NGK Iridium cho Honda City bộ 4",
        "Bộ kích bình ô tô Baseus 1000A",
        "Bạt phủ ô tô chống nắng size M",
        "Máy lọc không khí mini cho ô tô",
    ]

    items = []
    filter_subcats = [
        "oil_filter",
        "oil_filter",
        "oil_filter",
        "oil_filter",
        "oil_filter",
        "oil_filter",
        "oil_filter",
        "air_filter",
        "cabin_filter",
        "engine_oil",
    ]
    filter_queries = [
        "lọc dầu toyota vios",
        "lọc dầu fortuner",
        "lọc dầu honda city",
        "lọc dầu honda crv",
        "lọc dầu mazda 3",
        "lọc dầu hyundai accent",
        "lọc dầu kia seltos",
        "lọc gió động cơ toyota",
        "lọc gió điều hòa honda civic",
        "dầu nhớt motul 5w30",
    ]
    for name, subcategory, query_seed in zip(filters, filter_subcats, filter_queries):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    mirror_subcats = [
        "side_mirror",
        "side_mirror",
        "side_mirror",
        "side_mirror",
        "headlight",
        "taillight",
        "fog_light",
        "signal_light",
        "mirror_cover",
        "mirror_accessory",
    ]
    mirror_queries = [
        "gương chiếu hậu honda city",
        "gương chiếu hậu toyota vios",
        "gương mazda 3",
        "gương accent",
        "đèn pha fortuner",
        "đèn hậu honda crv",
        "đèn sương mù kia morning",
        "đèn xi nhan gương cx5",
        "chụp gương corolla cross",
        "gương cầu lồi ô tô",
    ]
    for name, subcategory, query_seed in zip(mirrors_lights, mirror_subcats, mirror_queries):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    tire_subcats = [
        "tire",
        "tire",
        "tire",
        "tire",
        "tire",
        "tire",
        "tire",
        "tire",
        "spare_tire",
        "tpms",
    ]
    tire_queries = [
        "lốp michelin 185 65r15",
        "lốp bridgestone 205 55r16",
        "lốp goodyear 195 65r15",
        "lốp continental 215 55r17",
        "lốp maxxis 265 65r17",
        "lốp yokohama 205 60r16",
        "lốp dunlop 225 45r17",
        "lốp pirelli 225 50r17",
        "lốp dự phòng gấp gọn",
        "cảm biến áp suất lốp",
    ]
    for name, subcategory, query_seed in zip(tires, tire_subcats, tire_queries):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    camera_subcats = [
        "dashcam",
        "dashcam",
        "dashcam",
        "wiper",
        "wiper",
        "wiper",
        "inflator",
        "phone_holder",
        "car_charger",
        "car_vacuum",
    ]
    camera_queries = [
        "camera hành trình vietmap",
        "camera hành trình 70mai",
        "camera hành trình ddpai",
        "gạt mưa bosch 24 inch",
        "gạt mưa bosch 16 inch",
        "gạt mưa denso",
        "bơm lốp ô tô mini",
        "giá đỡ điện thoại ô tô",
        "sạc nhanh ô tô anker",
        "máy hút bụi ô tô",
    ]
    for name, subcategory, query_seed in zip(cameras_wipers, camera_subcats, camera_queries):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    accessory_subcats = [
        "floor_mat",
        "floor_mat",
        "steering_cover",
        "car_care",
        "battery",
        "battery",
        "spark_plug",
        "jump_starter",
        "car_cover",
        "air_purifier",
    ]
    accessory_queries = [
        "thảm lót sàn toyota vios",
        "thảm lót sàn honda city",
        "bọc vô lăng da",
        "nước rửa kính ô tô",
        "ắc quy gs 45ah",
        "ắc quy delkor 60ah",
        "bugi ngk iridium",
        "kích bình ô tô",
        "bạt phủ ô tô",
        "máy lọc không khí ô tô",
    ]
    for name, subcategory, query_seed in zip(accessories, accessory_subcats, accessory_queries):
        items.append({"name": name, "subcategory": subcategory, "query_seed": query_seed})
    assert len(items) == 50
    return items


CATEGORY_BUILDERS = {
    "Book": build_book_items,
    "Electronics": build_electronics_items,
    "Fashion": build_fashion_items,
    "Food": build_food_items,
    "Sports": build_sports_items,
    "Toys": build_toys_items,
    "HomeAppliance": build_home_appliance_items,
    "Beauty": build_beauty_items,
    "Stationery": build_stationery_items,
    "Automotive": build_automotive_items,
}


def choose_price(category):
    low, high = PRICE_RANGES[category]
    if high >= 10_000_000:
        step = 100_000
    elif high >= 1_000_000:
        step = 10_000
    elif high >= 100_000:
        step = 5_000
    else:
        step = 1_000
    return int(random.randint(low // step, high // step) * step)



def choose_stock(category):
    low, high = STOCK_RANGES[category]
    return random.randint(low, high)



def build_product_catalog():
    print("[1/3] Generating product_catalog.csv ...")
    product_rows = []
    category_to_products = {category: [] for category in CATEGORIES}
    products_by_id = {}
    product_id = 1

    for category in CATEGORIES:
        items = CATEGORY_BUILDERS[category]()
        if len(items) != 50:
            raise ValueError(f"Category {category} must have exactly 50 products, got {len(items)}")

        for item in items:
            rating = round(float(np.clip(np.random.normal(4.3, 0.35), 3.4, 5.0)), 1)
            review_count = int(np.clip(np.random.lognormal(mean=4.4, sigma=0.75), 12, 5000))
            row = {
                "product_id": product_id,
                "name": item["name"],
                "category": category,
                "price": choose_price(category),
                "stock": choose_stock(category),
                "description": CATEGORY_DESCRIPTIONS[category].format(name=item["name"]),
                "rating": rating,
                "review_count": review_count,
                "image_url": f"https://picsum.photos/seed/{product_id}/400/400",
                "subcategory": item["subcategory"],
                "query_seed": item["query_seed"],
                "popularity_weight": max(1.0, rating * 2 + np.log1p(review_count)),
            }
            product_rows.append(row)
            category_to_products[category].append(row)
            products_by_id[product_id] = row
            product_id += 1

    if len(product_rows) != TOTAL_PRODUCTS:
        raise ValueError(f"Expected {TOTAL_PRODUCTS} products, got {len(product_rows)}")

    product_df = pd.DataFrame(product_rows)
    product_csv_path = os.path.join(OUTPUT_DIR, "product_catalog.csv")
    product_df[
        [
            "product_id",
            "name",
            "category",
            "price",
            "stock",
            "description",
            "rating",
            "review_count",
            "image_url",
        ]
    ].to_csv(product_csv_path, index=False, encoding="utf-8-sig")
    print(f"Saved: {product_csv_path}")
    return product_df, category_to_products, products_by_id



def build_search_query(product):
    base = product["query_seed"]
    patterns = [
        "{}",
        "{} giá tốt",
        "mua {} chính hãng",
        "{} khuyến mãi",
        "review {}",
        "{} giao nhanh",
    ]
    query = random.choice(patterns).format(base)
    if random.random() < 0.55:
        query = f"{query} {random.choice(QUERY_SUFFIXES[product['category']])}"
    return query.strip()



def build_metadata(action):
    page_options = {
        "view": ["home", "category", "product_detail", "recommendation"],
        "click": ["home", "category", "search_results", "product_detail"],
        "add_to_cart": ["product_detail", "bundle_offer", "flash_sale"],
        "purchase": ["checkout", "cart", "payment"],
        "search": ["search", "search_results"],
    }
    duration_ranges = {
        "view": (1500, 240000),
        "click": (500, 60000),
        "add_to_cart": (800, 45000),
        "purchase": (2000, 180000),
        "search": (700, 30000),
    }
    metadata = {
        "page": random.choice(page_options[action]),
        "position": random.randint(1, 20 if action in {"search", "click"} else 8),
        "duration_ms": random.randint(*duration_ranges[action]),
    }
    return json.dumps(metadata, ensure_ascii=False)



def choose_product(user_preferences, category_to_products, session_focus, previous_product=None, search_product=None):
    if search_product is not None and random.random() < 0.45:
        return search_product
    if previous_product is not None and random.random() < 0.25:
        return previous_product

    roll = random.random()
    if roll < 0.72:
        selected_category = session_focus
    elif roll < 0.92:
        selected_category = random.choice(user_preferences)
    else:
        selected_category = random.choice(CATEGORIES)

    candidates = category_to_products[selected_category]
    weights = [product["popularity_weight"] for product in candidates]
    return random.choices(candidates, weights=weights, k=1)[0]



def build_user_behavior(category_to_products):
    print("[2/3] Generating user_behavior.csv ...")
    user_preferences = {
        user_id: random.sample(CATEGORIES, random.randint(2, 3)) for user_id in range(1, TOTAL_USERS + 1)
    }

    session_plans = []
    for user_id in range(1, TOTAL_USERS + 1):
        session_count = random.randint(5, 10)
        for _ in range(session_count):
            session_plans.append(
                {
                    "user_id": user_id,
                    "session_id": str(uuid.uuid4()),
                    "event_count": 3,
                }
            )

    remaining_events = TARGET_USER_BEHAVIOR_ROWS - 3 * len(session_plans)
    if remaining_events < 0 or remaining_events > 7 * len(session_plans):
        raise ValueError("Unable to allocate exactly 10,000 user behavior rows with current session constraints")

    expandable_slots = []
    for idx in range(len(session_plans)):
        expandable_slots.extend([idx] * 7)
    for idx in random.sample(expandable_slots, remaining_events):
        session_plans[idx]["event_count"] += 1

    action_pool = (
        ["view"] * 5000
        + ["click"] * 2500
        + ["add_to_cart"] * 1500
        + ["purchase"] * 700
        + ["search"] * 300
    )
    random.shuffle(action_pool)

    records = []
    action_index = 0
    latest_session_start = NOW - timedelta(hours=6)

    for user_id in range(1, TOTAL_USERS + 1):
        preference_categories = user_preferences[user_id]
        user_sessions = [plan for plan in session_plans if plan["user_id"] == user_id]

        for session in user_sessions:
            session_focus = random.choice(preference_categories)
            session_start = fake.date_time_between(start_date=START_DATE, end_date=latest_session_start)
            current_time = session_start
            previous_product = None
            searched_product = None

            for _ in range(session["event_count"]):
                action = action_pool[action_index]
                action_index += 1
                product = choose_product(
                    user_preferences=preference_categories,
                    category_to_products=category_to_products,
                    session_focus=session_focus,
                    previous_product=previous_product,
                    search_product=searched_product,
                )
                if action == "search":
                    searched_product = product
                    query = build_search_query(product)
                else:
                    query = ""

                current_time += timedelta(seconds=random.randint(30, 1800))
                records.append(
                    {
                        "user_id": user_id,
                        "product_id": product["product_id"],
                        "action": action,
                        "timestamp": current_time,
                        "session_id": session["session_id"],
                        "query": query,
                        "metadata_json": build_metadata(action),
                    }
                )
                previous_product = product

    if len(records) != TARGET_USER_BEHAVIOR_ROWS:
        raise ValueError(f"Expected {TARGET_USER_BEHAVIOR_ROWS} user behavior rows, got {len(records)}")

    behavior_df = pd.DataFrame(records)
    behavior_df = behavior_df.sort_values(["user_id", "timestamp", "session_id"], kind="mergesort").reset_index(drop=True)
    behavior_df["timestamp"] = behavior_df["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")

    behavior_csv_path = os.path.join(OUTPUT_DIR, "user_behavior.csv")
    behavior_df.to_csv(behavior_csv_path, index=False, encoding="utf-8-sig")
    print(f"Saved: {behavior_csv_path}")
    return behavior_df, user_preferences



def normalize_pair(a, b):
    return (a, b) if a < b else (b, a)



def sample_same_category_pairs(category_to_products, pair_set):
    rows = []
    for category in CATEGORIES:
        product_ids = [product["product_id"] for product in category_to_products[category]]
        possible_pairs = list(combinations(product_ids, 2))
        selected_pairs = random.sample(possible_pairs, 150)
        for product_id_1, product_id_2 in selected_pairs:
            pair = normalize_pair(product_id_1, product_id_2)
            pair_set.add(pair)
            score = float(np.clip(np.random.normal(0.75, 0.11), 0.5, 0.99))
            rows.append(
                {
                    "product_id_1": pair[0],
                    "product_id_2": pair[1],
                    "similarity_score": round(score, 4),
                    "similarity_type": "same_category",
                }
            )
    return rows



def collect_products_by_subcategory(product_df, category, subcategories):
    mask = (product_df["category"] == category) & (product_df["subcategory"].isin(subcategories))
    return product_df.loc[mask].to_dict("records")



def sample_complementary_pairs(product_df, pair_set):
    book_candidates = collect_products_by_subcategory(product_df, "Book", ["textbook", "self_help", "novel"])
    stationery_candidates = collect_products_by_subcategory(product_df, "Stationery", ["notebook", "pen", "highlighter", "calculator"])
    food_candidates = collect_products_by_subcategory(product_df, "Food", ["tea", "noodles", "coffee", "cereal"])
    appliance_candidates = collect_products_by_subcategory(product_df, "HomeAppliance", ["kettle", "microwave", "rice_cooker", "blender", "air_fryer"])

    candidate_pairs = []
    for left in book_candidates:
        for right in stationery_candidates:
            candidate_pairs.append((left["product_id"], right["product_id"]))
    for left in food_candidates:
        for right in appliance_candidates:
            candidate_pairs.append((left["product_id"], right["product_id"]))

    random.shuffle(candidate_pairs)
    rows = []
    for left_id, right_id in candidate_pairs:
        pair = normalize_pair(left_id, right_id)
        if pair in pair_set:
            continue
        pair_set.add(pair)
        score = float(np.clip(np.random.normal(0.29, 0.04), 0.18, 0.35))
        rows.append(
            {
                "product_id_1": pair[0],
                "product_id_2": pair[1],
                "similarity_score": round(score, 4),
                "similarity_type": "complementary",
            }
        )
        if len(rows) == 100:
            break
    if len(rows) != 100:
        raise ValueError("Unable to generate enough complementary pairs")
    return rows



def sample_cross_category_pairs(product_df, pair_set, target_count):
    rows = []
    all_products = product_df[["product_id", "category"]].to_dict("records")
    while len(rows) < target_count:
        left, right = random.sample(all_products, 2)
        if left["category"] == right["category"]:
            continue
        pair = normalize_pair(left["product_id"], right["product_id"])
        if pair in pair_set:
            continue
        pair_set.add(pair)
        score = float(np.clip(np.random.normal(0.16, 0.06), 0.05, 0.35))
        rows.append(
            {
                "product_id_1": pair[0],
                "product_id_2": pair[1],
                "similarity_score": round(score, 4),
                "similarity_type": "cross_category",
            }
        )
    return rows



def build_product_similarity(product_df, category_to_products):
    print("[3/3] Generating product_similarity.csv ...")
    pair_set = set()
    same_category_rows = sample_same_category_pairs(category_to_products, pair_set)
    complementary_rows = sample_complementary_pairs(product_df, pair_set)
    cross_category_rows = sample_cross_category_pairs(product_df, pair_set, 400)

    similarity_rows = same_category_rows + complementary_rows + cross_category_rows
    if len(similarity_rows) != 2000:
        raise ValueError(f"Expected 2000 similarity rows, got {len(similarity_rows)}")

    similarity_df = pd.DataFrame(similarity_rows)
    similarity_df = similarity_df.sort_values(["product_id_1", "product_id_2", "similarity_type"]).reset_index(drop=True)
    similarity_csv_path = os.path.join(OUTPUT_DIR, "product_similarity.csv")
    similarity_df.to_csv(similarity_csv_path, index=False, encoding="utf-8-sig")
    print(f"Saved: {similarity_csv_path}")
    return similarity_df



def main():
    print("Starting dataset generation for AI-powered e-commerce microservices...")
    product_df, category_to_products, _ = build_product_catalog()
    behavior_df, _ = build_user_behavior(category_to_products)
    similarity_df = build_product_similarity(product_df, category_to_products)

    print("\nGeneration completed successfully.")
    print(f"product_catalog.csv rows: {len(product_df)}")
    print(f"user_behavior.csv rows: {len(behavior_df)}")
    print(f"product_similarity.csv rows: {len(similarity_df)}")


if __name__ == "__main__":
    main()
