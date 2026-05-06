PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS point_transactions;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS time_slots;
DROP TABLE IF EXISTS tiers;
DROP TABLE IF EXISTS user_rewards;
DROP TABLE IF EXISTS rewards;
DROP TABLE IF EXISTS activity_logs;
DROP TABLE IF EXISTS ai_logs;
DROP TABLE IF EXISTS chat_memory;
DROP TABLE IF EXISTS event_participants;
DROP TABLE IF EXISTS events;
DROP TABLE IF EXISTS challenge_participants;
DROP TABLE IF EXISTS challenges;
DROP TABLE IF EXISTS user_missions;
DROP TABLE IF EXISTS missions;
DROP TABLE IF EXISTS group_members;
DROP TABLE IF EXISTS groups;
DROP TABLE IF EXISTS friends;
DROP TABLE IF EXISTS gym_activities;
DROP TABLE IF EXISTS activities;
DROP TABLE IF EXISTS user_preferences;
DROP TABLE IF EXISTS gyms;
DROP TABLE IF EXISTS user_profiles;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE user_profiles (
    user_id INTEGER PRIMARY KEY,
    name TEXT,
    age INTEGER,
    gender TEXT,
    energy_level TEXT DEFAULT 'medium',
    stress_level TEXT DEFAULT 'medium',
    mood TEXT,
    goal TEXT DEFAULT 'movement',
    fitness_level TEXT,
    available_time INTEGER DEFAULT 30,
    preferred_time TEXT,
    location_type TEXT DEFAULT 'home',
    location_label TEXT,
    preferred_activities TEXT,
    onboarding_step TEXT DEFAULT 'welcome_1',
    onboarding_completed BOOLEAN DEFAULT 0,
    permissions_map BOOLEAN DEFAULT 0,
    permissions_notifications BOOLEAN DEFAULT 0,
    commitment_signed BOOLEAN DEFAULT 0,
    latitude REAL,
    longitude REAL,
    indoor_preference BOOLEAN DEFAULT 1,
    social_preference TEXT,
    avatar_style TEXT NOT NULL DEFAULT 'spark',
    avatar_color TEXT NOT NULL DEFAULT 'ruby',
    avatar_accessory TEXT NOT NULL DEFAULT 'bolt',
    avatar_skin_tone TEXT NOT NULL DEFAULT 'warm',
    avatar_hair_style TEXT NOT NULL DEFAULT 'soft_bob',
    avatar_hair_color TEXT NOT NULL DEFAULT 'dark',
    avatar_eye_style TEXT NOT NULL DEFAULT 'soft',
    avatar_eyewear TEXT NOT NULL DEFAULT 'none',
    avatar_background TEXT NOT NULL DEFAULT 'sunrise',
    avatar_motto TEXT,
    last_active DATETIME,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE user_preferences (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    preferred_intensity TEXT,
    preferred_duration INTEGER,
    preferred_activity_type TEXT,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE gyms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE,
    password TEXT,
    address TEXT,
    city TEXT,
    latitude REAL,
    longitude REAL,
    owner_id INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(owner_id) REFERENCES users(id)
);

CREATE TABLE activities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    goal TEXT NOT NULL,
    intensity TEXT NOT NULL,
    duration INTEGER NOT NULL,
    location_type TEXT NOT NULL,
    equipment_required TEXT,
    min_energy TEXT,
    max_stress TEXT,
    is_social BOOLEAN DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE gym_activities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    gym_id INTEGER NOT NULL,
    activity_id INTEGER NOT NULL,
    FOREIGN KEY(gym_id) REFERENCES gyms(id) ON DELETE CASCADE,
    FOREIGN KEY(activity_id) REFERENCES activities(id) ON DELETE CASCADE,
    UNIQUE(gym_id, activity_id)
);

CREATE TABLE time_slots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    gym_id INTEGER NOT NULL,
    activity_id INTEGER NOT NULL,
    start_at DATETIME NOT NULL,
    end_at DATETIME NOT NULL,
    capacity INTEGER NOT NULL DEFAULT 12,
    available_spots INTEGER NOT NULL DEFAULT 12,
    price_eur REAL NOT NULL DEFAULT 25.0,
    status TEXT NOT NULL DEFAULT 'scheduled',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(gym_id) REFERENCES gyms(id) ON DELETE CASCADE,
    FOREIGN KEY(activity_id) REFERENCES activities(id) ON DELETE CASCADE
);

