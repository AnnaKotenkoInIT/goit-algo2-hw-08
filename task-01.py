import random
import time
from collections import OrderedDict

class LRUCache:
    def __init__(self, capacity: int):
        self.cache = OrderedDict()
        self.capacity = capacity

    def get(self, key):
        if key not in self.cache:
            return -1

        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)

        self.cache[key] = value

        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)

# Without cache
def range_sum_no_cache(array, left, right):
    return sum(array[left:right + 1])

def update_no_cache(array, index, value):
    array[index] = value

# With cache
cache = LRUCache(1000)

def range_sum_with_cache(array, left, right):
    key = (left, right)

    cached_value = cache.get(key)

    if cached_value != -1:
        return cached_value

    result = sum(array[left:right + 1])
    cache.put(key, result)

    return result

def update_with_cache(array, index, value):
    array[index] = value

    # Invalidate all cached ranges that contain the updated index
    keys_to_remove = []

    for left, right in cache.cache.keys():
        if left <= index <= right:
            keys_to_remove.append((left, right))

    for key in keys_to_remove:
        del cache.cache[key]

# Query generator
def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [
        (
            random.randint(0, n // 2),
            random.randint(n // 2, n - 1)
        )
        for _ in range(hot_pool)
    ]

    queries = []

    for _ in range(q):
        if random.random() < p_update:
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)

            queries.append(("Update", idx, val))
        else:
            if random.random() < p_hot:
                left, right = random.choice(hot)
            else:
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)

            queries.append(("Range", left, right))

    return queries


# Performance testing
N = 100_000
Q = 50_000

array = [random.randint(1, 100) for _ in range(N)]
queries = make_queries(N, Q)

# Without cache
array_no_cache = array.copy()
start = time.perf_counter()

for query in queries:
    if query[0] == "Range":
        _, left, right = query
        range_sum_no_cache(array_no_cache, left, right)
    else:
        _, index, value = query
        update_no_cache(array_no_cache, index, value)

time_no_cache = time.perf_counter() - start

# With cache
array_cache = array.copy()
cache = LRUCache(1000)
start = time.perf_counter()

for query in queries:
    if query[0] == "Range":
        _, left, right = query
        range_sum_with_cache(array_cache, left, right)
    else:
        _, index, value = query
        update_with_cache(array_cache, index, value)

time_with_cache = time.perf_counter() - start


# Results
speedup = time_no_cache / time_with_cache
і
print(f"Without cache: {time_no_cache:.2f} s")
print(
    f"LRU cache    : {time_with_cache:.2f} s "
    f"(speedup ×{speedup:.2f})"
)