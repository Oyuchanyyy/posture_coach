import csv
import matplotlib.pyplot as plt
from advisor import find, BAD_SCORE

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

    # 折れ線グラフ
    plt.plot(secs, scores)

    #横線
    plt.axhline(BAD_SCORE, color="red", linestyle="--")

    onset = find(path)

    # 縦線
    if onset is not None:

        plt.axvline(onset / 60, color="orange")

    # グラフの単位、タイトル等
    plt.xlabel("time [min]")
    plt.ylabel("score")
    plt.title("Posture score")

    plt.savefig("docs/graph.png")
    plt.show()

if __name__ == "__main__":
    show_graph("logs/posture_20261210_121636.csv")