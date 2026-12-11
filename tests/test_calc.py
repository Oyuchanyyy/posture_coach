from calc import angle_score, ratio_score

# 角度が2度ずれたら5点減点
def test_angle_score():

    assert angle_score(2) == 5

# 比率が10%縮んだら25点減点
def test_ratio_score():

    assert ratio_score(0.1) == 25

# 角度が50度を超えたときは100点減点
def test_angle_score_limit():

    assert angle_score(50) == 100

# 比率がマイナスの時は0点、100%を超えたときは点100点減点
def test_ratio_score_limit():

    assert ratio_score(-0.1) == 0
    assert ratio_score(1.5) == 100