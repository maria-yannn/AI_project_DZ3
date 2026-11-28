import pandas as pd

# Read interaktomika
df = pd.read_excel(r'C:\Users\Пользователь\Documents\AI_project\data\Данные интерактомики.xlsx')

# Show only rows with 'yes' in 'Представлен в обеих повторностях'
df_both = df[df['Представлен в обеих повторностях'] == 'yes']
print('=== Белки в обеих повторностях ===')
print(df_both[['ID', 'Навзвание', 'Представлен в обеих повторностях', 'Описание, функция']].to_string())
print()
print(f'Всего в обеих повторностях: {len(df_both)}')
print()

# Show SERRATE
serrate = df[df['ID'].str.contains('Q9ZVD0', na=False)]
print('=== SERRATE ===')
print(serrate[['ID', 'Навзвание', 'Представлен в обеих повторностях']].to_string())
print()

# Read dGAG Report
df2 = pd.read_excel(r'C:\Users\Пользователь\Documents\AI_project\data\dGAG Report - v2.xlsx')
print('Columns:', df2.columns.tolist())
print('Shape:', df2.shape)
print()
print(df2.head(5).to_string())