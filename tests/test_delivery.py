"""Tests for Member 4: delivery management, CSP and Hill Climbing."""

import itertools
import unittest

from config import DIFFICULTY_SETTINGS, SHIFT_DURATION
from delivery import orders
from delivery.ai_planner import plan_ai
from delivery.csp import assign_pending, solve
from delivery.hill_climbing import hill_climb
from delivery.planning import (best_plan, is_valid_plan, make_travel,
                               start_of)
from game.game_state import GameState
from models import Order, Rider

# A small city: ten nodes in a straight line, one unit apart.
LINE = {
    "nodes": {
        f"N{i:02d}": {
            "position": (i * 10, 0),
            "name": f"Node {i}",
            "type": {1: "Restaurant", 2: "Restaurant", 8: "Customer",
                     9: "Customer"}.get(i, "Intersection"),
        }
        for i in range(10)
    }
}


def travel(start, goal):
    steps = abs(int(start[1:]) - int(goal[1:]))
    return float(steps), float(steps)


def rider(rider_id, node):
    return Rider(rider_id, node, LINE["nodes"][node]["position"])


def make_state(riders, new_orders):
    state = GameState()
    state.city = LINE
    state.riders = riders
    state.orders = new_orders
    state.delivery_plans = {r.rider_id: [] for r in riders}
    return state


class ScenarioTests(unittest.TestCase):

    def test_same_seed_gives_same_orders(self):
        def snapshot():
            return [(o.order_id, o.restaurant, o.customer, o.arrival_time)
                    for o in orders.generate_scenario(LINE, "Medium")]
        self.assertEqual(snapshot(), snapshot())

    def test_difficulty_settings_are_used(self):
        for level, settings in DIFFICULTY_SETTINGS.items():
            scenario = orders.generate_scenario(LINE, level)
            self.assertTrue(all(o.arrival_time < SHIFT_DURATION
                                for o in scenario))
            self.assertEqual(scenario[1].arrival_time,
                             settings["order_interval"])
            self.assertEqual(
                scenario[0].deadline - scenario[0].arrival_time,
                settings["delivery_deadline"])
            self.assertEqual(len({o.order_id for o in scenario}),
                             len(scenario))
            self.assertEqual(len(orders.create_riders(LINE, level)),
                             settings["riders"])

    def test_future_orders_are_hidden(self):
        state = make_state([rider(1, "N00")], [])
        scenario = orders.generate_scenario(LINE, "Easy")
        orders.load_scenario(state, scenario)
        orders.release_orders(state, scenario)
        self.assertEqual(len(state.orders), 1)
        self.assertTrue(all(len(entry) == 2 for entry in state.order_schedule))
        state.elapsed_time = 31
        self.assertEqual(len(orders.release_orders(state, scenario)), 2)
        self.assertEqual(orders.release_orders(state, scenario), [])

    def test_replay_does_not_keep_old_status(self):
        state = make_state([rider(1, "N00")], [])
        scenario = orders.generate_scenario(LINE, "Easy")
        orders.load_scenario(state, scenario)
        orders.release_orders(state, scenario)
        orders.assign_order(state, 101, 1)
        orders.load_scenario(state, scenario)
        orders.release_orders(state, scenario)
        self.assertEqual(state.orders[0].status, "Pending")


