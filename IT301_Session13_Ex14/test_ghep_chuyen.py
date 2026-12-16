import random
from time import perf_counter

from ghep_chuyen import match_v1, match_v2, match_lines, route_of


ALGORITHMS = (match_v1, match_v2)


def test_kich_ban():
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
    original = requests[:]
    expected = ([("KH01", "KH03"), ("KH02", "KH05")], ["KH04", "KH06", "KH07"])
    for algorithm in ALGORITHMS:
        assert algorithm(requests) == expected
    assert match_lines(requests) == [
        "Ghép KH01 + KH03",
        "Ghép KH02 + KH05",
        "Còn chờ: KH04, KH06, KH07",
    ]
    assert requests == original


def test_chieu_va_chuan_hoa():
    requests = [
        ("KH01", " Mỹ Đình ", "Nội Bài"),
        ("KH02", "Nội Bài", "Mỹ Đình"),
        ("KH03", "mỹ đình", " nội bài "),
    ]
    assert route_of(" mỹ đình ", "Nội Bài ") == ("MỸ ĐÌNH", "NỘI BÀI")
    for algorithm in ALGORITHMS:
        assert algorithm(requests[:2]) == ([], ["KH01", "KH02"])
        assert algorithm(requests) == ([("KH01", "KH03")], ["KH02"])


def test_tu_ghep_va_thu_tu_cho():
    requests = [
        ("A", "X", "Y"),
        ("B", "P", "Q"),
        ("A", " x ", "y"),
        ("C", "X", "Y"),
        ("D", "X", "Y"),
        ("B", "p", " q "),
    ]
    for algorithm in ALGORITHMS:
        assert algorithm(requests[:3]) == ([], ["A", "B"])
        assert algorithm(requests) == ([("A", "C")], ["B", "D"])
        assert algorithm([("A", "X", "Y"), ("A", "Y", "X")]) == ([], ["A", "A"])


def test_rong_va_ghep_het():
    for algorithm in ALGORITHMS:
        assert algorithm([]) == ([], [])
        assert algorithm([("A", "X", "Y")]) == ([], ["A"])
        assert algorithm([("A", "X", "Y"), ("B", "X", "Y")]) == ([("A", "B")], [])
    assert match_lines([]) == ["Còn chờ: không có"]
    assert match_lines([("A", "X", "Y"), ("B", "X", "Y")]) == [
        "Ghép A + B",
        "Còn chờ: không có",
    ]


def test_200_danh_sach_ngau_nhien():
    rng = random.Random(14)
    places = ["X", "Y", "Z", " x ", " y ", "z", "Mỹ Đình", "mỹ đình"]
    for _ in range(200):
        requests = [
            (f"KH{rng.randrange(15):02d}", rng.choice(places), rng.choice(places))
            for _ in range(rng.randrange(101))
        ]
        original = requests[:]
        assert match_v1(requests) == match_v2(requests)
        assert requests == original


def test_du_lieu_lon():
    requests = [(f"A{i}", f"X{i}", f"Y{i}") for i in range(50000)]
    requests.extend((f"B{i}", f" x{i} ", f"y{i}") for i in range(50000))

    start = perf_counter()
    pairs, waiting = match_v2(requests)
    elapsed = perf_counter() - start

    assert len(pairs) == 50000 and waiting == []
    assert pairs == [(f"A{i}", f"B{i}") for i in range(50000)]
    assert elapsed < 1, elapsed


if __name__ == "__main__":
    tests = (
        test_kich_ban,
        test_chieu_va_chuan_hoa,
        test_tu_ghep_va_thu_tu_cho,
        test_rong_va_ghep_het,
        test_200_danh_sach_ngau_nhien,
        test_du_lieu_lon,
    )

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print(f"{len(tests)}/{len(tests)} kiểm tra đạt")
