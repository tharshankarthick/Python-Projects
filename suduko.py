import ast
import os
import cv2
import numpy as np
import pytesseract

pytesseract.pytesseract.tesseract_cmd = (
    "C:/Program Files/Tesseract-OCR/tesseract.exe"
)

FULL = (1 << 9) - 1


def read_input():
    raw = input("Enter Sudoku array or image path: ").strip()

    if raw.startswith("["):
        depth = raw.count("[") - raw.count("]")

        while depth > 0:
            line = input()
            raw += "\n" + line
            depth += line.count("[") - line.count("]")

        try:
            return ast.literal_eval(raw)
        except (ValueError, SyntaxError):
            raise ValueError("Invalid Sudoku array.")

    try:
        value = ast.literal_eval(raw)
        if isinstance(value, str):
            return value
    except (ValueError, SyntaxError):
        pass

    return raw.strip('"').strip("'")


def is_valid(grid, row, col, num):
    if num in grid[row]:
        return False

    if any(grid[r][col] == num for r in range(9)):
        return False

    br = (row // 3) * 3
    bc = (col // 3) * 3

    for r in range(br, br + 3):
        for c in range(bc, bc + 3):
            if grid[r][c] == num:
                return False

    return True


def validate_grid(grid):
    if not isinstance(grid, (list, tuple, np.ndarray)):
        raise ValueError("Input must be a Sudoku array.")

    if len(grid) != 9:
        raise ValueError("Sudoku must have 9 rows.")

    grid = [list(row) for row in grid]

    if any(len(row) != 9 for row in grid):
        raise ValueError("Every row must have 9 columns.")

    for row in grid:
        for num in row:
            if isinstance(num, bool) or not isinstance(num, (int, np.integer)):
                raise ValueError("Only integers from 0 to 9 are allowed.")

            if not 0 <= num <= 9:
                raise ValueError("Numbers must be between 0 and 9.")

    for r in range(9):
        for c in range(9):
            num = grid[r][c]

            if num:
                grid[r][c] = 0

                if not is_valid(grid, r, c, num):
                    raise ValueError(
                        f"Conflicting number at row {r+1}, column {c+1}"
                    )

                grid[r][c] = num

    return grid


def solve(grid):
    rows = [0] * 9
    cols = [0] * 9
    boxes = [0] * 9

    for r in range(9):
        for c in range(9):
            num = grid[r][c]

            if num:
                bit = 1 << (num - 1)
                b = (r // 3) * 3 + c // 3

                rows[r] |= bit
                cols[c] |= bit
                boxes[b] |= bit

    def backtrack():
        best = None
        best_candidates = 0
        min_count = 10

        for r in range(9):
            for c in range(9):
                if grid[r][c] == 0:
                    b = (r // 3) * 3 + c // 3
                    candidates = FULL & ~(rows[r] | cols[c] | boxes[b])
                    count = candidates.bit_count()

                    if count == 0:
                        return False

                    if count < min_count:
                        min_count = count
                        best = (r, c, b)
                        best_candidates = candidates

                        if count == 1:
                            break

            if min_count == 1:
                break

        if best is None:
            return True

        r, c, b = best
        candidates = best_candidates

        while candidates:
            bit = candidates & -candidates
            candidates ^= bit

            num = bit.bit_length()

            grid[r][c] = num
            rows[r] |= bit
            cols[c] |= bit
            boxes[b] |= bit

            if backtrack():
                return True

            grid[r][c] = 0
            rows[r] ^= bit
            cols[c] ^= bit
            boxes[b] ^= bit

        return False

    return backtrack()


def order_points(points):
    ordered = np.zeros((4, 2), dtype="float32")

    sums = points.sum(axis=1)
    diffs = np.diff(points, axis=1).ravel()

    ordered[0] = points[np.argmin(sums)]
    ordered[1] = points[np.argmin(diffs)]
    ordered[2] = points[np.argmax(sums)]
    ordered[3] = points[np.argmax(diffs)]

    return ordered


def find_sudoku_grid(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    threshold = cv2.adaptiveThreshold(
        blurred, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        11, 2
    )

    contours, _ = cv2.findContours(
        threshold,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    contours = sorted(
        contours,
        key=cv2.contourArea,
        reverse=True
    )

    for contour in contours:
        if cv2.contourArea(contour) < image.shape[0] * image.shape[1] * 0.05:
            continue

        perimeter = cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, 0.02 * perimeter, True)

        if len(approx) == 4:
            points = approx.reshape(4, 2).astype("float32")
            ordered = order_points(points)

            size = 450

            destination = np.array([
                [0, 0],
                [size - 1, 0],
                [size - 1, size - 1],
                [0, size - 1]
            ], dtype="float32")

            matrix = cv2.getPerspectiveTransform(
                ordered, destination
            )

            return cv2.warpPerspective(
                gray, matrix, (size, size)
            )

    raise ValueError("Sudoku grid not detected. Try a clearer image.")



def recognize_digit(cell):

    cell = cv2.resize(
        cell,
        (200, 200),
        interpolation=cv2.INTER_CUBIC
    )

    variants = []

    _, otsu = cv2.threshold(
        cell, 0, 255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    adaptive = cv2.adaptiveThreshold(
        cell, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        21, 8
    )

    variants.extend([otsu, adaptive])

    best_digit = 0
    best_confidence = -1

    for image in variants:

        image = cv2.copyMakeBorder(
            image, 25, 25, 25, 25,
            cv2.BORDER_CONSTANT,
            value=255
        )

        for psm in [10, 13, 8]:

            config = (
                f"--oem 3 --psm {psm} "
                "-c tessedit_char_whitelist=123456789"
            )

            data = pytesseract.image_to_data(
                image,
                config=config,
                output_type=pytesseract.Output.DICT
            )

            for digit, confidence in zip(
                data["text"], data["conf"]
            ):

                digit = digit.strip()

                try:
                    confidence = float(confidence)
                except ValueError:
                    continue

                if (
                    len(digit) == 1
                    and digit in "123456789"
                    and confidence > best_confidence
                ):
                    best_digit = int(digit)
                    best_confidence = confidence

    return best_digit


def image_to_grid(path):

    if not os.path.isfile(path):
        raise FileNotFoundError(f"Image not found: {path}")

    image = cv2.imread(path)

    if image is None:
        raise ValueError("Unable to read image.")

    sudoku = find_sudoku_grid(image)

    grid = []

    for r in range(9):

        row = []

        for c in range(9):

            cell = sudoku[
                r * 50 + 6:(r + 1) * 50 - 6,
                c * 50 + 6:(c + 1) * 50 - 6
            ]

            gray = cv2.GaussianBlur(
                cell, (3, 3), 0
            )

            _, binary = cv2.threshold(
                gray, 0, 255,
                cv2.THRESH_BINARY + cv2.THRESH_OTSU
            )

            ink = cv2.countNonZero(255 - binary)

            if ink < 12:
                row.append(0)
                continue

            digit = recognize_digit(gray)

            row.append(digit)

        grid.append(row)

    return grid


def print_grid(grid):
    print("\n" + "-" * 25)

    for r in range(9):
        if r % 3 == 0 and r:
            print("-" * 25)

        for c in range(9):
            if c % 3 == 0 and c:
                print("|", end=" ")

            print(grid[r][c], end=" ")

        print()

    print("-" * 25)


def main(puzzle_input):
    if isinstance(puzzle_input, str):
        print("\nImage input detected!")
        grid = image_to_grid(puzzle_input)

    elif isinstance(puzzle_input, (list, tuple, np.ndarray)):
        print("\nArray input detected!")
        grid = puzzle_input

    else:
        raise TypeError("Unsupported input type.")

    grid = validate_grid(grid)

    print("\nOriginal Sudoku:")
    print_grid(grid)

    print("\nSolving...")

    if solve(grid):
        print("\nSolved Sudoku:")
        print_grid(grid)
        return grid

    print("\nNo solution exists.")
    return None


try:
    puzzle_input = read_input()
    solution = main(puzzle_input)

except (ValueError, TypeError, FileNotFoundError) as error:
    print("\nError:", error)

except pytesseract.TesseractNotFoundError:
    print("\nTesseract installation not found. Check the executable path.")



    

