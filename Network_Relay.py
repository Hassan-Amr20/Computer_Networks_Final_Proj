import random
import time

class Route:

    condition_key = {
        0: (1, 1, 1),
        1: (0.65, 0.6, 0.6),
        2: (0.4, 0.35, 0.3),
        3: (0.25, 0.25, 0.2),
        4: (0.1, 0.15, 0.1)
    }

    transitions = {
        0: [1, 2],
        1: [0, 2],
        2: [1, 3],
        3: [2, 4],
        4: [2, 3]
    }

    transition_weights = {
        0: [0.3, 0.7],
        1: [0.3, 0.7],
        2: [0.5, 0.5],
        3: [0.7, 0.3],
        4: [0.7, 0.3]
    }

    def __init__(self, address, traff_coef, stability, condition = 2):
            self.address = address
            self.traff_coef = traff_coef
            self.stability = stability
            self.condition = condition
            self.metrics = (0,0,0)
            self.timer = 0
            self.history = []
            self.start_time = time.time()
            

    def set_metrics(self):
        RTT = max(0, min(1, random.uniform(self.condition_key[self.condition][0] * 0.93, self.condition_key[self.condition][0] * 1.07)))
        P_Loss = max(0, min(1, random.uniform(self.condition_key[self.condition][1] * 0.93, self.condition_key[self.condition][1] * 1.07)))
        Jitt = max(0, min(1, random.uniform(self.condition_key[self.condition][2] * 0.93, self.condition_key[self.condition][2] * 1.07)))

        self.metrics = (RTT, P_Loss, Jitt)
        self.history.append({
        "timestamp": time.time() - self.start_time,
        "condition": self.condition,
        "RTT": RTT,
        "P_Loss": P_Loss,
        "Jitt": Jitt
                            })

    def get_metrics(self):
        return self.metrics

    def get_traff(self):
        return self.traff_coef

    def get_address(self):
        return self.address

    def get_history(self):
        return self.history

    def vary_condition(self, delta_time):
        self.timer += delta_time

        if self.timer >= 10:
            self.timer -= 10

            probability = 0.35 * (
                0.1 + 0.9 * (1 - self.stability) ** 1.95
            )

            if random.random() < probability:
                self.condition = random.choices(self.transitions[self.condition],weights=self.transition_weights[self.condition])[0]

address_table = dict()

class RelayRouter:
    selected_route = 0
    RTT_weight = 0.4
    P_Loss_weight = 0.35
    Jitt_weight = 0.25
    Traff_weight = 0.2


    def calc_route_score(self, address):
        R = address_table[address]
        RTT = R.get_metrics()[0]
        P_Loss = R.get_metrics()[1]
        Jitt = R.get_metrics()[2]
        Traff = R.get_traffic()

        score = RTT*self.RTT_weight + P_Loss*self.P_Loss_weight + Jitt*self.Jitt_weight + Traff*self.Traff_weight
        return score


    def check_routes(self, addresses):
        self.selected_route = address_table[addresses[0]]
        for address in addresses:
            testing_score = self.calc_route_score(address)
            if testing_score < self.calc_route_score(self.selected_route):
                self.selected_route = address



