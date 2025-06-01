from abc import ABC, abstractmethod


class InvalidMachineTuringFormat(Exception):
    """Exception raised for invalid Turing machine configurations."""

    pass


class TuringMachine(ABC):
    """
    Abstract base class representing a Turing machine.

    Attributes:
        Q (set[int]): Set of machine states
        GAMMA (set): Tape alphabet symbols
        q (int): Current state identifier
        default_value: Default symbol for empty tape cells
        DELTA (dict): Transition function mapping (state, symbol) to (new_state, write_symbol, move)
        FINAL (set[int]): Set of accepting/halting states
        tape (dict[int, any]): Current tape contents with cell positions as keys
        current_cell (int): Current position of the tape head

    The Turing machine is defined by the 7-tuple (Q, GAMMA, q, default_value, DELTA, FINAL, initial_tape)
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
        Initialize the Turing machine with given parameters.

        Args:
            Q: Set of machine states (must contain integers)
            GAMMA: Tape alphabet symbols
            q: Initial state identifier
            default_value: Default symbol for empty tape cells (must be in GAMMA)
            DELTA: Transition dictionary with:
                key: (current_state, current_symbol)
                value: (new_state, write_symbol, move_direction)
            FINAL: Set of final states (must contain integers)
            initial_tape: Initial tape configuration as {position: symbol}

        Raises:
            InvalidMachineTuringFormat: For any invalid parameter configuration
        """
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

            if key[1] not in self.GAMMA or value[1] not in self.GAMMA:
                raise InvalidMachineTuringFormat("Invalid DELTA.")

            if value[2] not in ["R", "N", "L"]:
                raise InvalidMachineTuringFormat("Invalid DELTA.")

        if default_value not in self.GAMMA:
            raise InvalidMachineTuringFormat("Invalid dafault value.")

        self.default_value = default_value

        self.DELTA = DELTA.copy()

        for x in FINAL:
            if not isinstance(x, int):
                raise InvalidMachineTuringFormat("Invalid FINAL.")

        self.FINAL = FINAL.copy()

        for key, value in initial_tape.items():
            if not isinstance(key, int):
                raise InvalidMachineTuringFormat("Invalid initial tape.")
            if value not in self.GAMMA:
                raise InvalidMachineTuringFormat("Invalid initial tape.")

        self.tape = initial_tape
        self.current_cell = 0

    def get_state(self):
        """
        Get the current machine state and tape symbol.

        Returns:
            tuple: (current_state, current_symbol) at head position
        """
        if self.current_cell not in self.tape:
            self.tape[self.current_cell] = self.default_value
        return (self.q, self.tape[self.current_cell])

    @abstractmethod
    def _make_turn(self, turn: tuple):
        """
        Process a machine transition (abstract method).

        Args:
            turn: Transition tuple (new_state, write_symbol, move_direction)
        """
        pass

    def __iter__(self):
        """Return the Turing machine as an iterator."""
        return self

    def __next__(self):
        """
        Execute one machine step (transition).

        Returns:
            tuple: Executed transition (new_state, write_symbol, move_direction)

        Raises:
            StopIteration: When entering a final state
            InvalidMachineTuringFormat: For undefined transitions
        """
        if self.q in self.FINAL:
            raise StopIteration

        if self.get_state() not in self.DELTA:
            raise InvalidMachineTuringFormat("Invalid DELTA.")

        turn = self.DELTA[self.get_state()]

        self._make_turn(turn)

        return turn

    def get_tape(self):
        """
        Get non-default tape contents.

        Returns:
            dict: Tape cells with non-default values {position: symbol}
        """
        return {
            key: value
            for key, value in self.tape.items()
            if value != self.default_value
        }

    def get_result(self):
        """
        Extract result from tape starting at current position.

        Scans right from current head position until encountering default_value.

        Returns:
            tuple: Sequence of symbols from current position to first default value
        """
        result = []
        while (
            self.current_cell in self.tape
            and self.tape[self.current_cell] != self.default_value
        ):
            result.append(self.tape[self.current_cell])
            self.current_cell += 1
        return tuple(result)
