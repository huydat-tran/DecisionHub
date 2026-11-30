    -- =====================================================================
-- DecisionHub - Seed dữ liệu mẫu: 50 foods + ingredients + food_ingredients
-- Chạy sau khi tạo database và apply migration Alembic.
-- Có thể chạy lại: foods được kiểm tra theo name; ingredients và mapping dùng INSERT IGNORE.
-- Lưu ý: foods.name hiện không UNIQUE trong model, nên script không thêm UNIQUE constraint.
-- =====================================================================

SET NAMES utf8mb4;
USE decision_hub;

-- 1. Ingredients: thêm TOÀN BỘ nguyên liệu trước khi tạo mapping
INSERT IGNORE INTO ingredients (name) VALUES
    ('Bánh phở'),
    ('Thịt bò'),
    ('Hành lá'),
    ('Bún tươi'),
    ('Thịt heo nướng'),
    ('Rau sống'),
    ('Cơm tấm'),
    ('Sườn nướng'),
    ('Trứng ốp la'),
    ('Bánh mì'),
    ('Thịt nguội'),
    ('Pate'),
    ('Tôm sú'),
    ('Đậu hũ'),
    ('Nấm hương'),
    ('Đậu phộng'),
    ('Mì Quảng'),
    ('Thịt gà'),
    ('Sả ớt'),
    ('Hải sản'),
    ('Hành tây'),
    ('Gừng'),
    ('Xương bò'),
    ('Chả lụa'),
    ('Giò heo'),
    ('Đậu xanh'),
    ('Nếp'),
    ('Cua đồng'),
    ('Cà chua'),
    ('Tôm'),
    ('Thịt heo'),
    ('Rau thơm'),
    ('Trứng gà'),
    ('Dưa cải'),
    ('Cơm trắng'),
    ('Cá'),
    ('Nước mắm'),
    ('Dứa'),
    ('Khoai tây'),
    ('Cà rốt'),
    ('Sả'),
    ('Lá é'),
    ('Đậu phụ'),
    ('Mực'),
    ('Cần tây'),
    ('Bánh tráng'),
    ('Xoài xanh'),
    ('Khô bò'),
    ('Trứng cút'),
    ('Ngô ngọt'),
    ('Bơ'),
    ('Chân gà'),
    ('Miến'),
    ('Sữa chua'),
    ('Nếp cẩm'),
    ('Đậu đỏ'),
    ('Đường'),
    ('Cà phê'),
    ('Sữa đặc'),
    ('Trà'),
    ('Đào'),
    ('Cam'),
    ('Dầu ăn'),
    ('Muối'),
    ('Bột mì'),
    ('Dưa hấu'),
    ('Dừa'),
    ('Xoài');

