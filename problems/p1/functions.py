import random

FIELD_SIZE = 6
STAT_NAMES = ["Claw", "Fang", "Scale", "Tail"]
SCORE_TO_WIN = 10

def base_six_read(number):
    number = number.strip()
    if number == "":
        raise ValueError(number + " is not a valid integer.")
    value = 0
    power = 0
    for x in number[::-1]:
        if x == "-":
            value *= -1
            continue

        try:
            x = int(x)
        except:
            raise ValueError(number + " is not a valid integer.")
        
        if int(x) > 5:
            raise ValueError(number + " is not a base six number due to digit " + str(x))
        value += int(x) * (pow(6, power))
        power += 1

    return value

def base_six_string(number):
    value = ""
    sign = ""
    if number < 0:
        sign = "-"
        number *= -1

    while True:
        value = str(number % 6) + value
        number = int(number / 6)
        if number == 0:
            return sign + value

def read_beast(line):
    name = ""
    while line[0] not in "0123456789":
        name += line[0]
        line = line[1:]
        if len(line) == 0:
            return
    name = name.strip()    
    
    line = line.split(" ")
    for x in range(len(line)):
        try:
            line[x] = base_six_read(line[x])
        except:
            raise ValueError(line[x] + " is not a valid integer.")
    
    return [name, line[0], line[1], line[2], line[3], line[4]]

def read_deck(filename):
    deck = []
    with open(filename, "r") as f:
        contents = f.readlines()
    
    for line in contents:
        deck.append(read_beast(line))
        if deck[-1] == None:
            deck = deck[:-1]

    return deck

def initialize_field(deck):
    random.shuffle(deck)
    field = deck[:FIELD_SIZE]
    deck = deck[FIELD_SIZE:]
    return field, deck

def ability_string(stats):
    string = ""
    for x in range(len(STAT_NAMES)):
        string += base_six_string(stats[x]) + " " + STAT_NAMES[x]
        if x < len(STAT_NAMES) - 1:
            string += ", "
        if x == len(STAT_NAMES) - 2:
            string += "and "
    string += "."
    return string

def beast_string(beast):
    return "A " + beast[0] + ", worth " + base_six_string(beast[1]) + " points. It has " + ability_string(beast[2:])

def get_choice(options):
    while True:
        for i in range(len(options)):
            print(base_six_string(i + 1) + ": " + options[i])
        
        choice = input()
        try:
            choice = base_six_read(choice)
            if choice > len(options) or choice < 1:
                print("Choice out of range. Must be between 1 and " + base_six_string(len(options)))
            else:
                return choice - 1
        except:
            print("Selection must be a number.")

def roll_dice(num):
    out = 0
    for x in range(num):
        result = random.randint(1,6)
        print("Rolled a " + base_six_string(result))
        out += result
    print("Total: " + base_six_string(out))
    return out

def game():
    players = 2
    deck = read_deck("deck_a.txt") + read_deck("deck_b.txt")
    field, deck = initialize_field(deck)
    
    player_vps = [0 for x in range(players)]
    player_stats = [[0, 0, 0, 0] for x in range(players)]
    while True:
        for p_num in range(players):
            print("Player " + base_six_string(p_num + 1) + "'s turn.")
            print("You currently have " + base_six_string(player_vps[p_num]) + " victory points.")
            print("and")
            for i in range(len(STAT_NAMES)):
                print("+" + base_six_string(player_stats[p_num][i]) + " to " + STAT_NAMES[i])

            print("")
            print("Which beast will you persue?")
            beast = get_choice([beast_string(x) for x in field])

            print("")
            print("Which attribute will you use?")
            stat = get_choice(STAT_NAMES)

            print("")
            result = roll_dice(2)
            if player_stats[p_num][stat] > 0:
                result += player_stats[p_num][stat]
                print("+ " + base_six_string(player_stats[p_num][stat]) + " = " + base_six_string(result))
            if result >= field[beast][stat + 2]:
                print("You claimed the " + field[beast][0] + "!")

                player_stats[p_num][stat] += 1
                player_vps[p_num] += field[beast][1]
                if player_vps[p_num] >= SCORE_TO_WIN:
                    print("")
                    print("Player " + base_six_string(p_num + 1) + " wins!")
                    return ""
                field[beast] = deck.pop()
            else:
                print("You failed to claim the " + field[beast][0] + "!")
            
            print("")
