# ==============================
# RIDER RUSH - CONFIGURATION
# ==============================

# Window settings
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "Rider Rush"

# Game settings
MAX_RIDERS = 3
RIDER_CAPACITY = 2
SHIFT_DURATION = 120

# Scoring settings
ON_TIME_SCORE = 100
LATE_SCORE = 30
UNDELIVERED_PENALTY = 50
# Gameplay balance: each travelled distance unit costs 0.1 points.
# The original team specification used 1; this is an agreed-rule change if adopted.
DISTANCE_PENALTY = 0.1

# Default navigation algorithm
DEFAULT_ALGORITHM = "A*"

# Map area
MAP_X = 20
MAP_Y = 110
MAP_WIDTH = 840
MAP_HEIGHT = 480

# Difficulty settings
DIFFICULTY_SETTINGS = {
    "Easy": {
        "riders": 2,
        "order_interval": 15,
        "delivery_deadline": 60,
        "traffic": "Low"
    },

    "Medium": {
        "riders": 3,
        "order_interval": 10,
        "delivery_deadline": 45,
        "traffic": "Medium"
    },

    "Hard": {
        "riders": 3,
        "order_interval": 6,
        "delivery_deadline": 30,
        "traffic": "High"
    }
}

# Default scenario seed
RANDOM_SEED = 42
