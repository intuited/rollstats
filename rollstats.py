""" brute-force calculator for roll probabilities
"""

from itertools import product
from numpy import histogram
from functools import reduce
from collections import defaultdict
from collections import namedtuple

def generate_result_frequencies():
    """Finds out how many combinations there are which yield each possible value using 4d6rr1

    1s are rerolled as many times as needed, meaning that the result range is effectively 2-6.

    Also has some statistical analysis outputted because I haven't moved that to a better location yet.

    >>> generate_result_frequencies() # doctest: +ELLIPSIS
    combos: [(2, 2, 2, 2), (2, 2, 2, 3), ..., (6, 6, 6, 5), (6, 6, 6, 6)]
    number of occurrences of each value: {6: 1, 7: 4, 8: 10, 9: 21, 10: 38, 11: 58, 12: 79, 13: 94, 14: 100, 15: 91, 16: 70, 17: 42, 18: 17}
    chance of occurrence of each value: {6: '0.16', 7: '0.64', 8: '1.60', 9: '3.36', 10: '6.08', 11: '9.28', 12: '12.64', 13: '15.04', 14: '16.00', 15: '14.56', 16: '11.20', 17: '6.72', 18: '2.72'}
    cumulative chance of occurrence of each value: {6: '0.16', 7: '0.80', 8: '2.40', 9: '5.76', 10: '11.84', 11: '21.12', 12: '33.76', 13: '48.80', 14: '64.80', 15: '79.36', 16: '90.56', 17: '97.28', 18: '100.00'}
    {6: 1, 7: 4, 8: 10, 9: 21, 10: 38, 11: 58, 12: 79, 13: 94, 14: 100, 15: 91, 16: 70, 17: 42, 18: 17}

    """
    kh3_total = lambda rolls: sum(rolls) - min(rolls)
    rolls_4d6rr1 = list(product(range(2, 7), repeat=4))
    print(f"combos: {rolls_4d6rr1}")
    total_4d6rr1kh3 = [kh3_total(roll) for roll in rolls_4d6rr1]
    counts, values = histogram(total_4d6rr1kh3, bins=range(6, 20))
    ret = dict(zip(values, counts))
    print(f"number of occurrences of each value: {ret}")
    probs = [f"{count / sum(counts) * 100:.2f}" for count in counts]
    print(f"chance of occurrence of each value: {dict(zip(values, probs))}")
    cumcounts = reduce(lambda a, x: a + [a[-1]+x] if len(a) else [x], counts, [])
    cumprobs = [f"{count / sum(counts) * 100:.2f}" for count in cumcounts]
    print(f"cumulative chance of occurrence of each value: {dict(zip(values, cumprobs))}")
    return ret
result_frequencies = generate_result_frequencies()

def multiroll_combos_bruteforce(NUM_STAT_ROLLS=2):
    """ The brute-force method fails here.
    I waited about a minute for it to calculate the histogram for totals of 3 stat rolls.  it took 0.362s to do that for 2 stat rolls.
    Later I let it run and it took 3m30s to complete the histogram for 3 stat rolls.
    """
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