-- 2. Foods: thêm từng món nếu name chưa tồn tại
INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Phở bò', 'Phở bò truyền thống với nước dùng hầm xương, bánh phở và thịt bò.', 45000, 'breakfast', 30, 'https://loremflickr.com/640/480/pho,vietnamese', '["vietnamese", "beef", "hot"]', 1
FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM foods WHERE name = 'Phở bò');
INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Phở gà', 'Phở gà với nước dùng thanh ngọt, thịt gà xé và rau thơm.', 40000, 'breakfast', 25, 'https://loremflickr.com/640/480/chicken,noodle,soup', '["vietnamese", "chicken", "soup"]', 1
FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM foods WHERE name = 'Phở gà');
INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh mì thịt', 'Bánh mì giòn kẹp thịt nguội, pate, rau thơm và nước sốt.', 25000, 'breakfast', 10, 'https://loremflickr.com/640/480/banhmi,sandwich', '["vietnamese", "bread", "fast-food"]', 1
FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM foods WHERE name = 'Bánh mì thịt');
INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún bò Huế', 'Bún bò Huế với nước dùng đậm đà, thịt bò, giò heo và sa tế.', 50000, 'breakfast', 35, 'https://loremflickr.com/640/480/bunbo,vietnamese', '["vietnamese", "beef", "spicy"]', 1
    UNION ALL SELECT 'Cơm tấm sườn' AS food_name, 'Cơm trắng' AS ingredient_name
    UNION ALL SELECT 'Cơm tấm sườn' AS food_name, 'Thịt heo' AS ingredient_name
    UNION ALL SELECT 'Cơm tấm sườn' AS food_name, 'Trứng gà' AS ingredient_name
    UNION ALL SELECT 'Cơm tấm sườn' AS food_name, 'Nước mắm' AS ingredient_name
    UNION ALL SELECT 'Cơm gà xối mỡ' AS food_name, 'Cơm trắng' AS ingredient_name
    UNION ALL SELECT 'Cơm gà xối mỡ' AS food_name, 'Thịt gà' AS ingredient_name
    UNION ALL SELECT 'Cơm gà xối mỡ' AS food_name, 'Dầu ăn' AS ingredient_name
    UNION ALL SELECT 'Cơm rang dưa bò' AS food_name, 'Cơm trắng' AS ingredient_name
    UNION ALL SELECT 'Cơm rang dưa bò' AS food_name, 'Thịt bò' AS ingredient_name
    UNION ALL SELECT 'Cơm rang dưa bò' AS food_name, 'Dưa cải' AS ingredient_name
    UNION ALL SELECT 'Cơm rang dưa bò' AS food_name, 'Trứng gà' AS ingredient_name
    UNION ALL SELECT 'Cơm cá kho tộ' AS food_name, 'Cơm trắng' AS ingredient_name
    UNION ALL SELECT 'Cơm cá kho tộ' AS food_name, 'Cá' AS ingredient_name
    UNION ALL SELECT 'Cơm cá kho tộ' AS food_name, 'Nước mắm' AS ingredient_name
    UNION ALL SELECT 'Bún thịt nướng' AS food_name, 'Bún tươi' AS ingredient_name
    UNION ALL SELECT 'Bún thịt nướng' AS food_name, 'Thịt heo' AS ingredient_name
    UNION ALL SELECT 'Bún thịt nướng' AS food_name, 'Rau thơm' AS ingredient_name
    UNION ALL SELECT 'Bánh đa cua' AS food_name, 'Cua đồng' AS ingredient_name
    UNION ALL SELECT 'Bánh đa cua' AS food_name, 'Bún tươi' AS ingredient_name
    UNION ALL SELECT 'Bánh đa cua' AS food_name, 'Thịt heo' AS ingredient_name
    UNION ALL SELECT 'Cơm bò lúc lắc' AS food_name, 'Cơm trắng' AS ingredient_name
    UNION ALL SELECT 'Cơm bò lúc lắc' AS food_name, 'Thịt bò' AS ingredient_name
    UNION ALL SELECT 'Cơm bò lúc lắc' AS food_name, 'Cà rốt' AS ingredient_name
    UNION ALL SELECT 'Bún cá' AS food_name, 'Bún tươi' AS ingredient_name
    UNION ALL SELECT 'Bún cá' AS food_name, 'Cá' AS ingredient_name
    UNION ALL SELECT 'Bún cá' AS food_name, 'Cà chua' AS ingredient_name
    UNION ALL SELECT 'Cơm rang hải sản' AS food_name, 'Cơm trắng' AS ingredient_name
    UNION ALL SELECT 'Cơm rang hải sản' AS food_name, 'Tôm' AS ingredient_name
    UNION ALL SELECT 'Cơm rang hải sản' AS food_name, 'Mực' AS ingredient_name
    UNION ALL SELECT 'Cơm rang hải sản' AS food_name, 'Trứng gà' AS ingredient_name
    UNION ALL SELECT 'Bánh xèo' AS food_name, 'Tôm' AS ingredient_name
    UNION ALL SELECT 'Bánh xèo' AS food_name, 'Thịt heo' AS ingredient_name
    UNION ALL SELECT 'Bánh xèo' AS food_name, 'Bánh tráng' AS ingredient_name
    UNION ALL SELECT 'Lẩu thái hải sản' AS food_name, 'Tôm' AS ingredient_name
    UNION ALL SELECT 'Lẩu thái hải sản' AS food_name, 'Mực' AS ingredient_name
    UNION ALL SELECT 'Lẩu thái hải sản' AS food_name, 'Cá' AS ingredient_name
    UNION ALL SELECT 'Lẩu thái hải sản' AS food_name, 'Sả' AS ingredient_name
    UNION ALL SELECT 'Lẩu gà lá é' AS food_name, 'Thịt gà' AS ingredient_name
    UNION ALL SELECT 'Lẩu gà lá é' AS food_name, 'Lá é' AS ingredient_name
    UNION ALL SELECT 'Lẩu gà lá é' AS food_name, 'Sả' AS ingredient_name
    UNION ALL SELECT 'Thịt kho trứng' AS food_name, 'Thịt heo' AS ingredient_name
    UNION ALL SELECT 'Thịt kho trứng' AS food_name, 'Trứng gà' AS ingredient_name
    UNION ALL SELECT 'Thịt kho trứng' AS food_name, 'Nước mắm' AS ingredient_name
    UNION ALL SELECT 'Canh chua cá' AS food_name, 'Cá' AS ingredient_name
    UNION ALL SELECT 'Canh chua cá' AS food_name, 'Cà chua' AS ingredient_name
    UNION ALL SELECT 'Canh chua cá' AS food_name, 'Dứa' AS ingredient_name
    UNION ALL SELECT 'Gà rang muối' AS food_name, 'Thịt gà' AS ingredient_name
    UNION ALL SELECT 'Gà rang muối' AS food_name, 'Sả' AS ingredient_name
    UNION ALL SELECT 'Gà rang muối' AS food_name, 'Muối' AS ingredient_name
    UNION ALL SELECT 'Sườn xào chua ngọt' AS food_name, 'Thịt heo' AS ingredient_name
    UNION ALL SELECT 'Sườn xào chua ngọt' AS food_name, 'Cà chua' AS ingredient_name
    UNION ALL SELECT 'Sườn xào chua ngọt' AS food_name, 'Đường' AS ingredient_name
    UNION ALL SELECT 'Cá hồi áp chảo' AS food_name, 'Cá' AS ingredient_name
    UNION ALL SELECT 'Cá hồi áp chảo' AS food_name, 'Bơ' AS ingredient_name
    UNION ALL SELECT 'Cá hồi áp chảo' AS food_name, 'Cà rốt' AS ingredient_name
    UNION ALL SELECT 'Bò sốt vang' AS food_name, 'Thịt bò' AS ingredient_name
    UNION ALL SELECT 'Bò sốt vang' AS food_name, 'Cà rốt' AS ingredient_name
    UNION ALL SELECT 'Bò sốt vang' AS food_name, 'Khoai tây' AS ingredient_name
    UNION ALL SELECT 'Đậu phụ sốt cà chua' AS food_name, 'Đậu phụ' AS ingredient_name
    UNION ALL SELECT 'Đậu phụ sốt cà chua' AS food_name, 'Cà chua' AS ingredient_name
    UNION ALL SELECT 'Đậu phụ sốt cà chua' AS food_name, 'Hành lá' AS ingredient_name
    UNION ALL SELECT 'Mực xào cần tỏi' AS food_name, 'Mực' AS ingredient_name
    UNION ALL SELECT 'Mực xào cần tỏi' AS food_name, 'Cần tây' AS ingredient_name
    UNION ALL SELECT 'Mực xào cần tỏi' AS food_name, 'Hành lá' AS ingredient_name
    UNION ALL SELECT 'Nem chua rán' AS food_name, 'Thịt heo' AS ingredient_name
    UNION ALL SELECT 'Nem chua rán' AS food_name, 'Bột mì' AS ingredient_name
    UNION ALL SELECT 'Nem chua rán' AS food_name, 'Đường' AS ingredient_name
    UNION ALL SELECT 'Khoai tây chiên' AS food_name, 'Khoai tây' AS ingredient_name
    UNION ALL SELECT 'Khoai tây chiên' AS food_name, 'Muối' AS ingredient_name
    UNION ALL SELECT 'Khoai tây chiên' AS food_name, 'Bơ' AS ingredient_name
    UNION ALL SELECT 'Gỏi cuốn tôm thịt' AS food_name, 'Tôm' AS ingredient_name
    UNION ALL SELECT 'Gỏi cuốn tôm thịt' AS food_name, 'Thịt heo' AS ingredient_name
    UNION ALL SELECT 'Gỏi cuốn tôm thịt' AS food_name, 'Bánh tráng' AS ingredient_name
    UNION ALL SELECT 'Bánh tráng trộn' AS food_name, 'Bánh tráng' AS ingredient_name
    UNION ALL SELECT 'Bánh tráng trộn' AS food_name, 'Xoài xanh' AS ingredient_name
    UNION ALL SELECT 'Bánh tráng trộn' AS food_name, 'Trứng cút' AS ingredient_name
    UNION ALL SELECT 'Bánh tráng trộn' AS food_name, 'Khô bò' AS ingredient_name
    UNION ALL SELECT 'Há cảo hấp' AS food_name, 'Tôm' AS ingredient_name
    UNION ALL SELECT 'Há cảo hấp' AS food_name, 'Thịt heo' AS ingredient_name
    UNION ALL SELECT 'Há cảo hấp' AS food_name, 'Bột mì' AS ingredient_name
    UNION ALL SELECT 'Bắp xào bơ' AS food_name, 'Ngô ngọt' AS ingredient_name
    UNION ALL SELECT 'Bắp xào bơ' AS food_name, 'Bơ' AS ingredient_name
    UNION ALL SELECT 'Bắp xào bơ' AS food_name, 'Hành lá' AS ingredient_name
    UNION ALL SELECT 'Chân gà sốt Thái' AS food_name, 'Chân gà' AS ingredient_name
    UNION ALL SELECT 'Chân gà sốt Thái' AS food_name, 'Đường' AS ingredient_name
    UNION ALL SELECT 'Chân gà sốt Thái' AS food_name, 'Sả' AS ingredient_name
    UNION ALL SELECT 'Bánh gối' AS food_name, 'Thịt heo' AS ingredient_name
    UNION ALL SELECT 'Bánh gối' AS food_name, 'Miến' AS ingredient_name
    UNION ALL SELECT 'Bánh gối' AS food_name, 'Trứng cút' AS ingredient_name
    UNION ALL SELECT 'Sữa chua nếp cẩm' AS food_name, 'Sữa chua' AS ingredient_name
    UNION ALL SELECT 'Sữa chua nếp cẩm' AS food_name, 'Nếp cẩm' AS ingredient_name
    UNION ALL SELECT 'Sữa chua nếp cẩm' AS food_name, 'Đường' AS ingredient_name
    UNION ALL SELECT 'Chè ba màu' AS food_name, 'Đậu xanh' AS ingredient_name
    UNION ALL SELECT 'Chè ba màu' AS food_name, 'Đậu đỏ' AS ingredient_name
    UNION ALL SELECT 'Chè ba màu' AS food_name, 'Đường' AS ingredient_name
    UNION ALL SELECT 'Cà phê sữa đá' AS food_name, 'Cà phê' AS ingredient_name
    UNION ALL SELECT 'Cà phê sữa đá' AS food_name, 'Sữa đặc' AS ingredient_name
    UNION ALL SELECT 'Cà phê sữa đá' AS food_name, 'Đường' AS ingredient_name
    UNION ALL SELECT 'Trà đào cam sả' AS food_name, 'Trà' AS ingredient_name
    UNION ALL SELECT 'Trà đào cam sả' AS food_name, 'Đào' AS ingredient_name
    UNION ALL SELECT 'Trà đào cam sả' AS food_name, 'Cam' AS ingredient_name
    UNION ALL SELECT 'Trà đào cam sả' AS food_name, 'Sả' AS ingredient_name
    UNION ALL SELECT 'Trà sữa trân châu' AS food_name, 'Trà' AS ingredient_name
    UNION ALL SELECT 'Trà sữa trân châu' AS food_name, 'Sữa đặc' AS ingredient_name
    UNION ALL SELECT 'Trà sữa trân châu' AS food_name, 'Đường' AS ingredient_name
    UNION ALL SELECT 'Nước ép cam' AS food_name, 'Cam' AS ingredient_name
    UNION ALL SELECT 'Nước ép cam' AS food_name, 'Đường' AS ingredient_name
    UNION ALL SELECT 'Sinh tố bơ' AS food_name, 'Bơ' AS ingredient_name
    UNION ALL SELECT 'Sinh tố bơ' AS food_name, 'Sữa đặc' AS ingredient_name
    UNION ALL SELECT 'Sinh tố bơ' AS food_name, 'Đường' AS ingredient_name
    UNION ALL SELECT 'Nước ép dưa hấu' AS food_name, 'Dưa hấu' AS ingredient_name
    UNION ALL SELECT 'Nước ép dưa hấu' AS food_name, 'Đường' AS ingredient_name
    UNION ALL SELECT 'Trà chanh' AS food_name, 'Trà' AS ingredient_name
    UNION ALL SELECT 'Trà chanh' AS food_name, 'Đường' AS ingredient_name
    UNION ALL SELECT 'Nước dừa tươi' AS food_name, 'Dừa' AS ingredient_name
    UNION ALL SELECT 'Sinh tố xoài' AS food_name, 'Xoài' AS ingredient_name
    UNION ALL SELECT 'Sinh tố xoài' AS food_name, 'Sữa đặc' AS ingredient_name
    UNION ALL SELECT 'Sinh tố xoài' AS food_name, 'Đường' AS ingredient_name
    UNION ALL SELECT 'Matcha latte' AS food_name, 'Trà' AS ingredient_name
    UNION ALL SELECT 'Matcha latte' AS food_name, 'Sữa đặc' AS ingredient_name
    UNION ALL SELECT 'Matcha latte' AS food_name, 'Đường' AS ingredient_name
) AS mapping
INNER JOIN foods f ON f.name = mapping.food_name
INNER JOIN ingredients i ON i.name = mapping.ingredient_name;

-- 4. Kiểm tra số lượng dữ liệu và món chưa có nguyên liệu
SELECT COUNT(*) AS total_foods FROM foods;
SELECT COUNT(*) AS total_ingredients FROM ingredients;