"""Writes baseline.log and current.log for a mock checkout service."""
import random, uuid
random.seed(7)
def ok(): return f"2026-12-16T10:{random.randint(0,59):02d}:00Z INFO checkout completed order_{random.randint(10000,99999)} in {random.randint(40,300)}ms"
def cache(): return f"2026-12-16T10:{random.randint(0,59):02d}:00Z WARN cache miss for key 'cart:{uuid.uuid4()}'"
def retry(): return f"2026-12-16T10:{random.randint(0,59):02d}:00Z WARN payment provider retry {random.randint(1,3)} for order_{random.randint(10000,99999)}"
def pool(): return f"2026-12-16T11:{random.randint(0,59):02d}:00Z ERROR db pool exhausted: 50 of 50 connections busy, waited {random.randint(5,30)}s"
base = [ok() for _ in range(900)] + [cache() for _ in range(80)] + [retry() for _ in range(20)]
cur = [ok() for _ in range(700)] + [cache() for _ in range(70)] + [retry() for _ in range(90)] + [pool() for _ in range(40)]
random.shuffle(base); random.shuffle(cur)
open("data/baseline.log", "w").write("\n".join(base) + "\n")
open("data/current.log", "w").write("\n".join(cur) + "\n")