class ManagementTests(unittest.TestCase):

    def setUp(self):
        self.state = make_state(
            [rider(1, "N00")],
            [Order(101 + i, "N01", "N08", 0, 60) for i in range(3)])

    def test_capacity_and_duplicate_assignment(self):
        self.assertTrue(orders.assign_order(self.state, 101, 1))
        self.assertFalse(orders.assign_order(self.state, 101, 1))
        self.assertTrue(orders.assign_order(self.state, 102, 1))
        self.assertFalse(orders.assign_order(self.state, 103, 1))
        self.assertEqual(self.state.orders[2].status, "Pending")
        self.assertFalse(orders.assign_order(self.state, 999, 1))
        self.assertFalse(orders.assign_order(self.state, 103, 9))

    def test_collect_then_deliver(self):
        orders.assign_order(self.state, 101, 1)
        my_rider = self.state.riders[0]
        self.assertIsNone(orders.complete_stop(self.state, 1))  # not there
        my_rider.current_node = "N01"
        orders.complete_stop(self.state, 1)
        self.assertEqual(self.state.orders[0].status, "Collected")
        my_rider.current_node = "N08"
        self.state.elapsed_time = 12
        orders.complete_stop(self.state, 1)
        self.assertEqual(self.state.orders[0].status, "Delivered")
        self.assertEqual(self.state.orders[0].delivery_time, 12)
        self.assertEqual(my_rider.assigned_orders, [])
        self.assertIsNone(orders.next_stop(self.state, 1))

    def test_change_priority(self):
        orders.assign_order(self.state, 101, 1)
        orders.assign_order(self.state, 102, 1)
        self.assertTrue(orders.change_priority(self.state, 102))
        self.assertEqual(self.state.riders[0].assigned_orders, [102, 101])
        self.assertEqual(self.state.delivery_plans[1][0][:2], (102, "pickup"))
        self.assertFalse(orders.change_priority(self.state, 103))

    def test_information(self):
        orders.assign_order(self.state, 101, 1)
        self.assertEqual(orders.order_info(self.state, 101)["rider_id"], 1)
        self.assertEqual(orders.rider_info(self.state, 1)["free_slots"], 1)
        self.assertIsNone(orders.order_info(self.state, 999))


class PlanningTests(unittest.TestCase):

    def test_pickup_always_before_delivery(self):
        first = Order(101, "N05", "N01", 0, 60)
        second = Order(102, "N02", "N09", 0, 60)
        plan, _ = best_plan(rider(1, "N00"), [first, second], 0, travel)
        self.assertEqual(len(plan), 4)
        self.assertTrue(is_valid_plan(plan, {101: first, 102: second}))

    def test_collected_order_needs_only_delivery(self):
        order = Order(101, "N05", "N08", 0, 60)
        order.status = "Collected"
        plan, _ = best_plan(rider(1, "N06"), [order], 0, travel)
        self.assertEqual(plan, [(101, "deliver", "N08")])

    def test_delivery_after_shift_end_earns_nothing(self):
        # Only one of the two can arrive before the shift ends: do it first.
        far = Order(101, "N01", "N09", 0, 200)
        near = Order(102, "N01", "N02", 100, 200)
        for order in (far, near):
            order.status = "Collected"
        plan, _ = best_plan(rider(1, "N01"), [far, near],
                            SHIFT_DURATION - 3, travel)
        self.assertEqual(plan[0][0], 102)

    def test_rider_finishes_current_road_first(self):
        moving = rider(1, "N00")
        moving.current_path = ["N00", "N01", "N02"]
        moving.edge_progress = 0.5
        self.assertEqual(start_of(moving), "N01")

    def test_make_travel(self):
        calls = []

        def find_route(city, start, goal, algorithm):
            calls.append(algorithm)
            return {"found": goal != "N09", "travel_time": 4.0,
                    "distance": 7.0}

        cost = make_travel(LINE, find_route)
        self.assertEqual(cost("N00", "N01"), (4.0, 7.0))
        self.assertEqual(cost("N00", "N01"), (4.0, 7.0))
        self.assertEqual(calls, ["A*"])
        self.assertEqual(cost("N00", "N09"), (float("inf"), float("inf")))
        self.assertEqual(cost("N03", "N03"), (0.0, 0.0))


class CspTests(unittest.TestCase):

    def test_respects_capacity_and_leaves_extra_pending(self):
        riders = [rider(1, "N00"), rider(2, "N09")]
        pending = [Order(101 + i, "N01", "N08", i, 60 + i) for i in range(7)]
        result = assign_pending(pending, riders, 0)
        self.assertEqual(sorted(result), [101, 102, 103, 104])
        for rider_id in (1, 2):
            self.assertEqual(list(result.values()).count(rider_id), 2)

    def test_on_time_orders_beat_late_ones(self):
        full = rider(1, "N00")
        full.assigned_orders = [999]
        late = Order(101, "N01", "N08", 0, 10)
        fresh = Order(102, "N01", "N08", 20, 80)
        self.assertEqual(assign_pending([late, fresh], [full], 20), {102: 1})

    def test_backtracks_when_first_choice_fails(self):
        # B can only use rider 1, so A must give it up.
        result = solve(["A", "B"], {"A": [1, 2], "B": [1]}, {1: 1, 2: 1})
        self.assertEqual(result, {"A": 2, "B": 1})

    def test_no_solution(self):
        self.assertIsNone(solve(["A", "B"], {"A": [1], "B": [1]}, {1: 1}))

    def test_no_riders_free(self):
        busy = rider(1, "N00")
        busy.assigned_orders = [1, 2]
        self.assertEqual(
            assign_pending([Order(101, "N01", "N08", 0, 60)], [busy], 0), {})


