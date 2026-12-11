from config import SHIFT_DURATION, DEFAULT_ALGORITHM


class GameState:

    def __init__(self):

        # Current screen and game settings
        self.screen = "home"
        self.mode = "Human"
        self.difficulty = "Easy"
        self.algorithm = DEFAULT_ALGORITHM

        # Game environment
        self.city = None
        self.orders = []
        self.riders = []

        # Score and timing
        self.score = 0
        self.elapsed_time = 0.0
        self.time_left = float(SHIFT_DURATION)
        self.paused = False

        # Selected order and rider
        self.selected_order_id = None
        self.selected_rider_id = None

        # Navigation information
        self.route_result = None

        # AI information
        self.ai_logs = []
        self.hill_climbing_enabled = True

        # Performance information
        self.metrics = {}
        self.results = {}