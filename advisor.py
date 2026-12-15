import csv
import glob
from calc import mov_ave

# N未満を不良姿勢、M秒続けば崩れている
BAD_SCORE = 70
BAD_SECONDS = 60

# csv読んで、崩れ始めの秒を返す。何もなければNone
def find(path):

    bad_start = None

    # csvを開く
    with open(path, newline="") as f:

        reader = csv.reader(f)

        # 見出し以外の1行も何もなかったら崩れ始めは無しと判断
        if next(reader, None) is None:

            return None

        secs = []
        scores = []

        # 1行ずつ読む
        for row in reader:

            # 1,2列目を数字にしておく
            secs.append(int(row[0]))
            scores.append(int(row[1]))


        # 平均した点数で判定
        for sec, score in zip(secs, mov_ave(scores)):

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

# 崩れ始め時間の平均処理
def ave_onset(folder):

    # 各csvファイルのデータ保管用
    onsets = []

    # 各々のcsvファイルから崩れ始める時間を抽出
    for path in glob.glob(f"{folder}/*.csv"):

        onset = find(path)

        # Noneでなかったらデータを追加
        if onset is not None:

            onsets.append(onset)

    # 全く何もなければそのまま返す
    if len(onsets) == 0:

        return None

    # 崩れ始めの時間の平均を返す
    return sum(onsets) / len(onsets)

if __name__ == "__main__":

    print(ave_onset("logs"))