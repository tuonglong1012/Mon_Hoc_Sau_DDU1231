from dung_chung import KHO_P2, cua_so

TAI_LIEU = "D3"
CAC_K = [1, 2]


def bang_ngu_canh(k, tai_lieu=TAI_LIEU):
    return cua_so(KHO_P2[tai_lieu], k)


def so_cap(k, tai_lieu=TAI_LIEU):
    return sum(len(nc) for _, nc in bang_ngu_canh(k, tai_lieu))


if __name__ == "__main__":
    for k in CAC_K:
        print(f"k = {k}: {so_cap(k)} cap")
        for tu, nc in bang_ngu_canh(k):
            print(" ", tu.encode("unicode_escape").decode(), "->", len(nc), "tu ngu canh")
