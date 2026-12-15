from advisor import find

# テスト用csv作成
def make_csv(folder, scores):

    path = folder / "test.csv"
    lines = ["sec,score"]

    # secとscoreに時間と点数を代入
    for sec, score in enumerate(scores):

        lines.append(f"{sec},{score}")

    # それぞれのデータを改行で一つに
    path.write_text("\n".join(lines))
    return path

# 崩れ始めが10秒からの時
def test_find_onset(tmp_path):

    # 10秒は90点、その後110秒は50点
    scores = [90] * 10 + [50] * 110
    path = make_csv(tmp_path, scores)
    assert find(path) == 20

# 姿勢が崩れても30秒で直ったとき
def test_find_short(tmp_path):

    # 10秒は90点、その後30秒は50点、その後50秒は90点
    scores = [90] * 10 + [50] * 30 + [90] * 50
    path = make_csv(tmp_path, scores)
    assert find(path) is None

# 姿勢が崩れなかった時
def test_find_notbad(tmp_path):

    # 100秒90点
    scores = [90] * 100
    path = make_csv(tmp_path, scores)
    assert find(path) is None

# csvが空っぽの時
def test_find_empty(tmp_path):

    path = tmp_path / "empty.csv"
    path.write_text("")
    assert find(path) is None