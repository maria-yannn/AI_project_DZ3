import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

# --- ТВОИ ПУТИ ---
# Папка с исходными таблицами
data_dir = r"C:\Users\Пользователь\Documents\AI_project\data"
# Имя файла (проверь, чтобы оно точно совпадало, включая расширение .xlsx)
file_name = "coprecipitation_GV0418-GV0437.xlsx" 
file_path = os.path.join(data_dir, file_name)

# Папка, куда сохраним график (рядом с paper.tex)
output_dir = r"C:\Users\Пользователь\Documents\AI_project\paper"
output_file = os.path.join(output_dir, "mass_spec_plot.png")

try:
    # Читаем Excel
    print(f"Загружаю данные из: {file_path}")
    df = pd.read_excel(file_path, sheet_name='report')
    
    # Берем колонки iBAQ (названия должны точно совпадать с шапкой в таблице)
    wt = pd.to_numeric(df['WT - iBAQ'], errors='coerce').fillna(0)
    dgag = pd.to_numeric(df['dGAG - iBAQ'], errors='coerce').fillna(0)
    
    # Для логарифмической шкалы заменяем нули на минимальное значение (например, 1000)
    # Иначе log10(0) выдаст ошибку
    min_val = 1000 
    wt = wt.replace(0, min_val)
    dgag = dgag.replace(0, min_val)
    
    plt.figure(figsize=(8, 8))
    # Рисуем точки
    plt.scatter(np.log10(wt), np.log10(dgag), alpha=0.6, c='blue', edgecolors='k', s=50)
    
    # Красная линия (где WT == dGAG)
    plt.plot([3, 10], [3, 10], 'r--', linewidth=2, label='y = x (равное содержание)')
    
    # Подписываем оси и заголовок
    plt.xlabel('log10(Интенсивность WT - iBAQ)', fontsize=12)
    plt.ylabel('log10(Интенсивность dGAG - iBAQ)', fontsize=12)
    plt.title('Сравнение белков в осадке WT и dGAG', fontsize=14)
    plt.legend()
    plt.grid(True, linestyle=':', alpha=0.7)
    
    # Создаем папку paper, если ее вдруг нет
    os.makedirs(output_dir, exist_ok=True)
    
    # Сохраняем
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✅ График успешно сохранен по пути: {output_file}")
    
except Exception as e:
    print(f"❌ Ошибка: {e}")
    print("Проверь, что файл Excel лежит в папке data и называется точно так же.")
    