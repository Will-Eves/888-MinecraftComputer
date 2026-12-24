# get input file name
file_path = input('Enter input file name: ')

# read file in
from pathlib import Path

content = Path(file_path).read_text(encoding="utf-8")

lines = content.split('\n')

# now get instruction data
instructions = []
values = []
for line in lines:
    l = line.split('-')
    instructions.append(l[0])
    values.append(l[1])

MAX_LENGTH = 256
while len(instructions) < MAX_LENGTH-1:
    # fill the rest of the instructions with goto 255 commands
    instructions.append('0000')
    values.append('11111111')

if len(instructions) < MAX_LENGTH:
    # make the final instruction a setpx 0 instruction
    instructions.append('1101')
    values.append('00000000')

import mcschematic

# Create a new schematic object
schem = mcschematic.MCSchematic()

# the block you are standing on is (0, -1, 0)

# -10 z per instruction
ins = 0
for z in range(16):
    for x in range(16):
        y = -3

        # edit values x,z
        for i in reversed(range(8)):
            if values[ins][i] == '1':
                schem.setBlock((-(x*3), y, -(z*6)), "minecraft:redstone_block")
            else:
                schem.setBlock((-(x*3), y, -(z*6)), "minecraft:white_concrete")
            y -= 2
        
        y -= 2

        # edit instruction x,z
        for i in reversed(range(4)):
            if instructions[ins][i] == '1':
                schem.setBlock((-(x*3), y, -(z*6)), "minecraft:redstone_block")
            else:
                schem.setBlock((-(x*3), y, -(z*6)), "minecraft:white_concrete")
            y -= 2
        
        ins += 1

# Save to MCHPRS WorldEdit folder
schem.save(
    outputFolderPath="../mchprs/schems",
    schemName="program",
    version=mcschematic.Version.JE_1_20_4
)

# minecraft commands:
# //schem load program.schem
# //paste -a