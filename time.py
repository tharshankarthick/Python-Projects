import time
from datetime import datetime

DIGITS = {
    '0': ["#####", "#   #", "#   #", "#   #", "#####"],
    '1': ["  #  ", " ##  ", "  #  ", "  #  ", "#####"],
    '2': ["#####", "    #", "#####", "#    ", "#####"],
    '3': ["#####", "    #", "#####", "    #", "#####"],
    '4': ["#   #", "#   #", "#####", "    #", "    #"],
    '5': ["#####", "#    ", "#####", "    #", "#####"],
    '6': ["#####", "#    ", "#####", "#   #", "#####"],
    '7': ["#####", "    #", "   # ", "  #  ", "  #  "],
    '8': ["#####", "#   #", "#####", "#   #", "#####"],
    '9': ["#####", "#   #", "#####", "    #", "#####"],
    ':': ["     ", "  #  ", "     ", "  #  ", "     "],
    ' ': ["     ", "     ", "     ", "     ", "     "]
}


def generate_time(text):
    rows = [""] * 5
    for char in text:
        pattern = DIGITS.get(char, ["?????"] * 5)
        for i in range(5):
            rows[i] += pattern[i] + "  "
    return "\n".join(rows)

def clear_terminal():
    print("\033c",end="")

while True:
    clear_terminal()
    current_time = datetime.now().strftime("%H:%M:%S")
    print(generate_time(current_time))
    time.sleep(1)