CREATE TABLE bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    slot_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'reserved',
    payment_status TEXT NOT NULL DEFAULT 'pending',
    list_price_eur REAL NOT NULL,
    discount_eur REAL NOT NULL DEFAULT 0,
    final_price_eur REAL NOT NULL,
    points_earned INTEGER NOT NULL DEFAULT 0,
    payment_method TEXT,
    payment_reference TEXT,
    payment_confirmed_at DATETIME,
    otp_code TEXT,
    otp_expires_at DATETIME,
    access_code_status TEXT NOT NULL DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(slot_id) REFERENCES time_slots(id) ON DELETE CASCADE
);

CREATE TABLE friends (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    friend_id INTEGER NOT NULL,
    status TEXT DEFAULT 'pending',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(friend_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    created_by INTEGER,
    gym_id INTEGER,
    FOREIGN KEY(created_by) REFERENCES users(id),
    FOREIGN KEY(gym_id) REFERENCES gyms(id)
);

CREATE TABLE group_members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    role TEXT DEFAULT 'member',
    FOREIGN KEY(group_id) REFERENCES groups(id) ON DELETE CASCADE,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE missions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    goal TEXT,
    reward_points INTEGER DEFAULT 0,
    duration INTEGER,
    is_group BOOLEAN DEFAULT 0,
    location_type TEXT DEFAULT 'any',
    mission_type TEXT DEFAULT 'daily',
    status TEXT DEFAULT 'active',
    starts_at DATETIME,
    ends_at DATETIME
);

CREATE TABLE user_missions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    mission_id INTEGER NOT NULL,
    progress INTEGER DEFAULT 0,
    completed BOOLEAN DEFAULT 0,
    started_at DATETIME,
    completed_at DATETIME,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(mission_id) REFERENCES missions(id) ON DELETE CASCADE
);

CREATE TABLE challenges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    start_date DATETIME,
    end_date DATETIME
);

CREATE TABLE challenge_participants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    challenge_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    score INTEGER DEFAULT 0,
    FOREIGN KEY(challenge_id) REFERENCES challenges(id) ON DELETE CASCADE,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    latitude REAL,
    longitude REAL,
    start_date DATETIME,
    end_date DATETIME,
    gym_id INTEGER,
    group_id INTEGER,
    FOREIGN KEY(gym_id) REFERENCES gyms(id),
    FOREIGN KEY(group_id) REFERENCES groups(id)
);

CREATE TABLE event_participants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    FOREIGN KEY(event_id) REFERENCES events(id) ON DELETE CASCADE,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE chat_memory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    role TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE ai_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    context TEXT,
    filtered_count INTEGER,
    selected_activity INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(selected_activity) REFERENCES activities(id)
);

CREATE TABLE activity_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    activity_id INTEGER NOT NULL,
    duration INTEGER,
    calories INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(activity_id) REFERENCES activities(id) ON DELETE CASCADE
);

CREATE TABLE tiers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    points_required INTEGER NOT NULL,
    discount_eur REAL NOT NULL DEFAULT 0,
    perk TEXT
);

CREATE TABLE rewards (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    points_required INTEGER NOT NULL,
    discount_eur REAL DEFAULT 0,
    category TEXT DEFAULT 'discount'
);

CREATE TABLE user_rewards (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    reward_id INTEGER NOT NULL,
    obtained_at DATETIME,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(reward_id) REFERENCES rewards(id) ON DELETE CASCADE
);

CREATE TABLE point_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    points INTEGER NOT NULL,
    type TEXT NOT NULL,
    description TEXT NOT NULL,
    booking_id INTEGER,
    mission_id INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(booking_id) REFERENCES bookings(id) ON DELETE SET NULL,
    FOREIGN KEY(mission_id) REFERENCES missions(id) ON DELETE SET NULL
);

CREATE INDEX idx_user_profiles_location ON user_profiles(latitude, longitude);
CREATE INDEX idx_activities_goal_intensity ON activities(goal, intensity);
CREATE INDEX idx_gym_activities_gym ON gym_activities(gym_id);
CREATE INDEX idx_chat_memory_user ON chat_memory(user_id, id DESC);
CREATE INDEX idx_slots_gym_start ON time_slots(gym_id, start_at);
CREATE INDEX idx_bookings_user_created ON bookings(user_id, created_at DESC);
CREATE INDEX idx_points_user_created ON point_transactions(user_id, created_at DESC);
