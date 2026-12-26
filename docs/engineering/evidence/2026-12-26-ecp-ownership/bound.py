"""Check the remaining-work bound for the count observer between resets."""
def check():
    transitions = 0
    for left in range(5):
        for expected in range(256):
            before = 255 * left + expected
            if left:
                assert 255 * (left - 1) + expected < before  # fallback
            for observed in range(1, 256):
                # Allow all depths. Depth refusal can only remove transitions.
                cost = int(observed != expected)
                if cost > left:
                    continue
                after = 255 * (left - cost) + observed - 1
                assert 0 <= after < before
                transitions += 1
    print('Count model checked', transitions, 'admitted record transitions')
    print('Bound from four units and expected zero: 1020 records plus attempts combined')


if __name__ == '__main__':
    check()
