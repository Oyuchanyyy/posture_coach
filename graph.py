import csv
import matplotlib.pyplot as plt
from advisor import find, BAD_SCORE
import glob
from calc import mov_ave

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
    plt.savefig(path.replace(".csv", ".png"))
    plt.show()

if __name__ == "__main__":

    # 記録順に変更
    paths = sorted(glob.glob("logs/*.csv"))

    # 記録が無ければサンプルを使用
    if len(paths) == 0:

        paths = ["sample_logs/posture_20261214_160611.csv"]

    show_graph(paths[-1])