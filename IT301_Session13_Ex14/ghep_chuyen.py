def route_of(pickup, destination):
    return pickup.strip().upper(), destination.strip().upper()


def match_v1(requests):
    pairs = []
    waiting = []

    for customer, pickup, destination in requests:
        route = route_of(pickup, destination)

        for index, (waiting_route, waiting_customer) in enumerate(waiting):
            if waiting_route == route:
                if waiting_customer != customer:
                    pairs.append((waiting_customer, customer))
                    waiting.pop(index)
                break
        else:
            waiting.append((route, customer))

    return pairs, [customer for route, customer in waiting]


def match_v2(requests):
    pairs = []
    waiting = {}

    for customer, pickup, destination in requests:
        route = route_of(pickup, destination)
        waiting_customer = waiting.get(route)

        if waiting_customer is None:
            waiting[route] = customer
        elif waiting_customer != customer:
            pairs.append((waiting_customer, customer))
            del waiting[route]

    return pairs, list(waiting.values())


def match_lines(requests):
    pairs, waiting = match_v2(requests)
    lines = [f"Ghép {first} + {second}" for first, second in pairs]
    lines.append("Còn chờ: " + (", ".join(waiting) if waiting else "không có"))
    return lines


if __name__ == "__main__":
    requests = [
        ("KH01", "Mỹ Đình", "Nội Bài"),
        ("KH02", "Cầu Giấy", "Hoàn Kiếm"),
        ("KH03", " mỹ đình ", "nội bài"),
        ("KH04", "Nội Bài", "Mỹ Đình"),
        ("KH05", "cầu giấy", " hoàn kiếm "),
        ("KH06", "Giáp Bát", "Hà Đông"),
        ("KH06", " giáp bát ", "hà đông"),
        ("KH07", "Long Biên", "Đông Anh"),
    ]

    for line in match_lines(requests):
        print(line)

    print(match_v1(requests) == match_v2(requests))
