from one_tape_turing import InvalidMachineTuringFormat
from default_turing import DefaultTuringMachine
from semi_infiniy_turing import SemiInfinityTuringMachine
from multi_tape_turing import MultiTapeTuringMachine


if __name__ == "__main__":
    filename = input("Input json filename: ")
    print(
        "Choose turing machine type:\n"
        "1 - default turing machine\n"
        "2 - semi-infinity tape turing machine\n"
        "3 - multy-tape turing machine"
    )
    turing_type = int(input())
    match turing_type:
        case 1:
            tm = DefaultTuringMachine.from_json(filename)
        case 2:
            tm = SemiInfinityTuringMachine.from_json(filename)
        case 3:
            tm = MultiTapeTuringMachine.from_json(filename)
        case _:
            raise InvalidMachineTuringFormat("Incorrect type.")
    for x in tm:
        pass
    res = tm.get_result()
    print(res)
    
    # for factorial.json
    # print(len(res[3]))
