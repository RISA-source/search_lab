def num(x):
    """Pretty number: 13 -> '13', 13.4000001 -> '13.4'."""
    if isinstance(x, float):
        x = round(x, 1)
        return str(int(x)) if x == int(x) else str(x)
    return str(x)
