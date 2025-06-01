import ast
import json
from one_tape_turing import InvalidMachineTuringFormat


class MultiTapeTuringMachine:
    """
    A multi-tape Turing machine implementation.

    Represents a Turing machine with multiple independent tapes, each with its own read/write head.
    The machine follows the standard multi-tape Turing machine model with:
        - k tapes (k = tapes_count)
        - Shared state control
        - Independent head movement per tape

    Attributes:
        tapes_count (int): Number of tapes in the machine
        Q (set[int]): Set of machine states
        GAMMA (set): Tape alphabet symbols
        q (int): Current state identifier
        default_value: Default symbol for empty tape cells
        DELTA (dict): Transition function
        FINAL (set[int]): Set of final/halting states
        tapes (list[dict]): Tape contents as list of {position: symbol} dictionaries
        current_cells (list[int]): Current head positions for each tape
    """

    def __init__(
        self,
        tapes_count: int,
        Q: set,
        GAMMA: set,
        q: int,
        default_value,
        DELTA: dict,
        FINAL: set,
        initial_tapes: list,
    ):
        """
        Initialize a multi-tape Turing machine.

        Args:
            tapes_count: Number of tapes (must be > 0)
            Q: Set of machine states (must contain integers)
            GAMMA: Tape alphabet symbols
            q: Initial state identifier
            default_value: Default symbol for empty cells (must be in GAMMA)
            DELTA: Transition dictionary with:
                key: (current_state, (tape1_symbol, tape2_symbol, ...))
                value: (new_state, (tape1_write, tape1_move), (tape2_write, tape2_move), ...)
            FINAL: Set of final states (must contain integers)
            initial_tapes: Initial tape configurations as list of {position: symbol} dicts

        Raises:
            InvalidMachineTuringFormat: For any invalid parameter configuration
        """

        if tapes_count <= 0:
            raise InvalidMachineTuringFormat("Invalid tapes number.")

        self.tapes_count = tapes_count

        for x in Q:
            if not isinstance(x, int):
                raise InvalidMachineTuringFormat("Invalid Q.")

        self.Q = set(Q.copy())

        self.GAMMA = set(GAMMA.copy())

        self.q = q

        for key, value in DELTA.items():
            if (not isinstance(key, tuple)) or (not isinstance(value, tuple)):
                raise InvalidMachineTuringFormat("Invalid DELTA.")

            if key[0] not in self.Q or value[0] not in self.Q:
                raise InvalidMachineTuringFormat("Invalid DELTA.")

            for i in range(1, len(key[1])):
                if key[1][i] not in self.GAMMA:
                    raise InvalidMachineTuringFormat("Invalid DELTA.")

            for i in range(1, len(value)):
                if value[i][0] not in self.GAMMA:
                    raise InvalidMachineTuringFormat("Invalid DELTA.")
                if value[i][1] not in ["R", "L", "N"]:
                    raise InvalidMachineTuringFormat("Invalid DELTA.")

        if default_value not in self.GAMMA:
            raise InvalidMachineTuringFormat("Invalid dafault value.")

        self.default_value = default_value

        self.DELTA = DELTA.copy()

        for x in FINAL:
            if not isinstance(x, int):
                raise InvalidMachineTuringFormat("Invalid FINAL.")

        self.FINAL = FINAL.copy()

        for initial_tape in initial_tapes:
            for key, value in initial_tape.items():
                if not isinstance(key, int):
                    raise InvalidMachineTuringFormat("Invalid initial tapes.")
                if value not in self.GAMMA:
                    raise InvalidMachineTuringFormat("Invalid initial tapes.")

        self.tapes = initial_tapes
        self.current_cells = [0] * self.tapes_count

    @classmethod
    def from_json(cls, filename: str):
        """
        Create machine instance from JSON configuration file.

        Expected JSON format:
        [
            tapes_count: int,
            Q: list[int],
            GAMMA: list[str],
            q: int,
            default_value: str,
            DELTA: dict with stringified keys: "(state, (sym1, sym2,...))" ->
                [new_state, [write1, move1], [write2, move2], ...],
            FINAL: list[int],
            initial_tapes: list of dicts {str(position): symbol}
        ]

        Args:
            filename: Path to JSON configuration file

        Returns:
            MultiTapeTuringMachine: Configured instance

        Raises:
            FileNotFoundError: If specified file doesn't exist
            JSONDecodeError: For invalid JSON formatting
            InvalidMachineTuringFormat: For invalid machine configuration
        """

        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)
            data[1] = set(data[1])
            data[2] = set(data[2])
            data[5] = {
                ast.literal_eval(key): ast.literal_eval(data[5][key]) for key in data[5]
            }
            data[6] = set(data[6])
            data[7] = [{int(key): dct[key] for key in dct} for dct in data[7]]
            return MultiTapeTuringMachine(*list(data))

    def get_state(self):
        """
        Get current machine state and symbols under all tape heads.

        Returns:
            tuple: (current_state, (tape1_symbol, tape2_symbol, ...))
        """
        current_values = []
        for i in range(self.tapes_count):
            if self.current_cells[i] not in self.tapes[i]:
                self.tapes[i][self.current_cells[i]] = self.default_value
            current_values.append(self.tapes[i][self.current_cells[i]])
        return (self.q, tuple(current_values))

    def _make_turn(self, turn: tuple):
        """
        Execute a single transition (state update, write, and moves).

        Args:
            turn: Transition tuple in format:
                (new_state, (tape1_write, tape1_move), (tape2_write, tape2_move), ...)

        Special behavior:
            - If a write operation uses '#' symbol, the cell is deleted
            - Moves can be 'R' (right), 'L' (left), or 'N' (no move)

        Raises:
            InvalidMachineTuringFormat: For invalid move directions
        """
        self.q = turn[0]

        for i in range(self.tapes_count):
            if self.current_cells[i] not in self.tapes[i]:
                self.tapes[i][self.current_cells[i]] = self.default_value
            self.tapes[i][self.current_cells[i]] = turn[i + 1][0]

            if turn[i + 1][0] == "#":
                del self.tapes[i][self.current_cells[i]]

            match turn[i + 1][1]:
                case "R":
                    self.current_cells[i] += 1

                case "L":
                    self.current_cells[i] -= 1

                case "N":
                    pass

                case _:
                    raise InvalidMachineTuringFormat("Invalid DELTA.")

    def __iter__(self):
        """Return the machine as an iterator for step-by-step execution."""
        return self

    def __next__(self):
        """
        Execute one machine step (transition).

        Returns:
            tuple: Executed transition tuple

        Raises:
            StopIteration: When entering a final state
            InvalidMachineTuringFormat: For undefined transitions
        """
        if self.q in self.FINAL:
            raise StopIteration

        current_state = self.get_state()

        if current_state not in self.DELTA:
            raise InvalidMachineTuringFormat("Invalid DELTA.")

        turn = self.DELTA[current_state]

        self._make_turn(turn)

        return turn

    def get_tape(self):
        """
        Get non-default tape contents for all tapes.

        Returns:
            list: List of dictionaries, each containing non-default cells for a tape
                   in format {position: symbol}
        """
        return [
            {key: value for key, value in tape.items() if value != self.default_value}
            for tape in self.tapes
        ]

    def get_result(self):
        """
        Extract results from all tapes starting at current head positions.

        For each tape:
            - Starts at current head position
            - Scans right until encountering default_value
            - Returns sequence of symbols

        Returns:
            tuple: Tuple of tuples containing symbol sequences for each tape
        """
        results = []
        for i in range(self.tapes_count):
            results.append([])
            while (
                self.current_cells[i] in self.tapes[i]
                and self.tapes[i][self.current_cells[i]] != self.default_value
            ):
                results[i].append(self.tapes[i][self.current_cells[i]])
                self.current_cells[i] += 1
            results[-1] = tuple(results[-1])
        return tuple(results)
