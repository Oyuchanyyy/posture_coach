import csv
import matplotlib.pyplot as plt
from advisor import find, BAD_SCORE

# 平均の秒数
WINDOW = 30

# 移動平均
def mov_ave(values):

    result = []

    for i in range(len(values)):

        # 直前30秒を平均した値をリストに
        start = max(0, i - WINDOW + 1)
        window = values[start:i + 1]
        result.append(sum(window) / len(window))

    return result

# graphの表示
def show_graph(path):

    secs = []
    scores = []

    # csvを読み込む
    with open(path, newline="") as f:

        reader = csv.reader(f)
        next(reader)

        # 列の値をリストに追加
        for row in reader:

            secs.append(int(row[0]) / 60)
            scores.append(int(row[1]))

    # 平均前と平均後を重ねた折れ線グラフ
    plt.plot(secs, scores, alpha=0.3, label="score")
    plt.plot(secs, mov_ave(scores), label="30s average")

    #横線
    plt.axhline(BAD_SCORE, color="red", linestyle="--", label=f"bad score (< {BAD_SCORE})")

    onset = find(path)

    # 縦線
    if onset is not None:

        plt.axvline(onset / 60, color="green", label="onset")

    # グラフの単位、タイトル等
    plt.xlabel("time [min]")
    plt.ylabel("score")
    plt.title("Posture score")

    # グラフの保存、表示等
    plt.legend()
    plt.savefig("docs/graph.png")
    plt.show()

if __name__ == "__main__":
    show_graph("logs/posture_20261210_121636.csv")