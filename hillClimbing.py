

import random

def conflicts(board):
    count = 0
    n = len(board)

    for i in range(n):
        for j in range(i + 1, n):
           
            if board[i] == board[j] or abs(board[i] - board[j]) == abs(i - j): 
                count += 1

    return count


def hill_climbing():
    n = 8

    board = [random.randint(0, n - 1) for _ in range(n)]

    while True:
        current_conflicts = conflicts(board)

        if current_conflicts == 0:
            return board

        best_board = board[:]
        best_conflicts = current_conflicts

        for col in range(n):
            for row in range(n):
                if row == board[col]:
                    continue

                new_board = board[:]
                new_board[col] = row

                new_conflicts = conflicts(new_board)

                if new_conflicts < best_conflicts:
                    best_conflicts = new_conflicts
                    best_board = new_board

        if best_conflicts >= current_conflicts:
            board = [random.randint(0, n - 1) for _ in range(n)]
        else:
            board = best_board




def main():
    solution = hill_climbing()

    print("Solution:")
    for row in solution:
        print(row, end=" ")
    print()

    print("Number of conflicts:", conflicts(solution))

if __name__ == "__main__":
    main()