from collections import deque


def hasPairSum(targetSum, numbers):
    seen = set()
    for n in numbers:
        if targetSum - n in seen:
            return True
        seen.add(n)
    return False


def findWeakness(numbers, preamble):
    recent = deque(numbers[:preamble])
    for i in range(preamble, len(numbers)):
        n = numbers[i]
        if not hasPairSum(n, recent):
            return i
        else:
            recent.popleft()
            recent.append(n)
    raise ValueError("No weakness found")


def findEncryptionWeakness(numbers, preamble):
    weakness = findWeakness(numbers, preamble)
    targetSum = numbers[weakness]
    rangeSum = 0
    left = 0
    for right, n in enumerate(numbers):
        rangeSum += n
        while rangeSum > targetSum:
            rangeSum -= numbers[left]
            left += 1
        if rangeSum == targetSum:
            smallest = min(numbers[left : right + 1])
            largest = max(numbers[left : right + 1])
            return smallest + largest


def part_a(data, preamble=25):
    numbers = [int(n) for n in data.splitlines()]
    return numbers[findWeakness(numbers, preamble)]


def part_b(data, preamble=25):
    numbers = [int(n) for n in data.splitlines()]
    return findEncryptionWeakness(numbers, preamble)


def example_part_a(data: str) -> int:
    return part_a(data, preamble=5)


def example_part_b(data: str) -> int | None:
    return part_b(data, preamble=5)
