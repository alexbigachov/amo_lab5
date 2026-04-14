def parse_matrix(entries, n):
    """Читає значення з Entry-віджетів, повертає матрицю A і вектор b."""
    A = []
    b = []
    for i in range(n):
        row = []
        for j in range(n):
            val = entries[i][j].get().strip().replace(",", ".")
            row.append(float(val))
        b_val = entries[i][n].get().strip().replace(",", ".")
        b.append(float(b_val))
        A.append(row)
    return A, b


def fmt(val, width=8):
    """Форматує число для відображення у таблиці."""
    s = f"{val:>{width}.4f}"
    return s