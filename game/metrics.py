def calculate_metrics(state):

    delivered = [
        o for o in state.orders
        if o.status == "Delivered"
    ]

    on_time = sum(
        1 for o in delivered
        if o.delivery_time <= o.deadline
    )

    late = len(delivered) - on_time

    undelivered = len(state.orders) - len(delivered)

    distance = sum(
        r.distance_travelled for r in state.riders
    )

    avg_time = 0

    if delivered:
        avg_time = sum(
            o.delivery_time - o.arrival_time
            for o in delivered
        ) / len(delivered)

    return {
        "score": state.score,
        "total_orders": len(state.orders),
        "on_time": on_time,
        "late": late,
        "undelivered": undelivered,
        "avg_delivery_time": round(avg_time, 2),
        "distance": round(distance, 2)
    }
