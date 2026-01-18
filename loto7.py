import csv
import os

# 次の回数を取得
def get_next_round(csv_file):
    if not os.path.exists(csv_file):
        return 1
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)
        rounds = [int(row[0]) for row in reader if row and row[0].isdigit()]
        return max(rounds) + 1 if rounds else 1

# 予想を追加
def add_prediction(csv_file, prediction_type, numbers):
    round_number = get_next_round(csv_file)
    numbers_str = ','.join(str(n) for n in numbers)
    with open(csv_file, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if os.path.getsize(csv_file) == 0:
            writer.writerow(['回数', 'タイプ', '数字'])
        writer.writerow([round_number, prediction_type, numbers_str])
    print(f"{round_number}回目の予想を追加しました：{prediction_type} → {numbers_str}")

# 一致数を計算
def check_accuracy(prediction_numbers, winning_numbers):
    return len(set(prediction_numbers) & set(winning_numbers))

# 全予想の一致数を更新
def analyze_all_predictions(csv_file, winning_numbers):
    rows = []
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        rows = list(reader)

    for row in rows[1:]:
        prediction_numbers = [int(n) for n in row[2].split(',')]
        accuracy = check_accuracy(prediction_numbers, winning_numbers)
        row.append(accuracy)

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['回数', 'タイプ', '数字', '一致数'])
        writer.writerows(rows[1:])

    print("全予想の一致数を更新しました")

# 強い数字ランキング
def analyze_strong_numbers(csv_file):
    number_counts = {}
    weighted_counts = {}

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)

        for row in reader:
            numbers = [int(n) for n in row[2].split(',')]
            accuracy = int(row[3])

            for num in numbers:
                number_counts[num] = number_counts.get(num, 0) + 1
                weighted_counts[num] = weighted_counts.get(num, 0) + accuracy

    sorted_counts = sorted(number_counts.items(), key=lambda x: x[1], reverse=True)
    sorted_weighted = sorted(weighted_counts.items(), key=lambda x: x[1], reverse=True)

    print("\n=== 出現回数ランキング ===")
    for num, count in sorted_counts:
        print(f"{num}: {count}回")

    print("\n=== 強い数字ランキング（重み付き） ===")
    for num, score in sorted_weighted:
        print(f"{num}: スコア {score}")

# 実行部分
add_prediction('loto7_predictions.csv', '対抗', [4,5,10,11,12,13,14])
analyze_all_predictions('loto7_predictions.csv', [1,3,5,7,9,11,13])
analyze_strong_numbers('loto7_predictions.csv')
def generate_honmei_prediction(csv_file):
    number_counts = {}
    weighted_counts = {}

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)

        for row in reader:
            # ★ 一致数が無い行はスキップ
            if len(row) < 4:
                continue

            numbers = [int(n) for n in row[2].split(',')]
            accuracy = int(row[3])

            for num in numbers:
                number_counts[num] = number_counts.get(num, 0) + 1
                weighted_counts[num] = weighted_counts.get(num, 0) + accuracy

    sorted_weighted = sorted(weighted_counts.items(), key=lambda x: x[1], reverse=True)

    lucky_nums = {1, 6, 7, 8, 9, 3}
    honmei = []

    for num, score in sorted_weighted:
        if num in lucky_nums:
            honmei.append(num)
        if len(honmei) == 7:
            break

    if len(honmei) < 7:
        for num, score in sorted_weighted:
            if num not in honmei:
                honmei.append(num)
            if len(honmei) == 7:
                break

    print("\n=== 本命予想（AI自動生成） ===")
    print(honmei)

    return honmei
