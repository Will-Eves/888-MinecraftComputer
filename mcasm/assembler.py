# create constants
tokens = ['lbl', 'debug', 'speedup', 'define', 'goto', 'gotoif', 'setif', 'setgoal', 'clearmem', 'setmloc', 'setmval', 'copymval', 'seta', 'setb', 'add', 'sub', 'dispbin', 'setpx', 'setpy', 'draw']
sorted_tokens = list(reversed(sorted(tokens, key=len)))

# get input file name
file_path = input('Enter input file name: ')
out_path = input('Enter output file name: ')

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

# remove all debugs | speedups
remove_list = []
for i in range(len(instructions)):
    cmd = instructions[i][0]

    if cmd == 'debug' or cmd == 'speedup':
        remove_list.append(i-len(remove_list))

for r in remove_list:
    instructions.pop(r)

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
        defines[name] = value
        define_count += 1
        delete_index.append(i)

# remove define lines
for i in reversed(range(len(delete_index))):
    instructions.pop(delete_index[i])

# replace defines
for i in range(len(instructions)):
    if instructions[i][1] in defines:
        instructions[i][1] = defines[instructions[i][1]]

for i in range(len(instructions)):
    print(i+1, instructions[i])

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

# remove the lbl, debug, and speedup tokens
tokens.pop(0)
tokens.pop(0)
tokens.pop(0)
tokens.pop(0)

# translate tokens into numbers
num_tokens = []

for i in range(len(tokens)):
    num_tokens.append(i)

# translate instructions to machine code
def as_bin(value, bits, reverse=True):
    b = [0] * bits

    neg = value < 0 # determine if negative

    value = abs(value) # ignore sign for now

    for i in range(value):
        # add one
        z = 0
        while True:
            if b[z] == 1:
                b[z] = 0
                z += 1
            else:
                b[z] = 1
                break
    
    # now change bits for signed numbers
    if neg:
        for i in range(value):
            if b[i] == 1:
                b[i] = 0
            else:
                b[i] = 1
        
        # add one
        z = 0
        while True:
            if b[z] == 1:
                b[z] = 0
                z += 1
            else:
                b[z] = 1
                break

    o = ''

    if reverse:
        for i in reversed(range(bits)):
            o += str(b[i])
    else:
        for i in range(bits):
            o += str(b[i])
    
    return o

def from_bin(bits, bit_count):
    o = 0

    m = 1
    for i in range(1, bit_count+1):
        if bits[i-1] == '1':
            o += m

        m *= 2
    
    return o

# create output
output = ''
bin_output = ''
for i in range(len(instructions)):
    num_cmd = int(num_tokens[tokens.index(instructions[i][0])])
    if instructions[i][1] == '':
        value = 0
    else:
        value = int(instructions[i][1])

    output += as_bin(num_cmd, 4) + '-' + as_bin(value, 8, False) + '\n'
    bin_output += as_bin(num_cmd, 4) + as_bin(value, 8, False)

if len(bin_output) % 24 != 0:
    # add a random final command
    # getgoal 0 (does nothing at the end of a program)
    bin_output += '0011' + '00000000'

# create final binary output
final_output = ''
for i in range(0, len(bin_output), 8):
    final_output += chr(from_bin(bin_output[i:i+8], 8))

# write to file
with open(out_path, "w", encoding="utf-8") as file:
    file.write(output[:-1])
    # file.write('\n\n')
    # file.write(final_output)
    print('Successfully compiled file!')