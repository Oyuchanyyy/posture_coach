import csv

# N未満を不良姿勢、M秒続けば崩れている
BAD_SCORE = 70
BAD_SECONDS = 60

# csv読んで、崩れ始めの秒を返す。何もなければNone
def find(path):

    bad_start = None

    # sample_logsにcsvが入る
    with open(path, newline="") as f:

        reader = csv.reader(f)
        next(reader)

        # 1行ずつ読む
        for row in reader:

            # 1,2列目を数字にしておく
            sec = int(row[0])
            score = int(row[1])

            # スコアが70未満であるか
            if score < BAD_SCORE:

                # 不良姿勢時が無ければ、そのスタートの時間を入れる
                if bad_start is None:

                    bad_start = sec

                # 不良姿勢が60秒以上続けば、そのスタートの時間を返す
                if sec - bad_start >= BAD_SECONDS:

                    return bad_start

            # 姿勢が直ったら記録消去
            else:

                bad_start = None

    return None

print(find("logs/posture_20261210_121636.csv"))