honmei_numbers = generate_honmei_prediction('loto7_predictions.csv')
add_prediction('loto7_predictions.csv', '本命AI', honmei_numbers)
def generate_mix_prediction(csv_file):
    # 本命AIの一致数を直近5回分だけ集計
    honmei_scores = []

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)

        for row in reader:
            if len(row) < 4:
                continue

            type_name = row[1]
            accuracy = int(row[3])

            if type_name == "本命AI":
                honmei_scores.append(accuracy)

    # 直近5回だけに絞る
    honmei_scores = honmei_scores[-5:]

    # データが少ない場合の初期値
    if len(honmei_scores) == 0:
        avg_honmei = 0
    else:
        # ★ 重み付け（最新ほど重く）
        weights = [3, 2, 1, 1, 1]
        weights = weights[-len(honmei_scores):]

        weighted_sum = sum(s * w for s, w in zip(honmei_scores[::-1], weights[::-1]))
        avg_honmei = weighted_sum / sum(weights)

    print(f"\n=== 本命AIの直近平均一致数（重み付き）: {avg_honmei:.2f} ===")

    # ★ A-3 の比率変動ロジック
    if avg_honmei >= 3:
        honmei_count = 5
        taikou_count = 2
        print("→ 本命が絶好調のため、本命5:対抗2 に設定")
    elif avg_honmei >= 2:
        honmei_count = 4
        taikou_count = 3
        print("→ 本命が安定して強いため、本命4:対抗3 に設定")
    elif avg_honmei >= 1:
        honmei_count = 3
        taikou_count = 4
        print("→ 本命が弱いため、本命3:対抗4 に設定")
    else:
        honmei_count = 2
        taikou_count = 5
        print("→ 本命が不調のため、本命2:対抗5 に設定")

    # 強い数字ランキングを取得
    number_counts = {}
    weighted_counts = {}

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)

        for row in reader:
            if len(row) < 4:
                continue

            numbers = [int(n) for n in row[2].split(',')]
            accuracy = int(row[3])

            for num in numbers:
                number_counts[num] = number_counts.get(num, 0) + 1
                weighted_counts[num] = weighted_counts.get(num, 0) + accuracy

    sorted_weighted = sorted(weighted_counts.items(), key=lambda x: x[1], reverse=True)

    # 本命AIの予想を取得
    honmei = generate_honmei_prediction(csv_file)

    # 本命から必要数だけ採用
    honmei_pick = honmei[:honmei_count]

    # 対抗（強い数字）から必要数だけ採用（重複なし）
    taikou_pick = []
    for num, score in sorted_weighted:
        if num not in honmei_pick:
            taikou_pick.append(num)
        if len(taikou_pick) == taikou_count:
            break

    # ミックス予想を作成
    mix = honmei_pick + taikou_pick
    mix = sorted(mix)

    print("\n=== 学習型ミックス予想（A-3：流れを読むAI） ===")
    print(mix)

    return mix


# ★ CSVに追加（既存のミックスAIを置き換え）
mix_numbers = generate_mix_prediction('loto7_predictions.csv')
add_prediction('loto7_predictions.csv', 'ミックスAI', mix_numbers)
import random
def generate_random_mix_10(csv_file):
    # まず A-3 の比率を取得
    base_mix = generate_mix_prediction(csv_file)

    # 本命AIの数字（候補群）
    honmei = generate_honmei_prediction(csv_file)

    # 強い数字ランキング（対抗候補）
    number_counts = {}
    weighted_counts = {}

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)

        for row in reader:
            if len(row) < 4:
                continue
            numbers = [int(n) for n in row[2].split(',')]
            accuracy = int(row[3])
            for num in numbers:
                number_counts[num] = number_counts.get(num, 0) + 1
                weighted_counts[num] = weighted_counts.get(num, 0) + accuracy

    sorted_weighted = sorted(weighted_counts.items(), key=lambda x: x[1], reverse=True)
    taikou_candidates = [num for num, score in sorted_weighted]

    print("\n=== 10口ランダムミックス予想（A-3ベース） ===")

    for i in range(1, 11):
        # A-3 の比率を再取得（流れを読む）
        base_mix = generate_mix_prediction(csv_file)
        honmei_count = len(base_mix) - 2
        taikou_count = 7 - honmei_count

        # 本命からランダム選択
        honmei_pick = random.sample(honmei, honmei_count)

        # 対抗から重み付きランダム
        taikou_pick = []
        while len(taikou_pick) < taikou_count:
            num = random.choice(taikou_candidates)
            if num not in honmei_pick and num not in taikou_pick:
                taikou_pick.append(num)

        # 1口完成
        mix = sorted(honmei_pick + taikou_pick)

        print(f"{i}口目: {mix}")

        # CSV に保存（B方式）
        add_prediction(csv_file, f"10口AI_{i}", mix)
        import csv
import os

# 次の回数を取得
def get_next_round(csv_file):
    if not os.path.exists(csv_file):
        return 1
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)
        rounds = [int(row[0]) for row in reader if row and row[0].isdigit()]
        return max(rounds) + 1 if rounds else 1

# 予想を追加
def add_prediction(csv_file, prediction_type, numbers):
    round_number = get_next_round(csv_file)
    numbers_str = ','.join(str(n) for n in numbers)
    with open(csv_file, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if os.path.getsize(csv_file) == 0:
            writer.writerow(['回数', 'タイプ', '数字'])
        writer.writerow([round_number, prediction_type, numbers_str])
    print(f"{round_number}回目の予想を追加しました：{prediction_type} → {numbers_str}")

# 一致数を計算
def check_accuracy(prediction_numbers, winning_numbers):
    return len(set(prediction_numbers) & set(winning_numbers))

# 全予想の一致数を更新
def analyze_all_predictions(csv_file, winning_numbers):
    rows = []
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        rows = list(reader)

    for row in rows[1:]:
        prediction_numbers = [int(n) for n in row[2].split(',')]
        accuracy = check_accuracy(prediction_numbers, winning_numbers)
        row.append(accuracy)

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['回数', 'タイプ', '数字', '一致数'])
        writer.writerows(rows[1:])

    print("全予想の一致数を更新しました")

