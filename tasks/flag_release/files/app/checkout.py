from app.flags import is_on


def page():
    return "one-step checkout" if is_on("new_checkout") else "old checkout"