def statroll_combos(rolls, result_frequencies=result_frequencies):
    """
    References result_frequencies to find the total number of combinations of dice rolls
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
    combos_per_combo = lambda tup: reduce(lambda x, y: x*result_frequencies[y], tup, 1)
    return sum(combos_per_combo(combo) for combo in rolls)

def multiroll_bytotal(NUM_STAT_ROLLS=2):
    """ Generate the set of combinations of rolls for NUM_STAT_ROLLS stats.

    Returns it as a dictionary indexed by sum of the stats.

    >>> multiroll_bytotal(NUM_STAT_ROLLS=2) # doctest: +ELLIPSIS
    defaultdict(<class 'list'>, {12: [(6, 6)], 13: [(6, 7), (7, 6)], 14: [(6, 8), (7, 7), (8, 6)], ..., 34: [(16, 18), (17, 17), (18, 16)], 35: [(17, 18), (18, 17)], 36: [(18, 18)]})
    """
    stat_combos = product(range(6, 19), repeat=NUM_STAT_ROLLS)
    ret = defaultdict(list)
    for multiroll in stat_combos:
        ret[sum(multiroll)] += (multiroll,)
    return ret

def multiroll_total_combinations(result_frequencies=result_frequencies, NUM_STAT_ROLLS=2):
    """
    Okay, so there's a less brute-force method where you
    product up all the combinations of stat rolls
    and then add the number of combinations that can produce those stat rolls.

    This does that, and returns the frequencies of each possible total as a dictionary indexed by the total.

    >>> multiroll_total_combinations(NUM_STAT_ROLLS=2)
    {12: 1, 13: 8, 14: 36, 15: 122, 16: 344, 17: 840, 18: 1823, 19: 3576, 20: 6412, 21: 10588, 22: 16184, 23: 22972, 24: 30337, 25: 37284, 26: 42616, 27: 45204, 28: 44332, 29: 39968, 30: 32863, 31: 24336, 32: 15944, 33: 8974, 34: 4144, 35: 1428, 36: 289}
    >>> multiroll_total_combinations(NUM_STAT_ROLLS=3) # doctest: +ELLIPSIS
    {18: 1, 19: 12, 20: 78, 21: 367, 22: 1398, 23: 4554, 24: 13096, ..., 42: 22217965, ..., 50: 1096884, 51: 452865, 52: 150654, 53: 36414, 54: 4913}
    >>> multiroll_total_combinations(NUM_STAT_ROLLS=6) # doctest: +ELLIPSIS
    {36: 1, 37: 24, 38: 300, 39: 2606, 40: 17688, 41: 99912, 42: 488265, ..., 69: 583987836893914, ..., 106: 2806305600, 107: 357803964, 108: 24137569}
    """
    return dict( (total, statroll_combos(rolls)) for total, rolls in multiroll_bytotal(NUM_STAT_ROLLS).items() )

def statroll_stats(freqs):
    """
    Do a bit of statistical analysis of the roll frequencies.

    >>> statroll_stats(multiroll_total_combinations(NUM_STAT_ROLLS=6))
    36: 0.00000000%
    37: 0.00000000%
    38: 0.00000000%
    39: 0.00000000%
    40: 0.00000000%
    41: 0.00000000%
    42: 0.00000000%
    43: 0.00000000%
    44: 0.00000002%
    45: 0.00000007%
    46: 0.00000024%
    47: 0.00000076%
    48: 0.00000228%
    49: 0.00000651%
    50: 0.00001761%
    51: 0.00004541%
    52: 0.00011197%
    53: 0.00026475%
    54: 0.00060164%
    55: 0.00131686%
    56: 0.00278118%
    57: 0.00567684%
    58: 0.01121479%
    59: 0.02146999%
    60: 0.03987673%
    61: 0.07192733%
    62: 0.12611025%
    63: 0.21510264%
    64: 0.35719316%
    65: 0.57785205%
    66: 0.91128688%
    67: 1.40173421%
    68: 2.10415225%
    69: 3.08392126%
    70: 4.41515225%
    71: 6.17727711%
    72: 8.44976127%
    73: 11.30504453%
    74: 14.80015436%
    75: 18.96779836%
    76: 23.80805839%
    77: 29.28199485%
    78: 35.30845123%
    79: 41.76508179%
    80: 48.49411251%
    81: 55.31264991%
    82: 62.02659148%
    83: 68.44651604%
    84: 74.40349496%
    85: 79.76267858%
    86: 84.43281962%
    87: 88.37054869%
    88: 91.57908932%
    89: 94.10200611%
    90: 96.01333232%
    91: 97.40587036%
    92: 98.37952993%
    93: 99.03128465%
    94: 99.44779064%
    95: 99.70106975%
    96: 99.84706899%
    97: 99.92648268%
    98: 99.96702023%
    99: 99.98631078%
    100: 99.99479826%
    101: 99.99821522%
    102: 99.99945710%
    103: 99.99985728%
    104: 99.99996878%
    105: 99.99999465%
    106: 99.99999936%
    107: 99.99999996%
    108: 100.00000000%
    """
    total_freq = 0
    cumfreqs = []
    for total, freq in freqs.items():
        total_freq += freq
        cumfreqs += [ (total, total_freq) ]
    #print(cumfreqs)
    percentiles = dict( (total, f"{cumfreq / total_freq * 100:.8f}") for (total, cumfreq) in cumfreqs )
    for (total, pct) in percentiles.items():
        print(f"{total}: {pct}%")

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
