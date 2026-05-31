import os
import pandas as pd

DATASET_PATH = 'dataset.csv'

if os.path.exists(DATASET_PATH):
    try:
        df = pd.read_csv(DATASET_PATH, sep=None, engine='python', encoding='utf-8')
    except Exception:
        df = pd.read_csv(DATASET_PATH, sep=None, engine='python', encoding='cp1251')
else:
    df = None
    print(f"Файл {DATASET_PATH} не найден!")

if __name__ == '__main__':
    if df is not None:
        report_lines = []
        report_lines.append("ОТЧЕТ ПО АНАЛИЗУ ДАННЫХ")

        rows = df.shape[0]
        cols = df.shape[1]
        report_lines.append(f"Размерность данных: строк - {rows}, столбцов - {cols}\n")

        report_lines.append("Типы данных по столбцам")
        for col in df.columns:
            report_lines.append(f"Столбец '{col}': тип {df[col].dtype}")
        report_lines.append("")

        report_lines.append("Пропущенные значения")
        for col in df.columns:
            missing_count = df[col].isna().sum()
            report_lines.append(f"Столбец '{col}': {missing_count} пропусков")
        report_lines.append("")

        report_lines.append("Статистика по признакам")

        for col in df.columns:
            if df[col].dtype in ['int64', 'float64']:
                mean_val = df[col].mean()
                median_val = df[col].median()
                std_val = df[col].std()

                report_lines.append(f"Числовой столбец '{col}':")
                report_lines.append(f"  Среднее: {mean_val:.2f}")
                report_lines.append(f"  Медиана: {median_val:.2f}")
                report_lines.append(f"  Стандартное отклонение: {std_val:.2f}")
            else:
                unique_vals = df[col].dropna().unique()
                val_counts = df[col].value_counts()

                report_lines.append(f"Текстовый столбец '{col}':")
                report_lines.append(f"  Уникальные значения: {list(unique_vals)}")
                report_lines.append("  Частота:")
                for val in val_counts.index:
                    count = val_counts[val]
                    report_lines.append(f"    {val}: {count} раз")
            report_lines.append("")

        final_report = "\n".join(report_lines)

        print(final_report)

        with open('report.txt', 'w', encoding='utf-8') as f:
            f.write(final_report)

        print("Отчет записан в report.txt")