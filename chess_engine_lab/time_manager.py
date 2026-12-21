"""Time allocation for search."""
import time
class TimeManager:
    def __init__(self, limit_ms=5000):
        self.limit_ms=limit_ms; self.start=None
    def start_clock(self): self.start=time.monotonic(); return self
    def elapsed_ms(self):
        return 0 if self.start is None else (time.monotonic()-self.start)*1000
    def remaining_ms(self): return max(0,self.limit_ms-self.elapsed_ms())
    def expired(self): return self.elapsed_ms()>=self.limit_ms
    @staticmethod
    def allocate(remaining_ms, increment_ms=0, moves_to_go=30):
        if remaining_ms<=0: return 10
        budget=remaining_ms/max(1,moves_to_go)+increment_ms*0.8
        return int(max(10,min(budget,remaining_ms*0.4)))
