# The 888 (8-bit Minecraft Computer)
An 8-bit computer created entirely in vanilla Minecraft with redstone.

- **396** bytes of **ROM**
- **128** bytes of **RAM**
- 8-bit **Arithmatic Logic Unit**
- 8-bit **Program Counter**
- **16x16** pixel display + 8-bit binary display.

## Photo of Computer

![Photo of Computer](img/computer_back.png)

*Image Contents: **Blue** section is the **RAM**, **Pink** section is the **ROM**, **Orange** section is the **ALU**, **Yellow** section is the **Display**, and **Red** wires are data buses*

## Running the Computer

1. You can either run the computer in vanilla minecraft by simply downloading the world file from `/worldfile/`, or you can download the `/mchprs/` folder and run MCHPRS in that directory.

*You should run the world in MCHPRS, as it will be significantly faster and easier to use*.

*If running in MCHPRS, you must join the server in a 1.20.4 installation. The port it is hosted on is **0.0.0.0:25565**. Join this port as a server*.

2. To import a program, head over to the **ROM** and stand in the small box above it. For MCHPRS, load your program with the `//load` command, and paste it with the `//paste -a` command. For normal worldedit, load your program with the `//schem load program.schem` command, and paste it with the `//paste -a` command.

3. To run the program, there is a control panel in front of the display. First, click the **RESET COMPUTER** button, which will refresh the program counter and screen, and then click the **RUN PROGRAM** button.

*Note: If using MCHPRS, after clicking **RUN PROGRAM**, you can speed up execution with the `/redpiler compile --io-only` and `/rtps x` command, with `x` being whatever speed you wish to run the computer at. When stopping the program, first run `/redpiler reset --update` and then click **RESET COMPUTER***.

## Architecture

The 888 uses a **RISC** instruction set with a **12-bit** word size. The first **4** bits are the opcode, and the remaining **8** bits are the value bits. The clock runs on a **69 redstone tick** (0.144hz, 138 game tick) cycle. However, with MCHPRS, the clock can be sped up ~**23kHz** (23,364 operations per real-life second measured on my laptop). It is a 1 stage pipeline for the sake of simplicity (every instruction finishes before the next one runs). While a 1 stage pipeline seems simple, it is actually the best way to increase the clock cycle when using MCHPRS.

## Assembly Language

The assembly language is written in the format `opcode value`.

Individual instructions must be written on separate lines.

Comments are the same as python where they start with a "#", and the remainder of the line afterwards is a comment.

Because it is an 8 bit computer, values can either be thought of as unsigned (0 - 255), or signed (-128 - 127).

[Program Control](#assembly---program-control)

[Memory Control](#assembly---memory-control)

[Arithmatic Control](#assembly---arithmatic-control-alu)

[Display Control](#assembly---display-control)

[Compilation and Interpretation](#assembly---compilation-and-interpretation)

There are a few example programs to be found in the `/src/` folder of the repo.

### Example: Fibannoci Sequence

```MineCraft Assembly
# program to output the first N fib numbers

clearmem 0 # standard practice

# set var "a" to 0
define A=2
setmloc A # memory location 2
setmval 0 # memory value

# set var "b" to 1
define B=3
setmloc B
setmval 1

# set var "c" to 0
define C=4
setmloc C
setmval 0

# start the loop
lbl FibLoop

    # add var "a" and var "b" to var "c"
    seta A
    setb B
    add C

    # display var "c"
    dispbin C

    # set var "a" to value of var "b"
    setmloc A
    copymval B

    # set var "b" to value of var "c"
    setmloc B
    copymval C

# return to start of loop
goto FibLoop
```

### Assembly - Program Control

`goto val` (0000-xxxxxxxx) -> Go to line **val** of program code.

`gotoif val` (0001-xxxxxxxx) -> Go to line **val** of program code if the conditionial equals the conditional goal.

`setif loc` (0010-xxxxxxxx) -> Set the conditional to the value of the memory location **loc**.

`setgoal val` (0011-xxxxxxxx) -> Sets the conditional goal to **val**.

In the assembly language, a special `lbl` tag is added. The assembler automatically translates these labels later into hardcoded lines. Used like:

```
lbl FibLoop

goto FibLoop
```

There is also a special `define` tag added. It does not add to the actual program length, and is instead translated into a raw number value in the program memory. Used like:

```mcasm
define playerX_loc=0
setmloc playerX_loc
```

And for the interpreter only, there are two other extra tags, `debug` and `speedup`. The `debug` tag prints out the value of a memory location to the terminal, and the `speedup` tag tells the interpreter to multiply its execution speed.

These tags are automatically removed when the program is assembled, so you don't have to worry about removing them.

```
debug 0

speedup 10
```

### Assembly - Memory Control

`clearmem val` (0100-xxxxxxxx) -> Clears all the memory to the value **val**.

`setmloc loc` (0101-xxxxxxxx) -> Sets the write location of memory to the location **loc**.

`setmval val` (0110-xxxxxxxx) -> Sets the value of the selected memory location to **val**.

`copymval loc` (0111-xxxxxxxx) -> Copies the value of the memory location **loc** to the current selected memory location. (Changes the selected memory location in the process to **loc**).

### Assembly - Arithmatic Control (ALU)

`seta loc` (1000-xxxxxxxx) -> Sets the value of register A to the value stored in the memory location **loc**.

`setb loc` (1001-xxxxxxxx) -> Sets the value of register B to the value stored in the memory location **loc**.

`add loc` (1010-xxxxxxxx) -> Writes the addition value of the A and B registers to the memory location **loc**.

`sub loc` (1011-xxxxxxxx) -> Writes the subtraction value of the A and B registers to the memory location **loc**.

### Assembly - Display Control

`dispbin loc` (1100-xxxxxxxx) -> Displays the binary value of the memory location **loc**.

`setpx loc` (1101-xxxxxxxx) -> Sets the X value of the draw pixel to the value of the memory location **loc** (only reads the first 4 bits).

`setpy loc` (1110-xxxxxxxx) -> Sets the Y value of the draw pixel to the value of the memory location **loc** (only reads the first 4 bits).

`draw loc` (1111-xxxxxxxx) -> Draws a pixel at the current GPU X and Y values. If the value at the memory location **loc** is `val % 2 == 0` then the pixel will be cleared, and if the value `val % 2 == 1` then the pixel will be drawn.

### Assembly - Compilation/Interpretation

The language is compiled using the *mcasm/assembler.py* script. The script will ask for an input file name, as well as an output file name, and will then compile the .mcasm file into a .mcexe file.

The .mcexe file can be imported into the minecraft world using the *mcasm/worldbuilder.py* script. The script will ask for an input file name, and will then create a worldedit schematic file in the *mchprs/schems* folder with the name *program.schem*. This schematic can be copied into the computer by sitting in the small box above the program ROM (the pink section), and the running the `//schem load program.schem` and `//paste -a` commands.

The *mcasm/interpreter.py* script runs .mcasm program on a virtual version of the minecraft computer for testing. The script will ask for an input file name, and will then run the script with a small virtual display in the console.