import time

# create constants
tokens = ['lbl', 'define', 'debug', 'speedup', 'goto', 'gotoif', 'setif', 'setgoal', 'clearmem', 'setmloc', 'setmval', 'copymval', 'seta', 'setb', 'add', 'sub', 'dispbin', 'setpx', 'setpy', 'draw']
sorted_tokens = list(reversed(sorted(tokens, key=len)))

# get input file name
file_path = input('Enter input file name: ')

# read file in
from pathlib import Path

content = Path(file_path).read_text(encoding="utf-8")

lines = content.split('\n')

# remove comments and tabs
for i in range(len(lines)):
    line = lines[i]
    new_line = ''

    for c in line:
        if c == '#':
            break
        if c == '\t' or c == ' ':
            continue
        
        new_line += c

    lines[i] = new_line

lines = [line for line in lines if line != '']

# tokenize
instructions = []
for i in range(len(lines)):
    line = lines[i]

    token = None

    for t in sorted_tokens:
        if line[:min(len(t), len(line))] == t:
            token = t
            break
    
    # removes all lines with incorrect syntax
    if token != None:
        instructions.append([token, line[len(token):]])
    else:
        print(f"Error ({i+1}): Token does not exist.")

# turn defines (define) into hardcoded numbers
defines = {}
define_count = 0
delete_index = []

# determine defines
for i in range(len(instructions)):
    if instructions[i][0] == 'define':
        val = instructions[i][1].split('=')

        name = val[0]
        value = val[1]

        # define goes to next line
        defines[name] = int(value)
        define_count += 1
        delete_index.append(i)

# remove define lines
for i in reversed(range(len(delete_index))):
    instructions.pop(delete_index[i])

# replace defines
for i in range(len(instructions)):
    if instructions[i][1] in defines:
        instructions[i][1] = defines[instructions[i][1]]

# turn labels (lbl) into hardcoded numbers
labels = {}
label_count = 0
delete_index = []

# determine labels
for i in range(len(instructions)):
    if instructions[i][0] == 'lbl':
        # lbl goes to next line
        labels[instructions[i][1]] = i - label_count
        label_count += 1
        delete_index.append(i)

# remove label lines
for i in reversed(range(len(delete_index))):
    instructions.pop(delete_index[i])

# replace labels
for i in range(len(instructions)):
    if instructions[i][1] in labels:
        instructions[i][1] = labels[instructions[i][1]]

# remove the lbl and define tokens
tokens.pop(0)
tokens.pop(0)

# translate num to binary display (reversed for this)
def as_bin(value, bits):
    b = [0] * bits

    for i in range(value):
        # add one
        z = 0
        while z < 8:
            if b[z] == 1:
                b[z] = 0
                z += 1
            else:
                b[z] = 1
                break
    
    o = ''

    for i in range(bits):
        o += str(b[i])
    
    final_o = ''

    for i in range(len(o)):
        final_o += o[i]
        if (i+1)%2 == 0:
            final_o += '-'

    return final_o[:-1] + f" ({value})"

# run the code
MAX_VALUE = 255

mem = [0] * 128
mem_loc = 0

bin_disp = '00-00-00-00'
screen = []
for y in range(16):
    screen.append(['.'] * 16)

if_goal = MAX_VALUE
if_val = 0

a_reg = 0
b_reg = 0

ticks_per_cycle = 44
speedup = 1.0
time_to_complete = 0

def time_str(seconds):
    hours = 0
    minutes = 0

    while seconds >= 3600.0:
        seconds -= 3600.0
        hours += 1
    
    while seconds >= 60.0:
        seconds -= 60.0
        minutes += 1
    
    seconds = int(seconds)

    return f"{hours} Hours, {minutes} Minutes, {seconds} Seconds"

def show_display():
    global time_to_complete
    # show screen
    for y in reversed(range(len(screen))):
        o = ''
        for x in range(len(screen[y])):
            o += screen[y][x]
        print(o + '|')
    print('-'*17)
    print()

    # show binary display
    print(bin_disp)
    print()

    # show total time
    print(f"Game time to complete: {time_str(time_to_complete)}")

i = 0
wait = True
if len(instructions) > 0:
    if instructions[0][0] == 'speedup':
        wait = False

while i < len(instructions):
    if wait:
        time.sleep((ticks_per_cycle / 10.0) / speedup)
        time_to_complete += ticks_per_cycle / 10.0

    wait = True

    command = instructions[i][0]
    value = instructions[i][1]

    if value == '':
        value = 0
    else:
        value = int(value)

    if command == 'goto':
        i = value - 1 # -1 to counter the i += 1
    elif command == 'gotoif':
        # check conditional
        if if_val == if_goal:
            i = value - 1 # -1 to counter the i += 1
    elif command == 'setif':
        if_val = mem[value]
        mem_loc = value
    elif command == 'setgoal':
        if_goal = value
    elif command == 'clearmem':
        mem = [value] * 256
    elif command == 'setmloc':
        mem_loc = value
    elif command == 'setmval':
        mem[mem_loc] = value
    elif command == 'copymval':
        mem[mem_loc] = mem[value]
        mem_loc = value
    elif command == 'seta':
        a_reg = mem[value]
        mem_loc = value
    elif command == 'setb':
        b_reg = mem[value]
        mem_loc = value
    elif command == 'add':
        mem[value] = a_reg + b_reg
        mem_loc = value
    elif command == 'sub':
        mem[value] = a_reg - b_reg
        mem_loc = value
    elif command == 'dispbin':
        bin_disp = as_bin(mem[value], 8)
        show_display()

        mem_loc = value
    elif command == 'setpx':
        draw_x = max(min(mem[value], 15), 0)
        mem_loc = value
    elif command == 'setpy':
        draw_y = max(min(mem[value], 15), 0)
        mem_loc = value
    elif command == 'draw':
        if mem[value]%2 == 0:
            screen[draw_y][draw_x] = '.'
        else:
            screen[draw_y][draw_x] = '#'
        
        show_display()
        
        mem_loc = value
    elif command == 'debug':
        print(f"Memory location {value}: {mem[value]}")
        wait = False
    elif command == 'speedup':
        speedup = float(value)
        wait = False


    i += 1

print(f"Game time to complete: {time_str(time_to_complete)}")