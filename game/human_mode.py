from delivery.orders import assign_order, get_order


def human_assign_order(state, order_id, rider_id):

    if state.mode != "Human":
        return False

    success = assign_order(state, order_id, rider_id)

    if success:
        order = get_order(state, order_id)
        order.algorithm = state.algorithm
        state.message = "Order assigned successfully!"
    else:
        state.message = "Cannot assign order!"

    return success
