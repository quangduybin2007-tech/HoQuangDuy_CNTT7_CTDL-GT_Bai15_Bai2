import platform
import timeit
from statistics import median
from ghep_chuyen import route_of, match_v1, match_v2


def count_v1(requests):
    waiting = []
    comparisons = 0
    trace = []

    for customer, pickup, destination in requests:
        route = route_of(pickup, destination)
        before = comparisons

        for index, (waiting_route, waiting_customer) in enumerate(waiting):
            comparisons += 1
            if waiting_route == route:
                if waiting_customer != customer:
                    waiting.pop(index)
                break
        else:
            waiting.append((route, customer))

        trace.append(comparisons - before)

    return comparisons, trace


class CountedRoute(tuple):
    comparisons = 0

    def __eq__(self, other):
        CountedRoute.comparisons += 1
        return tuple.__eq__(self, other)

    __hash__ = tuple.__hash__


def count_v2(requests):
    CountedRoute.comparisons = 0
    waiting = {}
    lookups = 0
    trace = []

    for customer, pickup, destination in requests:
        route = CountedRoute(route_of(pickup, destination))
        before = CountedRoute.comparisons
        lookups += 1
        waiting_customer = waiting.get(route)

        if waiting_customer is None:
            waiting[route] = customer
        elif waiting_customer != customer:
            del waiting[route]

        trace.append(CountedRoute.comparisons - before)

    return CountedRoute.comparisons, lookups, trace


def make_requests(n):
    return [(f"KH{i}", f"X{i}", f"Y{i}") for i in range(n)]


def main():
    print("Python:", platform.python_version())
    print("Hệ điều hành:", platform.platform())
    print("n | v1 (ms) | v2 (ms) | so sánh v1 | so sánh v2 | tra cứu v2")
    for n in (2000, 4000, 8000):
        requests = make_requests(n)
        first = median(timeit.repeat(lambda: match_v1(requests), repeat=3, number=1)) * 1000
        second = median(timeit.repeat(lambda: match_v2(requests), repeat=3, number=1)) * 1000
        count1, _ = count_v1(requests)
        count2, lookups, _ = count_v2(requests)

        print(f"{n} | {first:.6f} | {second:.6f} | {count1} | {count2} | {lookups}")

    requests = [(f"A{i}", f"X{i}", f"Y{i}") for i in range(50000)]
    requests.extend((f"B{i}", f" x{i} ", f"y{i}") for i in range(50000))
    elapsed = median(timeit.repeat(lambda: match_v2(requests), repeat=3, number=1))
    print(f"100.000 yêu cầu: {elapsed:.6f} giây")

    sample = [
        ("KH01", "Mỹ Đình", "Nội Bài"),
        ("KH02", "Cầu Giấy", "Hoàn Kiếm"),
        ("KH03", " mỹ đình ", "nội bài"),
        ("KH04", "Nội Bài", "Mỹ Đình"),
        ("KH05", "cầu giấy", " hoàn kiếm "),
        ("KH06", "Giáp Bát", "Hà Đông"),
        ("KH06", " giáp bát ", "hà đông"),
        ("KH07", "Long Biên", "Đông Anh"),
    ]
    print("Chạy tay V1:", count_v1(sample))
    print("Chạy tay V2:", count_v2(sample))


if __name__ == "__main__":
    main()