# 強い数字ランキング
def analyze_strong_numbers(csv_file):
    number_counts = {}
    weighted_counts = {}

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)

        for row in reader:
            numbers = [int(n) for n in row[2].split(',')]
            accuracy = int(row[3])

            for num in numbers:
                number_counts[num] = number_counts.get(num, 0) + 1
                weighted_counts[num] = weighted_counts.get(num, 0) + accuracy

    sorted_counts = sorted(number_counts.items(), key=lambda x: x[1], reverse=True)
    sorted_weighted = sorted(weighted_counts.items(), key=lambda x: x[1], reverse=True)

    print("\n=== 出現回数ランキング ===")
    for num, count in sorted_counts:
        print(f"{num}: {count}回")

    print("\n=== 強い数字ランキング（重み付き） ===")
    for num, score in sorted_weighted:
        print(f"{num}: スコア {score}")

# 実行部分
add_prediction('loto7_predictions.csv', '対抗', [4,5,10,11,12,13,14])
analyze_all_predictions('loto7_predictions.csv', [1,3,5,7,9,11,13])
analyze_strong_numbers('loto7_predictions.csv')
def generate_honmei_prediction(csv_file):
    number_counts = {}
    weighted_counts = {}

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)

        for row in reader:
            # ★ 一致数が無い行はスキップ
            if len(row) < 4:
                continue

            numbers = [int(n) for n in row[2].split(',')]
            accuracy = int(row[3])

            for num in numbers:
                number_counts[num] = number_counts.get(num, 0) + 1
                weighted_counts[num] = weighted_counts.get(num, 0) + accuracy

    sorted_weighted = sorted(weighted_counts.items(), key=lambda x: x[1], reverse=True)

    lucky_nums = {1, 6, 7, 8, 9, 3}
    honmei = []

    for num, score in sorted_weighted:
        if num in lucky_nums:
            honmei.append(num)
        if len(honmei) == 7:
            break

    if len(honmei) < 7:
        for num, score in sorted_weighted:
            if num not in honmei:
                honmei.append(num)
            if len(honmei) == 7:
                break

    print("\n=== 本命予想（AI自動生成） ===")
    print(honmei)

    return honmei
honmei_numbers = generate_honmei_prediction('loto7_predictions.csv')
add_prediction('loto7_predictions.csv', '本命AI', honmei_numbers)
def generate_mix_prediction(csv_file):
    # 本命AIの一致数を直近5回分だけ集計
    honmei_scores = []

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)

        for row in reader:
            if len(row) < 4:
                continue

            type_name = row[1]
            accuracy = int(row[3])

            if type_name == "本命AI":
                honmei_scores.append(accuracy)

    # 直近5回だけに絞る
    honmei_scores = honmei_scores[-5:]

    # データが少ない場合の初期値
    if len(honmei_scores) == 0:
        avg_honmei = 0
    else:
        # ★ 重み付け（最新ほど重く）
        weights = [3, 2, 1, 1, 1]
        weights = weights[-len(honmei_scores):]

        weighted_sum = sum(s * w for s, w in zip(honmei_scores[::-1], weights[::-1]))
        avg_honmei = weighted_sum / sum(weights)

    print(f"\n=== 本命AIの直近平均一致数（重み付き）: {avg_honmei:.2f} ===")

    # ★ A-3 の比率変動ロジック
    if avg_honmei >= 3:
        honmei_count = 5
        taikou_count = 2
        print("→ 本命が絶好調のため、本命5:対抗2 に設定")
    elif avg_honmei >= 2:
        honmei_count = 4
        taikou_count = 3
        print("→ 本命が安定して強いため、本命4:対抗3 に設定")
    elif avg_honmei >= 1:
        honmei_count = 3
        taikou_count = 4
        print("→ 本命が弱いため、本命3:対抗4 に設定")
    else:
        honmei_count = 2
        taikou_count = 5
        print("→ 本命が不調のため、本命2:対抗5 に設定")

    # 強い数字ランキングを取得
    number_counts = {}
    weighted_counts = {}

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)

        for row in reader:
            if len(row) < 4:
                continue

            numbers = [int(n) for n in row[2].split(',')]
            accuracy = int(row[3])

            for num in numbers:
                number_counts[num] = number_counts.get(num, 0) + 1
                weighted_counts[num] = weighted_counts.get(num, 0) + accuracy

    sorted_weighted = sorted(weighted_counts.items(), key=lambda x: x[1], reverse=True)

    # 本命AIの予想を取得
    honmei = generate_honmei_prediction(csv_file)

    # 本命から必要数だけ採用
    honmei_pick = honmei[:honmei_count]

    # 対抗（強い数字）から必要数だけ採用（重複なし）
    taikou_pick = []
    for num, score in sorted_weighted:
        if num not in honmei_pick:
            taikou_pick.append(num)
        if len(taikou_pick) == taikou_count:
            break

    # ミックス予想を作成
    mix = honmei_pick + taikou_pick
    mix = sorted(mix)

    print("\n=== 学習型ミックス予想（A-3：流れを読むAI） ===")
    print(mix)

    return mix


