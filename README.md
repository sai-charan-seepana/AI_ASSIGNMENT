# Artificial Intelligence Assignment

## Language
Python 3

## Description
This program solves the helicopter relief-delivery problem using search and optimization techniques. It creates delivery plans while considering helicopter weight capacity, trip distance, total flight distance, village demand limits, and delivery costs.

## Requirements
- Python 3
- Only Python standard-library modules are used.

## How to Run

Open a terminal in the assignment folder and run:

```bash
python3 assignment.py input1.txt output1.txt
```

Arguments:
- `input.txt`: Input file containing cities, villages, package details, and helicopter information.
- `output.txt`: File where the generated delivery plan is written.

The program requires exactly two command-line arguments.

## Implemented Approaches

1. **Heuristic Search:** Selects promising delivery trips using a profit-per-distance priority.
2. **Branch and Bound:** Explores possible delivery plans using depth-first search and an upper-bound estimate.
3. **Local Search:** Starts with an initial plan and tries neighbouring plans, keeping improvements.
4. **Multi-village Greedy Plan:** Attempts to deliver packages to multiple villages in a single trip.

The default execution evaluates the generated plans and writes the plan with the highest objective value.

## Input and Output
The input and output formats follow the assignment specification.

The output contains one block for each helicopter, with its trip count, pickup quantities, village routes, delivery quantities, and the `-1` termination row.
