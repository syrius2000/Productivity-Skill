"""数の並びを要約する関数。"""


def mean(values):
    """平均を返す。空なら ValueError。"""
    values = list(values)
    if not values:
        raise ValueError("値がありません")
    return sum(values) / len(values)
