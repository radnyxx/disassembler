#!/usr/bin/env python3
"""hack CPU disassemblerrrr"""

import argparse
import sys

COMP_TABLE = {
    # a=0 variants (A-register)
    "0101010": "0",
    "0111111": "1",
    "0111010": "-1",
    "0001100": "D",
    "0110000": "A",
    "0001101": "!D",
    "0110001": "!A",
    "0001111": "-D",
    "0110011": "-A",
    "0011111": "D+1",
    "0110111": "A+1",
    "0001110": "D-1",  
    "0110010": "A-1",
    "0000010": "D+A",
    "0010011": "D-A",
    "0000111": "A-D", 
    "0000000": "D&A",
    "0010101": "D|A",
    
    # a=1 variants (M-memory)
    "1100000": "M",
    "1110001": "!M",
    "1110011": "-M",
    "1110111": "M+1",
    "1110010": "M-1",
    "1000010": "D+M",
    "1010011": "D-M",  
    "1000111": "M-D",
    "1000000": "D&M",  
    "1010101": "D|M",
}

DEST_TABLE = {
    "000": "",
    "001": "M",
    "010": "D",
    "011": "MD",
    "100": "A",
    "101": "AM",
    "110": "AD",
    "111": "AMD",
}

JUMP_TABLE = {
    "000": "",
    "001": "JGT",
    "010": "JEQ",
    "011": "JGE",
    "100": "JLT",
    "101": "JNE",
    "110": "JLE",
    "111": "JMP",
}


def disassemble_line(line):
    line = line.strip()


    if not line or line.startswith("//"):
        return None, None 

    if len(line) != 16:
        return None, f"malformed line - expected 16 bits, got {len(line)}"

    if not all(c in "01" for c in line):
        return None, "line contains non-binary characters"

    if line[0] == "0":
        bits = line[1:] 
        try:
            n = int(bits, 2)
        except ValueError:
            return None, "malformed A-instruction"
        return f"@{n}", None

    if line[:3] == "111":
    
        comp_bits = line[3:10]
        dest_bits = line[10:13]
        jump_bits = line[13:16]

        comp = COMP_TABLE.get(comp_bits)
        dest = DEST_TABLE.get(dest_bits)
        jump = JUMP_TABLE.get(jump_bits)

        if comp is None:
            return None, f"unknown comp field: {comp_bits}"

        parts = []
        if dest:
            parts.append(f"{dest}=")
        parts.append(comp)
        if jump:
            parts.append(f";{jump}")

        asm_line = "".join(parts)
        return asm_line, None

    return None, f"unknown instruction format: {line[:4]}"


def disassemble_file(input_path, output_target):
    try:
        with open(input_path, "r") as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"Error!!! input file not found: {input_path}", file=sys.stderr)
        return 1

    output_lines = []
    for line in lines:
        asm_line, error = disassemble_line(line)
        if error is None and asm_line is not None:
            output_lines.append(asm_line)
        elif error is not None:
            print(f"Warning: {error}", file=sys.stderr)

    if output_target == sys.stdout:
        for asm_line in output_lines:
            print(asm_line)
    else:
        with open(output_target, "w") as f:
            for asm_line in output_lines:
                f.write(asm_line + "\n")

    return 0


def main():
    parser = argparse.ArgumentParser(description="hack cpu disassembler")
    parser.add_argument("input", help="Path to input .hack file")
    parser.add_argument(
        "-o", "--output", help="path to output .asm file (default is stdout)",
        default=None,
    )
    args = parser.parse_args()

    if args.output:
        exit_code = disassemble_file(args.input, args.output)
    else:
        exit_code = disassemble_file(args.input, sys.stdout)

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
