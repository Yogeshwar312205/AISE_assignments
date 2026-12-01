

def isSafe(board, r, c, num):
    for i in range(9):
        if board[i][c] == str(num):
            return False
    for i in range(9):
        if board[r][i] == str(num):
            return False

    x = (r // 3) * 3
    y = (c // 3) * 3

    for i in range(x, x + 3):
        for j in range(y, y + 3):
            if board[i][j] == str(num):
                return False

    return True



def f(board, r, c):
    if r == 9:
        return True
    if c == 9:
        return f(board, r + 1, 0)
    if board[r][c] != '.':
        return f(board, r, c + 1)
    if board[r][c] == '.':
        for j in range(1, 10):
            if isSafe(board, r, c, j):
                board[r][c] = str(j)
                res = f(board, r, c + 1)
                if res:
                    return True
                board[r][c] = '.'   
    return False

def solveSudoku(board):
    f(board, 0, 0)



def main():
    board = [
        ["5", "3", ".", ".", "7", ".", ".", ".", "."],
        ["6", ".", ".", "1", "9", "5", ".", ".", "."],
        [".", "9", "8", ".", ".", ".", ".", "6", "."],
        ["8", ".", ".", ".", "6", ".", ".", ".", "3"],
        ["4", ".", "6", "8", ".", "3", ".", ".", "1"],
        ["7", ".", ".", ".", "2", ".", ".", ".", "6"],
        [".", "6", ".", ".", ".", ".", "2", "8", "."],
        [".", ".", ".", "4", "1", "9", ".", ".", "5"],
        [".", ".", ".", ".", "8", ".", ".", "7", "9"]
    ]

    solveSudoku(board)

    for i in range(9):
        if i % 3 == 0 and i != 0:
            print("- - - - - - - - - - - -")
        for j in range(9):
            if j % 3 == 0 and j != 0:
                print(" | ", end="")
            print(board[i][j], end=" ")
        print()


# if __name__ == "__main__":
#     main()



# def main():

#     board = []

#     for i in range(9):
#         row = list(input().strip())
#         board.append(row)

#     solveSudoku(board)

#     for i in range(9):
#         if i % 3 == 0 and i != 0:
#             print("- - - - - - - - - - - -")

#         for j in range(9):
#             if j % 3 == 0 and j != 0:
#                 print(" | ", end="")

#             print(board[i][j], end=" ")

#         print()


# if __name__ == "__main__":
#     main()