# ★ CSVに追加（既存のミックスAIを置き換え）
mix_numbers = generate_mix_prediction('loto7_predictions.csv')
add_prediction('loto7_predictions.csv', 'ミックスAI', mix_numbers)
import random
def generate_random_mix_10(csv_file):
    # まず A-3 の比率を取得
    base_mix = generate_mix_prediction(csv_file)

    # 本命AIの数字（候補群）
    honmei = generate_honmei_prediction(csv_file)

    # 強い数字ランキング（対抗候補）
    number_counts = {}
    weighted_counts = {}

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)

        for row in reader:
            if len(row) < 4:
                continue
            numbers = [int(n) for n in row[2].split(',')]
            accuracy = int(row[3])
            for num in numbers:
                number_counts[num] = number_counts.get(num, 0) + 1
                weighted_counts[num] = weighted_counts.get(num, 0) + accuracy

    sorted_weighted = sorted(weighted_counts.items(), key=lambda x: x[1], reverse=True)
    taikou_candidates = [num for num, score in sorted_weighted]

    print("\n=== 10口ランダムミックス予想（A-3ベース） ===")

    for i in range(1, 11):
        # A-3 の比率を再取得（流れを読む）
        base_mix = generate_mix_prediction(csv_file)
        honmei_count = len(base_mix) - 2
        taikou_count = 7 - honmei_count

        # 本命からランダム選択
        honmei_pick = random.sample(honmei, honmei_count)

        # 対抗から重み付きランダム
        taikou_pick = []
        while len(taikou_pick) < taikou_count:
            num = random.choice(taikou_candidates)
            if num not in honmei_pick and num not in taikou_pick:
                taikou_pick.append(num)

        # 1口完成
        mix = sorted(honmei_pick + taikou_pick)

        print(f"{i}口目: {mix}")

        # CSV に保存（B方式）
        add_prediction(csv_file, f"10口AI_{i}", mix)

        # ★ 追加：まとめ用リストに保存
        results.append(mix)

    # ★ 追加：10口まとめ表示
def generate_random_mix_10(csv_file):

    print("\n=== 10口ランダムミックス予想（A-3ベース） ===")

    results = []   # ← 追加

    for i in range(1, 11):

        base_mix = generate_mix_prediction(csv_file)
        honmei = generate_honmei_prediction(csv_file)

        honmei_count = len(base_mix) - 2
        taikou_count = 7 - honmei_count

        # 対抗候補の準備
        number_counts = {}
        weighted_counts = {}

        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if len(row) < 4:
                    continue
                numbers = [int(n) for n in row[2].split(',')]
                accuracy = int(row[3])
                for num in numbers:
                    number_counts[num] = number_counts.get(num, 0) + 1
                    weighted_counts[num] = weighted_counts.get(num, 0) + accuracy

        sorted_weighted = sorted(weighted_counts.items(), key=lambda x: x[1], reverse=True)
        taikou_candidates = [num for num, score in sorted_weighted]

        honmei_pick = random.sample(honmei, honmei_count)

        taikou_pick = []
        while len(taikou_pick) < taikou_count:
            num = random.choice(taikou_candidates)
            if num not in honmei_pick and num not in taikou_pick:
                taikou_pick.append(num)

        mix = sorted(honmei_pick + taikou_pick)

        print(f"{i}口目: {mix}")
        add_prediction(csv_file, f"10口AI_{i}", mix)

        results.append(mix)   # ← 追加

    # ★ 最後にまとめ表示
    print("\n=== 10口AIまとめ ===")
    for idx, r in enumerate(results, 1):
        print(f"{idx}口目: {r}")
generate_random_mix_10('loto7_predictions.csv')