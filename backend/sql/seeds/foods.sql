-- =====================================================================
-- DecisionHub - Seed dữ liệu mẫu Food & Ingredients
--
-- Chạy SAU khi đã tạo database (sql/init.sql) và đã apply migration Alembic
-- (tạo bảng ingredients, foods và food_ingredients).
--
-- An toàn khi chạy lại nhiều lần (INSERT IGNORE / WHERE NOT EXISTS).
-- =====================================================================

SET NAMES utf8mb4;
USE decision_hub;

-- ---------------------------------------------------------------------
-- 1. Seed ingredients
-- ---------------------------------------------------------------------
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
    ('Bánh canh'),
    ('Bánh cuốn'),
    ('Bánh mì'),
    ('Bánh phở'),
    ('Bánh tráng'),
    ('Bánh xèo'),
    ('Bún tươi'),
    ('Bơ tươi'),
    ('Bột gạo'),
    ('Cháo trắng'),
    ('Chân giò'),
    ('Chè đậu xanh'),
    ('Chả cá'),
    ('Chả cốm'),
    ('Chả lụa'),
    ('Chả mực'),
    ('Cua đồng'),
    ('Cà chua'),
    ('Cà phê'),
    ('Cá kho tộ'),
    ('Cá lóc'),
    ('Cá thu'),
    ('Cơm tấm'),
    ('Gan heo'),
    ('Giá đỗ'),
    ('Giò lụa'),
    ('Gừng tươi'),
    ('Hành lá'),
    ('Hành phi'),
    ('Hải sản'),
    ('Hến xào'),
    ('Hủ tiếu'),
    ('Khô bò'),
    ('Lươn đồng'),
    ('Lạp xưởng'),
    ('Miến dong'),
    ('Mì Quảng'),
    ('Măng tươi'),
    ('Mắm tôm'),
    ('Mộc nhĩ'),
    ('Nước cốt dừa'),
    ('Nấm hương'),
    ('Pate'),
    ('Phô mai'),
    ('Rau sống'),
    ('Ruốc thịt'),
    ('Sườn non'),
    ('Sườn nướng'),
    ('Sả ớt'),
    ('Sứa biển'),
    ('Sữa đặc'),
    ('Thịt bò'),
    ('Thịt băm'),
    ('Thịt gà'),
    ('Thịt heo nướng'),
    ('Thịt kho tàu'),
    ('Thịt nguội'),
    ('Thịt ngựa'),
    ('Thịt vịt'),
    ('Thịt ếch'),
    ('Tim heo'),
    ('Trà đào'),
    ('Trân châu đen'),
    ('Trứng bắc thảo'),
    ('Trứng cút'),
    ('Trứng gà'),
    ('Trứng vịt'),
    ('Trứng ốp la'),
    ('Tôm sú'),
    ('Xôi nếp'),
    ('Xúc xích'),
    ('Đậu hũ'),
    ('Đậu phộng'),
    ('Ốc nhồi');

