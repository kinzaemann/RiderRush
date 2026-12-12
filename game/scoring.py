from config import (
    ON_TIME_SCORE,
    LATE_SCORE,
    UNDELIVERED_PENALTY,
    DISTANCE_PENALTY
)


def calculate_score(state):

    score = 0

    for order in state.orders:

        if order.status == "Delivered":

            if order.delivery_time <= order.deadline:
                score += ON_TIME_SCORE
            else:
                score += LATE_SCORE

        elif state.time_left <= 0:
            score -= UNDELIVERED_PENALTY

    for rider in state.riders:
        score -= rider.distance_travelled * DISTANCE_PENALTY

    state.score = round(score, 2)

    return state.score
