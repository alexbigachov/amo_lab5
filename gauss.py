import copy

def gauss(A_input, b_input):
    """
    Розв'язання СЛАР методом Гауса з послідовним виключенням невідомих.
    Повертає: (x, steps, error)
      x     - список розв'язків
      steps - список словників з описом кожного кроку
      error - рядок з повідомленням про помилку або None
    """
    n = len(A_input)
    # Розширена матриця [A | b]
    M = [A_input[i][:] + [b_input[i]] for i in range(n)]
    steps = []

    # ── Пряме виключення ──────────────────────────────────────────────
    for k in range(n - 1):
        # Перестановка рядків (часткове ведення)
        max_row = k
        for i in range(k + 1, n):
            if abs(M[i][k]) > abs(M[max_row][k]):
                max_row = i
        if max_row != k:
            M[k], M[max_row] = M[max_row], M[k]
            steps.append({
                "type": "swap",
                "desc": f"Перестановка рядків {k+1} і {max_row+1}",
                "matrix": copy.deepcopy(M),
                "pivot": k,
            })

        if abs(M[k][k]) < 1e-12:
            return None, steps, "Матриця виродженa: нульовий провідний елемент"

        for i in range(k + 1, n):
            if abs(M[i][k]) < 1e-12:
                continue
            factor = M[i][k] / M[k][k]
            for j in range(k, n + 1):
                M[i][j] -= factor * M[k][j]
            steps.append({
                "type": "eliminate",
                "desc": (
                    f"Рядок {i+1} = Рядок {i+1} − "
                    f"({factor:.4f}) × Рядок {k+1}"
                ),
                "matrix": copy.deepcopy(M),
                "pivot": k,
                "target_row": i,
            })

    # ── Зворотна підстановка ──────────────────────────────────────────
    x = [0.0] * n
    x[n - 1] = M[n - 1][n] / M[n - 1][n - 1]
    steps.append({
        "type": "back",
        "desc": f"x{n} = {M[n-1][n]:.4f} / {M[n-1][n-1]:.4f} = {x[n-1]:.4f}",
        "matrix": copy.deepcopy(M),
        "pivot": n - 1,
        "x": x[:],
    })

    for i in range(n - 2, -1, -1):
        s = sum(M[i][j] * x[j] for j in range(i + 1, n))
        x[i] = (M[i][n] - s) / M[i][i]
        steps.append({
            "type": "back",
            "desc": f"x{i+1} = ({M[i][n]:.4f} − {s:.4f}) / {M[i][i]:.4f} = {x[i]:.4f}",
            "matrix": copy.deepcopy(M),
            "pivot": i,
            "x": x[:],
        })

    return x, steps, None


def check_residual(A, b, x):
    """Обчислення нев'язки ||Ax - b||∞"""
    n = len(A)
    max_res = 0.0
    for i in range(n):
        res = abs(sum(A[i][j] * x[j] for j in range(n)) - b[i])
        if res > max_res:
            max_res = res
    return max_res