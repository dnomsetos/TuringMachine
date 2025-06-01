import ast
import json
import one_tape_turing


class SemiInfinityTuringMachine(one_tape_turing.TuringMachine):
    """
    A Turing machine implementation with semi-infinite tape (right-infinite).

    Inherits from TuringMachine but restricts movement to prevent left-boundary
    violations. The tape extends infinitely to the right but has a fixed left
    boundary at position 0.

    Attributes:
        Inherits all attributes from TuringMachine base class

    The machine configuration follows the standard 7-tuple:
    (Q, GAMMA, q, default_value, DELTA, FINAL, initial_tape)
    """

    def __init__(
        self,
        Q: set,
        GAMMA: set,
        q: int,
        default_value,
        DELTA: dict,
        FINAL: set,
        initial_tape: dict,
    ):
        """
        Initialize semi-infinite Turing machine.

        Args:
            Q: Set of machine states (integers)
            GAMMA: Tape alphabet symbols
            q: Initial state identifier
            default_value: Default symbol for empty cells (must be in GAMMA)
            DELTA: Transition dictionary:
                key: (current_state, current_symbol)
                value: (new_state, write_symbol, move_direction)
            FINAL: Set of final states (integers)
            initial_tape: Initial tape configuration as {position: symbol}
                Note: Positions must be non-negative integers

        Raises:
            InvalidMachineTuringFormat: For any invalid configuration
        """
        super().__init__(Q, GAMMA, q, default_value, DELTA, FINAL, initial_tape)

    @classmethod
    def from_json(cls, filename: str):
        """
        Create machine instance from JSON configuration file.

        File format:
        [
            Q: list[int],
            GAMMA: list[str],
            q: int,
            default_value: str,
            DELTA: dict with stringified keys: "(state,symbol)" -> [new_state, write_symbol, move],
            FINAL: list[int],
            initial_tape: dict with string keys -> symbol values
        ]

        Args:
            filename: Path to JSON configuration file

        Returns:
            SemiInfinityTuringMachine: Configured instance

        Raises:
            FileNotFoundError: If specified file doesn't exist
            JSONDecodeError: For invalid JSON formatting
            InvalidMachineTuringFormat: For invalid machine configuration
        """
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)
            data[0] = set(data[0])
            data[1] = set(data[1])
            data[4] = {
                ast.literal_eval(key): ast.literal_eval(data[4][key]) for key in data[4]
            }
            data[5] = set(data[5])
            data[6] = {int(key): data[6][key] for key in data[6]}
            return SemiInfinityTuringMachine(*list(data))

    def _make_turn(self, turn):
        """
        Execute a single transition (state update, write, and move).

        Implements abstract method from TuringMachine base class.

        Args:
            turn: Transition tuple (new_state, write_symbol, move_direction)

        Raises:
            InvalidMachineTuringFormat:
                - For invalid move directions
                - If move would go left beyond tape boundary (position < 0)
        """
        self.q = turn[0]

        if self.current_cell not in self.tape:
            self.tape[self.current_cell] = self.default_value
        self.tape[self.current_cell] = turn[1]

        match turn[2]:
            case "R":
                self.current_cell += 1

            case "L":
                self.current_cell -= 1
                if self.current_cell < 0:
                    raise one_tape_turing.InvalidMachineTuringFormat(
                        "The carriage has moved beyond the tape boundary."
                    )

            case "N":
                pass

            case _:
                raise one_tape_turing.InvalidMachineTuringFormat("Invalid DELTA.")
