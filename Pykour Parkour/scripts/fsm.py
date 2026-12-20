class GameFSM:
    def __init__(self, initial_state, transitions, on_enter=None):
        self.state = initial_state
        self.transitions = transitions  # {(state, event_type): next_state}
        self.on_enter = on_enter or {}   # {state: callback_fn}
        self.previous_state = None

    def trigger(self, event):
        key = (self.state, event.type)
        if key in self.transitions:
            next_state = self.transitions[key]
            self.previous_state = self.state
            self.state = next_state
            if next_state in self.on_enter:
                self.on_enter[next_state](event)
            return True
        return False

    def is_state(self, state_name):
        return self.state == state_name