-- ---------------------------------------------------------------------
-- 2. Seed foods (đa dạng bữa ăn, mức giá VND, thời gian chuẩn bị, tags)
-- ---------------------------------------------------------------------
INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Phở bò tái', 'Nước dùng ninh xương ngọt thanh, thịt bò tái mềm kèm bánh phở truyền thống.', 45000.00, 'breakfast', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQvlK0dWOgWjtNmlZIzLPqh-Dbkvt4dszy5lYIh0j6eQQ&s=10', JSON_ARRAY('nước', 'truyền thống', 'nóng'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Phở bò tái');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh mì thịt đặc biệt', 'Bánh mì giòn kẹp thịt nguội, pate béo ngậy và rau dưa chua.', 25000.00, 'breakfast', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTRRyr1GMgLmQge95TsbeOVtr6KYa28F6fbg3h-oGejYA&s=10', JSON_ARRAY('nhanh', 'tiện lợi', 'khô'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh mì thịt đặc biệt');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún chả Hà Nội', 'Thịt heo nướng than hoa thơm lừng ăn kèm bún tươi, rau sống và nước mắm chua ngọt.', 50000.00, 'lunch', 20, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTGQ3V8TajN69LpSePYDKJ90Ue00xGBaEsfLgV8GyBW7w&s=10', JSON_ARRAY('truyền thống', 'đậm đà'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún chả Hà Nội');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cơm tấm sườn bì chả', 'Cơm tấm dẻo thơm ăn với sườn nướng mật ong, trứng ốp la và mỡ hành.', 55000.00, 'lunch', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS0NT9HOR098ySLy2TurfnlnLgu38dlg9nzZUNvCqBVbw&s=10', JSON_ARRAY('no lâu', 'đậm đà'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cơm tấm sườn bì chả');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cơm chiên đậu hũ nấm', 'Món chay thanh đạm với đậu hũ chiên giòn và nấm hương xào thơm.', 35000.00, 'lunch', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS1LRT9ppOzNgUFUJd4fspqHh8TV6H-6bXWUix-GjDpIKpU3KmVw0iRzAFr&s=10', JSON_ARRAY('chay', 'thanh đạm', 'nhanh'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cơm chiên đậu hũ nấm');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Mì Quảng tôm thịt', 'Sợi mì Quảng vàng óng ăn kèm tôm sú, thịt gà, đậu phộng rang và bánh tráng.', 48000.00, 'dinner', 18, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTtpsTdQenvge6SMSdeIQqKDkRxRxaKmBxEWeAqGrVjww&s=10', JSON_ARRAY('đặc sản', 'đậm đà'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Mì Quảng tôm thịt');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún thái hải sản cay', 'Nước dùng chua cay sả ớt kích thích vị giác với tôm sú và hải sản tươi.', 65000.00, 'dinner', 25, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS8ppHyH4cKK_4YJNbXhrde7yJff9FGFQItNmnZQv5GBA&s=10', JSON_ARRAY('cay', 'nước', 'hải sản'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún thái hải sản cay');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Gỏi cuốn tôm thịt', 'Bữa nhẹ thanh mát với tôm sú, rau sống cuốn bánh tráng chấm tương đậu phộng.', 30000.00, 'snack', 10, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQ_J3WwDs5yo43RuNKNqUo_wJUm0Rpz8TWqfk8Rk_ROLA&s=10', JSON_ARRAY('thanh đạm', 'nhanh', 'ít dầu mỡ'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Gỏi cuốn tôm thịt');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún thang Hà Nội', 'Nước dùng gà ninh trong veo, sợi bún nhỏ kèm trứng tráng thái chỉ, giò lụa, thịt gà xé và nấm hương.', 55000.00, 'breakfast', 20, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTzHgJyrYwd_nnC-MF8f571h9HIjaI2hDXR1q3vBsFdfA&s=10', JSON_ARRAY('nước', 'truyền thống', 'đặc sản', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún thang Hà Nội');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Phở cuốn Ngũ Xã', 'Bánh phở trắng mềm cuốn thịt bò xào tỏi thơm lừng cùng rau thơm, chấm nước mắm chua ngọt.', 45000.00, 'breakfast', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTa4XAn2x93qHaRAr3IWbvYoQt29kXQgIwyLUSW6vaATQ&s=10', JSON_ARRAY('thanh đạm', 'đặc sản', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Phở cuốn Ngũ Xã');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún ốc nguội Hà Nội', 'Ốc nhồi giòn sần sật ăn cùng bún lá và nước dùng chua thanh vị giấm bỗng thoang thoảng mùi ớt chưng.', 45000.00, 'lunch', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTQymGMb2HiKUApg3p8sx0tcZMmCbcbGrJ72h1ghpTeRg&s=10', JSON_ARRAY('đặc sản', 'thanh đạm', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún ốc nguội Hà Nội');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Xôi chả mực Hạ Long', 'Xôi nếp cái hoa vàng dẻo thơm ăn kèm chả mực giã tay chiên vàng giòn sần sật trứ danh.', 50000.00, 'breakfast', 10, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTMkiwME5Kgt487g0VrTueegrV2MKSXtyqjH-boRggaig&s=10', JSON_ARRAY('đặc sản', 'no lâu', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Xôi chả mực Hạ Long');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh cuốn chả mực Quảng Ninh', 'Bánh cuốn tráng mỏng nhân thịt băm mộc nhĩ ăn kèm chả mực Hạ Long giòn ngọt.', 45000.00, 'breakfast', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRADQ3TpOHIZ_P8t4CKIlkvrSdYdWVUDxzF7hrzuYIfmw&s=10', JSON_ARRAY('đặc sản', 'nóng', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh cuốn chả mực Quảng Ninh');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún cá cay Hải Phòng', 'Nước dùng cá chua cay đậm đà với cá rán giòn, chả cá thu, lòng cá và rau cần xanh mướt.', 45000.00, 'breakfast', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQ8nn49kKW51p0KzFUxD_rkpSGfeM3VLoxMGR5tMB0bAQ&s=10', JSON_ARRAY('cay', 'nước', 'đặc sản', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún cá cay Hải Phòng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh mì que cay Hải Phòng', 'Bánh mì que nhỏ giòn tan phết pate béo ngậy chấm cùng tương ớt chí chương cay nồng.', 15000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQr1zaxeNErZWRew1SRxG9uxQNTK8BiQGqWyWyS1YCNZw&s=10', JSON_ARRAY('ăn vặt', 'cay', 'nhanh', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh mì que cay Hải Phòng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún chả chấm Hà Nam', 'Thịt ba chỉ nướng sém cạnh thơm mùi sả ăn kèm bún lá, chả nướng và nước mắm tiêu tỏi.', 40000.00, 'lunch', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQAK-eawluFSVTOyA15TK87LPNSI4pCpt9JbPb06-v-HA&s=10', JSON_ARRAY('đặc sản', 'đậm đà', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún chả chấm Hà Nam');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cơm cháy chà bông Ninh Bình', 'Cơm cháy đáy nồi chiên giòn rụm phủ ruốc thịt mặn ngọt và mỡ hành thơm phức.', 35000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS9b5lwqvuhm2qP9YOlr8HEsXXdhsR0dFTzv9dGokDWzw&s=10', JSON_ARRAY('ăn vặt', 'giòn', 'đặc sản', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cơm cháy chà bông Ninh Bình');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Miến lươn giòn Nghệ An', 'Lươn đồng chiên giòn tan ăn cùng miến dong xào hoặc chan nước dùng ninh xương lươn ngọt đậm.', 50000.00, 'breakfast', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRBLvrWjmooLzJx0M8wECTcTguy2Q_2DxE5KcsoJnO66w&s=10', JSON_ARRAY('đặc sản', 'nước', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Miến lươn giòn Nghệ An');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Phở chua Lạng Sơn', 'Bánh phở trộn sốt chua ngọt đặc trưng cùng thịt xá xíu, lạp xưởng, khoai môn chiên giòn và đậu phộng.', 45000.00, 'lunch', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQHUpumkTrCWqqH7SvNXpxWVKZ_2ii4Sdcj6f3RBaFR2A&s=10', JSON_ARRAY('đặc sản', 'trộn', 'Tây Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Phở chua Lạng Sơn');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Khâu nhục Lạng Sơn', 'Thịt ba chỉ hấp cách thủy mềm tan trong miệng cùng cải muối mặn mà đậm chất núi rừng.', 85000.00, 'dinner', 25, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTRpgVx6U5t3-okllVVDRYJB1rqCukr2QuWQWfrzcbO1w&s=10', JSON_ARRAY('đặc sản', 'đậm đà', 'Tây Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Khâu nhục Lạng Sơn');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cơm lam gà nướng Tây Bắc', 'Cơm nếp nướng trong ống tre thơm mùi nứa non ăn kèm gà đồi nướng mắc khén chấm chẩm chéo.', 95000.00, 'dinner', 25, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTxCxdMcFh7ipWWtaJ3_c88n9KHlwlmKruPbhOGCn6Y9g&s=10', JSON_ARRAY('đặc sản', 'nướng', 'Tây Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cơm lam gà nướng Tây Bắc');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Thắng cố ngựa Bắc Hà', 'Món ăn truyền thống vùng cao nấu từ thịt ngựa cùng thảo quả, quế chi và các loại rau rừng.', 90000.00, 'dinner', 30, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSyBOAi1JouwMaJCsu8HjBfD6kTlcvaedmt4LA2HvLgLQ&s=10', JSON_ARRAY('đặc sản', 'nóng', 'Tây Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Thắng cố ngựa Bắc Hà');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh cuốn trứng Cao Bằng', 'Bánh cuốn tráng cùng trứng gà lòng đào béo ngậy, chan nước dùng xương ninh ngọt lịm.', 35000.00, 'breakfast', 10, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS-po3jhyayN_zyVQ9EAIV09L3ZBl73qwi_sBsfu54MOg&s=10', JSON_ARRAY('đặc sản', 'nóng', 'Tây Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh cuốn trứng Cao Bằng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Phở vịt quay Cao Bằng', 'Bánh phở dai mềm chan nước dùng thảo mộc ăn kèm vịt quay lá mắc mật da giòn rụm.', 50000.00, 'breakfast', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTurG0r2-PNLDDrGVw96uH1ozWuMnRUNasjhiMgwjxpkg&s=10', JSON_ARRAY('đặc sản', 'nước', 'Tây Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Phở vịt quay Cao Bằng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cháo ấu tẩu Hà Giang', 'Cháo ninh từ củ ấu tẩu bùi đắng nhẹ kết hợp chân giò hầm, thịt băm và trứng gà bổ dưỡng.', 45000.00, 'dinner', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTiSPNUDM0smrBqKc4_R0yAoYQ0SqhteS0Ea86F2TXlEQ&s=10', JSON_ARRAY('đặc sản', 'nóng', 'Tây Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cháo ấu tẩu Hà Giang');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh đúc nóng Hà Nội', 'Bánh đúc bột gạo dẻo quánh nóng hổi phủ thịt băm xào mộc nhĩ, hành phi và nước mắm ấm.', 25000.00, 'snack', 8, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQLkaSCXhMSAamuQwy_ilGwKzVgl-1v2ceuVTRaqm5yTA&s=10', JSON_ARRAY('ăn vặt', 'nóng', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh đúc nóng Hà Nội');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Nộm bò khô hoàn kiếm', 'Đu đủ xanh bào sợi giòn sần sật trộn thịt bò khô, gan cháy, lạc rang và nước sốt chua ngọt.', 35000.00, 'snack', 8, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQBO6fxtv21VYEZZUV15AMPU4c987PP8zrdPBAtl4FImw&s=10', JSON_ARRAY('ăn vặt', 'chua cay', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Nộm bò khô hoàn kiếm');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh giò nóng chả cốm', 'Bánh giò mềm mịn nhân thịt băm mộc nhĩ ăn kèm chả cốm dẻo thơm và dưa góp.', 28000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSLpa70HL82nop_EXApc055lbMO8jD3DJCP1WL6K0lPqA&s=10', JSON_ARRAY('ăn vặt', 'nóng', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh giò nóng chả cốm');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún mọc dọc mùng', 'Nước dùng xương ninh thanh ngọt với mọc giò sống nấm hương, sườn non và dọc mùng giòn mát.', 45000.00, 'lunch', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSBhuTbHCrJFPABaOSZ8IHhpTJ03ysUv282Rwj4qqinlw&s=10', JSON_ARRAY('nước', 'thanh đạm', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún mọc dọc mùng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cá kho làng Vũ Đại & cơm trắng', 'Cá trắm đen kho niêu đất suốt 12 tiếng với riềng, gừng, thịt ba chỉ săn chắc đậm vị.', 75000.00, 'dinner', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRsP3k-DfEuFUJi6_HsjNymoHuY6LJosWuF3T3rv1Fc6w&s=10', JSON_ARRAY('cơm nhà', 'đặc sản', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cá kho làng Vũ Đại & cơm trắng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh tôm Hồ Tây', 'Bánh bột chiên vàng giòn với tôm đồng tươi nguyên con, cuốn rau sống chấm nước mắm chua ngọt.', 55000.00, 'snack', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQSEbg91Ivd5D6XK4RjKge9nA2tdZa4zTs6ZP3GsPpwKw&s=10', JSON_ARRAY('ăn vặt', 'giòn', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh tôm Hồ Tây');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Chè lam Phủ Quảng', 'Bánh dẻo làm từ bột nếp rang, mật mía, gừng tươi cay ấm và đậu phộng bùi bùi.', 20000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSXuy-agb-clcvfpWobe7GcoPS44HCxqfW7BlhoBkROgA&s=10', JSON_ARRAY('tráng miệng', 'ngọt', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Chè lam Phủ Quảng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Tào phớ nước đường hoa nhài', 'Tào phớ đậu nành mịn màng chan nước đường hoa nhài thơm mát cùng trân châu dai giòn.', 18000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRhfh23_j21vpZMEtrpP4kz5G5EH194hFV0ZNbcARZCyw&s=10', JSON_ARRAY('tráng miệng', 'mát lạnh', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Tào phớ nước đường hoa nhài');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún ngan chặt Hà Nội', 'Thịt ngan luộc da vàng bóng chặt miếng vừa ăn, chấm mắm tỏi ớt và chan nước dùng măng tiết.', 50000.00, 'lunch', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQFTI-oJGAWsyvZyN93NV7fcKHpfmwMu4V9aMbAvvhyvQ&s=10', JSON_ARRAY('nước', 'đậm đà', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún ngan chặt Hà Nội');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Xôi khúc nóng Hà Nội', 'Bánh khúc thơm mùi lá khúc đồng quê nhân đậu xanh thịt mỡ, bọc ngoài lớp xôi nếp dẻo.', 25000.00, 'breakfast', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTGqP2CJZ7FqS72M6H4Hs6Mx_HZRPClI-Q2zfQ8jP29uw&s=10', JSON_ARRAY('nhanh', 'no lâu', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Xôi khúc nóng Hà Nội');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún giả cầy chân giò', 'Chân giò thui vàng nấu cùng riềng, mẻ, mắm tôm thơm nức mũi ăn kèm bún tươi.', 50000.00, 'dinner', 20, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcREQbAD08DvG51jEElR4wWxHi6fc3yQl0hrl5nvLyGsSQ&s=10', JSON_ARRAY('đậm đà', 'truyền thống', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún giả cầy chân giò');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh gai Tứ Trụ', 'Bánh nếp lá gai đen nhánh dẻo thơm nhân đậu xanh, dừa nạo, mứt bí ngọt dịu.', 20000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSlkPot02Q7B9LURhRa0lkOrycyMD-okxsU3Zq7iRA-_A&s=10', JSON_ARRAY('tráng miệng', 'đặc sản', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh gai Tứ Trụ');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Sữa chua nếp cẩm', 'Nếp cẩm đồ dẻo thơm lên men nhẹ quyện cùng sữa chua trắng mịn mát lạnh bổ dưỡng.', 25000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTgvFSH3XjDHvELAjL5mWaNeut2MlE447OvobbGrBfHGQ&s=10', JSON_ARRAY('tráng miệng', 'mát lạnh', 'healthy'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Sữa chua nếp cẩm');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh cuốn Phủ Lý chả nướng', 'Bánh cuốn tráng mỏng rắc hành phi ăn kèm thịt ba chỉ nướng than hoa và nước chấm đu đủ.', 40000.00, 'breakfast', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTZTSysLTxRO-YtROCKkwk9U1of3952iHj2B85aAiVghQ&s=10', JSON_ARRAY('đặc sản', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh cuốn Phủ Lý chả nướng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Lẩu riêu cua bắp bò sườn sụn (1 người)', 'Nồi lẩu mini riêu cua đồng thơm ngậy nhúng bắp bò hoa, sườn sụn giòn và rau sống.', 110000.00, 'dinner', 20, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSTYABvwt3YqsSgKD1ndm6cMGQ_-j_yqN-yitFIAAFm9g&s=10', JSON_ARRAY('nóng', 'nước', 'đặc sản', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Lẩu riêu cua bắp bò sườn sụn (1 người)');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Nem chua rán phố cổ', 'Nem chua tẩm bột chiên vàng giòn bên ngoài, dẻo chua nhẹ bên trong chấm tương ớt.', 35000.00, 'snack', 10, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQOOABQArFeayEuC7Fbt0uY59xt1r9eQuBaY4hX2QOapg&s=10', JSON_ARRAY('ăn vặt', 'giòn', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Nem chua rán phố cổ');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh rán mặn nhân thịt', 'Vỏ bánh bột nếp chiên giòn rụm bọc nhân thịt băm, miến, mộc nhĩ chấm nước mắm chua ngọt.', 20000.00, 'snack', 8, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS8v1uzFWTYSU1YOsJFw3NEz53LYL--zLapdL6MV28k_w&s=10', JSON_ARRAY('ăn vặt', 'giòn', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh rán mặn nhân thịt');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Trà chanh giã tay Hà Nội', 'Chanh tươi Quảng Đông giã tay thơm tinh dầu hòa cùng trà xanh thanh mát giải nhiệt.', 22000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT2pFZrg6ntjz02uYLjdB-XAZD1GzHL0pIg6skL4tQCLQ&s=10', JSON_ARRAY('đồ uống', 'mát lạnh', 'miền Bắc'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Trà chanh giã tay Hà Nội');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cơm hến Huế', 'Cơm nguội trộn hến xào đậm đà, tóp mỡ giòn, đậu phộng, rau thơm và chén nước hến nóng hổi.', 30000.00, 'breakfast', 10, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTPoX6JuTlTvEWwY2gTk7G-nSAvj3TSDK2BP-uv-ucaMw&s=10', JSON_ARRAY('đặc sản', 'trộn', 'cay', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cơm hến Huế');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún hến Vĩ Dạ', 'Bún tươi trộn hến sông Hương ngọt thịt, mắm ruốc Huế, khế chua và ớt chưng cay nồng.', 30000.00, 'breakfast', 10, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSlReje1qorJ-PQ3wozAUuyV7NlgiNvPw_qGPccuoWRWA&s=10', JSON_ARRAY('đặc sản', 'cay', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún hến Vĩ Dạ');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh bèo chén Huế', 'Những chén bánh bèo bột gạo mềm mịn phủ tôm cháy đỏ au, tóp mỡ giòn và nước mắm ngọt.', 35000.00, 'snack', 10, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSE7aqheZhJMW3EeqpLmKkokwS79ZjyZ852LJXuV2Yt0w&s=10', JSON_ARRAY('ăn vặt', 'đặc sản', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh bèo chén Huế');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh bột lọc trần nhân tôm thịt', 'Bánh bột lọc trong veo dai sần sật bọc tôm rim và thịt ba chỉ đậm đà chấm mắm ớt.', 35000.00, 'snack', 10, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTPU2VOoikvndcI8Ulwd72cMjHcKo-0xI4LX20LnMwAZA&s=10', JSON_ARRAY('ăn vặt', 'đặc sản', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh bột lọc trần nhân tôm thịt');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh nậm Huế gói lá dong', 'Bánh bột gạo hấp lá dong mềm tan với nhân tôm thịt băm nhuyễn thơm dịu.', 35000.00, 'snack', 10, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTuyQ6gVYWw4zjlxvLO6SEQr5LvrGHDxtEwqAcijAJ-CA&s=10', JSON_ARRAY('ăn vặt', 'thanh đạm', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh nậm Huế gói lá dong');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh khoái Thượng Tứ', 'Bánh chiên giòn vàng ươm nhân tôm, thịt, giá đỗ ăn kèm rau sống và nước lèo gan đậu phộng.', 45000.00, 'dinner', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSkyBpvNRJBrbhJYOpA8cNUsDJbu5UVpiH6EEZSzxNbtA&s=10', JSON_ARRAY('đặc sản', 'giòn', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh khoái Thượng Tứ');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh canh Nam Phổ Huế', 'Nước dùng sệt đỏ màu gạch cua và tôm giã nhuyễn, sợi bánh canh bột gạo mềm ấm bụng.', 35000.00, 'breakfast', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQBWsL7rZP2UscpdVRkHNXfYYdhgHRaAuTUMJb2CbfAfw&s=10', JSON_ARRAY('nước', 'nóng', 'đặc sản', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh canh Nam Phổ Huế');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cao lầu Hội An', 'Sợi mì cao lầu vàng dai ăn kèm thịt xá xíu đậm vị, da heo chiên giòn, rau Trà Quế và ít nước sốt.', 45000.00, 'lunch', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQfCXC5whBJqfo5fPbBcm3-Nh4gQjglODy-uZClZ-VAQA&s=10', JSON_ARRAY('đặc sản', 'trộn', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cao lầu Hội An');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cơm gà Hội An', 'Cơm nấu nước luộc gà vàng óng hạt tơi, trộn thịt gà xé phay, hành tây, rau răm và đồ chua.', 45000.00, 'lunch', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRlNnMwhY8BrZGnf6Wt5UGxXgpcbHBi3OvkXlGGwGmF5Q&s=10', JSON_ARRAY('đặc sản', 'no lâu', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cơm gà Hội An');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh mì Phượng Hội An', 'Ổ bánh mì giòn rụm kẹp đầy ắp thịt xá xíu, chả lụa, pate, rau thơm và nước sốt gia truyền.', 35000.00, 'breakfast', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQmRDp0V5uw0pumxKXTAZUnQ8iIoL8jkvkSGWubq4fe_w&s=10', JSON_ARRAY('nhanh', 'đặc sản', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh mì Phượng Hội An');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh tráng cuốn thịt heo Đà Nẵng', 'Thịt ba chỉ heo hai đầu da luộc mềm cuốn bánh tráng đại lộc, rau sống chấm mắm nêm cay.', 65000.00, 'dinner', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQT3wcM9-9c9Ta_57FbbyIkU5VXtcfEVLr7OrZmCYeF0g&s=10', JSON_ARRAY('đặc sản', 'thanh đạm', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh tráng cuốn thịt heo Đà Nẵng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún mắm nêm thịt quay Đà Nẵng', 'Bún tươi trộn thịt heo quay da giòn, nem chua, mít non luộc, đậu phộng và mắm nêm tỏi ớt.', 40000.00, 'lunch', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTckiRKTr9bmz_fHFc_aFr8o-HV8Hg5teDiGQ6lOGGAMw&s=10', JSON_ARRAY('đặc sản', 'trộn', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún mắm nêm thịt quay Đà Nẵng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún chả cá Đà Nẵng', 'Nước dùng ninh từ xương cá và bí đỏ ngọt thanh, chả cá thu chiên dai ngon kèm mắm ruốc.', 40000.00, 'breakfast', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRePZscBBkKQHa5zlBLgjr-Hv0-c2LfoiPPUBNso6UbKA&s=10', JSON_ARRAY('nước', 'đặc sản', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún chả cá Đà Nẵng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Mì Quảng ếch Đà Nẵng', 'Mì Quảng sợi to ăn kèm ếch đồng um sả nghệ thấm vị, bánh tráng nướng và rau sống tươi.', 50000.00, 'lunch', 18, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRPdqdtdzsALNasfpldRzXJhVbCLiTs3BGNvy9HiVlu-w&s=10', JSON_ARRAY('đặc sản', 'đậm đà', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Mì Quảng ếch Đà Nẵng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh xèo vỏ Bình Định', 'Bánh xèo đúc khuôn nhỏ giòn rụm nhân tôm nhảy hoặc mực tươi, ăn kèm rau sống và nước mắm tỏi.', 40000.00, 'dinner', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRI2GxEVNt7kmk4aoBpwMxl7JJBNXX-zlsVOzYYozPL-g&s=10', JSON_ARRAY('đặc sản', 'giòn', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh xèo vỏ Bình Định');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún sứa Nha Trang', 'Nước dùng cá liệt trong veo ngọt thanh với miếng sứa giòn sần sật và chả cá hấp.', 45000.00, 'breakfast', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQyi7TITYYH4vv5SBpP90YvhCF4DRp3dDLk1-0eEMfHog&s=10', JSON_ARRAY('nước', 'thanh đạm', 'hải sản', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún sứa Nha Trang');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Nem nướng Ninh Hòa Nha Trang', 'Nem thịt nướng thơm phức cuốn bánh tráng chiên giòn, rau sống và sốt tương nếp béo bùi.', 55000.00, 'dinner', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRHAIaqt3dxKUaJeKbTcmpGtDsjWjJrX2aBL6hVc7_l7A&s=10', JSON_ARRAY('đặc sản', 'đậm đà', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Nem nướng Ninh Hòa Nha Trang');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh căn hải sản Phan Thiết', 'Bánh căn nướng khuôn đất nóng hổi nhân tôm mực tươi, chấm nước mắm cà chua xíu mại.', 40000.00, 'snack', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRZpun6Ie9m9NW-WAHQMf8ywBd-O4m1wCqnBhm4eXYDww&s=10', JSON_ARRAY('ăn vặt', 'nóng', 'hải sản', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh căn hải sản Phan Thiết');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh hỏi lòng heo Phú Yên', 'Bánh hỏi lá hẹ mềm mịn ăn kèm lòng heo luộc giòn ngọt, thịt ba chỉ và nước mắm nhĩ.', 45000.00, 'breakfast', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSL9RAIrfn8wgJ7BurCiEZQbnGLg6RmkIZSbN1FZ_lo_A&s=10', JSON_ARRAY('đặc sản', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh hỏi lòng heo Phú Yên');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cơm gà xé Phú Yên', 'Cơm dẻo nấu nước luộc gà ăn kèm thịt gà ta xé phay, hành tím ngâm chua và mắm tỏi ớt.', 45000.00, 'lunch', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS9tHwf8HPLAvPeEtsXgDTQMO17G_Ap6dTd8EKo7TBMTw&s=10', JSON_ARRAY('đặc sản', 'no lâu', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cơm gà xé Phú Yên');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Súp lươn cay Nghệ An & bánh mì', 'Thịt lươn đồng xào nghệ ớt cay nồng trong nước dùng sánh ngọt, ăn kèm bánh mì giòn.', 45000.00, 'breakfast', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTp8m0xyXK3IlMMcsuisNNGkVdnnJQpVuhZ7QEkG2AvJw&s=10', JSON_ARRAY('nóng', 'cay', 'đặc sản', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Súp lươn cay Nghệ An & bánh mì');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh bèo nóng chén Thanh Hóa', 'Bánh bèo hấp mềm phủ nhân tôm thịt xào hành phi, ăn kèm nước mắm chua ngọt ấm nóng.', 30000.00, 'snack', 10, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQ-24x9YnTTXLBCGELhLXhVGrsj0fBk6-CtNM7mamUnBQ&s=10', JSON_ARRAY('ăn vặt', 'nóng', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh bèo nóng chén Thanh Hóa');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cháo canh cá lóc Quảng Bình', 'Sợi bánh canh bột mì dai ngon nấu cùng cá lóc đồng chiên sơ, hành ngò thơm lừng.', 40000.00, 'breakfast', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTOIXCI5vuJcw7sueYN0ZrrbJo6_n0I_D8QebEopIsu2g&s=10', JSON_ARRAY('nước', 'nóng', 'đặc sản', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cháo canh cá lóc Quảng Bình');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh ướt lòng gà Đà Lạt', 'Bánh ướt mềm mướt trộn thịt gà xé phay, lòng gà luộc, hành phi và nước mắm chua ngọt.', 45000.00, 'lunch', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR8dzC0Lwet47HWOZQO8KMWw0zm5QcqMiHGQkPmNkwTBA&s=10', JSON_ARRAY('đặc sản', 'trộn', 'Tây Nguyên'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh ướt lòng gà Đà Lạt');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh mì xíu mại chén Đà Lạt', 'Chén nước dùng ngọt thanh với viên xíu mại thịt băm mềm mại, da heo và bánh mì nóng giòn.', 30000.00, 'breakfast', 10, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSPS7W5BcPTBdAkmlBf_xeT5Q4G6C1W1nQg06VAyMlIXg&s=10', JSON_ARRAY('nóng', 'nhanh', 'Tây Nguyên'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh mì xíu mại chén Đà Lạt');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh căn trứng cút Đà Lạt', 'Bánh căn nướng giòn vỏ nhân trứng cút béo bùi, chấm nước mắm hành mỡ và xíu mại nóng.', 35000.00, 'breakfast', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTJuF5zJ_sZY8gd2mcAdKfwcbv88HPA38twtiLaSAMvhg&s=10', JSON_ARRAY('nóng', 'đặc sản', 'Tây Nguyên'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh căn trứng cút Đà Lạt');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Phở khô Gia Lai (Phở hai tô)', 'Một tô bánh phở khô trộn thịt bằm hành phi đậm đà, kèm một tô nước dùng bò tái ngọt thanh.', 50000.00, 'breakfast', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTp3CCwaKyFr5BLS7RD7a9ZLRVZD2US8SzuE8mJtsyLzw&s=10', JSON_ARRAY('đặc sản', 'Tây Nguyên'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Phở khô Gia Lai (Phở hai tô)');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún đỏ Buôn Ma Thuột', 'Sợi bún to nhuộm màu điều đỏ bắt mắt ăn kèm riêu cua, trứng cút, chả viên và rau cần.', 35000.00, 'breakfast', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQTdV4-I75AbiId2DkEYzpJSxsTHjcXM_XjXV86glaP3Q&s=10', JSON_ARRAY('đặc sản', 'nước', 'Tây Nguyên'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún đỏ Buôn Ma Thuột');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Gỏi lá Kon Tum', 'Hơn 40 loại lá rừng ăn kèm thịt ba chỉ luộc, tôm rang và chén nước chấm bỗng rượu đặc trưng.', 75000.00, 'dinner', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRZJ8V_vzRAs6Y1x9cYqZoOaqJb1hMpbhHDiqRzuxgQFQ&s=10', JSON_ARRAY('đặc sản', 'healthy', 'Tây Nguyên'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Gỏi lá Kon Tum');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Kem bơ Đà Lạt', 'Bơ sáp Đà Lạt xay mịn béo ngậy phủ viên kem dừa mát lạnh và dừa khô giòn rụm.', 30000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT7nKHbYu-lSadmv0bSpcZzdb-pc18m3xADnjv6ADO1WA&s=10', JSON_ARRAY('tráng miệng', 'mát lạnh', 'Tây Nguyên'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Kem bơ Đà Lạt');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Sữa đậu nành nóng & bánh su kem', 'Ly sữa đậu nành nấu lá dứa nóng hổi thơm lừng ăn kèm bánh su kem nhân ngọt béo.', 20000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTuvnDQ9a8OUawZfnhUC6cvwpC7ZixpGkKDDySq_CzxgQ&s=10', JSON_ARRAY('đồ uống', 'nóng', 'Tây Nguyên'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Sữa đậu nành nóng & bánh su kem');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Chè bắp Cồn Hến', 'Chè nấu từ bắp non ngọt thanh quyện cùng nước cốt dừa béo nhẹ giải nhiệt ngày hè.', 20000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT1EnkKZ51SshDIHCD-_eyeT92fG3Z5yOG4VjLGwzwhig&s=10', JSON_ARRAY('tráng miệng', 'ngọt', 'miền Trung'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Chè bắp Cồn Hến');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Lẩu gà lá é Đà Lạt (1 người)', 'Nồi lẩu mini thơm nồng vị lá é, măng tươi giòn ngọt và thịt gà ta săn chắc.', 115000.00, 'dinner', 20, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTXz1xqmbhrVGNorBv3r0y_CxzCSrH6Cus22LZol5vJWQ&s=10', JSON_ARRAY('nóng', 'nước', 'đặc sản', 'Tây Nguyên'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Lẩu gà lá é Đà Lạt (1 người)');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Hủ tiếu Mỹ Tho', 'Sợi hủ tiếu dai đặc trưng chan nước dùng xương ninh, tôm tươi, thịt xá xíu, tim gan heo.', 50000.00, 'breakfast', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRmhYUFrfw9AoqNR5cWDdOWGPDo7exM6r_f7TTqLunsNQ&s=10', JSON_ARRAY('nước', 'đặc sản', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Hủ tiếu Mỹ Tho');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Hủ tiếu Sa Đéc', 'Sợi hủ tiếu bột gạo Sa Đéc trắng mềm không chua, ăn cùng nước dùng ngọt thanh và thịt bằm.', 45000.00, 'breakfast', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSkKPUJv6l6-NsT-ZLXLiRQ4_L-rmpQwuerch-ptdPlCA&s=10', JSON_ARRAY('nước', 'đặc sản', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Hủ tiếu Sa Đéc');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Hủ tiếu bò kho bánh mì', 'Thịt bò nạm gân hầm mềm nhừ trong nước sốt ngũ vị hương cà rốt thơm lừng, ăn kèm bánh mì.', 50000.00, 'breakfast', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT31jcxkuLycmhE2MtPKQ73Fu5OXjla19RyowrslVZ03g&s=10', JSON_ARRAY('nóng', 'no lâu', 'đậm đà', 'miền Nam'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Hủ tiếu bò kho bánh mì');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún mắm miền Tây', 'Nước dùng nấu từ mắm cá linh đậm đà với tôm sú, mực tươi, heo quay giòn bì và rau đắng.', 65000.00, 'lunch', 20, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSs57DDOX1AmiuQmJ5UEW4KpGPOuCqcgVgxOHVazSUMEQ&s=10', JSON_ARRAY('nước', 'đặc sản', 'hải sản', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún mắm miền Tây');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún nước lèo Sóc Trăng', 'Nước dùng mắm bò hóc thơm mùi sả và ngải bún, ăn kèm cá lóc đồng, tôm tươi và heo quay.', 50000.00, 'lunch', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTNHTffUIWbkt6Ctl9Y0OZLRRn5XspDjVA0Lro3rvw8ag&s=10', JSON_ARRAY('nước', 'đặc sản', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún nước lèo Sóc Trăng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh canh Trảng Bàng', 'Sợi bánh canh bột gạo mềm dai chan nước dùng xương hầm trong veo, ăn kèm thịt chân giò luộc.', 55000.00, 'lunch', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT16lVgUmR9ZgXEDVDd_d2ule3CT4dgFNUXwvbE6D4LOg&s=10', JSON_ARRAY('nước', 'đặc sản', 'miền Nam'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh canh Trảng Bàng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh tằm bì nước cốt dừa', 'Sợi bánh tằm dẻo mềm trộn bì heo thính gạo thơm, chan nước cốt dừa béo ngậy và mắm ngọt.', 35000.00, 'snack', 10, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQaydqBVMy0MGIJYqYsqW_ZzRaOS-A3tn8Hg4gAQyB68w&s=10', JSON_ARRAY('ăn vặt', 'đặc sản', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh tằm bì nước cốt dừa');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh cống Sóc Trăng', 'Bánh chiên giòn rụm từ bột gạo, đậu xanh, thịt băm và tôm nguyên con ăn kèm rau sống.', 35000.00, 'snack', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcStN0M8lCVnsztqgMRNzXaJ3L5qisXqxp33J2HvapSoAQ&s=10', JSON_ARRAY('ăn vặt', 'giòn', 'đặc sản', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh cống Sóc Trăng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cơm tấm sườn bì chả trứng hấp', 'Đĩa cơm tấm Sài Gòn chuẩn vị với sườn cốt lết nướng than, bì thính, chả trứng hấp và đồ chua.', 55000.00, 'lunch', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSNcxpaaGigVTtk4cVQ6cwqLJ2x5z4rtCLOy1laPaiWXg&s=10', JSON_ARRAY('no lâu', 'đậm đà', 'miền Nam'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cơm tấm sườn bì chả trứng hấp');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cơm chiên Dương Châu', 'Cơm chiên hạt tơi vàng ươm cùng lạp xưởng, tôm sú, trứng gà, đậu Hà Lan và cà rốt.', 50000.00, 'lunch', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTLM7_FD8_GfDpVNggq5u4-osfnFbiDlmaNEb1asi4HrQ&s=10', JSON_ARRAY('no lâu', 'nhanh', 'miền Nam'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cơm chiên Dương Châu');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cơm gà Hải Nam Sài Gòn', 'Cơm nấu mỡ gà thơm béo ăn kèm gà luộc da giòn mềm mọng, sốt gừng hành và canh cải.', 55000.00, 'lunch', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRSleif99VyCQyXBnbOHFElrEoqbW8Z7u3HTadiKSGhiw&s=10', JSON_ARRAY('no lâu', 'thanh đạm', 'miền Nam'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cơm gà Hải Nam Sài Gòn');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh mì phá lấu bò Sài Gòn', 'Lòng bò nấu nước cốt dừa và ngũ vị hương béo thơm đậm đà, chấm kèm bánh mì nóng giòn.', 35000.00, 'snack', 10, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQ8TBLaw8MSe9n4urfNp4Sb_7TT3fhgw6snll2qwhpcQQ&s=10', JSON_ARRAY('ăn vặt', 'đặc sản', 'miền Nam'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh mì phá lấu bò Sài Gòn');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bò né 3 ngon bánh mì', 'Chảo gang xèo xèo với thịt bò bít tết mềm ngọt, trứng ốp la, pate, xúc xích và xà lách.', 60000.00, 'breakfast', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTZ9sbwQMjUOFHYAiU54Sm_DZE6NRU6I3j22TD8sAJKww&s=10', JSON_ARRAY('nóng', 'no lâu', 'miền Nam'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bò né 3 ngon bánh mì');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún kèn Hà Tiên', 'Nước dùng nấu từ cá nhồng hoặc cá lóc giã nhuyễn với nước cốt dừa, sả ớt béo thơm lạ miệng.', 40000.00, 'breakfast', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQuy8aX8IajDsGtb6KAHmCCiekaFEXZBE44lOg_E8Ldig&s=10', JSON_ARRAY('nước', 'đặc sản', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún kèn Hà Tiên');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh canh cá lóc bột xắt', 'Sợi bánh canh xắt tay mềm dẻo nấu cùng cá lóc đồng chắc thịt và hành phi thơm phức.', 40000.00, 'dinner', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQmjRQaaN3X7SMI2yj8j9d5CoWcrOFBKmiw5buL5yGuVg&s=10', JSON_ARRAY('nước', 'nóng', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh canh cá lóc bột xắt');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cá tai tượng chiên xù cuốn bánh tráng', 'Cá tai tượng chiên xù vảy giòn rụm cuốn bánh tráng, bún tươi, rau sống chấm mắm nêm.', 130000.00, 'dinner', 25, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRDruCULEIfi4tyk5l5UaWxGJUBErTWsRr4QftBmYoL6w&s=10', JSON_ARRAY('đặc sản', 'giòn', 'nhóm bạn', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cá tai tượng chiên xù cuốn bánh tráng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Canh chua cá bông lau & cơm trắng', 'Canh chua miền Tây nấu bạc hà, đậu bắp, thơm, cà chua cùng cá bông lau béo ngọt.', 60000.00, 'lunch', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcStGVJqnpXmeha7DwZgZ-yLIm5-HIdhhOEbASSmB4pxVw&s=10', JSON_ARRAY('cơm nhà', 'thanh đạm', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Canh chua cá bông lau & cơm trắng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Tép rang dừa & cơm trắng', 'Tép đồng rang săn chắc cùng nước cốt dừa béo ngậy mặn ngọt đưa cơm chuẩn vị miền Tây.', 50000.00, 'lunch', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSXOHHWK8d50POxu-cBXfEr0_RDGM0abTyXIbFRMsEZfQ&s=10', JSON_ARRAY('cơm nhà', 'đậm đà', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Tép rang dừa & cơm trắng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bò bía Sài Gòn', 'Bánh tráng mềm cuốn củ sắn xào tôm khô, lạp xưởng, trứng tráng thái sợi chấm tương đen.', 25000.00, 'snack', 8, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR3xw_ttneXQ7y7F-x-Fa49cCrTewAn8gpnd1aWnI4E5Q&s=10', JSON_ARRAY('ăn vặt', 'thanh đạm', 'miền Nam'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bò bía Sài Gòn');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Súp cua trứng bắc thảo', 'Súp cua sánh mịn với thịt cua xé, trứng cút, trứng bắc thảo béo bùi và ngò rí thơm.', 35000.00, 'snack', 10, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQU5lBkaclX-nniu_CHZ8czPzA8tOYHea0yR2MrOsDQ7w&s=10', JSON_ARRAY('ăn vặt', 'nóng', 'bổ dưỡng', 'miền Nam'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Súp cua trứng bắc thảo');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh tráng cuốn sốt me bơ', 'Bánh tráng dẻo cuốn trứng cút, khô bò, hành phi chấm sốt me chua ngọt và bơ trứng béo ngậy.', 25000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTMji3E9SbGCWO_OAQil4I3OAS325nZuCEU7IGfEOMoFg&s=10', JSON_ARRAY('ăn vặt', 'nhanh', 'miền Nam'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh tráng cuốn sốt me bơ');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Chè khúc bạch hạnh nhân', 'Những viên khúc bạch phô mai mềm mịn ngập trong nước đường nhãn nhục thanh mát và hạnh nhân lát.', 35000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTZVFFOtd9JjPgvu2HqMbrgx_jERUJF1ShERq3nYdcMpg&s=10', JSON_ARRAY('tráng miệng', 'mát lạnh', 'miền Nam'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Chè khúc bạch hạnh nhân');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Chè thưng miền Tây', 'Chè nấu từ đậu xanh, khoai môn, nấm mèo, bột báng hòa quyện nước cốt dừa béo thơm.', 22000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTgxpfYnKu4UyWT4iCLm-LhhYnYP08JF09cDJLXvK73rw&s=10', JSON_ARRAY('tráng miệng', 'ngọt', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Chè thưng miền Tây');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh chuối nướng nước cốt dừa', 'Bánh chuối xiêm nướng vàng thơm phức chan nước cốt dừa sánh mịn và đậu phộng rang.', 25000.00, 'snack', 8, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSvN8aZQAxlEzPv63CfOhUNPUdxhd3HfygfeWNiR-q4UQ&s=10', JSON_ARRAY('tráng miệng', 'ngọt', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh chuối nướng nước cốt dừa');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Hủ tiếu gõ sa tế cay', 'Hủ tiếu nước dùng thanh ngọt thêm sa tế ớt sả cay nồng, thịt nạc thái mỏng và bò viên.', 35000.00, 'dinner', 10, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTGkb6kpp_UfZ40AhFpA6LjK1Tj2t2KSYiSMQZvQXYVkQ&s=10', JSON_ARRAY('nước', 'cay', 'tiết kiệm', 'miền Nam'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Hủ tiếu gõ sa tế cay');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Cơm tấm bì tàu hũ ky chay', 'Cơm tấm dẻo ăn kèm bì chay trộn thính, tàu hũ ky chiên giòn, chả chay và nước mắm chay.', 35000.00, 'lunch', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQDhm3dEmNN_W0yKAXzahnTw5SeC3M_3RNtiDzAUMPi9A&s=10', JSON_ARRAY('chay', 'thanh đạm', 'miền Nam'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Cơm tấm bì tàu hũ ky chay');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bún xào chay thập cẩm', 'Bún tươi xào cùng đậu hũ chiên, nấm hương, cà rốt, cải ngọt thấm gia vị chay thanh đạm.', 35000.00, 'dinner', 12, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSzJ_RGkDA61AL8lsFWNyJKF43Z1Dv5cmN3-_37Uqql4w&s=10', JSON_ARRAY('chay', 'thanh đạm', 'ít dầu mỡ'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bún xào chay thập cẩm');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Gỏi ngó sen tôm thịt', 'Ngó sen giòn sần sật trộn tôm sú luộc, thịt ba chỉ, đậu phộng rang và bánh phồng tôm giòn.', 65000.00, 'dinner', 15, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSWkG0Wfj7I8osa4-OrAnVRCr0lwfG_6GxkHQmSJHs3FQ&s=10', JSON_ARRAY('thanh đạm', 'đặc sản', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Gỏi ngó sen tôm thịt');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bánh pía sầu riêng trứng muối', 'Bánh ngàn lớp mềm mịn nhân đậu xanh sầu riêng thơm lừng hòa quyện trứng muối mặn bùi.', 30000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSre8UGEMQR5kCqmvubUA5l7QLc9k2pFSiF4vnQq4KBAQ&s=10', JSON_ARRAY('tráng miệng', 'đặc sản', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bánh pía sầu riêng trứng muối');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Bạc xỉu đá Sài Gòn', 'Sữa tươi kết hợp sữa đặc ngọt ngào điểm thêm chút cà phê phin thơm dịu nhẹ nhàng.', 28000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRTfYjaa91B6yxNgEHODAckMcA3CX1WMDrG18BMGqMezA&s=10', JSON_ARRAY('đồ uống', 'ngọt', 'miền Nam'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Bạc xỉu đá Sài Gòn');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Nước mía sầu riêng', 'Nước mía ép tươi ngọt mát hòa quyện cùng múi sầu riêng xay béo ngậy đặc trưng miền Nam.', 25000.00, 'snack', 5, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSC7BgYveUTKi7JiZo9arn1DgUvGAk3fEmjqmW33VVPEQ&s=10', JSON_ARRAY('đồ uống', 'mát lạnh', 'miền Nam'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Nước mía sầu riêng');

INSERT INTO foods (name, description, price, meal_type, prep_time, image_url, tags, is_active)
SELECT 'Lẩu mắm miền Tây (1 người)', 'Nồi lẩu mini đậm hương mắm cá linh cùng cá basa, tôm sú, mực tươi và hơn 10 loại rau đồng.', 125000.00, 'dinner', 20, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQOT_PliSAHRg217FKoquQBotzHn6wRSkFvtv0jsfjHTQ&s=10', JSON_ARRAY('nóng', 'nước', 'đặc sản', 'miền Tây'), 1
WHERE NOT EXISTS (SELECT 1 FROM foods f WHERE f.name = 'Lẩu mắm miền Tây (1 người)');

-- ---------------------------------------------------------------------
-- 3. Seed food_ingredients (tra cứu theo tên để không phụ thuộc ID)
-- ---------------------------------------------------------------------
INSERT IGNORE INTO food_ingredients (food_id, ingredients_id)
SELECT f.id, i.id
FROM foods f
JOIN ingredients i ON (
    (f.name = 'Phở bò tái' AND i.name IN ('Bánh phở', 'Thịt bò', 'Hành lá'))
    OR (f.name = 'Bánh mì thịt đặc biệt' AND i.name IN ('Bánh mì', 'Thịt nguội', 'Pate', 'Rau sống'))
    OR (f.name = 'Bún chả Hà Nội' AND i.name IN ('Bún tươi', 'Thịt heo nướng', 'Rau sống'))
    OR (f.name = 'Cơm tấm sườn bì chả' AND i.name IN ('Cơm tấm', 'Sườn nướng', 'Trứng ốp la', 'Hành lá'))
    OR (f.name = 'Cơm chiên đậu hũ nấm' AND i.name IN ('Cơm tấm', 'Đậu hũ', 'Nấm hương', 'Hành lá'))
    OR (f.name = 'Mì Quảng tôm thịt' AND i.name IN ('Mì Quảng', 'Tôm sú', 'Thịt gà', 'Đậu phộng', 'Rau sống'))
    OR (f.name = 'Bún thái hải sản cay' AND i.name IN ('Bún tươi', 'Tôm sú', 'Hải sản', 'Sả ớt'))
    OR (f.name = 'Gỏi cuốn tôm thịt' AND i.name IN ('Bún tươi', 'Tôm sú', 'Rau sống', 'Đậu phộng'))
    OR (f.name = 'Bún thang Hà Nội' AND i.name IN ('Bún tươi', 'Thịt gà', 'Trứng gà', 'Giò lụa', 'Nấm hương', 'Hành lá'))
    OR (f.name = 'Phở cuốn Ngũ Xã' AND i.name IN ('Bánh phở', 'Thịt bò', 'Rau sống'))
    OR (f.name = 'Bún ốc nguội Hà Nội' AND i.name IN ('Bún tươi', 'Ốc nhồi', 'Cà chua', 'Rau sống'))
    OR (f.name = 'Xôi chả mực Hạ Long' AND i.name IN ('Xôi nếp', 'Chả mực', 'Hành phi'))
    OR (f.name = 'Bánh cuốn chả mực Quảng Ninh' AND i.name IN ('Bánh cuốn', 'Chả mực', 'Thịt băm', 'Mộc nhĩ'))
    OR (f.name = 'Bún cá cay Hải Phòng' AND i.name IN ('Bún tươi', 'Cá thu', 'Chả cá', 'Cà chua', 'Hành lá'))
    OR (f.name = 'Bánh mì que cay Hải Phòng' AND i.name IN ('Bánh mì', 'Pate'))
    OR (f.name = 'Bún chả chấm Hà Nam' AND i.name IN ('Bún tươi', 'Thịt heo nướng', 'Rau sống'))
    OR (f.name = 'Cơm cháy chà bông Ninh Bình' AND i.name IN ('Cơm tấm', 'Ruốc thịt', 'Hành lá'))
    OR (f.name = 'Miến lươn giòn Nghệ An' AND i.name IN ('Miến dong', 'Lươn đồng', 'Hành phi', 'Rau sống'))
    OR (f.name = 'Phở chua Lạng Sơn' AND i.name IN ('Bánh phở', 'Thịt heo nướng', 'Lạp xưởng', 'Đậu phộng'))
    OR (f.name = 'Khâu nhục Lạng Sơn' AND i.name IN ('Thịt kho tàu', 'Hành lá'))
    OR (f.name = 'Cơm lam gà nướng Tây Bắc' AND i.name IN ('Xôi nếp', 'Thịt gà', 'Sả ớt'))
    OR (f.name = 'Thắng cố ngựa Bắc Hà' AND i.name IN ('Thịt ngựa', 'Sả ớt', 'Rau sống'))
    OR (f.name = 'Bánh cuốn trứng Cao Bằng' AND i.name IN ('Bánh cuốn', 'Trứng gà', 'Hành lá'))
    OR (f.name = 'Phở vịt quay Cao Bằng' AND i.name IN ('Bánh phở', 'Thịt vịt', 'Hành lá'))
    OR (f.name = 'Cháo ấu tẩu Hà Giang' AND i.name IN ('Cháo trắng', 'Chân giò', 'Thịt băm', 'Trứng gà'))
    OR (f.name = 'Bánh đúc nóng Hà Nội' AND i.name IN ('Bột gạo', 'Thịt băm', 'Mộc nhĩ', 'Hành phi'))
    OR (f.name = 'Nộm bò khô hoàn kiếm' AND i.name IN ('Khô bò', 'Đậu phộng', 'Rau sống'))
    OR (f.name = 'Bánh giò nóng chả cốm' AND i.name IN ('Bột gạo', 'Thịt băm', 'Mộc nhĩ', 'Chả cốm'))
    OR (f.name = 'Bún mọc dọc mùng' AND i.name IN ('Bún tươi', 'Sườn non', 'Nấm hương', 'Hành lá'))
    OR (f.name = 'Cá kho làng Vũ Đại & cơm trắng' AND i.name IN ('Cơm tấm', 'Cá kho tộ', 'Hành lá'))
    OR (f.name = 'Bánh tôm Hồ Tây' AND i.name IN ('Tôm sú', 'Bột gạo', 'Rau sống'))
    OR (f.name = 'Chè lam Phủ Quảng' AND i.name IN ('Đậu phộng', 'Gừng tươi'))
    OR (f.name = 'Tào phớ nước đường hoa nhài' AND i.name IN ('Đậu hũ', 'Trân châu đen'))
    OR (f.name = 'Bún ngan chặt Hà Nội' AND i.name IN ('Bún tươi', 'Thịt vịt', 'Măng tươi', 'Hành lá'))
    OR (f.name = 'Xôi khúc nóng Hà Nội' AND i.name IN ('Xôi nếp', 'Thịt kho tàu', 'Hành phi'))
    OR (f.name = 'Bún giả cầy chân giò' AND i.name IN ('Bún tươi', 'Chân giò', 'Mắm tôm', 'Rau sống'))
    OR (f.name = 'Bánh gai Tứ Trụ' AND i.name IN ('Bột gạo', 'Nước cốt dừa'))
    OR (f.name = 'Sữa chua nếp cẩm' AND i.name IN ('Xôi nếp', 'Sữa đặc'))
    OR (f.name = 'Bánh cuốn Phủ Lý chả nướng' AND i.name IN ('Bánh cuốn', 'Thịt heo nướng', 'Hành phi', 'Rau sống'))
    OR (f.name = 'Lẩu riêu cua bắp bò sườn sụn (1 người)' AND i.name IN ('Cua đồng', 'Thịt bò', 'Sườn non', 'Đậu hũ', 'Rau sống'))
    OR (f.name = 'Nem chua rán phố cổ' AND i.name IN ('Thịt băm'))
    OR (f.name = 'Bánh rán mặn nhân thịt' AND i.name IN ('Bột gạo', 'Thịt băm', 'Mộc nhĩ'))
    OR (f.name = 'Trà chanh giã tay Hà Nội' AND i.name IN ('Trà đào'))
    OR (f.name = 'Cơm hến Huế' AND i.name IN ('Cơm tấm', 'Hến xào', 'Đậu phộng', 'Rau sống'))
    OR (f.name = 'Bún hến Vĩ Dạ' AND i.name IN ('Bún tươi', 'Hến xào', 'Đậu phộng', 'Rau sống'))
    OR (f.name = 'Bánh bèo chén Huế' AND i.name IN ('Bột gạo', 'Tôm sú', 'Hành phi'))
    OR (f.name = 'Bánh bột lọc trần nhân tôm thịt' AND i.name IN ('Tôm sú', 'Thịt kho tàu', 'Hành phi'))
    OR (f.name = 'Bánh nậm Huế gói lá dong' AND i.name IN ('Bột gạo', 'Tôm sú', 'Thịt băm'))
    OR (f.name = 'Bánh khoái Thượng Tứ' AND i.name IN ('Bột gạo', 'Tôm sú', 'Giá đỗ', 'Đậu phộng', 'Rau sống'))
    OR (f.name = 'Bánh canh Nam Phổ Huế' AND i.name IN ('Bánh canh', 'Tôm sú', 'Cua đồng', 'Hành lá'))
    OR (f.name = 'Cao lầu Hội An' AND i.name IN ('Mì Quảng', 'Thịt heo nướng', 'Rau sống'))
    OR (f.name = 'Cơm gà Hội An' AND i.name IN ('Cơm tấm', 'Thịt gà', 'Rau sống'))
    OR (f.name = 'Bánh mì Phượng Hội An' AND i.name IN ('Bánh mì', 'Thịt nguội', 'Pate', 'Chả lụa', 'Rau sống'))
    OR (f.name = 'Bánh tráng cuốn thịt heo Đà Nẵng' AND i.name IN ('Bánh tráng', 'Thịt kho tàu', 'Rau sống'))
    OR (f.name = 'Bún mắm nêm thịt quay Đà Nẵng' AND i.name IN ('Bún tươi', 'Thịt heo nướng', 'Đậu phộng', 'Rau sống'))
    OR (f.name = 'Bún chả cá Đà Nẵng' AND i.name IN ('Bún tươi', 'Chả cá', 'Cà chua', 'Rau sống'))
    OR (f.name = 'Mì Quảng ếch Đà Nẵng' AND i.name IN ('Mì Quảng', 'Thịt ếch', 'Sả ớt', 'Đậu phộng', 'Rau sống'))
    OR (f.name = 'Bánh xèo vỏ Bình Định' AND i.name IN ('Bánh xèo', 'Tôm sú', 'Giá đỗ', 'Rau sống'))
    OR (f.name = 'Bún sứa Nha Trang' AND i.name IN ('Bún tươi', 'Sứa biển', 'Chả cá', 'Hành lá'))
    OR (f.name = 'Nem nướng Ninh Hòa Nha Trang' AND i.name IN ('Thịt heo nướng', 'Bánh tráng', 'Rau sống', 'Đậu phộng'))
    OR (f.name = 'Bánh căn hải sản Phan Thiết' AND i.name IN ('Bột gạo', 'Tôm sú', 'Hải sản', 'Hành lá'))
    OR (f.name = 'Bánh hỏi lòng heo Phú Yên' AND i.name IN ('Bún tươi', 'Thịt kho tàu', 'Hành lá', 'Rau sống'))
    OR (f.name = 'Cơm gà xé Phú Yên' AND i.name IN ('Cơm tấm', 'Thịt gà', 'Rau sống'))
    OR (f.name = 'Súp lươn cay Nghệ An & bánh mì' AND i.name IN ('Lươn đồng', 'Bánh mì', 'Sả ớt', 'Hành lá'))
    OR (f.name = 'Bánh bèo nóng chén Thanh Hóa' AND i.name IN ('Bột gạo', 'Tôm sú', 'Thịt băm', 'Hành phi'))
    OR (f.name = 'Cháo canh cá lóc Quảng Bình' AND i.name IN ('Bánh canh', 'Cá lóc', 'Hành lá'))
    OR (f.name = 'Bánh ướt lòng gà Đà Lạt' AND i.name IN ('Bánh cuốn', 'Thịt gà', 'Hành phi', 'Rau sống'))
    OR (f.name = 'Bánh mì xíu mại chén Đà Lạt' AND i.name IN ('Bánh mì', 'Thịt băm', 'Hành lá'))
    OR (f.name = 'Bánh căn trứng cút Đà Lạt' AND i.name IN ('Bột gạo', 'Trứng cút', 'Hành lá'))
    OR (f.name = 'Phở khô Gia Lai (Phở hai tô)' AND i.name IN ('Bánh phở', 'Thịt băm', 'Thịt bò', 'Hành phi'))
    OR (f.name = 'Bún đỏ Buôn Ma Thuột' AND i.name IN ('Bún tươi', 'Cua đồng', 'Trứng cút', 'Rau sống'))
    OR (f.name = 'Gỏi lá Kon Tum' AND i.name IN ('Rau sống', 'Tôm sú', 'Thịt kho tàu'))
    OR (f.name = 'Kem bơ Đà Lạt' AND i.name IN ('Bơ tươi', 'Nước cốt dừa', 'Sữa đặc'))
    OR (f.name = 'Sữa đậu nành nóng & bánh su kem' AND i.name IN ('Đậu hũ', 'Sữa đặc'))
    OR (f.name = 'Chè bắp Cồn Hến' AND i.name IN ('Nước cốt dừa'))
    OR (f.name = 'Lẩu gà lá é Đà Lạt (1 người)' AND i.name IN ('Thịt gà', 'Măng tươi', 'Nấm hương', 'Sả ớt'))
    OR (f.name = 'Hủ tiếu Mỹ Tho' AND i.name IN ('Hủ tiếu', 'Tôm sú', 'Tim heo', 'Gan heo', 'Hành lá'))
    OR (f.name = 'Hủ tiếu Sa Đéc' AND i.name IN ('Hủ tiếu', 'Thịt băm', 'Tôm sú', 'Hành lá'))
    OR (f.name = 'Hủ tiếu bò kho bánh mì' AND i.name IN ('Thịt bò', 'Bánh mì', 'Sả ớt', 'Hành lá'))
    OR (f.name = 'Bún mắm miền Tây' AND i.name IN ('Bún tươi', 'Tôm sú', 'Hải sản', 'Thịt heo nướng', 'Rau sống'))
    OR (f.name = 'Bún nước lèo Sóc Trăng' AND i.name IN ('Bún tươi', 'Cá lóc', 'Tôm sú', 'Rau sống'))
    OR (f.name = 'Bánh canh Trảng Bàng' AND i.name IN ('Bánh canh', 'Chân giò', 'Hành lá', 'Rau sống'))
    OR (f.name = 'Bánh tằm bì nước cốt dừa' AND i.name IN ('Bột gạo', 'Nước cốt dừa', 'Rau sống'))
    OR (f.name = 'Bánh cống Sóc Trăng' AND i.name IN ('Bột gạo', 'Tôm sú', 'Thịt băm', 'Rau sống'))
    OR (f.name = 'Cơm tấm sườn bì chả trứng hấp' AND i.name IN ('Cơm tấm', 'Sườn nướng', 'Trứng gà', 'Hành lá'))
    OR (f.name = 'Cơm chiên Dương Châu' AND i.name IN ('Cơm tấm', 'Lạp xưởng', 'Tôm sú', 'Trứng gà', 'Hành lá'))
    OR (f.name = 'Cơm gà Hải Nam Sài Gòn' AND i.name IN ('Cơm tấm', 'Thịt gà', 'Gừng tươi', 'Hành lá'))
    OR (f.name = 'Bánh mì phá lấu bò Sài Gòn' AND i.name IN ('Bánh mì', 'Thịt bò', 'Nước cốt dừa'))
    OR (f.name = 'Bò né 3 ngon bánh mì' AND i.name IN ('Thịt bò', 'Trứng ốp la', 'Pate', 'Xúc xích', 'Bánh mì'))
    OR (f.name = 'Bún kèn Hà Tiên' AND i.name IN ('Bún tươi', 'Cá lóc', 'Nước cốt dừa', 'Sả ớt', 'Rau sống'))
    OR (f.name = 'Bánh canh cá lóc bột xắt' AND i.name IN ('Bánh canh', 'Cá lóc', 'Hành phi', 'Hành lá'))
    OR (f.name = 'Cá tai tượng chiên xù cuốn bánh tráng' AND i.name IN ('Cá lóc', 'Bánh tráng', 'Bún tươi', 'Rau sống'))
    OR (f.name = 'Canh chua cá bông lau & cơm trắng' AND i.name IN ('Cơm tấm', 'Cá lóc', 'Cà chua', 'Giá đỗ'))
    OR (f.name = 'Tép rang dừa & cơm trắng' AND i.name IN ('Cơm tấm', 'Tôm sú', 'Nước cốt dừa', 'Hành lá'))
    OR (f.name = 'Bò bía Sài Gòn' AND i.name IN ('Bánh tráng', 'Lạp xưởng', 'Trứng gà', 'Đậu phộng'))
    OR (f.name = 'Súp cua trứng bắc thảo' AND i.name IN ('Cua đồng', 'Trứng bắc thảo', 'Trứng cút', 'Hành lá'))
    OR (f.name = 'Bánh tráng cuốn sốt me bơ' AND i.name IN ('Bánh tráng', 'Trứng cút', 'Khô bò', 'Hành phi'))
    OR (f.name = 'Chè khúc bạch hạnh nhân' AND i.name IN ('Phô mai', 'Sữa đặc'))
    OR (f.name = 'Chè thưng miền Tây' AND i.name IN ('Chè đậu xanh', 'Nước cốt dừa', 'Đậu phộng'))
    OR (f.name = 'Bánh chuối nướng nước cốt dừa' AND i.name IN ('Nước cốt dừa', 'Đậu phộng'))
    OR (f.name = 'Hủ tiếu gõ sa tế cay' AND i.name IN ('Hủ tiếu', 'Thịt bò', 'Sả ớt', 'Hành lá'))
    OR (f.name = 'Cơm tấm bì tàu hũ ky chay' AND i.name IN ('Cơm tấm', 'Đậu hũ', 'Hành lá'))
    OR (f.name = 'Bún xào chay thập cẩm' AND i.name IN ('Bún tươi', 'Đậu hũ', 'Nấm hương', 'Rau sống'))
    OR (f.name = 'Gỏi ngó sen tôm thịt' AND i.name IN ('Tôm sú', 'Thịt kho tàu', 'Đậu phộng', 'Rau sống'))
    OR (f.name = 'Bánh pía sầu riêng trứng muối' AND i.name IN ('Bột gạo', 'Trứng vịt'))
    OR (f.name = 'Bạc xỉu đá Sài Gòn' AND i.name IN ('Cà phê', 'Sữa đặc'))
    OR (f.name = 'Nước mía sầu riêng' AND i.name IN ('Nước cốt dừa'))
    OR (f.name = 'Lẩu mắm miền Tây (1 người)' AND i.name IN ('Tôm sú', 'Hải sản', 'Cá lóc', 'Rau sống'))
);
