from config import RIDER_CAPACITY, DEFAULT_ALGORITHM


# ORDER CLASS
class Order:

    def __init__(self, order_id, restaurant, customer,
                 arrival_time, deadline):

        self.order_id = order_id
        self.restaurant = restaurant
        self.customer = customer

        self.arrival_time = arrival_time
        self.deadline = deadline

        self.status = "Pending"
        self.assigned_rider = None
        self.algorithm = DEFAULT_ALGORITHM

        self.pickup_time = None
        self.delivery_time = None


# RIDER CLASS
class Rider:

    def __init__(self, rider_id, current_node, position):

        self.rider_id = rider_id
        self.current_node = current_node
        self.position = position

        self.assigned_orders = []
        self.capacity = RIDER_CAPACITY
        self.available = True

        self.status = "Idle"

        self.current_path = []
        self.distance_travelled = 0.0
        self.target_node = None

        self.algorithm = DEFAULT_ALGORITHM

        self.path_index = 0
        self.edge_progress = 0.0
