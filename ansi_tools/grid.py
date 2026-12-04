import random
import time

from ansi_tools.frame import AnsiCoordinate, AnsiFrameBuffer
from ansi_tools.term_handler import open_raw_mode, write_flush


X_RES = 80
Y_RES = 25

# fmt: off
alphabet = (
    'A','B','C','D','E','F','G','H','I','J','K','L','M',
    'N','O','P','Q','R','S','T','U','V','W','X','Y','Z',
    'a','b','c','d','e','f','g','h','i','j','k','l','m',
    'n','o','p','q','r','s','t','u','v','w','x','y','z',
    '0','1','2','3','4','5','6','7','8','9',
    '!','"','#','$','%','&',"'",'(',')','*','+',',','-',
    '.','/',':', ';','<','=','>','?','@','[',']','^',
    '_','`','{','|','}','~',' ',
)
# fmt: on


with open_raw_mode():
    frame_buffer = AnsiFrameBuffer(X_RES, Y_RES)
    for _ in range(120):
        for cell, _ in frame_buffer.iterate():
            frame_buffer.update_cell(cell, random.choice(alphabet))

        write_flush(frame_buffer.dump_ansi())
        time.sleep(1 / 20)
