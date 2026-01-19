import math
from itertools import combinations

INTERACTION_DELTA = 25
EVENT_TRIGGER_FRAMES = 3
EVENT_DECAY = 1


def center(b):
    x1, y1, x2, y2 = b
    return ((x1 + x2) // 2, (y1 + y2) // 2)


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


class RiskEngine:
    def __init__(self):
        self.prev_pair_dists = {}
        self.event_frames = 0
        self.crash_active = False
    def calculate_risk(self, frame, vehicles):
        centers = [center(v["bbox"]) for v in vehicles]
        interaction = False

        for i, j in combinations(range(len(centers)), 2):
            d = dist(centers[i], centers[j])
            key = (i, j)

            if key in self.prev_pair_dists:
                if abs(self.prev_pair_dists[key] - d) > INTERACTION_DELTA:
                    interaction = True

            self.prev_pair_dists[key] = d

        if interaction:
            self.event_frames += 1
        else:
            self.event_frames = max(0, self.event_frames - EVENT_DECAY)

        print(
            f"Vehicles: {len(vehicles)} | "
            f"Interaction: {interaction} | "
            f"EventFrames: {self.event_frames}"
        )

        if self.event_frames >= EVENT_TRIGGER_FRAMES:
            self.crash_active = True
            return True, "Crash interaction detected"

        if self.event_frames == 0:
            self.crash_active = False

        return False, None

