""" brute-force calculator for roll probabilities

>>> multiroll_total_combinations

"""

from itertools import product
from numpy import histogram
from functools import reduce
from collections import defaultdict
from collections import namedtuple

kh3_total = lambda rolls: sum(rolls) - min(rolls)
rolls_4d6rr1 = list(product(range(2, 7), repeat=4))
print(rolls_4d6rr1)
print("\n")
total_4d6rr1kh3 = [kh3_total(roll) for roll in rolls_4d6rr1]
counts, values = histogram(total_4d6rr1kh3, bins=range(6, 20))
combos_byrollresult = dict(zip(values, counts))
print(f"number of occurrences of each value: {combos_byrollresult}")
probs = [f"{count / sum(counts) * 100:.2f}" for count in counts]
print(f"chance of occurrence of each value: {dict(zip(values, probs))}")
#print(f"counts: {counts}")
cumcounts = reduce(lambda a, x: a + [a[-1]+x] if len(a) else [x], counts, [])
cumprobs = [f"{count / sum(counts) * 100:.2f}" for count in cumcounts]
print(f"cumulative chance of occurrence of each value: {dict(zip(values, cumprobs))}")

# the brute-force method fails here
# I waited about a minute for it to calculate the histogram for totals of 3 stat rolls.  it took 0.362s to do that for 2 stat rolls.
# Later I let it run and it took 3m30s to complete the histogram for 3 stat rolls.
NUM_STAT_ROLLS=2
def it_hist(it):
    results = defaultdict(lambda: 0)
    for value in it:
        results[value] += 1
    return results
rolls_6_4d6rr1 = product(rolls_4d6rr1, repeat=NUM_STAT_ROLLS)
def total_6rolls(rolls):
    return sum(sum(roll) - min(roll) for roll in rolls)
totals6 = (total_6rolls(rolls) for rolls in rolls_6_4d6rr1)
print(it_hist(totals6))

# okay so there's a less brute-force method where you
# product up all the combinations of stat rolls
# and then add the number of combinations that can produce those stat rolls
NUM_STAT_ROLLS=2
stat_combos = product(range(6, 19), repeat=NUM_STAT_ROLLS)
multiroll_bytotal = defaultdict(list)
for multiroll in stat_combos:
    multiroll_bytotal[sum(multiroll)] += (multiroll,)
print(f"rolls for multiple stats by grand total: {multiroll_bytotal}")

def statroll_combos(rolls, combos_byrollresult=combos_byrollresult):
    """
    References combos_byrollresult to find the total number of combinations of dice rolls
    which can give that total result for all stats.

    rolls: a list of tuples each containing the set of results of stat rolls with the given total.

    >>> statroll_combos([(6, 6)], {6: 1}) # total of 12
    1
    >>> statroll_combos([(6, 7), (7, 6)], {6: 1, 7: 4}) # total of 13
    8
    >>> statroll_combos([(6, 8), (7, 7), (8, 6)], {6: 1, 7: 4, 8: 10}) # total of 14
    36
    >>> statroll_combos([(6, 6, 6)], {6: 1}) # total of 18 for 3 stats
    1
    >>> statroll_combos([(6, 6, 7), (6, 7, 6), (7, 6, 6)], {6: 1, 7: 4}) # total of 19 for 3 stats
    12
    """
    combos_per_combo = lambda tup: reduce(lambda x, y: x*combos_byrollresult[y], tup, 1)
    return sum(combos_per_combo(combo) for combo in rolls)

multiroll_total_combinations = [(total, statroll_combos(rolls)) for total, rolls in multiroll_bytotal.items()]

##// multiroll_result = namedtuple("MultiRoll", ["total", "stat_values"] )
##// mr_results = [multiroll_result(total=sum(dice), stat_values

# uhh not sure
##  rolls_4d6rr1 = list(product(range(2, 7), repeat=4))
##  
##  rolls_4d6rr1kh3 = [kh3_total(rolls) for rolls in rolls_4d6rr1]
##  
##  print(histogram(rolls_4d6rr1kh3, bins=range(6,19)))
##  print(dict(zip(*reversed(histogram(rolls_4d6rr1kh3, bins=range(6,19))))))
##  
##  #totals_6_4d6rr1kh3 = 