class HillClimbingTests(unittest.TestCase):

    def test_fixes_a_bad_assignment(self):
        riders = [rider(1, "N00"), rider(2, "N09")]
        by_id = {101: Order(101, "N09", "N08", 0, 60),
                 102: Order(102, "N00", "N01", 0, 60)}
        solution, before, after, steps = hill_climb(
            {1: [101], 2: [102]}, riders, by_id, 0, travel)
        self.assertEqual(solution, {1: [102], 2: [101]})
        self.assertLess(after, before)
        self.assertGreater(steps, 0)

    def test_collected_orders_never_move(self):
        riders = [rider(1, "N00"), rider(2, "N09")]
        order = Order(101, "N09", "N08", 0, 60)
        order.status = "Collected"
        solution = hill_climb({1: [101], 2: []}, riders, {101: order}, 0,
                              travel)[0]
        self.assertEqual(solution, {1: [101], 2: []})


class AiPlannerTests(unittest.TestCase):

    def scenario(self, hill_climbing):
        state = make_state(
            [rider(1, "N00"), rider(2, "N09")],
            [Order(101, "N09", "N08", 0, 60), Order(102, "N00", "N01", 0, 60)])
        state.hill_climbing_enabled = hill_climbing
        plan_ai(state, travel)
        return state

    def test_assigns_and_plans(self):
        state = self.scenario(True)
        by_id = {o.order_id: o for o in state.orders}
        for my_rider in state.riders:
            plan = state.delivery_plans[my_rider.rider_id]
            self.assertTrue(is_valid_plan(plan, by_id))
            self.assertLessEqual(len(my_rider.assigned_orders), 2)
        self.assertTrue(all(o.status == "Assigned" for o in state.orders))
        self.assertEqual(state.orders[0].assigned_rider, 2)
        self.assertTrue(state.ai_logs)

    def test_hill_climbing_can_be_switched_off(self):
        state = self.scenario(False)
        self.assertFalse(any("Hill Climbing" in line
                             for line in state.ai_logs))

    def test_collected_order_stays_with_its_rider(self):
        state = self.scenario(True)
        carried = state.orders[0]
        carried.status = "Collected"
        owner = carried.assigned_rider
        state.orders.append(Order(103, "N01", "N08", 1, 60))
        plan_ai(state, travel)
        self.assertEqual(carried.assigned_rider, owner)
        self.assertIn(101, state.riders[owner - 1].assigned_orders)

    def test_full_shift(self):
        """Play whole shifts and check the game rules at every step."""
        for level, climbing in itertools.product(DIFFICULTY_SETTINGS,
                                                 (True, False)):
            with self.subTest(level=level, hill_climbing=climbing):
                self.play(level, climbing)

    def play(self, level, climbing):
        state = make_state(orders.create_riders(LINE, level), [])
        state.hill_climbing_enabled = climbing
        scenario = orders.generate_scenario(LINE, level)
        orders.load_scenario(state, scenario)
        carrier = {}
        for tick in range(SHIFT_DURATION + 60):
            state.elapsed_time = float(tick)
            orders.release_orders(state, scenario)
            plan_ai(state, travel)
            for my_rider in state.riders:
                stop = orders.next_stop(state, my_rider.rider_id)
                if stop:        # move one node per second
                    here = int(my_rider.current_node[1:])
                    goal = int(stop[2][1:])
                    here += (goal > here) - (goal < here)
                    my_rider.current_node = f"N{here:02d}"
                    orders.complete_stop(state, my_rider.rider_id)
            self.assertTrue(orders.capacity_ok(state.riders))
            held = [i for r in state.riders for i in r.assigned_orders]
            self.assertEqual(len(held), len(set(held)))
            for order in state.orders:
                if order.status == "Collected":
                    owner = carrier.setdefault(order.order_id,
                                               order.assigned_rider)
                    self.assertEqual(order.assigned_rider, owner)
        self.assertEqual(len(state.orders), len(scenario))
        self.assertTrue(all(o.status == "Delivered" for o in state.orders))


if __name__ == "__main__":
    unittest.main()
