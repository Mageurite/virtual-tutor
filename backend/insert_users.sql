-- 首先检查是否已有这些用户
SELECT COUNT(*) FROM user WHERE email IN ('a', 'b');

-- 如果不存在，则插入tutor用户
INSERT OR IGNORE INTO user (email, password_hash, role, status, created_at, last_login)
VALUES ('a', '$pbkdf2-sha256$29000$test_hash_for_a$test_value', 'tutor', 'active', datetime('now'), datetime('now'));

-- 插入对应的UserProfile
INSERT OR IGNORE INTO user_profile (user_id, username, full_name, bio, created_at, updated_at)
SELECT id, 'a', 'Tutor A', 'Test tutor account', datetime('now'), datetime('now')
FROM user WHERE email = 'a';

-- 如果不存在，则插入student用户
INSERT OR IGNORE INTO user (email, password_hash, role, status, created_at, last_login)
VALUES ('b', '$pbkdf2-sha256$29000$test_hash_for_b$test_value', 'student', 'active', datetime('now'), datetime('now'));

-- 插入对应的UserProfile
INSERT OR IGNORE INTO user_profile (user_id, username, full_name, bio, created_at, updated_at)
SELECT id, 'b', 'Student B', 'Test student account', datetime('now'), datetime('now')
FROM user WHERE email = 'b';

-- 查询插入的结果
SELECT u.id, u.email, u.role, p.username
FROM user u
JOIN user_profile p ON u.id = p.user_id
WHERE u.email IN ('a', 'b');